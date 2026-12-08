"""Table 2 of Haddad, Kozak and Santosh (2020): the market and PC1-PC5 on their own bm.

For the excess market return (on the log market bm) and each of the five
largest anomaly PCs (on the PC's own bm, ``preprocessing.py``), over
1974-01 to 2017-12:

- ``coef``, ``t_nw``: the predictive slope and its Newey-West t (24 lags);
- ``bias``, ``p_value``: from a parametric bootstrap under the null of no
  predictability. A restricted VAR(1) (the return is its mean plus noise,
  the bm an AR(1)) is fitted on the full sample; 10,000 histories are
  simulated by drawing its residual pairs with replacement, the bm
  starting at its first value. The return innovation of month t is paired
  with the innovation of the bm measured at the end of month t, which is
  the predictor two rows later (``preprocessing.PREDICTOR_LAG``): that
  pair carries the correlation behind the Stambaugh bias (-0.85 for the
  market on Kozak's deciles, against -0.07 one row later). The
  bias is the mean simulated slope (the true slope is zero), the p-value
  two-sided, the share of simulated |t| at least the actual |t| (the
  paper does not say; two-sided matches its p-values, one-sided gives
  0.27 instead of 0.48 for PC5 on Kozak's deciles);
- ``r2``, ``oos_r2``: in-sample R2, and the out-of-sample R2 on 1996-2017
  from first-half coefficients (``predictive.r2``, in %);
- ``p90``, ``p95``, ``p99``: placebo critical values of the OOS R2 (Kelly
  and Pruitt 2013): six Gaussian AR(1) predictors with the first-half mean,
  autocorrelation and covariance of the six bm series, independent of the
  returns, 1,000 draws, each used to forecast the actual returns out of
  sample.

Units. Coefficients and biases are reported in the paper's units: percent
monthly return per unit of the predictor, with each anomaly's return and bm
spread scaled to the first-half volatility of the market's return and log
bm (``preprocessing`` scales them to one; the paper's equal-variance scaling
is to the market's, as in Kozak, Nagel and Santosh 2020). t-statistics,
p-values and R2 do not depend on units.

The update: our build again to ``UPDATE_END``, same method and split (in
sample 1974-2025, out of sample 1996-2025), checked at the "ours" level for
information, not as a target.

Outputs, in ``OUTPUT_DIR``: ``table2.csv`` (paper, Kozak's deciles, our
build and the update, one block of rows each) and ``table2.tex``.
"""

import numpy as np
import pandas as pd

import predictive
import preprocessing
import replication_targets
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE2_NAME = "table2"
N_BOOTSTRAP = 10_000
N_PLACEBO = 1_000
PLACEBO_PERCENTILES = {"p90": 90, "p95": 95, "p99": 99}
SEED = 20200224  # the paper's Advance Access date
# The month-t return moves with the bm measured at the end of month t, which
# is the predictor of row t + 1 + PREDICTOR_LAG
INNOVATION_OFFSET = 1 + preprocessing.PREDICTOR_LAG
ROWS = ["coef", "t_nw", "bias", "p_value", "r2", "oos_r2", *PLACEBO_PERCENTILES]
ROW_LABELS = {
    "coef": "Own bm",
    "t_nw": "(t, Newey-West)",
    "bias": "bias",
    "p_value": "p-value",
    "r2": "R2",
    "oos_r2": "OOS R2",
    "p90": "OOS R2 90th",
    "p95": "OOS R2 95th",
    "p99": "OOS R2 99th",
}
SOURCE_LABELS = {
    "paper": "Paper",
    "kozak": "Kozak's deciles",
    "ours": "Our build",
    "update": "Our build, to 2025",
}
CAPTION = (
    "Predicting the market and the five largest anomaly PCs with their own "
    "book-to-market ratio, as in Table 2 of Haddad, Kozak and Santosh (2020), "
    "1974-01 to 2017-12. Coefficients in percent, with anomaly returns and bm "
    "spreads scaled to the market's first-half volatility; Newey-West t with 24 "
    "lags; bias and p-value from 10,000 restricted VAR(1) bootstrap histories; "
    "R2 in percent; OOS R2 from coefficients fitted on 1974-1995 applied to "
    "1996-2017; the last three rows are placebo critical values of the OOS R2. "
    "The update (our build, to 2025) keeps the method and the split: in sample "
    "1974-2025, out of sample evaluated on 1996-2025."
)


def paper_units(inputs, columns):
    """Factor converting each column's slope to the paper's units."""
    fh = inputs.first_half
    pc_unit = 100 * inputs.mkt_ret[fh].std() / inputs.mkt_bm[fh].std()
    return pd.Series(
        [100.0 if c == preprocessing.MARKET else pc_unit for c in columns],
        index=columns,
    )


def regression_stats(returns, predictors, first_half):
    """Slope, Newey-West t, R2 and OOS R2 of each column on its own predictor."""
    fh = first_half.to_numpy()
    rows = {}
    for col in returns:
        y, x = returns[col].to_numpy(), predictors[col].to_numpy()
        slope, t = predictive.slope_and_nw_t(y, x)
        fitted = predictive.forecast(predictive.ols_forecaster, x, y, np.ones_like(fh))
        oos = predictive.forecast(predictive.ols_forecaster, x, y, fh)
        rows[col] = {
            "coef": slope,
            "t_nw": t,
            "r2": predictive.r2(y, fitted),
            "oos_r2": predictive.r2(y[~fh], oos[~fh]),
        }
    return pd.DataFrame(rows)


def null_var_bootstrap(y, x, n_sims, rng, offset=INNOVATION_OFFSET):
    """Simulated slopes and Newey-West t under the restricted VAR(1): ``(b, t)``.

    The return innovation of row t is drawn jointly with the bm innovation
    of row ``t + offset``; the bm innovations of rows 1 to ``offset - 1``
    are drawn on their own.
    """
    T = len(y)
    c, rho = predictive.ols(x[1:], x[:-1])
    v_all = x[1:] - c - rho * x[:-1]  # v_all[s - 1] is row s's innovation
    u = (y - y.mean())[: T - offset]
    v = v_all[offset - 1 :]
    draws = rng.integers(0, len(u), size=(n_sims, T))
    y_sim = y.mean() + u[draws]
    shocks = np.empty((n_sims, T + offset))
    shocks[:, offset:] = v[draws]
    shocks[:, 1:offset] = v_all[rng.integers(0, len(v_all), (n_sims, offset - 1))]
    x_sim = np.empty_like(y_sim)
    x_sim[:, 0] = x[0]
    for t in range(1, T):
        x_sim[:, t] = c + rho * x_sim[:, t - 1] + shocks[:, t]
    return predictive.slope_and_nw_t(y_sim, x_sim)


def bootstrap_stats(returns, predictors, actual_t, n_sims=N_BOOTSTRAP, seed=SEED):
    """Bias (mean simulated slope) and two-sided p-value (share of |t| >= actual)."""
    rng = np.random.default_rng(seed)
    rows = {}
    for col in returns:
        b, t = null_var_bootstrap(
            returns[col].to_numpy(), predictors[col].to_numpy(), n_sims, rng
        )
        p_value = (np.abs(t) >= abs(actual_t[col])).mean()
        rows[col] = {"bias": b.mean(), "p_value": p_value}
    return pd.DataFrame(rows)


def simulate_ar1(mean, rho, cov, n_periods, n_sims, rng):
    """Gaussian VAR(1) with diagonal ``rho``, stationary mean and covariance.

    Starts from the stationary distribution. Returns ``(n_sims, n_periods, k)``.
    """
    k = len(mean)
    a = np.diag(rho)
    shock_cov = cov - a @ cov @ a
    values, vectors = np.linalg.eigh(shock_cov)
    shock_root = vectors * np.sqrt(np.clip(values, 0, None))
    start_root = np.linalg.cholesky(cov)
    out = np.empty((n_sims, n_periods, k))
    dev = rng.standard_normal((n_sims, k)) @ start_root.T
    for t in range(n_periods):
        if t:
            dev = dev * rho + rng.standard_normal((n_sims, k)) @ shock_root.T
        out[:, t] = dev
    return out + mean


def placebo_critical_values(
    returns, predictors, first_half, n_sims=N_PLACEBO, seed=SEED
):
    """Percentiles of the OOS R2 of each return on a placebo AR(1) predictor."""
    rng = np.random.default_rng(seed)
    fh = first_half.to_numpy()
    p_fh = predictors[fh]
    rho = np.array([p_fh[c].autocorr() for c in p_fh])
    sims = simulate_ar1(
        p_fh.mean().to_numpy(), rho, p_fh.cov().to_numpy(), len(fh), n_sims, rng
    )
    rows = {}
    for j, col in enumerate(returns):
        y = returns[col].to_numpy()
        x = sims[:, :, j]
        # first-half OLS for every draw at once, then the second-half R2
        xd = x[:, fh] - x[:, fh].mean(axis=1, keepdims=True)
        slope = (xd * (y[fh] - y[fh].mean())).sum(axis=1) / (xd**2).sum(axis=1)
        e = y[~fh] - slope[:, None] * x[:, ~fh]  # the intercept does not move var(e)
        oos = 100 * (1 - e.var(axis=1) / y[~fh].var())
        rows[col] = {k: np.percentile(oos, q) for k, q in PLACEBO_PERCENTILES.items()}
    return pd.DataFrame(rows)


def table2(inputs, n_bootstrap=N_BOOTSTRAP, n_placebo=N_PLACEBO, seed=SEED):
    """Table 2 for one source: rows ``ROWS``, columns MKT, PC1-PC5."""
    returns, predictors = inputs.factors(preprocessing.N_FACTORS)
    stats = regression_stats(returns, predictors, inputs.first_half)
    boot = bootstrap_stats(returns, predictors, stats.loc["t_nw"], n_bootstrap, seed)
    crit = placebo_critical_values(
        returns, predictors, inputs.first_half, n_placebo, seed
    )
    table = pd.concat([stats, boot, crit]).loc[ROWS]
    units = paper_units(inputs, table.columns)
    table.loc[["coef", "bias"]] *= units
    return table


def paper_table():
    return pd.concat(
        [
            replication_targets.PAPER_TABLE2,
            replication_targets.PAPER_TABLE2_OOS_CRITICAL,
        ]
    ).loc[ROWS]


def combined_table(tables):
    """The paper's block, then one block per source: index ``(source, row)``."""
    blocks = {SOURCE_LABELS["paper"]: paper_table()}
    blocks.update({SOURCE_LABELS[s]: t for s, t in tables.items()})
    return pd.concat(blocks, names=["Source", "Statistic"])


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE2_NAME}.csv", float_format="%.4f")
    latex = (
        table.rename(index=ROW_LABELS, level="Statistic")
        .reset_index()
        .to_latex(
            index=False,
            float_format="{:.2f}".format,
            caption=CAPTION,
            label=f"tab:{TABLE2_NAME}",
            position="htbp",
            escape=True,
        )
    )
    (output_dir / f"{TABLE2_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    tables, checks = {}, []
    for source in preprocessing.SOURCES[::-1]:  # kozak first
        tables[source] = table2(preprocessing.build_inputs(source))
        result = replication_targets.table2_checks(tables[source], level=source)
        checks.append(result.assign(source=source))
    # the update: our build to UPDATE_END, same method and split (checked at
    # the "ours" level for information, not as a target)
    tables["update"] = table2(preprocessing.build_inputs("ours", end=UPDATE_END))
    update_checks = replication_targets.table2_checks(tables["update"], "ours")
    table = combined_table(tables)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    with pd.option_context("display.width", 120):
        print(table.round(2).to_string())
        print()
        print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))
        print()
        print("Update to 2025, for information (not a target):")
        print(update_checks.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
