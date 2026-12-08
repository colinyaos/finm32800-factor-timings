"""Unit tests for ``constrained_timing.py`` on synthetic problems.

No data is needed, so these tests run in GitHub Actions. Each solver is
checked for feasibility (its constraint holds), for agreeing with the
unconstrained solution when the constraint is slack, and for optimality
against feasible alternatives.
"""

from itertools import product

import numpy as np
import pandas as pd
import pytest
from scipy import optimize

import constrained_timing as ct

K = 3  # market and two PCs
N = 6  # anomalies
GAMMA = 5.0


def problem(seed=0):
    """A random positive-definite covariance and expected-return vector."""
    rng = np.random.default_rng(seed)
    a = rng.normal(0, 0.02, (K, K))
    sigma = a @ a.T + np.diag(rng.uniform(0.001, 0.003, K))
    mu = rng.normal(0.004, 0.01, K)
    return mu, sigma


def exposures(seed=0):
    rng = np.random.default_rng(seed)
    names = [f"a{i}" for i in range(N)]
    eigenvectors = pd.DataFrame(rng.normal(size=(N, K - 1)), index=names)
    scale = pd.Series(rng.uniform(0.02, 0.05, N), index=names)
    beta = pd.Series(rng.uniform(-0.3, 0.3, N), index=names)
    return ct.exposures(eigenvectors, scale, beta, k=K - 1)


def utility(w, mu, sigma, gamma=GAMMA):
    return w @ mu - gamma / 2 * w @ sigma @ w


def test_exposures_reproduce_the_factor_portfolio():
    # PC_j = sum_i q_ij (F_i - beta_i MKT) / s_i, so w'Z = m MKT + a'F
    rng = np.random.default_rng(3)
    names = [f"a{i}" for i in range(N)]
    q = pd.DataFrame(rng.normal(size=(N, K - 1)), index=names)
    s = pd.Series(rng.uniform(0.02, 0.05, N), index=names)
    beta = pd.Series(rng.uniform(-0.3, 0.3, N), index=names)
    ex = ct.exposures(q, s, beta, k=K - 1)
    mkt = rng.normal(size=50)
    F = rng.normal(size=(50, N))
    pcs = ((F - np.outer(mkt, beta)) / s.to_numpy()) @ q.to_numpy()
    Z = np.column_stack([mkt, pcs])
    w = rng.normal(size=K)
    assert Z @ w == pytest.approx(mkt * (ex.market @ w) + F @ (ex.anomaly @ w))


def test_risk_aversion_sets_the_static_portfolio_volatility():
    mu, sigma = problem()
    est = type("E", (), {"mean": pd.Series(mu), "sigma": pd.DataFrame(sigma)})
    gamma = ct.risk_aversion(est, vol=0.10)
    w = ct.unconstrained(mu, sigma, gamma)
    assert np.sqrt(12 * w @ sigma @ w) == pytest.approx(0.10)


@pytest.mark.parametrize("seed", range(5))
def test_leverage_cap_holds_and_beats_scaling_down(seed):
    mu, sigma = problem(seed)
    ex = exposures(seed)
    free = ct.unconstrained(mu, sigma, GAMMA)
    cap = 0.5 * ct.gross_exposure(free, ex)  # binding by construction
    w = ct.leverage_capped(mu, sigma, GAMMA, ex, cap)
    assert ct.gross_exposure(w, ex) <= cap + 1e-6
    # at least as good as the feasible start: the free solution scaled down
    assert utility(w, mu, sigma) >= utility(0.5 * free, mu, sigma) - 1e-10


def test_slack_leverage_cap_returns_the_unconstrained_solution():
    mu, sigma = problem()
    ex = exposures()
    free = ct.unconstrained(mu, sigma, GAMMA)
    w = ct.leverage_capped(mu, sigma, GAMMA, ex, 2 * ct.gross_exposure(free, ex))
    np.testing.assert_allclose(w, free)


def test_monthly_leverage_weights_match_independent_sign_constraints():
    # On a small portfolio we can enumerate every face of the gross-exposure
    # ball. This checks the auxiliary-variable QP even where a leg crosses zero.
    mu, sigma = problem()
    ex = exposures()
    signs = np.array(list(product((-1, 1), repeat=N + 1)))
    faces = signs @ np.vstack([ex.market, 2 * ex.anomaly])
    cap = 2.0
    means = pd.DataFrame([np.zeros(K), mu, -mu, 0.4 * mu, mu])
    weights = ct.factor_weights("leverage", means, pd.DataFrame(sigma), GAMMA, ex, cap)
    for m, w in zip(means.to_numpy(), weights.to_numpy(), strict=True):
        ref = optimize.minimize(
            lambda x: -utility(x, m, sigma),
            np.zeros(K),
            jac=lambda x: GAMMA * sigma @ x - m,
            constraints=optimize.LinearConstraint(faces, -np.inf, cap),
            method="SLSQP",
            options={"ftol": 1e-14},
        )
        assert ref.success, ref.message
        assert ct.gross_exposure(w, ex) <= cap + 1e-8
        np.testing.assert_allclose(w, ref.x, atol=1e-6)


def test_vol_target_scales_the_free_direction():
    mu, sigma = problem()
    w = ct.vol_targeted(mu, sigma, 0.03)
    assert np.sqrt(w @ sigma @ w) == pytest.approx(0.03)
    free = ct.unconstrained(mu, sigma, GAMMA)
    cosine = np.dot(w, free) / np.linalg.norm(w) / np.linalg.norm(free)
    assert cosine == pytest.approx(1)  # same direction


@pytest.mark.parametrize("seed", range(5))
def test_long_legs_only_keeps_legs_non_negative_and_is_optimal(seed):
    rng = np.random.default_rng(seed)
    n = 8
    a = rng.normal(0, 0.02, (n, n))
    sigma = a @ a.T + np.diag(rng.uniform(0.001, 0.003, n))
    mu = rng.normal(0.002, 0.01, n)
    w = ct.long_legs_only(mu, sigma, GAMMA)
    assert (w[1:] >= -1e-10).all()
    for _ in range(200):
        x = np.clip(w + rng.normal(0, 0.05, n), [-np.inf] + [0] * (n - 1), None)
        assert utility(x, mu, sigma) <= utility(w, mu, sigma) + 1e-9


def test_long_legs_only_matches_unconstrained_when_slack():
    sigma = np.diag([0.002, 0.003, 0.004])
    mu = np.array([0.005, 0.004, 0.006])  # all positive, diagonal: all weights > 0
    np.testing.assert_allclose(
        ct.long_legs_only(mu, sigma, GAMMA),
        ct.unconstrained(mu, sigma, GAMMA),
        rtol=1e-5,
    )


def test_batched_leg_solver_satisfies_first_order_conditions():
    rng = np.random.default_rng(17)
    design = rng.normal(size=(12, 12))
    sigma = 0.001 * (design @ design.T + np.eye(12))
    means = rng.normal(0, 0.01, size=(8, 12))
    means[0] = 0
    w = ct.nonnegative_leg_weights(means, sigma, GAMMA)
    gradient = means - GAMMA * w @ sigma
    assert (w[:, 1:] >= 0).all()
    np.testing.assert_allclose(gradient[:, 0], 0, atol=1e-11)
    assert np.max(gradient[:, 1:]) < 1e-11
    np.testing.assert_allclose(w[:, 1:] * gradient[:, 1:], 0, atol=1e-11)


def test_leg_model_recovers_loadings():
    rng = np.random.default_rng(0)
    T = 400
    factors = pd.DataFrame(rng.normal(0, 0.04, (T, K)), columns=["MKT", "PC1", "PC2"])
    B_true = rng.normal(0, 1, (4, K))
    legs = pd.DataFrame(
        factors.to_numpy() @ B_true.T + rng.normal(0, 1e-4, (T, 4)),
        columns=[f"l{i}" for i in range(4)],
    )
    B, D = ct.leg_model(legs, factors, np.ones(T, bool))
    np.testing.assert_allclose(B[0], [1, 0, 0])  # the market is its own factor
    np.testing.assert_allclose(B[1:], B_true, atol=1e-3)
    assert D[0] == 0 and (D[1:] < 1e-7).all()


def months(start="1974-01-01", end="2025-12-01"):
    return pd.date_range(start, end, freq="MS")


def test_paper_designs_match_timing_windows():
    m = months(end="2017-12-01")
    first_half = m < pd.Timestamp("1996-01-01")
    for sample in ("is", "oos"):
        [(estimation, evaluation)] = ct.DESIGNS[sample].blocks(m)
        expected = ct.timing.windows(first_half, sample)
        np.testing.assert_array_equal(estimation, expected[0])
        np.testing.assert_array_equal(evaluation, expected[1])


def test_real_time_never_estimates_on_what_it_evaluates():
    m = months()
    blocks = ct.DESIGNS["real_time"].blocks(m)
    assert len(blocks) == 2025 - 1996 + 1
    covered = np.zeros(len(m), dtype=int)
    for estimation, evaluation in blocks:
        assert m[estimation].max() < m[evaluation].min()  # no look-ahead
        assert m[estimation].min() == m[0]  # expanding from the start
        assert len(set(m[evaluation].year)) == 1  # one calendar year
        covered += evaluation
    # every month from 1996 is evaluated exactly once, none before
    np.testing.assert_array_equal(
        covered, (m >= pd.Timestamp("1996-01-01")).astype(int)
    )


@pytest.mark.parametrize("name", ["post_published", "post_frozen", "post_refit"])
def test_post_publication_designs_evaluate_2018_on(name):
    m = months()
    [(estimation, evaluation)] = ct.DESIGNS[name].blocks(m)
    assert m[evaluation].min() == pd.Timestamp("2018-01-01")
    assert m[evaluation].max() == pd.Timestamp("2025-12-01")
    assert m[estimation].max() < pd.Timestamp("2018-01-01")


def test_kozak_runs_stop_in_2017():
    assert ct.DESIGNS["real_time"].end_for("kozak") == ct.REPLICATION_END
    assert ct.DESIGNS["real_time"].end_for("ours") == ct.UPDATE_END


def test_periods_split_only_spans_that_cross_publication():
    assert list(ct.periods(months("1996-01-01"))) == [
        "1996-2025",
        "1996-2017",
        "2018-2025",
    ]
    assert list(ct.periods(months("1996-01-01", "2017-12-01"))) == ["1996-2017"]
    assert list(ct.periods(months("2018-01-01"))) == ["2018-2025"]


def synthetic_monthly(seed=0, start="2010-01-01", end="2025-12-01"):
    rng = np.random.default_rng(seed)
    m = months(start, end)
    rows = []
    for constraint in ("none", "leverage"):
        base = rng.normal(0.005, 0.03, len(m))
        for strategy in ct.timing.STRATEGIES:
            rows.append(
                pd.DataFrame(
                    {
                        "design": "real_time",
                        "source": "ours",
                        "constraint": constraint,
                        "cap": 2.0 if constraint == "leverage" else np.nan,
                        "strategy": strategy,
                        "month": m,
                        "ret": base + rng.normal(0.001, 0.01, len(m)),
                        "gross": 1.0,
                        "binds": False,
                        "mean_variance": 0.001,
                        "gamma": GAMMA,
                    }
                )
            )
    return pd.concat(rows, ignore_index=True)


def test_summary_information_ratio_is_against_same_constraint_and_period():
    monthly = synthetic_monthly()
    stats = ct.summary(monthly).set_index(["constraint", "period", "strategy"])
    run = monthly[monthly["constraint"] == "leverage"].pivot(
        index="month", columns="strategy", values="ret"
    )
    post = run[run.index >= pd.Timestamp("2018-01-01")]
    expected = ct.timing.information_ratio(
        post["factor_timing"], post["factor_investing"]
    )
    got = stats.loc[("leverage", "2018-2025", "factor_timing"), "information_ratio"]
    assert got == pytest.approx(expected)
    assert np.isnan(
        stats.loc[("leverage", "2018-2025", "factor_investing"), "information_ratio"]
    )


@pytest.mark.parametrize("source", ct.SOURCES)
def test_unconstrained_runs_reproduce_table6_data(source):
    import table6

    expected = table6.strategy_table(ct.preprocessing.build_inputs(source))
    for sample in ("is", "oos"):
        monthly, _ = ct.run_job(sample, source, "none", np.nan)
        stats = ct.summary(monthly).set_index("strategy")
        for stat in ("sharpe", "ir"):
            column = "information_ratio" if stat == "ir" else "sharpe"
            np.testing.assert_allclose(
                stats[column].to_numpy(),
                expected.loc[f"{sample}_{stat}"].to_numpy(),
                rtol=1e-10,
            )
