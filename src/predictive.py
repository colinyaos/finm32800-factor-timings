"""Predictive regressions and forecasters shared by Tables 2, 3 and 5.

Haddad, Kozak and Santosh (2020) forecast monthly returns with valuation
ratios. Every frame from ``preprocessing.build_inputs`` is row-aligned:
row m holds the return of month m and its (already lagged) predictor, so
every regression here regresses a row on the same row.

Definitions, from the paper:

- **R2** (footnote 15): ``1 - var(r - r_hat) / var(r)``. It is based on
  variances, not on squared errors, so a constant bias in the forecast does
  not count against it; out of sample it is negative when the forecast and
  the return are negatively correlated, or the forecast is too volatile.
- **Total R2** (footnote 17): ``1 - tr cov(e) / tr cov(r)`` over a set of
  returns, the variance-weighted average of their R2.
- **Out of sample**: fit on the first half (1974-01 to 1995-12), forecast
  the second (1996-01 to 2017-12) with the first-half coefficients.
- **Newey-West t**: Bartlett kernel with a two-year window (footnote 14),
  24 lags, weights ``1 - l / 25``, no small-sample correction.

Forecasters (Table 5) take a fitting sample ``(X, y)`` and return a
function that maps predictors to forecasts. Predictors are standardized
on the fitting sample where the method's penalty depends on their scale
(ridge, Lasso, 3PRF); OLS forecasts do not depend on scale. "1 DoF" is the
paper's choice of penalty: one effective degree of freedom, as many as the
main method spends on each PC (its own bm).
"""

import numpy as np
from scipy.optimize import brentq
from sklearn.linear_model import lars_path

NW_LAGS = 24  # two-year Bartlett window, footnote 14


########################################################################################
## Regression statistics
########################################################################################


def ols(y, X):
    """OLS of ``y`` on a constant and the columns of ``X``: ``[a, b1, ..., bk]``."""
    X = np.column_stack([np.ones(len(y)), X])
    return np.linalg.lstsq(X, y, rcond=None)[0]


def slope_and_nw_t(y, x, lags=NW_LAGS):
    """Slope of ``y`` on a constant and ``x``, and its Newey-West t-statistic.

    Vectorized: ``y`` and ``x`` are ``(T,)`` or ``(S, T)`` (S regressions,
    one per row, each over T periods). Returns ``(slope, t)``, scalars or
    ``(S,)`` arrays. With an intercept, the slope's HAC variance is the
    long-run variance of ``x_dm * e`` over ``sum(x_dm**2)**2``.
    """
    y, x = np.atleast_2d(y), np.atleast_2d(x)
    xd = x - x.mean(axis=1, keepdims=True)
    sxx = (xd**2).sum(axis=1)
    b = (xd * (y - y.mean(axis=1, keepdims=True))).sum(axis=1) / sxx
    e = y - y.mean(axis=1, keepdims=True) - b[:, None] * xd
    g = xd * e
    lrv = (g**2).sum(axis=1)
    for lag in range(1, lags + 1):
        weight = 1 - lag / (lags + 1)
        lrv += 2 * weight * (g[:, lag:] * g[:, :-lag]).sum(axis=1)
    t = b / np.sqrt(lrv / sxx**2)
    if b.size == 1:
        return b.item(), t.item()
    return b, t


def r2(y, y_hat):
    """The paper's R2: ``1 - var(y - y_hat) / var(y)``, in percent.

    ``y`` and ``y_hat`` are ``(T,)`` or ``(T, N)``; one R2 per column.
    """
    y, y_hat = np.asarray(y, float), np.asarray(y_hat, float)
    return 100 * (1 - (y - y_hat).var(axis=0) / y.var(axis=0))


def total_r2(Y, Y_hat):
    """Total R2 of a set of returns (columns), in percent: trace ratio."""
    Y, Y_hat = np.asarray(Y, float), np.asarray(Y_hat, float)
    return 100 * (1 - (Y - Y_hat).var(axis=0).sum() / Y.var(axis=0).sum())


def summarize_r2(Y, Y_hat):
    """Total R2 and the mean, median and SD of the columns' R2, in percent."""
    each = r2(Y, Y_hat)
    return {
        "total": total_r2(Y, Y_hat),
        "mean": each.mean(),
        "median": np.median(each),
        "sd": each.std(ddof=1),
    }


########################################################################################
## Forecasters: fit on (X, y), return a predict function of X
########################################################################################


def _as_2d(X):
    X = np.asarray(X, float)
    return X[:, None] if X.ndim == 1 else X


def ols_forecaster(X, y):
    X = _as_2d(X)
    coef = ols(y, X)
    return lambda Xn: coef[0] + _as_2d(Xn) @ coef[1:]


class _Standardized:
    """Center ``y``, standardize ``X`` on the fitting sample; map back."""

    def __init__(self, X, y):
        self.X = _as_2d(X)
        self.mu, self.sd = self.X.mean(axis=0), self.X.std(axis=0)
        self.Xs = (self.X - self.mu) / self.sd
        self.y_mean = np.mean(y)
        self.yc = np.asarray(y, float) - self.y_mean

    def predictor(self, b_std):
        mu, sd, y_mean = self.mu, self.sd, self.y_mean
        return lambda Xn: y_mean + ((_as_2d(Xn) - mu) / sd) @ b_std


def ridge_penalty_for_dof(eigenvalues, dof):
    """The ridge penalty with ``sum(d / (d + penalty)) == dof``."""
    d = np.asarray(eigenvalues, float)
    if dof >= (d > 0).sum():
        return 0.0
    return brentq(lambda pen: (d / (d + pen)).sum() - dof, 1e-12, 1e12 * d.max())


def ridge_forecaster(X, y, dof=1.0):
    """Ridge on standardized predictors, penalty set for ``dof`` degrees of freedom."""
    s = _Standardized(X, y)
    gram = s.Xs.T @ s.Xs
    pen = ridge_penalty_for_dof(np.linalg.eigvalsh(gram), dof)
    b = np.linalg.solve(gram + pen * np.eye(len(gram)), s.Xs.T @ s.yc)
    return s.predictor(b)


def lasso_first_step(Xs, yc):
    """Lasso at one active predictor, the least-penalized such point.

    On the LARS path, the end of the first segment: the predictor most
    correlated with ``yc`` has entered and its coefficient grows until a
    second predictor is about to enter. Returns the coefficient vector.
    """
    if Xs.shape[1] == 1:
        return np.linalg.lstsq(Xs, yc, rcond=None)[0]
    _, _, coefs = lars_path(Xs, yc, method="lasso", max_iter=1)
    return coefs[:, -1]


def lasso_forecaster(X, y):
    """Lasso with one degree of freedom (one nonzero coefficient)."""
    s = _Standardized(X, y)
    return s.predictor(lasso_first_step(s.Xs, s.yc))


def lasso_ols_forecaster(X, y):
    """OLS post-Lasso: Lasso selects one predictor, OLS estimates its slope."""
    s = _Standardized(X, y)
    chosen = np.flatnonzero(lasso_first_step(s.Xs, s.yc))
    coef = ols(y, s.X[:, chosen])
    return lambda Xn: coef[0] + _as_2d(Xn)[:, chosen] @ coef[1:]


def three_prf_forecaster(X, y):
    """Kelly and Pruitt's three-pass regression filter, one factor, target as proxy.

    1. Each predictor on a constant and the target: loadings ``phi``.
    2. Each period, the cross-section of predictors on a constant and
       ``phi``: factor ``F_t``.
    3. The target on a constant and ``F_t``.
    Predictors are not standardized, as in Kelly and Pruitt (2013); on
    Kozak's deciles this reproduces the paper's row 7 of Table 5 (0.35%
    against 0.32%), standardizing does not (0.04%). Pass 2 uses only period
    t's predictors and the fitted ``phi``, so the filter applies to new
    periods with the fitted passes 1 and 3.
    """
    X, y = _as_2d(X), np.asarray(y, float)
    yc = y - y.mean()
    phi = (X - X.mean(axis=0)).T @ yc / (yc @ yc)
    phi_c = phi - phi.mean()

    def factor(Z):
        return (Z - Z.mean(axis=1, keepdims=True)) @ phi_c / (phi_c @ phi_c)

    coef = ols(y, factor(X))
    return lambda Xn: coef[0] + coef[1] * factor(_as_2d(Xn))


FORECASTERS = {
    "OLS": ols_forecaster,
    "Ridge 1DoF": ridge_forecaster,
    "Lasso 1DoF": lasso_forecaster,
    "Lasso-OLS 1DoF": lasso_ols_forecaster,
    "3PRF": three_prf_forecaster,
}


def forecast(forecaster, X, y, fit_rows):
    """Fit ``forecaster`` on ``fit_rows`` (skipping missing rows), forecast every row.

    ``X`` is ``(T, k)``, ``y`` ``(T,)``, ``fit_rows`` a boolean ``(T,)``.
    Rows with a missing predictor get a missing forecast.
    """
    X, y = _as_2d(X), np.asarray(y, float)
    ok = ~np.isnan(X).any(axis=1) & ~np.isnan(y)
    fit = fit_rows & ok
    predict = forecaster(X[fit], y[fit])
    out = np.full(len(y), np.nan)
    out[ok] = predict(X[ok])
    return out
