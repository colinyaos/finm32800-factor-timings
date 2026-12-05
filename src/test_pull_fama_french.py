"""Tests for the Fama-French pulls in pull_fama_french.py.

The query test runs the SQL against a small in-memory SQLite database with the
layout of the WRDS tables, and the parser is tested on a sample of
Siccodes49.txt; neither needs a connection. The ``test_*_data`` tests read
the pulled files, so conftest.py skips them until `doit pull:fama_french`
has run.
"""

import sqlite3
from pathlib import Path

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
