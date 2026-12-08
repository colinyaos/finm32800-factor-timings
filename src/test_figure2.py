"""Tests for ``figure2.py`` and ``replication_targets.figure2_checks``.

The offline tests build synthetic inputs with ``preprocessing.preprocess``
and a synthetic macro frame, and check the table's layout, that its factor
timing series is Table 7's, that recessions are not lagged, the shading
spans, the checks and that the figure is written. The data-backed test
checks Figure 2's claims for both sources; it is skipped until the data it
needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import figure2
import macro
import preprocessing
import replication_targets as rt
import table7
import table8
import timing
from settings import REPLICATION_END, REPLICATION_START, UPDATE_END

N_ANOMALIES = 8
T = 528


def synthetic_inputs(end=REPLICATION_END):
    """Random anomalies and market over the sample and the month before it,
    the same draws whatever ``end``."""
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
    return preprocessing.preprocess(ret, bm, mkt_ret, mkt_bm, source="ours", end=end)


@pytest.fixture(scope="module")
def inputs():
    return synthetic_inputs()


@pytest.fixture(scope="module")
def macro_df(inputs):
    """Random macro variables from the month before the sample; recessions in
    alternating two-year blocks."""
    rng = np.random.default_rng(1)
    months = pd.date_range(
        inputs.dates[0] - pd.DateOffset(months=1), inputs.dates[-1], freq="MS"
    )
    df = pd.DataFrame(
        rng.normal(size=(len(months), len(macro.MACRO_COLUMNS))),
        index=months,
        columns=macro.MACRO_COLUMNS,
    )
    df["recession"] = ((np.arange(len(months)) // 24) % 2).astype(float)
    return df


def test_table_layout_and_factor_timing_is_table7s(inputs, macro_df):
    table = figure2.figure2_table(inputs, macro_df)
    assert table.columns.tolist() == figure2.COLUMNS
    assert table.index.equals(inputs.dates)
    returns, predictors = inputs.factors(timing.N_FACTORS)
    stats = timing.evaluate_strategies(returns, predictors, inputs.first_half, "is")
    ft = stats.loc["factor_timing"]
    assert table["ft"].mean() == pytest.approx(ft["sdf_variance_mean"])
    assert table["ft"].std() == pytest.approx(ft["sdf_variance_sd"])


def test_recessions_are_the_months_own(inputs, macro_df):
    table = figure2.figure2_table(inputs, macro_df)
    # not shifted by a month, unlike the predictors
    expected = macro_df["recession"].reindex(inputs.dates)
    assert table["recession"].equals(expected)


def test_missing_recession_months_raise(inputs, macro_df):
    broken = macro_df.copy()
    broken.loc[inputs.dates[5], "recession"] = np.nan
    with pytest.raises(ValueError, match="recession"):
        figure2.figure2_table(inputs, broken)


def test_recession_spans_cover_whole_months():
    months = pd.date_range("2000-01-01", periods=7, freq="MS")
    recession = pd.Series([1, 1, 0, 0, 1, 0, 1], index=months)
    assert figure2.recession_spans(recession) == [
        (pd.Timestamp("2000-01-01"), pd.Timestamp("2000-03-01")),
        (pd.Timestamp("2000-05-01"), pd.Timestamp("2000-06-01")),
        (pd.Timestamp("2000-07-01"), pd.Timestamp("2000-08-01")),
    ]


def test_figure_is_written(inputs, macro_df, tmp_path):
    table = figure2.figure2_table(inputs, macro_df)
    figure2.figure({"kozak": table, "ours": table}, tmp_path / "fig")
    assert (tmp_path / "fig.png").stat().st_size > 0
    assert (tmp_path / "fig.pdf").stat().st_size > 0


def checks_of(ft, mt, recession):
    variances = pd.DataFrame({"ft": ft, "mt": mt})
    return rt.figure2_checks(variances, pd.Series(recession), "kozak")


@pytest.mark.parametrize("level", rt.LEVELS)
def test_figure2_checks_pass_on_the_papers_pattern(level):
    recession = [1, 1, 0, 0, 0, 0]
    variances = pd.DataFrame(
        {"ft": [5.0, 4.8, 2.5, 2.9, 1.0, 4.0], "mt": [2.0, 2.1, 1.9, 2.0, 2.2, 1.8]}
    )
    checks = rt.figure2_checks(variances, pd.Series(recession), level)
    assert len(checks) == 2 and checks["passes"].all()


def test_figure2_checks_fail_when_recessions_are_calm():
    checks = checks_of([1.0, 1.0, 3.0, 3.0], [1.0, 1.1, 1.0, 1.1], [1, 1, 0, 0])
    assert checks["passes"].tolist() == [False, True]


def test_figure2_checks_fail_when_market_timing_is_more_volatile():
    checks = checks_of([3.0, 3.1, 2.0, 2.1], [0.0, 9.0, 0.0, 9.0], [1, 1, 0, 0])
    assert checks["passes"].tolist() == [True, False]


def test_caption_reports_the_failures(inputs, macro_df):
    table = figure2.figure2_table(inputs, macro_df)
    checks = rt.figure2_checks(table, table["recession"], "ours").assign(source="ours")
    checks.loc[0, "passes"] = False
    text = figure2.caption({"ours": table}, checks)
    assert "only part of the paper's reading holds" in text
    assert "1 of 2 checks pass" in text


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_figure2_meets_targets_data(source):
    table = figure2.figure2_table(
        preprocessing.build_inputs(source), macro.load_macro()
    )
    assert len(table) == T
    assert table[["ft", "mt"]].gt(0).all().all()
    checks = rt.figure2_checks(table, table["recession"], source)
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"


def test_update_table_ends_market_timing_with_its_run(inputs, macro_df):
    short = synthetic_inputs(end="2010-12-01")
    table = figure2.update_table(inputs, short, macro_df)
    assert table.columns.tolist() == figure2.COLUMNS
    assert table.index.equals(inputs.dates)
    # factor timing over the whole sample, as the full run
    full = figure2.figure2_table(inputs, macro_df)
    assert table["ft"].equals(full["ft"])
    # market timing is the shorter run's, blank after it ends
    mt = figure2.figure2_table(short, macro_df)["mt"]
    assert table["mt"].loc[short.dates].equals(mt)
    assert table["mt"].loc["2011-01-01":].isna().all()
    assert table["recession"].equals(full["recession"])


def test_figure_with_the_update_panel_is_written(inputs, macro_df, tmp_path):
    table = figure2.figure2_table(inputs, macro_df)
    update = figure2.update_table(inputs, synthetic_inputs("2010-12-01"), macro_df)
    tables = {"kozak": table, "ours": table, "update": update}
    figure2.figure(tables, tmp_path / "fig")
    assert (tmp_path / "fig.png").stat().st_size > 0
    checks = pd.concat(
        rt.figure2_checks(df, df["recession"], "ours").assign(source=s)
        for s, df in tables.items()
    )
    text = figure2.caption(tables, checks)
    assert "market timing only to 2010-12" in text
    assert "of 4 checks pass" in text  # the update's are not counted


def test_figure2_update_data():
    macro_df = macro.load_macro()
    update = preprocessing.build_inputs("ours", end=UPDATE_END)
    end = table8.macro_end(macro_df)
    table = figure2.update_table(
        update, preprocessing.build_inputs("ours", end=end), macro_df
    )
    assert table.index[-1] == pd.Timestamp(UPDATE_END).replace(day=1)
    assert table["mt"].last_valid_index() == end
    assert table["mt"].loc[:end].notna().all()
    # the factor timing line is Table 7's update, and covers the 2020 recession
    t7 = table7.sdf_table(update)
    assert table["ft"].mean() == pytest.approx(t7.loc["mean_var", "factor_timing"])
    covid = table.loc["2020-01-01":"2021-12-01"]
    assert covid["recession"].eq(1).any() and covid["ft"].notna().all()
