"""Tests for ``table5.py``.

The method tests run offline on synthetic data. The data-backed test
builds the table for both sources; it is skipped until the data it needs
exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing
import table3
import table5


def test_factor_momentum_uses_only_the_previous_months():
    returns = pd.DataFrame({"a": [1.0, 1.0, -5.0, 1.0, 1.0, 1.0]})
    signal = table5.factor_momentum(returns, months=2)["a"]
    assert signal.isna().tolist() == [True, True, False, False, False, False]
    # row 3 sees rows 1-2 (mean -2), row 4 rows 2-3 (mean -2), row 5 rows 3-4
    assert signal.iloc[2:].tolist() == [1.0, 0.0, 0.0, 1.0]


def test_constant_predictor_forecasts_the_fitted_mean():
    # a binary anomaly's characteristic spread is always 1 - 0
    rng = np.random.default_rng(1)
    y = rng.normal(size=200)
    x = np.ones(200)
    fit_rows = np.arange(200) < 100
    out = table5.predictive.forecast(table5.predictive.ols_forecaster, x, y, fit_rows)
    assert out == pytest.approx(np.full(200, y[:100].mean()))


def test_pooled_forecasts_share_one_slope():
    rng = np.random.default_rng(0)
    x = pd.DataFrame(rng.normal(size=(300, 3)), columns=["a", "b", "c"])
    y = 0.5 * x + [1.0, -1.0, 0.0] + rng.normal(size=(300, 3)) * 0.01
    fit_rows = np.arange(300) < 150
    out = table5.pooled_forecasts(y, x, fit_rows)
    assert out.to_numpy() == pytest.approx(
        (0.5 * x + [1.0, -1.0, 0.0]).to_numpy(), abs=0.01
    )


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table5_data(source):
    inputs = preprocessing.build_inputs(source)
    table = table5.table5(inputs)
    skipped = sorted(table5.unavailable_rows(inputs))
    assert (table5.CHARACTERISTIC_ROW in skipped) == (source == "kozak")
    assert np.isfinite(table.drop(index=skipped).to_numpy()).all()
    assert table.loc[skipped].isna().all().all()
    # row 2 is the main method, Table 3's OOS column
    _, total = table3.anomaly_r2(inputs)
    assert table.loc[2, "total"] == pytest.approx(total["oos"])
