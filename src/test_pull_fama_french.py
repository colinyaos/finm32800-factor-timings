"""Tests for the Fama-French pulls in pull_fama_french.py.

The query test runs the SQL against a small in-memory SQLite database with the
layout of the WRDS tables, and the parser is tested on a sample of
Siccodes49.txt; neither needs a connection. The ``test_*_data`` tests read
the pulled files, so conftest.py skips them until `doit pull:fama_french`
has run.
"""

import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import pull_fama_french as pff
from settings import config

DATA_DIR = Path(config("DATA_DIR"))

SAMPLE_SICCODES49 = """\
 1 Agric  Agriculture
          0100-0199 Agricultural production - crops
          2048-2048 Prepared feeds for animals

 2 Food   Food Products
          2000-2009 Food and kindred products

49 Other  Almost Nothing
          4950-4959 Sanitary services
"""


# A cut-down French decile file: two sections, deciles in the last ten columns
SAMPLE_FRENCH = """This file was created using the 202609 CRSP database.

  Average Value Weight Returns -- Monthly
,<= 0,Lo 30,Lo 10,2-Dec,3-Dec,4-Dec,5-Dec,6-Dec,7-Dec,8-Dec,9-Dec,Hi 10
199901,  -99.99,  1.00,  1.0,  2.0,  3.0,  4.0,  5.0,  6.0,  7.0,  8.0,  9.0, 10.0
199902,  -99.99,  1.00, -1.0, -99.99, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,  0.0

  Average Equal Weighted Returns -- Monthly
,<= 0,Lo 30,Lo 10,2-Dec,3-Dec,4-Dec,5-Dec,6-Dec,7-Dec,8-Dec,9-Dec,Hi 10
199901,  -99.99,  9.00,  9.0,  9.0,  9.0,  9.0,  9.0,  9.0,  9.0,  9.0,  9.0,  9.0

  Number of Firms in Portfolios
,<= 0,Lo 30,Lo 10,2-Dec,3-Dec,4-Dec,5-Dec,6-Dec,7-Dec,8-Dec,9-Dec,Hi 10
199901,  5,  50,  10,  10,  10,  10,  10,  10,  10,  10,  10,  10
199902,  5,  50,  11,  11,  11,  11,  11,  11,  11,  11,  11,  11

    Sum of BE / Sum of ME
,<= 0,Lo 30,Lo 10,2-Dec,3-Dec,4-Dec,5-Dec,6-Dec,7-Dec,8-Dec,9-Dec,Hi 10
1999,  -99.99,  0.2,  0.1,  0.2,  0.3,  0.4,  0.5,  0.6,  0.7,  0.8,  0.9,  1.0
"""


def test_french_deciles_parse_the_value_weighted_returns():
    out = pff.french_deciles({"size": SAMPLE_FRENCH})
    jan = out[out["date"] == "1999-01-01"]
    assert jan["ret"].tolist() == pytest.approx([k / 100 for k in range(1, 11)])
    assert jan["n_firms"].eq(10).all() and (out["anomaly"] == "size").all()
    feb = out[out["date"] == "1999-02-01"].set_index("decile")
    assert feb.loc[1, "ret"] == pytest.approx(-0.01)
    assert np.isnan(feb.loc[2, "ret"])  # -99.99 is missing


def test_french_value_bm():
    out = pff.french_value_bm(SAMPLE_FRENCH)
    assert out["year"].eq(1999).all()
    assert out["bm"].tolist() == pytest.approx([k / 10 for k in range(1, 11)])


@pytest.mark.parametrize("table", pff.FF_TABLES.values())
def test_ff_query(table):
    conn = sqlite3.connect(":memory:")
    conn.execute("ATTACH DATABASE ':memory:' AS ff")
    conn.execute(f"CREATE TABLE {table} (date, mktrf, smb, hml, rf, umd)")
    day_after = (pd.Timestamp(pff.END_DATE) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    dates = ["1912-12-31", pff.START_DATE, "2000-01-03", pff.END_DATE, day_after]
    conn.executemany(
        f"INSERT INTO {table} VALUES (?, 0.01, 0.0, 0.0, 0.0001, 0.0)",
        [(d,) for d in dates],
    )
    result = pd.read_sql_query(pff.build_ff_query(table), conn)
    conn.close()
    assert list(result.columns) == pff.FF_COLUMNS
    assert sorted(result["date"]) == [pff.START_DATE, "2000-01-03", pff.END_DATE]


def test_parse_siccodes49():
    expected = pd.DataFrame(
        [(100, 199, 1), (2048, 2048, 1), (2000, 2009, 2), (4950, 4959, 49)],
        columns=pff.FF49_COLUMNS,
    )
    pd.testing.assert_frame_equal(pff.parse_siccodes49(SAMPLE_SICCODES49), expected)


@pytest.mark.parametrize("freq", pff.FF_TABLES)
def test_ff_factors_data(freq):
    df = pff.load_ff_factors(freq, DATA_DIR)
    assert list(df.columns) == pff.FF_COLUMNS
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert (df[pff.FF_COLUMNS[1:]].dtypes == "float64").all()
    assert df["date"].is_unique
    assert df["date"].max() <= pd.Timestamp(pff.END_DATE)


def test_ff49_data():
    df = pff.load_ff49(DATA_DIR)
    assert list(df.columns) == pff.FF49_COLUMNS
    assert (df.dtypes == "int64").all()
    assert sorted(df["ff49"].unique()) == list(range(1, 50))
    assert (df["sic_low"] <= df["sic_high"]).all()


def test_french_data():
    deciles = pff.load_french_deciles()
    assert set(deciles["anomaly"]) == set(pff.FRENCH_DECILE_FILES)
    assert deciles["decile"].between(1, 10).all()
    assert deciles["ret"].abs().max() < 3  # decimals, not percent
    bm = pff.load_french_value_bm()
    assert (
        bm.groupby("year")["bm"].apply(lambda b: b.is_monotonic_increasing)
    ).mean() > 0.95
