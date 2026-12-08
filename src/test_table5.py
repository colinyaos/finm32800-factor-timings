"""Tests for ``table5.py``.

The method tests run offline on synthetic data. The data-backed test
builds the table for both sources; it is skipped until the data it needs
exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing
import pull_sentiment
import replication_targets
import table3
import table5
from settings import UPDATE_END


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


def test_sentiment_predictor_uses_the_previous_month_end():
    months = pd.date_range("2000-01-01", periods=4, freq="MS")
    sentiment = pd.Series([1.0, 2.0, 3.0, 4.0], index=months)
    out = table5.sentiment_predictor(sentiment, months)
    assert out.isna().tolist() == [True, False, False, False]
    assert out.iloc[1:].tolist() == [1.0, 2.0, 3.0]  # end of m - 1 on row m


def test_unavailable_rows():
    class Inputs:
        char = None

    rows = table5.unavailable_rows(Inputs)
    assert rows == {table5.CHARACTERISTIC_ROW, *table5.SENTIMENT_ROWS}
    Inputs.char = pd.DataFrame()
    assert table5.unavailable_rows(Inputs, pd.Series(dtype=float)) == set()


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table5_data(source):
    inputs = preprocessing.build_inputs(source)
    sentiment = pull_sentiment.load_sentiment()[table5.SENTIMENT_INDEX]
    table = table5.table5(inputs, sentiment)
    skipped = sorted(table5.unavailable_rows(inputs, sentiment))
    assert skipped == ([table5.CHARACTERISTIC_ROW] if source == "kozak" else [])
    assert np.isfinite(table.drop(index=skipped).to_numpy()).all()
    assert table.loc[skipped].isna().all().all()
    # row 2 is the main method, Table 3's OOS column
    _, total = table3.anomaly_r2(inputs)
    assert table.loc[2, "total"] == pytest.approx(total["oos"])


def test_combined_table_has_the_update_block():
    paper = replication_targets.PAPER_TABLE5
    one = pd.DataFrame(1.0, index=paper.index, columns=replication_targets.TABLE5_STATS)
    table = table5.combined_table({"ours": one, "update": one})
    assert ("Ours, to 2025", "OOS total R2") in table.columns
    assert table[("Ours, to 2025", "Mean")].eq(1.0).all()


def test_table5_update_data():
    inputs = preprocessing.build_inputs("ours", end=UPDATE_END)
    sentiment = pull_sentiment.load_sentiment()[table5.SENTIMENT_INDEX]
    assert table5.unavailable_rows(inputs, sentiment) == set()
    table = table5.table5(inputs, sentiment)
    assert np.isfinite(table.to_numpy()).all()
