"""Tests for ``figure1.py``.

The offline tests build synthetic inputs with ``preprocessing.preprocess``
and check the table's layout, its R2 against ``predictive`` computed
directly, and that the figure is written. The data-backed test checks
Figure 1's claim for both sources against ``replication_targets.py``; it is
skipped until the data it needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import figure1
import predictive
import preprocessing
import replication_targets
from settings import REPLICATION_START, UPDATE_END

N_ANOMALIES = 8
T = 528


@pytest.fixture(scope="module")
def inputs():
    """Random anomalies and market over the sample and the month before it."""
    rng = np.random.default_rng(0)
    months = pd.date_range(
        pd.Timestamp(REPLICATION_START) - pd.DateOffset(months=1),
        periods=T + 1,
        freq="MS",
    )
    names = [f"a{i}" for i in range(N_ANOMALIES)]
    bm = pd.DataFrame(
        rng.normal(size=(T + 1, N_ANOMALIES)).cumsum(axis=0) * 0.1, months, names
    )
    ret = pd.DataFrame(rng.normal(size=(T + 1, N_ANOMALIES)), months, names)
    ret += 0.3 * bm.shift(1).fillna(0).to_numpy()  # some predictability
    mkt_ret = pd.Series(rng.normal(size=T + 1), months)
    mkt_bm = pd.Series(rng.normal(size=T + 1).cumsum() * 0.1, months)
    return preprocessing.preprocess(ret, bm, mkt_ret, mkt_bm, source="ours")


def test_one_row_per_pc_and_the_market(inputs):
    table = figure1.figure1_table(inputs)
    pcs = [f"PC{i}" for i in range(1, N_ANOMALIES + 1)]
    assert list(table.index) == [preprocessing.MARKET, *pcs]
    assert list(table.columns) == figure1.COLUMNS
    assert np.isnan(table.loc[preprocessing.MARKET, "variance_share"])
    assert table.loc[pcs, "variance_share"].sum() == pytest.approx(100)
    assert table.loc[pcs, "variance_share"].is_monotonic_decreasing


def test_r2_follow_the_definitions_of_predictive(inputs):
    table = figure1.figure1_table(inputs)
    fh = inputs.first_half.to_numpy()
    for pc in ["PC1", f"PC{N_ANOMALIES}"]:
        y, x = inputs.pc_ret[pc].to_numpy(), inputs.pc_bm[pc].to_numpy()
        a, b = predictive.ols(y, x)
        assert table.loc[pc, "r2"] == pytest.approx(predictive.r2(y, a + b * x))
        a, b = predictive.ols(y[fh], x[fh])
        oos = predictive.r2(y[~fh], a + b * x[~fh])
        assert table.loc[pc, "oos_r2"] == pytest.approx(oos)


def test_figure_is_written(inputs, tmp_path):
    table = figure1.figure1_table(inputs)
    figure1.figure({"kozak": table, "ours": table}, tmp_path / "fig")
    assert (tmp_path / "fig.png").stat().st_size > 0
    assert (tmp_path / "fig.pdf").stat().st_size > 0


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_figure1_meets_targets_data(source):
    table = figure1.figure1_table(preprocessing.build_inputs(source))
    assert len(table) == 1 + 50
    checks = replication_targets.figure1_checks(table, source)
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"


def test_figure_with_the_update_panel_is_written(inputs, tmp_path):
    table = figure1.figure1_table(inputs)
    tables = {"kozak": table, "ours": table, "update": table}
    figure1.figure(tables, tmp_path / "fig")
    assert (tmp_path / "fig.png").stat().st_size > 0
    checks = pd.concat(
        replication_targets.figure1_checks(table, "ours").assign(source=s)
        for s in tables
    )
    text = figure1.caption(tables, checks)
    assert "Panel C, the update" in text
    assert "of 4 checks pass" in text  # the update's are not counted


def test_figure1_update_data():
    table = figure1.figure1_table(preprocessing.build_inputs("ours", end=UPDATE_END))
    assert len(table) == 1 + 50
    assert np.isfinite(table[["r2", "oos_r2"]].to_numpy()).all()
