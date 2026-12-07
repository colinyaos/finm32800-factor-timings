"""Unit tests for ``timing.py`` on synthetic data with a known answer.

No data is needed, so these tests run in GitHub Actions.
"""

import numpy as np
import pandas as pd
import pytest

import timing

MONTHS = pd.date_range("1974-01-01", "2017-12-01", freq="MS")
FIRST_HALF = pd.Series(MONTHS < pd.Timestamp("1996-01-01"), index=MONTHS)
COLUMNS = ["MKT", "PC1", "PC2"]


def synthetic(seed=0, slope=0.02):
    """Returns ``slope * predictor + noise``, so the forecast slope is known."""
    rng = np.random.default_rng(seed)
    predictors = pd.DataFrame(
        rng.normal(0.0, 1.0, (len(MONTHS), len(COLUMNS))), index=MONTHS, columns=COLUMNS
    )
    noise = rng.normal(0.0, 0.01, predictors.shape)
    returns = 0.005 + slope * predictors + noise
    return returns, predictors


def test_windows():
    est, ev = timing.windows(FIRST_HALF, "is")
    assert est.all() and ev.all()
    est, ev = timing.windows(FIRST_HALF, "oos")
    assert est.sum() == 264 and ev.sum() == 264 and not (est & ev).any()
    with pytest.raises(ValueError):
        timing.windows(FIRST_HALF, "full")


def test_forecasts_recover_the_slope_from_the_estimation_window_only():
    returns, predictors = synthetic()
    first = FIRST_HALF.to_numpy()
    fc = timing.own_bm_forecasts(returns, predictors, first)
    implied = (fc["PC1"] - fc["PC1"].mean()) / (
        predictors["PC1"] - predictors["PC1"].mean()
    )
    assert implied.median() == pytest.approx(0.02, abs=0.002)
    # changing the second half's returns leaves the forecasts unchanged
    shifted = returns.copy()
    shifted[~first] += 1.0
    pd.testing.assert_frame_equal(
        fc, timing.own_bm_forecasts(shifted, predictors, first)
    )


def test_strategies_follow_equations_11_to_15():
    returns, predictors = synthetic()
    est = timing.estimate(returns, predictors, np.ones(len(MONTHS), bool))
    mu = timing.expected_returns(est)
    assert list(mu) == list(timing.STRATEGIES)
    fc, mean = est.forecasts, est.mean
    assert (mu["factor_investing"] == mean).all().all()
    assert (mu["market_timing"]["MKT"] == fc["MKT"]).all()
    assert (mu["market_timing"]["PC1"] == mean["PC1"]).all()
    pd.testing.assert_frame_equal(mu["factor_timing"], fc)
    assert (mu["anomaly_timing"]["MKT"] == mean["MKT"]).all()
    assert (mu["anomaly_timing"]["PC2"] == fc["PC2"]).all()
    assert (mu["pure_anomaly_timing"]["MKT"] == 0).all()
    pd.testing.assert_series_equal(
        mu["pure_anomaly_timing"]["PC1"], fc["PC1"] - mean["PC1"]
    )


def test_covariance_is_the_factor_timing_residual_covariance():
    returns, predictors = synthetic()
    every = np.ones(len(MONTHS), bool)
    est = timing.estimate(returns, predictors, every)
    pd.testing.assert_frame_equal(est.sigma, (returns - est.forecasts).cov())


def test_sdf_variance_of_the_optimal_portfolio_equals_its_expected_utility():
    # with w = Sigma^-1 mu, w' Sigma w = mu' Sigma^-1 mu (Tables 6 and 7 agree)
    returns, predictors = synthetic()
    est = timing.estimate(returns, predictors, np.ones(len(MONTHS), bool))
    mu = est.forecasts
    w = timing.mean_variance_weights(mu, est.sigma)
    assert timing.sdf_variance(w, est.sigma).mean() == pytest.approx(
        timing.expected_utility(mu, est.sigma)
    )


def test_ratios():
    rng = np.random.default_rng(1)
    r = pd.Series(rng.normal(0.01, 0.04, 600))
    assert timing.sharpe_ratio(r) == pytest.approx(np.sqrt(12) * r.mean() / r.std())
    assert timing.sharpe_ratio(3 * r) == pytest.approx(timing.sharpe_ratio(r))
    # the benchmark scaled, plus noise with mean zero and no covariance with
    # it: no alpha
    e = pd.Series(rng.normal(0, 0.01, 600))
    e = e - e.mean()
    e = e - e.cov(r) / r.var() * (r - r.mean())
    assert timing.information_ratio(2 * r + e, r) == pytest.approx(0.0, abs=1e-12)
    # a constant alpha with no residual risk beyond noise is positive
    other = 0.5 * r + 0.002 + pd.Series(rng.normal(0, 0.01, 600))
    assert timing.information_ratio(other, r) > 0


def test_evaluate_strategies_layout():
    returns, predictors = synthetic()
    for sample in timing.SAMPLES:
        stats = timing.evaluate_strategies(returns, predictors, FIRST_HALF, sample)
        assert list(stats.index) == list(timing.STRATEGIES)
        assert np.isnan(stats.loc["factor_investing", "information_ratio"])
        assert stats.loc["factor_investing", "sdf_variance_sd"] == pytest.approx(0.0)
