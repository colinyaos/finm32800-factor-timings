"""Tests for ``table2.py``.

The simulation tests run offline on synthetic data. The data-backed test
checks Table 2 for both sources against ``replication_targets.py``; it is
skipped until the data it needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing
import replication_targets
import table2
from settings import UPDATE_END

T = 528


def ar1(rng, rho, n=T, scale=1.0):
    x = np.empty(n)
    x[0] = 0.0
    for t in range(1, n):
        x[t] = rho * x[t - 1] + scale * rng.normal()
    return x


def test_bootstrap_bias_has_the_stambaugh_sign():
    # bm shocks of row t + offset move against the row-t return, so under the
    # null the slope on a persistent bm is biased upward
    rng = np.random.default_rng(0)
    shocks = rng.normal(size=T + 2)
    x = np.empty(T)
    x[0] = 0.0
    for t in range(1, T):
        x[t] = 0.98 * x[t - 1] + shocks[t]
    off = table2.INNOVATION_OFFSET
    y = 0.01 * rng.normal(size=T)
    y[: T - off] -= 0.02 * shocks[off:T]
    b, t = table2.null_var_bootstrap(y, x, 500, np.random.default_rng(1))
    assert b.shape == t.shape == (500,)
    assert b.mean() > 0


def test_bootstrap_without_predictability_rarely_rejects():
    rng = np.random.default_rng(2)
    x = ar1(rng, 0.9)
    y = rng.normal(size=T)
    _, t = table2.null_var_bootstrap(y, x, 1000, np.random.default_rng(3))
    assert 0.02 < (np.abs(t) > 1.96).mean() < 0.15


def test_simulate_ar1_matches_mean_autocorrelation_and_covariance():
    rng = np.random.default_rng(4)
    mean, rho = np.array([1.0, -2.0]), np.array([0.9, 0.5])
    cov = np.array([[1.0, 0.3], [0.3, 0.5]])
    sims = table2.simulate_ar1(mean, rho, cov, 2000, 50, rng)
    pooled = sims.reshape(-1, 2)
    assert pooled.mean(axis=0) == pytest.approx(mean, abs=0.05)
    assert np.cov(pooled.T) == pytest.approx(cov, abs=0.05)
    lag1 = np.mean([np.corrcoef(s[1:, 0], s[:-1, 0])[0, 1] for s in sims])
    assert lag1 == pytest.approx(0.9, abs=0.02)


def test_placebo_critical_values_are_ordered():
    rng = np.random.default_rng(5)
    months = pd.date_range("1974-01-01", periods=T, freq="MS")
    first_half = pd.Series(np.arange(T) < 264, index=months)
    returns = pd.DataFrame(rng.normal(size=(T, 2)), index=months, columns=["a", "b"])
    predictors = pd.DataFrame({"a": ar1(rng, 0.95), "b": ar1(rng, 0.8)}, index=months)
    crit = table2.placebo_critical_values(returns, predictors, first_half, 200)
    assert list(crit.index) == list(table2.PLACEBO_PERCENTILES)
    assert (crit.diff().iloc[1:] >= 0).all().all()


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table2_meets_targets_data(source):
    table = table2.table2(preprocessing.build_inputs(source), 200, 100)
    assert list(table.index) == table2.ROWS
    checks = replication_targets.table2_checks(table, source)
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"


def test_combined_table_has_the_update_block():
    one = pd.DataFrame(
        1.0, index=table2.ROWS, columns=replication_targets.TABLE2_COLUMNS
    )
    table = table2.combined_table({"ours": one, "update": one})
    sources = table.index.get_level_values("Source").unique().tolist()
    assert sources == ["Paper", "Our build", "Our build, to 2025"]


def test_table2_update_data():
    inputs = preprocessing.build_inputs("ours", end=UPDATE_END)
    assert inputs.dates[-1] == pd.Timestamp(UPDATE_END).replace(day=1)
    table = table2.table2(inputs, 200, 100)
    assert np.isfinite(table.to_numpy()).all()
