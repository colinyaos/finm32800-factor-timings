"""Unit tests for ``predictive.py`` on synthetic data with a known answer."""

import numpy as np
import pytest
import statsmodels.api as sm

import predictive

T = 400


@pytest.fixture
def rng():
    return np.random.default_rng(0)


def test_newey_west_matches_statsmodels(rng):
    x = np.cumsum(rng.normal(size=T)) * 0.1
    y = 0.3 * x + rng.normal(size=T)
    slope, t = predictive.slope_and_nw_t(y, x)
    fit = sm.OLS(y, sm.add_constant(x)).fit(
        cov_type="HAC", cov_kwds={"maxlags": 24, "use_correction": False}
    )
    assert slope == pytest.approx(fit.params[1])
    assert t == pytest.approx(fit.tvalues[1])


def test_newey_west_vectorizes_over_rows(rng):
    x, y = rng.normal(size=(3, T)), rng.normal(size=(3, T))
    slopes, ts = predictive.slope_and_nw_t(y, x)
    for i in range(3):
        assert (slopes[i], ts[i]) == pytest.approx(
            predictive.slope_and_nw_t(y[i], x[i])
        )


def test_r2_ignores_a_constant_bias_and_total_weights_by_variance(rng):
    y = rng.normal(size=(T, 2)) * [1.0, 3.0]
    assert predictive.r2(y, y + 5.0) == pytest.approx([100.0, 100.0])
    y_hat = np.column_stack([y[:, 0], np.zeros(T)])  # perfect, then useless
    assert predictive.r2(y, y_hat) == pytest.approx([100.0, 0.0])
    share = y[:, 0].var() / y.var(axis=0).sum()
    assert predictive.total_r2(y, y_hat) == pytest.approx(100 * share)


def test_ridge_penalty_gives_the_requested_dof():
    d = np.array([10.0, 4.0, 1.0, 0.5])
    pen = predictive.ridge_penalty_for_dof(d, 1.0)
    assert (d / (d + pen)).sum() == pytest.approx(1.0)
    assert predictive.ridge_penalty_for_dof(d, 4.0) == 0.0


def test_lasso_first_step_stops_where_a_second_predictor_ties(rng):
    X = rng.normal(size=(T, 5))
    y = X @ [0.5, 0.2, 0, 0, 0] + rng.normal(size=T)
    Xs, yc = (X - X.mean(0)) / X.std(0), y - y.mean()
    b = predictive.lasso_first_step(Xs, yc)
    assert np.flatnonzero(b).tolist() == [0]
    corr = np.abs(Xs.T @ (yc - Xs @ b))
    assert corr[0] == pytest.approx(corr[1:].max())


def test_lasso_ols_is_ols_on_the_selected_predictor(rng):
    X = rng.normal(size=(T, 4))
    y = 1.0 + 0.8 * X[:, 2] + rng.normal(size=T)
    forecast = predictive.lasso_ols_forecaster(X, y)(X)
    expected = predictive.ols_forecaster(X[:, 2], y)(X[:, 2])
    assert forecast == pytest.approx(expected)


def test_three_prf_recovers_a_planted_factor(rng):
    f = rng.normal(size=T)
    X = np.outer(f, np.linspace(0.5, 2.0, 20)) + rng.normal(size=(T, 20))
    y = f + rng.normal(size=T)
    forecast = predictive.three_prf_forecaster(X, y)(X)
    assert np.corrcoef(forecast, f)[0, 1] > 0.85  # target noise blurs pass 1


def test_forecast_fits_on_rows_and_skips_missing_predictors(rng):
    x = rng.normal(size=T)
    y = 2.0 * x + rng.normal(size=T) * 0.01
    x[:5] = np.nan
    fit_rows = np.arange(T) < T // 2
    out = predictive.forecast(predictive.ols_forecaster, x, y, fit_rows)
    assert np.isnan(out[:5]).all()
    assert out[T // 2 :] == pytest.approx(2.0 * x[T // 2 :], abs=0.01)
