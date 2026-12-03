"""Tests for the CRSP cleaning in clean_crsp.py.

The rule tests run offline on tiny hand-made panels. ``test_clean_crsp_data``
reads the cleaned file, so conftest.py skips it until `doit clean_crsp` has
run.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import clean_crsp as cc
import pull_crsp
from settings import REPLICATION_END, REPLICATION_START, config

DATA_DIR = Path(config("DATA_DIR"))

# Stocks per month in 1974-2017. The raw universe has 3,599 to 7,521 permnos a
# month before share classes are merged into one row per permco.
MIN_STOCKS, MAX_STOCKS = 3_000, 8_000

PASSING = {column: kept[0] for column, kept in cc.UNIVERSE.items()}


def _raw(rows):
    """A raw monthly pull: every row passes the universe unless it says otherwise."""
    defaults = {
        "permno": 1, "permco": 1, "date": "2000-01-31", "ret": 0.01, "retx": 0.01,
        "prc": 10.0, "shrout": 1_000.0, "vol": 100.0, "cfacshr": 1.0, "siccd": 3_000,
        **PASSING,
    }  # fmt: skip
    df = pd.DataFrame([{**defaults, **row} for row in rows])
    df["date"] = pd.to_datetime(df["date"])
    return df[pull_crsp.MONTHLY_COLUMNS]


def test_universe_filter():
    failing = {
        "sharetype": "AD",
        "securitytype": "FUND",
        "securitysubtype": "PFD",
        "usincflg": "N",
        "issuertype": "REIT",
        "primaryexch": "X",
        "conditionaltype": "NT",
        "tradingstatusflg": "H",
    }
    rows = [{"permno": 1, "permco": 1}]
    rows += [
        {"permno": i, "permco": i, column: value}
        for i, (column, value) in enumerate(failing.items(), start=2)
    ]
    rows.append({"permno": 99, "permco": 99, "issuertype": "ACOR", "primaryexch": "Q"})
    panel, log = cc.clean_crsp(_raw(rows))
    assert sorted(panel["permno"]) == [1, 99]

    steps = log[log["dataset"] == "crsp"].iloc[: len(cc.UNIVERSE)]
    assert steps["rows_removed"].tolist() == [1] * len(cc.UNIVERSE)
    assert steps["rows_before"].iloc[0] == len(rows)
    assert steps["rows_after"].iloc[-1] == 2


def test_month_is_first_of_month():
    panel, _ = cc.clean_crsp(_raw([{"date": "2000-02-29"}]))
    assert panel["month"].tolist() == [pd.Timestamp("2000-02-01")]
    assert panel["date"].tolist() == [pd.Timestamp("2000-02-29")]


def test_me_in_millions_and_nyse_flag():
    panel, _ = cc.clean_crsp(
        _raw(
            [
                {"permno": 1, "permco": 1, "prc": 20.0, "shrout": 5_000.0},
                {"permno": 2, "permco": 2, "primaryexch": "Q"},
            ]
        )
    )
    assert panel["me"].tolist() == [100.0, 10.0]  # $20 x 5M shares = $100M
    assert panel["nyse"].tolist() == [True, False]


def test_me_summed_over_share_classes():
    rows = [
        # permco 1: two classes, ME 10 and 30; the sum goes on permno 12
        {"permno": 11, "permco": 1, "prc": 10.0, "shrout": 1_000.0},
        {"permno": 12, "permco": 1, "prc": 30.0, "shrout": 1_000.0, "ret": 0.05},
        # permco 2: a tie, the lower permno keeps the row
        {"permno": 22, "permco": 2},
        {"permno": 21, "permco": 2},
        # permco 3: no class has a price, the row stays with NaN ME
        {"permno": 31, "permco": 3, "prc": np.nan},
        {"permno": 32, "permco": 3, "prc": np.nan},
    ]
    panel, log = cc.clean_crsp(_raw(rows))
    panel = panel.set_index("permno")
    assert sorted(panel.index) == [12, 21, 31]
    assert panel.loc[12, "me"] == 40.0
    assert panel.loc[12, "ret"] == 0.05  # the kept permno's own return
    assert panel.loc[21, "me"] == 20.0
    assert np.isnan(panel.loc[31, "me"])
    assert log["rows_removed"].iloc[-1] == 3


def test_lag_me_only_for_consecutive_months():
    dates = ["2000-01-31", "2000-02-29", "2000-04-28", "2000-05-31"]
    rows = [{"date": d, "shrout": 1_000.0 * (i + 1)} for i, d in enumerate(dates)]
    rows.append({"permno": 2, "permco": 2, "date": "2000-02-29"})  # another stock
    panel, _ = cc.clean_crsp(_raw(rows))
    lag = panel[panel["permno"] == 1]["lag_me"].tolist()
    assert np.isnan(lag[0])  # first month
    assert lag[1] == 10.0
    assert np.isnan(lag[2])  # March is missing
    assert lag[3] == 30.0
    assert np.isnan(panel[panel["permno"] == 2]["lag_me"].iloc[0])


def test_clean_crsp_data():
    df = cc.load_clean_crsp(DATA_DIR)
    assert list(df.columns) == cc.CLEAN_COLUMNS
    assert not df.duplicated(["permno", "month"]).any()
    assert not df.duplicated(["permco", "month"]).any()
    assert (df["month"].dt.day == 1).all()
    assert not (df["me"] < 0).any()
    assert not (df["lag_me"] < 0).any()

    sample = df[df["month"].between(REPLICATION_START, REPLICATION_END)]
    counts = sample.groupby("month")["permno"].count()
    assert counts.between(MIN_STOCKS, MAX_STOCKS).all(), counts.agg(["min", "max"])
    assert 0.15 < sample["nyse"].mean() < 0.60
