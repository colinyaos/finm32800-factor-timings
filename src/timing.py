"""Optimal factor timing portfolios: the method of Section 3 of the paper.

Haddad, Kozak and Santosh (2020) form mean-variance portfolios of the market
and the first five anomaly PCs (``Z``), ``w_t = Sigma^-1 E_t[Z_{t+1}]``
(their Equations 11-15), and compare five strategies that differ only in
the expected-return vector (Table 6); the conditional variance of the SDF is
``w_t' Sigma w_t`` (Table 7, Equation 16).

Inputs are ``preprocessing.FactorInputs.factors(5)``: the returns of
``MKT, PC1, ..., PC5`` and their own-bm predictors, row-aligned (row m holds
the return of month m and its predictor). Everything here is a pure function
of those frames, so the forecasts can come from any forecaster.

- **Forecasts.** Each factor is regressed on its own bm (OLS with a
  constant) over the estimation window; ``E_t[Z]`` is the fitted value in
  every row.
- **Covariance.** One homoscedastic matrix for every strategy: the
  covariance of the factor-timing forecast residuals over the estimation
  window. The paper: "All strategies assume a homoscedastic conditional
  covariance matrix, estimated as the covariance of forecast residuals"
  (Table 6 note).
- **Strategies** (``STRATEGIES``, the paper's Equations 11-15):
  factor investing uses the unconditional means; market timing replaces the
  market's mean with its forecast; factor timing uses every forecast;
  anomaly timing every forecast but the market's; pure anomaly timing sets
  the market's entry to zero and uses the PCs' forecasts minus their means.
- **Samples.** In sample (``"is"``): estimated and evaluated on 1974-2017.
  Out of sample (``"oos"``): estimated on the first half (1974-1995),
  evaluated on the second (1996-2017), as the paper does.
- **Metrics.** Annualized Sharpe ratio; information ratio against factor
  investing (the alpha over the residual volatility of a regression on the
  factor investing return); expected utility, ``12 * mean_t(mu_t' Sigma^-1
  mu_t)``, the paper's scaling (risk aversion 1/2, footnote 24); SDF
  variance ``12 * w_t' Sigma w_t``, averaged over time with its SD.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

import replication_targets

STRATEGIES = replication_targets.TABLE6_STRATEGIES
SAMPLES = ("is", "oos")
MARKET = "MKT"
MONTHS_PER_YEAR = 12
N_FACTORS = 5  # the market and PC1-PC5, as in the paper


@dataclass(frozen=True)
class Estimates:
    """One estimation window: forecasts for every row, means and covariance."""

    forecasts: pd.DataFrame
    mean: pd.Series
    sigma: pd.DataFrame


def windows(first_half, sample):
    """``(estimation, evaluation)`` row masks for ``"is"`` or ``"oos"``."""
    first_half = np.asarray(first_half, dtype=bool)
    if sample == "is":
        every = np.ones_like(first_half)
        return every, every
    if sample == "oos":
        return first_half, ~first_half
    raise ValueError(f"sample must be one of {SAMPLES}, not {sample!r}")


def own_bm_forecasts(returns, predictors, estimation):
    """Each column regressed on its own predictor over ``estimation`` rows;
    the fitted values in every row."""
    out = {}
    for col in returns.columns:
        x, y = predictors[col][estimation], returns[col][estimation]
        slope = x.cov(y) / x.var()
        out[col] = y.mean() + slope * (predictors[col] - x.mean())
    return pd.DataFrame(out, index=returns.index)


def estimate(returns, predictors, estimation):
    forecasts = own_bm_forecasts(returns, predictors, estimation)
    residuals = (returns - forecasts)[estimation]
    return Estimates(forecasts, returns[estimation].mean(), residuals.cov())


def expected_returns(est):
    """The five strategies' expected-return vectors, one frame each."""
    fc, mean = est.forecasts, est.mean
    static = pd.DataFrame(
        np.tile(mean.to_numpy(), (len(fc), 1)), index=fc.index, columns=fc.columns
    )
    market_timing = static.copy()
    market_timing[MARKET] = fc[MARKET]
    anomaly_timing = fc.copy()
    anomaly_timing[MARKET] = mean[MARKET]
    pure = fc - mean
    pure[MARKET] = 0.0
    return {
        "factor_investing": static,
        "market_timing": market_timing,
        "factor_timing": fc.copy(),
        "anomaly_timing": anomaly_timing,
        "pure_anomaly_timing": pure,
    }


def mean_variance_weights(mu, sigma, risk_aversion=1.0):
    """``Sigma^-1 mu_t / risk_aversion`` in every row."""
    inverse = np.linalg.inv(sigma.to_numpy())
    return pd.DataFrame(
        mu.to_numpy() @ inverse / risk_aversion, index=mu.index, columns=mu.columns
    )


def portfolio_returns(weights, returns):
    return (weights * returns).sum(axis=1)


def quadratic_form(x, sigma):
    """``x_t' Sigma x_t`` for every row of ``x``."""
    a = x.to_numpy()
    return pd.Series(np.einsum("ij,jk,ik->i", a, sigma.to_numpy(), a), index=x.index)


def sharpe_ratio(r):
    return np.sqrt(MONTHS_PER_YEAR) * r.mean() / r.std()


def information_ratio(r, benchmark):
    """Annualized alpha over residual volatility of ``r`` on ``benchmark``."""
    slope = r.cov(benchmark) / benchmark.var()
    alpha = r.mean() - slope * benchmark.mean()
    residual = r - slope * benchmark
    return np.sqrt(MONTHS_PER_YEAR) * alpha / residual.std()


def expected_utility(mu, sigma):
    """The paper's expected utility: ``12 * mean_t(mu_t' Sigma^-1 mu_t)``."""
    inverse = pd.DataFrame(np.linalg.inv(sigma.to_numpy()))
    return MONTHS_PER_YEAR * quadratic_form(mu, inverse).mean()


def sdf_variance(weights, sigma):
    """Annualized conditional SDF variance ``12 * w_t' Sigma w_t``, per row."""
    return MONTHS_PER_YEAR * quadratic_form(weights, sigma)


def evaluate_strategies(returns, predictors, first_half, sample):
    """Table 6 and 7 statistics of the five unconstrained strategies.

    One row per strategy: ``sharpe``, ``information_ratio`` (NaN for factor
    investing), ``expected_utility``, ``sdf_variance_mean`` and
    ``sdf_variance_sd`` over the evaluation rows.
    """
    estimation, evaluation = windows(first_half, sample)
    est = estimate(returns, predictors, estimation)
    rows, realized = {}, {}
    for strategy, mu in expected_returns(est).items():
        weights = mean_variance_weights(mu, est.sigma)
        realized[strategy] = portfolio_returns(weights, returns)[evaluation]
        variance = sdf_variance(weights, est.sigma)[evaluation]
        rows[strategy] = {
            "sharpe": sharpe_ratio(realized[strategy]),
            "expected_utility": expected_utility(mu[evaluation], est.sigma),
            "sdf_variance_mean": variance.mean(),
            "sdf_variance_sd": variance.std(),
        }
    benchmark = realized["factor_investing"]
    for strategy, r in realized.items():
        is_benchmark = strategy == "factor_investing"
        rows[strategy]["information_ratio"] = (
            np.nan if is_benchmark else information_ratio(r, benchmark)
        )
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("strategy")
