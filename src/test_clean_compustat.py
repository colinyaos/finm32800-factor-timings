"""Tests for the Compustat cleaning and the CRSP merge in clean_compustat.py.

The rule tests run offline on tiny hand-made frames. The ``test_*_data``
tests read the cleaned files, so conftest.py skips them until
`doit clean_compustat` has run.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import clean_compustat as ccs
import clean_crsp
import pull_compustat
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
TS = pd.Timestamp


def _frame(rows, columns, date_cols):
    """A frame with ``columns`` (NaN unless a row sets them)."""
    df = pd.DataFrame(rows, columns=columns)
    for col in date_cols:
        df[col] = pd.to_datetime(df[col])
    return df


def _funda(rows):
    return _frame(rows, pull_compustat.FUNDA_COLUMNS, ["datadate"])


def _fundq(rows):
    rows = [{"fyearq": 2000, "fqtr": 1} | row for row in rows]
    return _frame(rows, pull_compustat.FUNDQ_COLUMNS, ["datadate", "rdq"])


def _links(rows):
    defaults = {"liid": "01", "linktype": "LC", "linkprim": "P", "linkdt": "1990-01-01"}
    rows = [defaults | {"linkenddt": None} | row for row in rows]
    return _frame(rows, pull_compustat.LINK_COLUMNS, ["linkdt", "linkenddt"])


def _crsp(permnos, start, end):
    """A cleaned CRSP panel: each permno in every month from ``start`` to ``end``."""
    months = pd.date_range(start, end, freq="MS")
    rows = [{"permno": p, "permco": p, "month": m} for p in permnos for m in months]
    return _frame(rows, clean_crsp.CLEAN_COLUMNS, ["month"])


def _visible(panel, permno, column):
    """The months in which ``column`` is filled for ``permno``."""
    rows = panel[(panel["permno"] == permno) & panel[column].notna()]
    return rows["month"].tolist()


def _months(start, end):
    return list(pd.date_range(start, end, freq="MS"))


def test_book_equity_precedence():
    df = _funda(
        [
            # seq is used; ps is pstkrv; txditc added
            {"seq": 100, "ceq": 50, "pstk": 5, "at": 300, "lt": 100, "txditc": 10,
             "pstkrv": 8, "pstkl": 7},
            # no seq: ceq + pstk; ps falls to pstkl; missing txditc is 0
            {"ceq": 50, "pstk": 5, "at": 300, "lt": 100, "pstkl": 7},
            # no seq or ceq: at - lt; ps falls to pstk
            {"pstk": 5, "at": 300, "lt": 100, "txditc": 10},
            # ceq without pstk: at - lt; no preferred item: ps is 0
            {"ceq": 50, "at": 300, "lt": 100},
            # negative and zero book equity become NaN
            {"seq": 10, "pstkrv": 20},
            {"seq": 10, "pstkrv": 10},
        ]
    )  # fmt: skip
    se, ps, be = ccs.book_equity(df, **ccs.ANNUAL_BE)
    assert se.tolist() == [100, 55, 200, 200, 10, 10]
    assert ps.tolist() == [8, 7, 5, 0, 20, 10]
    assert be.tolist()[:4] == [102, 48, 205, 200]
    assert be.iloc[4:].isna().all()


def test_quarterly_book_equity():
    df = _fundq([{"seqq": 100, "pstkq": 5, "txditcq": 10}, {"ceqq": 50, "pstkq": 5}])
    se, ps, be = ccs.book_equity(df, **ccs.QUARTERLY_BE)
    assert se.tolist() == [100, 55]
    assert ps.tolist() == [5, 5]
    assert be.tolist() == [105, 50]


def test_link_date_validity_and_preference():
    link = _links(
        [
            # valid from March (the start month counts) to June 2000
            {"gvkey": "A", "permno": 1, "linkdt": "2000-03-15",
             "linkenddt": "2000-06-30"},
            # no end date: still active
            {"gvkey": "B", "permno": 2},
            # not a usable link type or primary flag
            {"gvkey": "C", "permno": 3, "linktype": "LS"},
            {"gvkey": "D", "permno": 4, "linkprim": "J"},
            # two valid links: P beats C
            {"gvkey": "E1", "permno": 5, "linkprim": "C"},
            {"gvkey": "E2", "permno": 5, "linktype": "LU"},
            # both P: LC beats LU
            {"gvkey": "F1", "permno": 6, "linktype": "LU"},
            {"gvkey": "F2", "permno": 6},
            # both P and LC: the most recent link start
            {"gvkey": "G1", "permno": 7},
            {"gvkey": "G2", "permno": 7, "linkdt": "1995-01-01"},
        ]
    )  # fmt: skip
    log = []
    link = ccs.clean_link_table(link, log)
    assert log[0]["rows_removed"] == 1 and log[1]["rows_removed"] == 1
    panel = ccs.link_permno_months(_crsp(range(1, 8), "2000-01", "2000-12"), link, log)
    assert _visible(panel, 1, "gvkey") == _months("2000-03", "2000-06")
    assert _visible(panel, 2, "gvkey") == _months("2000-01", "2000-12")
    assert _visible(panel, 3, "gvkey") == [] and _visible(panel, 4, "gvkey") == []
    gvkeys = panel.groupby("permno")["gvkey"].first()
    assert gvkeys[[5, 6, 7]].tolist() == ["E2", "F2", "G2"]
    assert log[-1]["rows_removed"] == 3 * 12


def _annual_panel(funda):
    crsp = _crsp([1, 2, 3], "2001-01", "2002-12")
    link = _links([{"gvkey": g, "permno": p} for p, g in enumerate("ABC", start=1)])
    empty_q = _fundq([])
    return ccs.build_panel(crsp, _funda(funda), empty_q, link)


def test_annual_june_convention():
    panel, annual, _, log = _annual_panel(
        [
            # December year-end, no fiscal 2001 record
            {"gvkey": "A", "datadate": "2000-12-31", "at": 1},
            # March year-end, no fiscal 2001 record
            {"gvkey": "B", "datadate": "2000-03-31", "at": 2},
            # two year-ends in 2000: the later one is kept
            {"gvkey": "C", "datadate": "2000-05-31", "at": 3},
            {"gvkey": "C", "datadate": "2000-12-31", "at": 4},
        ]
    )
    july_to_june = _months("2001-07", "2002-06")
    for permno in (1, 2, 3):
        # absent in June 2001, used July 2001 to June 2002, gone from July 2002
        assert _visible(panel, permno, "at") == july_to_june
    assert (annual["avail_month"] == TS("2001-07-01")).all()
    assert set(panel.loc[panel["permno"] == 3, "datadate_ann"].dropna()) == {
        TS("2000-12-31")
    }
    log = log.set_index("step")
    assert log.loc["two year-ends in one calendar year", "rows_removed"] == 1
    assert log.loc["annual match after June of t+1", "rows_removed"] == 3 * 6


def test_next_annual_record_replaces_the_last():
    panel, *_ = _annual_panel(
        [
            {"gvkey": "A", "datadate": "2000-12-31", "at": 1},
            {"gvkey": "A", "datadate": "2001-12-31", "at": 2},
        ]
    )
    rows = panel[panel["permno"] == 1].set_index("month")["at"]
    assert np.isnan(rows[TS("2001-06-01")])
    assert rows[TS("2002-06-01")] == 1 and rows[TS("2002-07-01")] == 2


def test_quarterly_availability_and_dedup():
    fundq = _fundq(
        [
            # public in May: used from June
            {"gvkey": "A", "datadate": "2000-03-31", "rdq": "2000-05-10"},
            # no rdq, or rdq before datadate: assumed public 3 months on, used from July
            {"gvkey": "B", "datadate": "2000-03-31"},
            {"gvkey": "C", "datadate": "2000-03-31", "rdq": "1999-12-01"},
            # a fiscal-year change repeats the quarter: the latest fyearq/fqtr is kept
            {"gvkey": "D", "datadate": "2000-03-31", "fyearq": 1999, "fqtr": 4,
             "ibq": 1},
            {"gvkey": "D", "datadate": "2000-03-31", "fyearq": 2000, "fqtr": 1,
             "ibq": 2},
            # Q1 is reported after Q2: Q1 is dropped
            {"gvkey": "E", "datadate": "2000-03-31", "rdq": "2000-10-15"},
            {"gvkey": "E", "datadate": "2000-06-30", "rdq": "2000-08-10"},
        ]
    )  # fmt: skip
    log = []
    q = ccs.clean_quarterly(fundq, log).set_index("gvkey")
    assert q.loc["A", "avail_month"] == TS("2000-06-01")
    assert q.loc[["B", "C"], "avail_month"].tolist() == [TS("2000-07-01")] * 2
    assert q.loc[["A", "B", "C"], "rdq_fallback"].tolist() == [False, True, True]
    assert q.loc["D", "ibq"] == 2
    assert q.loc["E", "datadate"] == TS("2000-06-30")
    assert [step["rows_removed"] for step in log] == [1, 1]


def test_quarterly_no_look_ahead_and_staleness():
    crsp = _crsp([1], "2000-01", "2000-12")
    fundq = _fundq([{"gvkey": "A", "datadate": "2000-03-31", "rdq": "2000-05-10"}])
    link = _links([{"gvkey": "A", "permno": 1}])
    panel, *_ = ccs.build_panel(crsp, _funda([]), fundq, link)
    # not in May, the report month; dropped after September, 6 months on
    assert _visible(panel, 1, "datadate_qtr") == _months("2000-06", "2000-09")


def test_same_month_reports_take_the_later_quarter():
    crsp = _crsp([1], "2000-07", "2000-12")
    fundq = _fundq(
        [
            # Q2 listed first, so only the sort, not the input order, picks it
            {"gvkey": "A", "datadate": "2000-06-30", "rdq": "2000-08-20"},
            {"gvkey": "A", "datadate": "2000-03-31", "rdq": "2000-08-05"},
        ]
    )
    link = _links([{"gvkey": "A", "permno": 1}])
    panel, *_ = ccs.build_panel(crsp, _funda([]), fundq, link)
    used = panel.set_index("month")["datadate_qtr"]
    assert pd.isna(used[TS("2000-08-01")])
    assert used[TS("2000-09-01") :].tolist() == [TS("2000-06-30")] * 4


def test_unlinked_rows_kept():
    crsp = _crsp([1, 2], "2001-01", "2001-12")
    link = _links([{"gvkey": "A", "permno": 1}])
    funda = _funda([{"gvkey": "A", "datadate": "2000-12-31", "at": 1}])
    panel, *_ = ccs.build_panel(crsp, funda, _fundq([]), link)
    assert len(panel) == len(crsp)
    assert panel.loc[panel["permno"] == 2, "gvkey"].isna().all()


def test_panel_data():
    df = ccs.load_panel(DATA_DIR)
    assert len(df) == len(clean_crsp.load_clean_crsp(DATA_DIR))
    assert not df.duplicated(["permno", "month"]).any()
    assert not (df["me"] < 0).any()
    ann, qtr = df["avail_ann"].notna(), df["avail_qtr"].notna()
    assert (df.loc[ann, "avail_ann"] <= df.loc[ann, "month"]).all()
    assert (df.loc[qtr, "avail_qtr"] <= df.loc[qtr, "month"]).all()
    window_end = df.loc[ann, "avail_ann"] + pd.offsets.MonthBegin(12)
    assert (df.loc[ann, "month"] < window_end).all()
    assert (df.loc[ann, "datadate_ann"] < df.loc[ann, "month"]).all()
    assert (df.loc[qtr, "datadate_qtr"] < df.loc[qtr, "month"]).all()


def test_clean_records_data():
    annual = ccs.load_annual_clean(DATA_DIR)
    quarterly = ccs.load_quarterly_clean(DATA_DIR)
    assert not annual.duplicated(["gvkey", "avail_month"]).any()
    assert not quarterly.duplicated(["gvkey", "datadate"]).any()
    assert not (annual["be"] <= 0).any() and not (quarterly["beq"] <= 0).any()
    assert (annual["avail_month"] > annual["datadate"]).all()
    assert (quarterly["avail_month"] > quarterly["datadate"]).all()
