"""Factor timing under realistic constraints: an extension of Table 6.

The paper's timing portfolios (``timing.py``) are unconstrained mean-variance
portfolios of the market and five anomaly PCs. This module solves the same
problem each month, ``max_w  w' mu_t - (gamma / 2) w' Sigma w``, with the
same expected returns ``mu_t`` (one per strategy) and covariance ``Sigma``,
under one constraint at a time, each standing for an investor:

- ``"none"`` (C0): the paper's portfolio, scaled by ``gamma``.
- ``"leverage"`` (C1, funding): gross exposure at most ``LEVERAGE_CAP``
  times capital (2, as Regulation T's 50% margin). Gross exposure is
  ``|market weight| + 2 * sum |anomaly weight|``: an anomaly position of 1 is
  $1 long its long leg and $1 short its short leg. Measured on the
  anomaly portfolios, so stocks held in several anomalies are not netted.
- ``"vol_target"`` (C2, risk budget): the paper's direction, scaled to the
  same volatility ``VOL_TARGET`` every month. Only the mix of factors
  varies, not total risk: this separates rotation from scaling.
- ``"no_short_legs"`` (C3, short sales): the assets are the market and the
  100 decile legs (deciles 1 and 10 of each anomaly), each financed at the
  risk-free rate; every leg weight non-negative, the market (an index
  future) free. The legs' expected returns and covariance come from their
  loadings on the six factors over the estimation window (no alphas, so
  they stay inside the paper's model): ``mu_leg = B mu_t`` and
  ``Sigma_leg = B Sigma B' + D``.
  ``"legs_unconstrained"`` is the same asset space without the constraint,
  to show how much of C3's effect is the change of assets.

Weights on the PCs translate exactly into weights on the market and the 50
anomalies, because each PC is a fixed combination of market-adjusted,
rescaled anomaly returns (``preprocessing.py``):
``w_anomaly = Q w_PC / scale`` and
``w_market = w_MKT - sum(beta * w_anomaly)``.

**Scale.** Without constraints, the scale of a portfolio does not change its
Sharpe or information ratio; with them it decides when they bind. The risk
aversion ``gamma`` is set so that unconstrained factor investing runs at
``VOL_TARGET`` (10% a year) over the estimation window, and is the same for
every strategy and constraint.

**Designs** (``DESIGNS``; the README's Extension section):

1. The paper's sample, on both sources: ``"is"`` (estimated and evaluated
   on 1974-2017) and ``"oos"`` (estimated on 1974-1995, evaluated on
   1996-2017), as Table 6.
2. After publication, our build only (Kozak's deciles stop in 2017),
   evaluated on 2018-2025: ``"post_published"``, the published model held
   fixed (factors from 1974-1995, estimates from 1974-2017); as checks,
   ``"post_frozen"`` (estimates from 1974-1995 too) and ``"post_refit"``
   (factors and estimates from 1974-2017).
3. ``"real_time"``: factors from 1974-1995, estimates redone each January
   on every earlier month, evaluated on 1996-2025 (Kozak's to 2017) and
   reported over the whole span and before and after 2018. The two parts
   come from the same procedure and the same data, so their difference is
   the publication effect, not a change of source.

**Criteria, fixed before the first results.** The question is whether
timing still adds value once a constraint is imposed, so every constrained
timing strategy is compared with factor investing *under the same
constraint* (in sample, a constraint can only lower expected utility, so the
comparison with the unconstrained portfolio says nothing by itself):

- primary: the out-of-sample information ratio of factor timing over factor
  investing, both constrained. A constraint "removes the value of timing" if
  it is at or below zero, and "weakens" it if it is below the unconstrained
  portfolio's;
- secondary: the out-of-sample Sharpe ratio of constrained factor timing
  against unconstrained factor timing, and the realized certainty
  equivalent ``12 * (mean - gamma / 2 * variance)`` of each.

Their uncertainty is in ``timing_bootstrap.py``.

**Outputs**, in ``OUTPUT_DIR``: ``constrained_timing_monthly.parquet``
(every run's monthly returns, gross exposure and ex-ante utility),
``constrained_timing.csv`` (statistics by design, source, period,
constraint and strategy), ``constrained_timing_leverage_caps.csv`` (the
same for every leverage cap) and ``constrained_timing_allocations.parquet``
(average weight of every asset held).
"""

import functools
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime

import clarabel
import numpy as np
import pandas as pd
from scipy import linalg, optimize, sparse
from threadpoolctl import threadpool_limits

import build_anomaly_portfolios
import preprocessing
import pull_fama_french
import timing
from settings import (
    PUBLICATION_DATE,
    REPLICATION_END,
    REPLICATION_START,
    SPLIT_DATE,
    UPDATE_END,
    config,
)

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")

N_FACTORS = 5
VOL_TARGET = 0.10  # annual
LEVERAGE_CAP = 2.0
LEVERAGE_CAPS = (1.0, 2.0, 3.0, 5.0)  # robustness
LEGS = (1, 10)
CONSTRAINTS = (
    "none",
    "leverage",
    "vol_target",
    "no_short_legs",
    "legs_unconstrained",
)
LEG_CONSTRAINTS = ("no_short_legs", "legs_unconstrained")  # on the decile legs
# A run: one design, source, constraint and leverage cap (NaN unless leverage)
RUN_KEYS = ["design", "source", "constraint", "cap"]
TOLERANCE = 1e-9
# A portfolio whose mean gross exposure is below this holds nothing: its
# Sharpe and information ratios are ratios of solver rounding, so not reported
EMPTY_EXPOSURE = 1e-4
RESULTS_NAME = "constrained_timing"


########################################################################################
## From PC weights to anomaly weights
########################################################################################


@dataclass(frozen=True)
class Exposures:
    """The linear map from factor weights to market and anomaly weights.

    ``anomaly`` is ``(n_anomalies, k + 1)``: anomaly weights are
    ``anomaly @ w`` (the market column is zero). ``market`` is ``(k + 1,)``:
    the market weight is ``market @ w``.
    """

    anomaly: np.ndarray
    market: np.ndarray
    names: list


def exposures(eigenvectors, ret_scale, beta, k=N_FACTORS):
    pcs = eigenvectors.iloc[:, :k].to_numpy() / ret_scale.to_numpy()[:, None]
    anomaly = np.column_stack([np.zeros(len(pcs)), pcs])
    market = np.eye(k + 1)[0] - beta.to_numpy() @ anomaly
    return Exposures(anomaly, market, list(eigenvectors.index))


def gross_exposure(w, ex):
    """``|market weight| + 2 * sum |anomaly weight|`` for one weight vector."""
    return abs(ex.market @ w) + 2 * np.abs(ex.anomaly @ w).sum()


########################################################################################
## One month's problem under each constraint
########################################################################################


def unconstrained(mu, sigma, gamma):
    return np.linalg.solve(sigma, mu) / gamma


def leverage_solver(sigma, gamma, ex, cap):
    """Prepare the sparse gross-exposure QP once per estimation block.

    For z = [market weight, 2 * anomaly weights], the auxiliary variables
    satisfy -u <= z <= u and sum(u) <= cap. Only expected returns change
    between months. Clarabel minimizes the negative mean-variance utility.
    """
    k = len(sigma)
    exposure = sparse.csc_matrix(np.vstack([ex.market, 2 * ex.anomaly]))
    n = exposure.shape[0]
    identity = sparse.eye(n)
    constraints = sparse.bmat(
        [
            [exposure, -identity],
            [-exposure, -identity],
            [sparse.csc_matrix((1, k)), np.ones((1, n))],
        ],
        format="csc",
    )
    bounds = np.r_[np.zeros(2 * n), cap]
    # A fixed positive change of objective units leaves every optimum unchanged.
    scale = timing.MONTHS_PER_YEAR / (gamma * VOL_TARGET**2)
    hessian = sparse.block_diag(
        [np.triu(scale * gamma * sigma), sparse.csc_matrix((n, n))], format="csc"
    )
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.presolve_enable = False  # the matrix must support q updates
    settings.tol_gap_abs = settings.tol_gap_rel = settings.tol_feas = 1e-10
    settings.max_threads = 1
    cone = [clarabel.NonnegativeConeT(len(bounds))]
    q = np.zeros(k + n)
    solver = clarabel.DefaultSolver(hessian, q, constraints, bounds, cone, settings)
    chol = linalg.cho_factor(sigma)

    def solve(mu):
        free = linalg.cho_solve(chol, mu) / gamma
        if gross_exposure(free, ex) <= cap:
            return free
        q[:k] = -scale * mu
        solver.update(q=q)
        result = solver.solve()
        w = np.asarray(result.x[:k])
        if (
            result.status != clarabel.SolverStatus.Solved
            or not np.isfinite(w).all()
            or gross_exposure(w, ex) > cap + 1e-8
        ):
            raise RuntimeError(
                f"Gross-exposure QP failed at cap {cap}: {result.status}"
            )
        return w

    return solve


def leverage_capped(mu, sigma, gamma, ex, cap, start=None):
    """One month's leverage-capped weights. The optimum is independent of start."""
    return leverage_solver(sigma, gamma, ex, cap)(mu)


def vol_targeted(mu, sigma, monthly_vol):
    """The unconstrained direction scaled to ``monthly_vol``."""
    direction = np.linalg.solve(sigma, mu)
    risk = np.sqrt(direction @ sigma @ direction)
    return direction * (monthly_vol / risk) if risk > 0 else direction


def nonnegative_leg_weights(means, sigma, gamma):
    """Solve the bound-constrained problem exactly as nonnegative least squares.

    The market weight is free. Substitute its first-order condition to get
    the Schur complement covariance of the legs. Its Cholesky factor is
    shared by all monthly right-hand sides.
    """
    if len(sigma) == 1:
        return means / (gamma * sigma[0, 0])
    beta = sigma[1:, 0] / sigma[0, 0]
    conditional = sigma[1:, 1:] - np.outer(beta, sigma[0, 1:])
    lower = linalg.cholesky(conditional, lower=True)
    rhs = (means[:, 1:] - means[:, :1] * beta) / gamma
    targets = linalg.solve_triangular(lower, rhs.T, lower=True).T
    legs = np.array([optimize.nnls(lower.T, target)[0] for target in targets])
    market = means[:, 0] / (gamma * sigma[0, 0]) - legs @ beta
    return np.column_stack([market, legs])


def long_legs_only(mu, sigma, gamma, start=None):
    """One month's weights with a free market position and non-negative legs."""
    return nonnegative_leg_weights(np.asarray(mu)[None, :], sigma, gamma)[0]


########################################################################################
## The decile legs (C3)
########################################################################################


def leg_returns(source, anomalies, data_dir=DATA_DIR):
    """Excess returns of deciles 1 and 10 of every anomaly, one column each."""
    rf = pull_fama_french.load_ff_factors("monthly", data_dir).set_index("date")["rf"]
    if source == "kozak":
        frames = {
            a: preprocessing.kozak_deciles(a, "ret10", data_dir) for a in anomalies
        }
    else:
        tidy = build_anomaly_portfolios.load_anomaly_portfolios(data_dir)
        tidy = tidy[tidy["anomaly"].isin(anomalies)]
        frames = {
            a: g.pivot(index="date", columns="decile", values="ret")
            for a, g in tidy.groupby("anomaly")
        }
    legs = {f"{a}_p{d}": frames[a][d] for a in anomalies for d in LEGS}
    total = pd.DataFrame(legs)
    return total.sub(rf.reindex(total.index), axis=0)


def leg_model(legs, factors, estimation):
    """Loadings ``B`` on the factors (with a constant) and residual variances.

    Returns ``(B, D)`` for the assets ``[MKT, legs...]``: the market's row is
    its own factor with no residual.
    """
    x = factors[estimation].to_numpy()
    x = np.column_stack([np.ones(len(x)), x])
    y = legs[estimation].to_numpy()
    coef, *_ = np.linalg.lstsq(x, y, rcond=None)
    residuals = y - x @ coef
    B = np.vstack([np.eye(factors.shape[1])[0], coef[1:].T])
    D = np.concatenate([[0.0], residuals.var(axis=0, ddof=1)])
    return B, D


########################################################################################
## Sample designs
########################################################################################


@dataclass(frozen=True)
class Design:
    """Where a run's factors, estimates and evaluation months come from.

    ``split``: betas, scales and PCs come from the months before it
    (``preprocessing.preprocess``). ``estimate_before``: forecasts, their
    residual covariance, the leg loadings and ``gamma`` come from the months
    before it (``None``: every month, in sample). ``evaluate_from``: the first
    month evaluated, through ``end``. With ``expanding``, the estimates are
    redone each January on every earlier month; ``gamma`` keeps its value of
    the first year, as an investor who chose a risk aversion once.
    """

    name: str
    sources: tuple
    split: datetime
    end: datetime
    estimate_before: datetime | None
    evaluate_from: datetime
    expanding: bool = False

    def end_for(self, source):
        """The last month for ``source``: Kozak's deciles stop in 2017."""
        return min(self.end, REPLICATION_END) if source == "kozak" else self.end

    def blocks(self, months):
        """``(estimation, evaluation)`` row masks, in time order."""
        months = pd.DatetimeIndex(months)
        evaluated = np.asarray(months >= pd.Timestamp(self.evaluate_from))
        if not self.expanding:
            if self.estimate_before is None:
                estimation = np.ones(len(months), dtype=bool)
            else:
                estimation = np.asarray(months < pd.Timestamp(self.estimate_before))
            return [(estimation, evaluated)]
        years = sorted(set(months[evaluated].year))
        return [
            (
                np.asarray(months < pd.Timestamp(year=year, month=1, day=1)),
                evaluated & np.asarray(months.year == year),
            )
            for year in years
        ]


SOURCES = preprocessing.SOURCES
DESIGNS = {
    d.name: d
    for d in (
        # 1. the paper's sample, as Table 6
        Design("is", SOURCES, SPLIT_DATE, REPLICATION_END, None, REPLICATION_START),
        Design("oos", SOURCES, SPLIT_DATE, REPLICATION_END, SPLIT_DATE, SPLIT_DATE),
        # 2. after publication: the published model, then two checks
        Design(
            "post_published",
            ("ours",),
            SPLIT_DATE,
            UPDATE_END,
            PUBLICATION_DATE,
            PUBLICATION_DATE,
        ),
        Design(
            "post_frozen",
            ("ours",),
            SPLIT_DATE,
            UPDATE_END,
            SPLIT_DATE,
            PUBLICATION_DATE,
        ),
        Design(
            "post_refit",
            ("ours",),
            PUBLICATION_DATE,
            UPDATE_END,
            PUBLICATION_DATE,
            PUBLICATION_DATE,
        ),
        # 3. in real time, re-estimated each January
        Design(
            "real_time",
            SOURCES,
            SPLIT_DATE,
            UPDATE_END,
            None,
            SPLIT_DATE,
            expanding=True,
        ),
    )
}


def periods(months):
    """Evaluation periods, labelled ``"YYYY-YYYY"``: the whole span and, if it
    spans ``PUBLICATION_DATE``, its parts before and after."""
    months = pd.DatetimeIndex(months)
    publication = pd.Timestamp(PUBLICATION_DATE)
    masks = [np.ones(len(months), dtype=bool)]
    if months.min() < publication <= months.max():
        masks += [np.asarray(months < publication), np.asarray(months >= publication)]
    return {f"{months[m].min().year}-{months[m].max().year}": m for m in masks}


########################################################################################
## Running every strategy under one constraint
########################################################################################


def risk_aversion(est, vol=VOL_TARGET):
    """``gamma`` at which unconstrained factor investing has volatility ``vol``."""
    mean = est.mean.to_numpy()
    sharpe_sq = timing.MONTHS_PER_YEAR * mean @ np.linalg.solve(est.sigma, mean)
    return np.sqrt(sharpe_sq) / vol


def solve_months(mu, solve):
    """Solve an entire block, evaluating a static portfolio only once."""
    if mu.empty:
        return mu.copy()
    rows = mu.to_numpy()
    if len(rows) > 1 and (rows == rows[0]).all():
        values = np.broadcast_to(solve(rows[:1]), rows.shape)
    else:
        values = solve(rows)
    return pd.DataFrame(values, index=mu.index, columns=mu.columns)


def factor_weights(constraint, mu, sigma, gamma, ex, cap=LEVERAGE_CAP):
    """Monthly weights on MKT and the PCs under a factor-space constraint."""
    s = sigma.to_numpy()
    if constraint == "leverage":
        solve = leverage_solver(s, gamma, ex, cap)
        return solve_months(mu, lambda rows: np.array([solve(m) for m in rows]))
    if constraint not in ("none", "vol_target"):
        raise KeyError(constraint)
    directions = solve_months(
        mu, lambda rows: linalg.solve(s, rows.T, assume_a="pos").T
    )
    if constraint == "none":
        return directions / gamma
    risk = np.sqrt(timing.quadratic_form(directions, sigma))
    mult = (VOL_TARGET / np.sqrt(timing.MONTHS_PER_YEAR)) / risk.where(risk > 0)
    return directions.mul(mult.fillna(0), axis=0)


def leg_weights(constraint, mu, sigma, gamma, B, D, names):
    """Monthly weights on the market and decile legs (C3 and its relaxation)."""
    mu_legs = pd.DataFrame(mu.to_numpy() @ B.T, index=mu.index, columns=names)
    s = B @ sigma.to_numpy() @ B.T + np.diag(D)
    if constraint == "no_short_legs":
        weights = solve_months(
            mu_legs, lambda rows: nonnegative_leg_weights(rows, s, gamma)
        )
    else:
        weights = solve_months(
            mu_legs, lambda rows: linalg.solve(s, rows.T, assume_a="pos").T / gamma
        )
    return weights, mu_legs, pd.DataFrame(s, index=names, columns=names)


def binding(constraint, free, ex, cap):
    """Months in which the unconstrained solution violates the constraint."""
    if constraint == "leverage":
        gross = free.apply(lambda row: gross_exposure(row.to_numpy(), ex), axis=1)
        return gross > cap + TOLERANCE
    if constraint == "vol_target":
        return pd.Series(True, index=free.index)
    return pd.Series(False, index=free.index)


def asset_weights(w, ex):
    """Factor weights as weights on the market and the 50 anomalies."""
    held = w.to_numpy()
    values = np.column_stack([held @ ex.market, held @ ex.anomaly.T])
    return pd.DataFrame(values, index=w.index, columns=[timing.MARKET, *ex.names])


def simulate(inputs, legs, design, constraint, cap=LEVERAGE_CAP):
    """Every strategy under one constraint, month by month, for one design.

    Returns ``(monthly, held)``. ``monthly`` has one row per month and
    strategy: the realized return ``ret``, the gross exposure, whether the
    constraint binds, and the ex-ante mean-variance utility
    ``w' mu - gamma / 2 w' Sigma w``, under the model of the month's
    estimation window. ``held`` is the matching weights on the assets
    actually held (the market and the anomalies, or the market and the
    decile legs), with a ``strategy`` column.
    """
    returns, predictors = inputs.factors(N_FACTORS)
    ex = exposures(inputs.eigenvectors, inputs.ret_scale, inputs.beta)
    names = [timing.MARKET, *legs.columns]
    assets = pd.concat([returns[timing.MARKET], legs], axis=1)
    assets.columns = names
    in_legs = constraint in LEG_CONSTRAINTS

    gamma, monthly, held = None, [], []
    for estimation, evaluation in design.blocks(returns.index):
        est = timing.estimate(returns, predictors, estimation)
        gamma = risk_aversion(est) if gamma is None else gamma
        if in_legs:
            B, D = leg_model(legs, returns, estimation)
        for strategy, mu in timing.expected_returns(est).items():
            mu = mu[evaluation]
            if in_legs:
                w, mu_x, sigma_x = leg_weights(
                    constraint, mu, est.sigma, gamma, B, D, names
                )
                r = timing.portfolio_returns(w, assets[evaluation])
                gross = w.abs().sum(axis=1)
                free = (
                    w
                    if constraint == "legs_unconstrained"
                    else leg_weights(
                        "legs_unconstrained", mu, est.sigma, gamma, B, D, names
                    )[0]
                )
                binds = (free.iloc[:, 1:] < -TOLERANCE).any(axis=1)
                positions = w
            else:
                w = factor_weights(constraint, mu, est.sigma, gamma, ex, cap)
                mu_x, sigma_x = mu, est.sigma
                r = timing.portfolio_returns(w, returns[evaluation])
                gross = w.apply(lambda row: gross_exposure(row.to_numpy(), ex), axis=1)
                free = (
                    w
                    if constraint == "none"
                    else factor_weights("none", mu, est.sigma, gamma, ex)
                )
                binds = binding(constraint, free, ex, cap)
                positions = asset_weights(w, ex)
            utility = (mu_x * w).sum(axis=1) - gamma / 2 * timing.quadratic_form(
                w, sigma_x
            )
            monthly.append(
                pd.DataFrame(
                    {
                        "month": r.index,
                        "strategy": strategy,
                        "ret": r.to_numpy(),
                        "gross": gross.to_numpy(),
                        "binds": np.asarray(binds, dtype=bool),
                        "mean_variance": utility.to_numpy(),
                    }
                )
            )
            held.append(positions.assign(strategy=strategy))
    return pd.concat(monthly, ignore_index=True).assign(gamma=gamma), pd.concat(held)


def allocations(held, legs):
    """Average weight and average share of gross exposure of every asset, by
    strategy and evaluation period. Without ``legs`` the assets are the market
    and the anomalies, and an anomaly position counts twice in the gross (a
    long leg and a short leg); with ``legs`` every asset counts once."""
    rows = []
    for strategy, w in held.groupby("strategy", sort=False):
        w = w.drop(columns="strategy")
        counts = pd.Series(1.0 if legs else 2.0, index=w.columns)
        counts[timing.MARKET] = 1.0
        exposure = w.abs() * counts
        share = exposure.div(exposure.sum(axis=1).replace(0, np.nan), axis=0)
        for period, mask in periods(w.index).items():
            rows.append(
                pd.DataFrame(
                    {
                        "strategy": strategy,
                        "period": period,
                        "asset": w.columns,
                        "mean_weight": w[mask].mean().to_numpy(),
                        "mean_share_of_gross": share[mask].mean().to_numpy(),
                    }
                )
            )
    return pd.concat(rows, ignore_index=True)


########################################################################################
## Statistics
########################################################################################


def summarize(r, benchmark, gamma, gross, binds, mean_variance):
    """One strategy's statistics over one period."""
    var = r.var()
    empty = gross.mean() < EMPTY_EXPOSURE
    return {
        "months": len(r),
        "sharpe": np.nan if empty else timing.sharpe_ratio(r),
        "information_ratio": (
            np.nan
            if empty or benchmark is None
            else timing.information_ratio(r, benchmark)
        ),
        "volatility": np.sqrt(timing.MONTHS_PER_YEAR * var),
        "certainty_equivalent": timing.MONTHS_PER_YEAR * (r.mean() - gamma / 2 * var),
        # in the paper's units: 2 * gamma * 12 * utility (Table 6 at gamma 1/2)
        "model_utility": 2 * gamma * timing.MONTHS_PER_YEAR * mean_variance.mean(),
        "mean_gross_exposure": gross.mean(),
        "binding_share": binds.mean(),
    }


def summary(monthly):
    """Statistics by run, evaluation period and strategy, from ``monthly``.

    A run is one design, source, constraint and cap; each strategy's
    information ratio is against factor investing in the same run and period.
    """
    rows = []
    for key, run in monthly.groupby(RUN_KEYS, sort=False, dropna=False):
        values = ["ret", "gross", "binds", "mean_variance"]
        wide = run.pivot(index="month", columns="strategy", values=values)
        gamma = run["gamma"].iloc[0]
        for period, mask in periods(wide.index).items():
            part = wide[mask]
            benchmark = part["ret"]["factor_investing"]
            for strategy in timing.STRATEGIES:
                stats = summarize(
                    part["ret"][strategy],
                    None if strategy == "factor_investing" else benchmark,
                    gamma,
                    part["gross"][strategy],
                    part["binds"][strategy].astype(bool),
                    part["mean_variance"][strategy],
                )
                labels = dict(zip(RUN_KEYS, key, strict=True))
                rows.append(
                    labels
                    | {"period": period, "strategy": strategy, "gamma": gamma}
                    | stats
                )
    return pd.DataFrame(rows)


########################################################################################
## Every design, source and constraint, in parallel
########################################################################################


def load(source, split, end, data_dir=DATA_DIR):
    """Inputs and decile legs for one source and preprocessing window."""
    inputs = preprocessing.build_inputs(source, data_dir, split=split, end=end)
    legs = leg_returns(source, list(inputs.ret.columns), data_dir)
    return inputs, legs.reindex(inputs.dates)


def jobs():
    """``(design, source, constraint, cap)`` for every run, slowest first."""
    out = []
    for design in DESIGNS.values():
        for source in design.sources:
            for constraint in CONSTRAINTS:
                caps = LEVERAGE_CAPS if constraint == "leverage" else (np.nan,)
                out += [(design.name, source, constraint, cap) for cap in caps]
    slow = ("leverage", "no_short_legs")
    return sorted(out, key=lambda job: job[2] not in slow)


def run_job(design_name, source, constraint, cap, data_dir=DATA_DIR, *, prepared=None):
    """One run: its monthly frame and, at the main cap, its allocations."""
    design = DESIGNS[design_name]
    inputs, legs = prepared or load(
        source, design.split, design.end_for(source), data_dir
    )
    solve_cap = LEVERAGE_CAP if np.isnan(cap) else cap
    monthly, held = simulate(inputs, legs, design, constraint, solve_cap)
    labels = dict(zip(RUN_KEYS, (design_name, source, constraint, cap), strict=True))
    main_run = np.isnan(cap) or cap == LEVERAGE_CAP
    in_legs = constraint in LEG_CONSTRAINTS
    weights = allocations(held, in_legs).assign(**labels) if main_run else None
    return monthly.assign(**labels), weights


def run_design(indexed_jobs, prepared):
    """Reuse one prepared panel for every constraint in a design/source pair."""
    with threadpool_limits(limits=1, user_api="blas"):
        return [(i, run_job(*job, prepared=prepared)) for i, job in indexed_jobs]


def run_all(data_dir=DATA_DIR, workers=None):
    """Run design/source pairs in parallel, reading each input window once."""
    todo = jobs()
    load_window = functools.cache(load)
    groups = {}
    for i, job in enumerate(todo):
        groups.setdefault(job[:2], []).append((i, job))
    results = [None] * len(todo)
    n_workers = min(workers or os.cpu_count() or 1, len(groups))
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        futures = {}
        for (name, source), group in groups.items():
            design = DESIGNS[name]
            prepared = load_window(
                source, design.split, design.end_for(source), data_dir
            )
            futures[pool.submit(run_design, group, prepared)] = (name, source)
        for done, future in enumerate(as_completed(futures), start=1):
            for i, result in future.result():
                results[i] = result
            print(f"[{done}/{len(groups)}] {' '.join(futures[future])}", flush=True)
    first = [*RUN_KEYS, "strategy", "month"]
    monthly = pd.concat([m for m, _ in results], ignore_index=True)
    monthly = monthly[first + [c for c in monthly.columns if c not in first]]
    monthly = monthly.sort_values(first, kind="stable", ignore_index=True)
    weights = pd.concat([w for _, w in results if w is not None], ignore_index=True)
    weights = weights.sort_values(RUN_KEYS, kind="stable", ignore_index=True)
    return monthly, weights


def main_runs(table):
    """The rows at the main leverage cap (and every other constraint)."""
    return table[table["cap"].isna() | (table["cap"] == LEVERAGE_CAP)]


def main():
    monthly, weights = run_all()
    stats = summary(monthly)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    monthly.to_parquet(OUTPUT_DIR / f"{RESULTS_NAME}_monthly.parquet", index=False)
    weights.to_parquet(OUTPUT_DIR / f"{RESULTS_NAME}_allocations.parquet", index=False)
    main_runs(stats).to_csv(OUTPUT_DIR / f"{RESULTS_NAME}.csv", index=False)
    stats[stats["constraint"] == "leverage"].to_csv(
        OUTPUT_DIR / f"{RESULTS_NAME}_leverage_caps.csv", index=False
    )
    show = ["sharpe", "information_ratio", "certainty_equivalent", "binding_share"]
    groups = main_runs(stats).groupby(["design", "source", "period"], sort=False)
    with pd.option_context("display.width", 200, "display.max_rows", 200):
        for (design, source, period), g in groups:
            print(f"\n== {design}, {source}, {period}")
            print(g.set_index(["constraint", "strategy"])[show].round(2).to_string())


if __name__ == "__main__":
    main()
