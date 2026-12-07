"""Unit tests for ``preprocessing.py`` on synthetic data with a known answer.

No data is needed, so these tests run in GitHub Actions. Each test plants a
structure (a market beta, a factor structure, a one-month shift) and checks
that the preprocessing recovers it.
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing

N_ANOMALIES = 6
# One month before the sample, for the lagged predictor of the first return
MONTHS = pd.date_range("1973-12-01", "2017-12-01", freq="MS")
FIRST_HALF = pd.Series(MONTHS < pd.Timestamp("1996-01-01"), index=MONTHS)
ANOMALIES = [f"a{i}" for i in range(1, N_ANOMALIES + 1)]


def orthogonal_on_first_half(noise, x):
    """``noise`` minus its first-half projection on ``x``: first-half cov zero."""
    slope = noise[FIRST_HALF].cov(x[FIRST_HALF]) / x[FIRST_HALF].var()
    return noise - slope * x


def synthetic_inputs(seed=0, beta=None):
    """Raw series as the loaders return them: ``ret, bm, mkt_ret, mkt_bm``.

    Each anomaly's return is ``beta * mkt_ret`` plus noise uncorrelated with
    the market over the first half, so its first-half beta is exactly
    ``beta``.
    """
    rng = np.random.default_rng(seed)
    beta = np.linspace(-0.5, 0.5, N_ANOMALIES) if beta is None else beta
    mkt_ret = pd.Series(rng.normal(0.005, 0.045, len(MONTHS)), index=MONTHS)
    mkt_bm = pd.Series(rng.normal(-0.5, 0.2, len(MONTHS)), index=MONTHS)
    ret, bm = {}, {}
    for name, b in zip(ANOMALIES, beta):
        noise = pd.Series(rng.normal(0.003, 0.03, len(MONTHS)), index=MONTHS)
        ret[name] = b * mkt_ret + orthogonal_on_first_half(noise, mkt_ret)
        bm[name] = pd.Series(rng.normal(1.0, 0.3, len(MONTHS)), index=MONTHS)
    return pd.DataFrame(ret), pd.DataFrame(bm), mkt_ret, mkt_bm


def run_preprocess(seed=0):
    ret, bm, mkt_ret, mkt_bm = synthetic_inputs(seed)
    return preprocessing.preprocess(ret, bm, mkt_ret, mkt_bm, source="synthetic")


def planted_returns(eigenvalues, eigenvectors, mean, seed=0):
    """Returns whose first-half sample covariance is exactly ``Q diag(lam) Q'``.

    White noise is whitened to an exactly identity first-half sample
    covariance, then given the planted covariance; ``mean`` is added after,
    so it moves the mean but not the covariance.
    """
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(len(MONTHS), len(eigenvalues)))
    first = z[FIRST_HALF.to_numpy()]
    chol = np.linalg.cholesky(np.cov(first, rowvar=False))
    white = (z - first.mean(axis=0)) @ np.linalg.inv(chol).T
    x = white @ np.diag(np.sqrt(eigenvalues)) @ eigenvectors.T + mean
    return pd.DataFrame(x, index=MONTHS, columns=ANOMALIES)


########################################################################################
## Market adjustment and rescaling
########################################################################################


def test_market_adjustment_removes_a_known_beta():
    beta = np.array([-1.0, -0.3, 0.0, 0.4, 0.9, 1.5])
    ret, _, mkt_ret, _ = synthetic_inputs(beta=beta)
    estimated = preprocessing.first_half_betas(ret, mkt_ret, FIRST_HALF)
    np.testing.assert_allclose(estimated.to_numpy(), beta, atol=1e-12)

    adjusted = preprocessing.market_adjust(ret, mkt_ret, estimated)
    first = adjusted[FIRST_HALF]
    cov = first.apply(lambda col: col.cov(mkt_ret[FIRST_HALF]))
    np.testing.assert_allclose(cov.to_numpy(), 0.0, atol=1e-12)


def test_bm_is_adjusted_with_the_return_beta():
    # bm = beta * mkt_bm + z, with beta the *return* beta: adjusting leaves z
    ret, bm, mkt_ret, mkt_bm = synthetic_inputs()
    beta = preprocessing.first_half_betas(ret, mkt_ret, FIRST_HALF)
    exposed = bm + np.outer(mkt_bm, beta)
    adjusted = preprocessing.market_adjust(exposed, mkt_bm, beta)
    np.testing.assert_allclose(adjusted.to_numpy(), bm.to_numpy(), atol=1e-12)


def test_rescaled_series_have_unit_first_half_variance():
    inputs = run_preprocess()
    first = inputs.first_half
    np.testing.assert_allclose(inputs.ret_adj[first].std(), 1.0, atol=1e-12)
    np.testing.assert_allclose(inputs.bm_adj[first].std(), 1.0, atol=1e-12)
    # the second half is not rescaled to one: no look-ahead
    assert not np.allclose(inputs.ret_adj[~first].std(), 1.0, atol=1e-6)


########################################################################################
## PCA
########################################################################################


def planted_structure():
    """Two strong factors (variances 6 and 3) over four weak ones (0.25 each)."""
    q, _ = np.linalg.qr(np.random.default_rng(1).normal(size=(N_ANOMALIES, 6)))
    eigenvalues = np.array([6.0, 3.0, 0.25, 0.25, 0.25, 0.25])
    return eigenvalues, q


def test_pca_recovers_a_planted_factor_structure():
    eigenvalues, q = planted_structure()
    ret = planted_returns(eigenvalues, q, mean=0.01)
    values, vectors = preprocessing.pca(ret, FIRST_HALF)

    np.testing.assert_allclose(values.to_numpy(), eigenvalues, atol=1e-10)
    shares = 100 * values / values.sum()
    assert shares["PC1"] == pytest.approx(60.0)
    assert shares["PC2"] == pytest.approx(30.0)
    # the two strong factors, up to sign
    for j in range(2):
        cosine = vectors.iloc[:, j].to_numpy() @ q[:, j]
        assert abs(cosine) == pytest.approx(1.0)


def test_pcs_have_positive_first_half_mean():
    eigenvalues, q = planted_structure()
    # a mean that some eigenvectors, as eigh returns them, would make negative
    mean = np.array([0.02, -0.03, 0.01, -0.01, 0.015, -0.02])
    ret = planted_returns(eigenvalues, q, mean=mean)
    _, vectors = preprocessing.pca(ret, FIRST_HALF)
    pc_mean = (ret[FIRST_HALF] @ vectors).mean()
    assert (pc_mean > 0).all()


def test_pc_returns_do_not_depend_on_the_input_sign():
    # Negating every return flips every eigenvector, and the convention
    # flips them back: the PC returns are the same
    eigenvalues, q = planted_structure()
    ret = planted_returns(eigenvalues, q, mean=0.01)
    _, vectors = preprocessing.pca(ret, FIRST_HALF)
    _, flipped = preprocessing.pca(-ret, FIRST_HALF)
    np.testing.assert_allclose(ret @ vectors, -ret @ flipped, atol=1e-12)


def test_preprocess_pcs_are_the_eigenvectors_applied_to_the_adjusted_series():
    inputs = run_preprocess()
    np.testing.assert_allclose(inputs.pc_ret, inputs.ret_adj @ inputs.eigenvectors)
    np.testing.assert_allclose(inputs.pc_bm, inputs.bm_adj @ inputs.eigenvectors)
    assert inputs.pc_ret.shape == (len(inputs.dates), N_ANOMALIES)
    assert inputs.variance_explained.sum() == pytest.approx(100.0)


########################################################################################
## Timing
########################################################################################


def test_timing_puts_last_months_bm_next_to_this_months_return():
    ret, bm, mkt_ret, mkt_bm = synthetic_inputs()
    inputs = preprocessing.preprocess(ret, bm, mkt_ret, mkt_bm, source="synthetic")

    assert inputs.dates[0] == pd.Timestamp("1974-01-01")
    assert inputs.dates[-1] == pd.Timestamp("2017-12-01")
    previous = inputs.dates - pd.offsets.MonthBegin(1)
    # returns are not shifted; bm and market bm come from the month before
    np.testing.assert_array_equal(inputs.ret, ret.loc[inputs.dates])
    np.testing.assert_array_equal(inputs.bm, bm.loc[previous])
    np.testing.assert_array_equal(inputs.mkt_bm, mkt_bm.loc[previous])
    # the first return, 1974-01, is predicted by the 1973-12 bm
    assert inputs.bm.iloc[0, 0] == bm.loc["1973-12-01"].iloc[0]


def test_lag_shifts_dates_not_rows():
    # A missing month must not pull an older bm into the wrong row
    bm = pd.Series(
        [1.0, 2.0, 3.0],
        index=pd.to_datetime(["2000-01-01", "2000-02-01", "2000-04-01"]),
    )
    lagged = preprocessing.lag_predictors(bm)
    assert lagged[pd.Timestamp("2000-03-01")] == 2.0
    assert pd.Timestamp("2000-04-01") not in lagged.index
    assert lagged[pd.Timestamp("2000-05-01")] == 3.0


def test_factors_are_row_aligned_market_and_pcs():
    inputs = run_preprocess()
    returns, predictors = inputs.factors(3)
    assert list(returns.columns) == ["MKT", "PC1", "PC2", "PC3"]
    assert list(predictors.columns) == list(returns.columns)
    assert returns.index.equals(predictors.index)
    np.testing.assert_array_equal(predictors["MKT"], inputs.mkt_bm)
    np.testing.assert_array_equal(predictors["PC2"], inputs.pc_bm["PC2"])


def test_missing_predictor_month_raises():
    ret, bm, mkt_ret, mkt_bm = synthetic_inputs()
    with pytest.raises(ValueError, match="anomaly bm spreads"):
        preprocessing.preprocess(
            ret, bm.drop(index=pd.Timestamp("1973-12-01")), mkt_ret, mkt_bm, "x"
        )


########################################################################################
## Inputs
########################################################################################


def test_market_log_bm_is_the_me_weighted_bm():
    size = pd.DataFrame(
        {
            "date": pd.Timestamp("2000-01-01"),
            "decile": [1, 2],
            "bm": [0.5, 1.0],
            "me": [3.0, 1.0],
        }
    )
    # (0.5 * 3 + 1.0 * 1) / 4 = 0.625
    out = preprocessing.market_log_bm(size)
    assert out.iloc[0] == pytest.approx(np.log(0.625))


def test_unknown_source_raises():
    with pytest.raises(ValueError, match="source"):
        preprocessing.build_inputs("french")


def test_characteristic_spreads_log_size_only():
    rows = []
    for date, (s1, s10, v1, v10) in {
        "1990-01-01": (100.0, 10.0, -0.5, 0.25),
        "1990-02-01": (200.0, 50.0, -0.25, 0.75),
    }.items():
        rows += [
            (date, "size", 1, s1),
            (date, "size", 10, s10),
            (date, "accruals", 1, v1),
            (date, "accruals", 10, v10),
            (date, "accruals", 5, 99.0),  # middle deciles are ignored
        ]
    tidy = pd.DataFrame(rows, columns=["date", "anomaly", "decile", "char"])
    spread = preprocessing.characteristic_spreads(tidy, ["size", "accruals"])
    assert list(spread.columns) == ["size", "accruals"]
    assert spread["size"].tolist() == pytest.approx([np.log(0.1), np.log(0.25)])
    assert spread["accruals"].tolist() == pytest.approx([0.75, 1.0])


def test_char_spreads_are_lagged_like_bm():
    ret, bm, mkt_ret, mkt_bm = synthetic_inputs()
    char = bm * 2.0
    inputs = preprocessing.preprocess(
        ret, bm, mkt_ret, mkt_bm, source="synthetic", char=char
    )
    pd.testing.assert_frame_equal(inputs.char, 2.0 * inputs.bm)
    assert run_preprocess().char is None
