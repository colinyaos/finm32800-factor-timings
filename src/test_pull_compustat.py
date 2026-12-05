"""Tests for the Compustat pulls in pull_compustat.py.

The query tests do NOT connect to WRDS. They run each query against a small
in-memory SQLite database with the layout of the WRDS tables, to check that it
keeps exactly the rows and columns the anomalies need. The coverage test checks
that the column lists hold every item that data_manual/anomaly_map.csv asks
for. The ``test_*_data`` tests read the pulled parquet files, so conftest.py
skips them until `doit pull:compustat` has run.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import pytest

import pull_compustat as pc
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
MANUAL_DATA_DIR = Path(config("MANUAL_DATA_DIR"))

FILTER_COLUMNS = ["indfmt", "datafmt", "popsrc", "consol"]
DAY_AFTER_END = (pd.Timestamp(pc.END_DATE) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")


def _connection():
    conn = sqlite3.connect(":memory:")
    conn.execute("ATTACH DATABASE ':memory:' AS comp")
    conn.execute("ATTACH DATABASE ':memory:' AS crsp")
    return conn


def _create(conn, table, columns, rows):
    """A table with ``columns`` plus one column no query selects."""
    columns = [*columns, "unselected"]
    conn.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
    rows = [{**{c: 1.0 for c in columns}, **row} for row in rows]
    conn.executemany(
        f"INSERT INTO {table} VALUES ({', '.join(f':{c}' for c in columns)})", rows
    )


def _fundamentals_rows():
    """Rows tagged by gvkey: 'keep*' pass the filters and window, the rest fail."""
    standard = {"indfmt": "INDL", "datafmt": "STD", "popsrc": "D", "consol": "C"}
    rows = [
        {"gvkey": "keep", "datadate": "2000-12-31"},
        {"gvkey": "keep_start", "datadate": pc.START_DATE},
        {"gvkey": "keep_end", "datadate": pc.END_DATE},
        {"gvkey": "too_early", "datadate": "1958-12-31"},
        {"gvkey": "too_late", "datadate": DAY_AFTER_END},
        {"gvkey": "fs", "datadate": "2000-12-31", "indfmt": "FS"},
        {"gvkey": "summ", "datadate": "2000-12-31", "datafmt": "SUMM_STD"},
        {"gvkey": "intl", "datadate": "2000-12-31", "popsrc": "I"},
        {"gvkey": "parent", "datadate": "2000-12-31", "consol": "P"},
    ]
    return [{**standard, **row} for row in rows]


@pytest.mark.parametrize(
    "table, columns, build_query",
    [
        ("comp.funda", pc.FUNDA_COLUMNS, pc.build_annual_query),
        ("comp.fundq", pc.FUNDQ_COLUMNS, pc.build_quarterly_query),
    ],
)
def test_fundamentals_query(table, columns, build_query):
    conn = _connection()
    _create(conn, table, [*columns, *FILTER_COLUMNS], _fundamentals_rows())
    result = pd.read_sql_query(build_query(), conn)
    conn.close()
    assert sorted(result["gvkey"]) == ["keep", "keep_end", "keep_start"]
    assert list(result.columns) == columns


@pytest.mark.parametrize("table", pc.SHORTINT_TABLES)
def test_short_interest_query(table):
    conn = _connection()
    layout = ["gvkey", "iid", "shortint", "shortintadj", "datadate", "splitadjdate"]
    rows = [
        {"gvkey": "keep_start", "iid": "01", "datadate": pc.START_DATE},
        {"gvkey": "keep_end", "iid": "01", "datadate": pc.END_DATE},
        {"gvkey": "too_early", "iid": "01", "datadate": "1958-12-31"},
        {"gvkey": "too_late", "iid": "01", "datadate": DAY_AFTER_END},
    ]
    _create(conn, table, layout, rows)
    result = pd.read_sql_query(pc.build_short_interest_query(table), conn)
    conn.close()
    assert sorted(result["gvkey"]) == ["keep_end", "keep_start"]
    assert list(result.columns) == pc.SHORTINT_COLUMNS
    assert set(result["source"]) == {table}


def test_link_table_query():
    conn = _connection()
    layout = ["gvkey", "linkprim", "liid", "linktype", "lpermno", "lpermco", "usedflag",
              "linkdt", "linkenddt"]  # fmt: skip
    rows = [
        {"gvkey": "lu_p", "linktype": "LU", "linkprim": "P", "lpermno": 1},
        {"gvkey": "lc_c", "linktype": "LC", "linkprim": "C", "lpermno": 2},
        {"gvkey": "ls_p", "linktype": "LS", "linkprim": "P", "lpermno": 3},
        {"gvkey": "nu_p", "linktype": "NU", "linkprim": "P", "lpermno": 4},
        {"gvkey": "lu_j", "linktype": "LU", "linkprim": "J", "lpermno": 5},
    ]
    _create(conn, "crsp.ccmxpf_linktable", layout, rows)
    result = pd.read_sql_query(pc.build_link_table_query(), conn)
    conn.close()
    assert sorted(result["gvkey"]) == ["lc_c", "ls_p", "lu_p"]
    assert sorted(result["permno"]) == [1, 2, 3]
    assert list(result.columns) == pc.LINK_COLUMNS


def _anomaly_map_items(source):
    """The fields anomaly_map.csv lists under ``source``, with BE items expanded."""
    items = set()
    for inputs in pd.read_csv(MANUAL_DATA_DIR / "anomaly_map.csv")["inputs"]:
        for part in inputs.split("; "):
            name, _, fields = part.partition(": ")  # ff49 has no fields
            if name == source:
                for field in fields.split(", "):
                    items |= set(pc.BE_ITEMS) if field == "BE items" else {field}
    return items


@pytest.mark.parametrize(
    "source, columns",
    [("comp_annual", pc.FUNDA_COLUMNS), ("comp_quarterly", pc.FUNDQ_COLUMNS)],
)
def test_columns_cover_anomaly_map(source, columns):
    items = _anomaly_map_items(source)
    assert items, f"no {source} items in anomaly_map.csv"
    assert items <= set(columns), f"missing: {sorted(items - set(columns))}"
    assert len(columns) == len(set(columns))


def _check_data(df, columns, keys, date_col, date_cols, int_cols, str_cols):
    assert list(df.columns) == columns
    for col in columns:
        if col in date_cols:
            assert pd.api.types.is_datetime64_any_dtype(df[col]), col
        elif col in int_cols:
            assert pd.api.types.is_integer_dtype(df[col]), col
        elif col in str_cols:
            assert df[col].dtype == object, col
        else:
            assert df[col].dtype == "float64", col
    assert not df.duplicated(keys).any(), f"duplicate {keys}"
    if date_col is not None:
        assert df[date_col].min() >= pd.Timestamp(pc.START_DATE)
        assert df[date_col].max() <= pd.Timestamp(pc.END_DATE)


def test_annual_data():
    df = pc.load_annual(DATA_DIR)
    _check_data(
        df,
        pc.FUNDA_COLUMNS,
        ["gvkey", "datadate"],
        "datadate",
        date_cols={"datadate"},
        int_cols={"fyear"},
        str_cols={"gvkey"},
    )


def test_quarterly_data():
    df = pc.load_quarterly(DATA_DIR)
    _check_data(
        df,
        pc.FUNDQ_COLUMNS,
        ["gvkey", "datadate", "fyearq", "fqtr"],
        "datadate",
        date_cols={"datadate", "rdq"},
        int_cols={"fyearq", "fqtr"},
        str_cols={"gvkey"},
    )


def test_short_interest_data():
    df = pc.load_short_interest(DATA_DIR)
    _check_data(
        df,
        pc.SHORTINT_COLUMNS,
        ["gvkey", "iid", "datadate", "source"],
        "datadate",
        date_cols={"datadate"},
        int_cols=set(),
        str_cols={"gvkey", "iid", "source"},
    )
    assert set(df["source"]) == set(pc.SHORTINT_TABLES)


def test_link_table_data():
    df = pc.load_link_table(DATA_DIR)
    _check_data(
        df,
        pc.LINK_COLUMNS,
        ["gvkey", "liid", "linkdt"],
        None,
        date_cols={"linkdt", "linkenddt"},
        int_cols={"permno"},
        str_cols={"gvkey", "liid", "linktype", "linkprim"},
    )
