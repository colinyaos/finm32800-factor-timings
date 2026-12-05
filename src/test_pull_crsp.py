"""Tests for the CRSP pulls in pull_crsp.py.

The query tests do NOT connect to WRDS. They run each query against a small
in-memory SQLite database with the layout of the WRDS tables. The
``test_*_data`` tests read the pulled files, so conftest.py skips them until
`doit pull:crsp` has run.
"""

import sqlite3
from pathlib import Path

import pandas as pd

import pull_crsp as pc
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
DAY_AFTER_END = (pd.Timestamp(pc.END_DATE) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
DAY_BEFORE_START = (pd.Timestamp(pc.START_DATE) - pd.Timedelta(days=1)).strftime(
    "%Y-%m-%d"
)

MSF_LAYOUT = [
    "permno", "permco", "siccd", "mthcaldt", "mthprc", "mthret", "mthretx",
    "mthvol", "usincflg", "issuertype", "securitytype", "securitysubtype",
    "sharetype", "primaryexch", "tradingstatusflg", "conditionaltype",
    "mthcumfacpr", "mthcumfacshr", "shrout",
]  # fmt: skip
DSF_LAYOUT = ["permno", "securitytype", "dlycaldt", "dlyprc", "dlyret", "dlyretx"]
INDEX_LAYOUT = ["indno", "dlycaldt", "dlytotret", "dlyprcret"]


def _connection():
    conn = sqlite3.connect(":memory:")
    for schema in ("crsp", "crsp_a_indexes"):
        conn.execute(f"ATTACH DATABASE ':memory:' AS {schema}")
    return conn


def _create(conn, table, columns, rows):
    """A table with ``columns`` (each defaulting to 1.0) plus filler rows."""
    conn.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
    rows = [{**{c: 1.0 for c in columns}, **row} for row in rows]
    conn.executemany(
        f"INSERT INTO {table} VALUES ({', '.join(f':{c}' for c in columns)})", rows
    )


def test_monthly_query():
    conn = _connection()
    rows = [
        {"permno": 1, "mthcaldt": "2000-01-31", "securitytype": "EQTY"},
        {"permno": 2, "mthcaldt": pc.START_DATE, "securitytype": "EQTY"},
        {"permno": 3, "mthcaldt": pc.END_DATE, "securitytype": "EQTY"},
        {"permno": 4, "mthcaldt": DAY_BEFORE_START, "securitytype": "EQTY"},
        {"permno": 5, "mthcaldt": DAY_AFTER_END, "securitytype": "EQTY"},
        {"permno": 6, "mthcaldt": "2000-01-31", "securitytype": "FUND"},
    ]
    _create(conn, "crsp.msf_v2", MSF_LAYOUT, rows)
    result = pd.read_sql_query(pc.build_monthly_query(), conn)
    conn.close()
    assert sorted(result["permno"]) == [1, 2, 3]
    assert list(result.columns) == pc.MONTHLY_COLUMNS


def test_daily_query():
    conn = _connection()
    rows = [
        {"permno": 1, "dlycaldt": "2000-01-03", "securitytype": "EQTY"},
        {"permno": 2, "dlycaldt": "2000-12-29", "securitytype": "EQTY"},
        {"permno": 3, "dlycaldt": "1999-12-31", "securitytype": "EQTY"},
        {"permno": 4, "dlycaldt": "2001-01-02", "securitytype": "EQTY"},
        {"permno": 5, "dlycaldt": "2000-06-30", "securitytype": "FUND"},
    ]
    _create(conn, "crsp.dsf_v2", DSF_LAYOUT, rows)
    result = pd.read_sql_query(pc.build_daily_query(2000), conn)
    capped = pd.read_sql_query(pc.build_daily_query(2000, end_date="2000-06-30"), conn)
    conn.close()
    assert sorted(result["permno"]) == [1, 2]
    assert list(result.columns) == pc.DAILY_COLUMNS
    assert sorted(capped["permno"]) == [1]


def test_daily_index_query():
    conn = _connection()
    rows = [
        {"indno": pc.VW_INDNO, "dlycaldt": "2000-01-03", "dlytotret": 0.01},
        {"indno": pc.EW_INDNO, "dlycaldt": "2000-01-03", "dlytotret": 0.02},
        {"indno": pc.VW_INDNO, "dlycaldt": "2000-01-04", "dlytotret": 0.03},
        {"indno": pc.EW_INDNO, "dlycaldt": "2000-01-04", "dlytotret": 0.04},
        {"indno": 1000080, "dlycaldt": "2000-01-03", "dlytotret": 0.09},
    ]
    _create(conn, "crsp.inddlyseriesdata", INDEX_LAYOUT, rows)
    result = pd.read_sql_query(pc.build_daily_index_query(), conn)
    conn.close()
    assert list(result.columns) == pc.DAILY_INDEX_COLUMNS
    result = result.sort_values("date").reset_index(drop=True)
    assert result["date"].tolist() == ["2000-01-03", "2000-01-04"]
    assert result["vwretd"].tolist() == [0.01, 0.03]
    assert result["ewretd"].tolist() == [0.02, 0.04]


def test_msix_query():
    conn = _connection()
    rows = [{"caldt": d} for d in (pc.START_DATE, pc.END_DATE, DAY_AFTER_END)]
    _create(conn, "crsp_a_indexes.msix", ["caldt", "vwretd", "ewretd"], rows)
    result = pd.read_sql_query(pc.build_msix_query(), conn)
    conn.close()
    assert sorted(result["caldt"]) == [pc.START_DATE, pc.END_DATE]


STR_COLUMNS = set(pc.MONTHLY_COLUMNS[pc.MONTHLY_COLUMNS.index("primaryexch") :])


def _check_dtypes(df, int_cols, str_cols=()):
    for col in df.columns:
        if col == "date":
            assert pd.api.types.is_datetime64_any_dtype(df[col]), col
        elif col in int_cols:
            assert df[col].dtype == "int64", col
        elif col in str_cols:
            assert df[col].dtype == object, col
        else:
            assert df[col].dtype == "float64", col


def test_monthly_data():
    df = pc.load_monthly(DATA_DIR)
    assert list(df.columns) == pc.MONTHLY_COLUMNS
    _check_dtypes(df, int_cols={"permno", "permco", "siccd"}, str_cols=STR_COLUMNS)
    assert not df.duplicated(["permno", "date"]).any()
    assert df["date"].min() >= pd.Timestamp(pc.START_DATE)
    assert df["date"].max() <= pd.Timestamp(pc.END_DATE)
    assert set(df["securitytype"]) == {"EQTY"}


def test_daily_data():
    folder = DATA_DIR / pc.DAILY_DIRNAME
    years = sorted(int(f.stem.rsplit("_", 1)[1]) for f in folder.glob("*.parquet"))
    assert years == list(range(pc.DAILY_START_YEAR, years[-1] + 1)), "gap in years"
    for year in (years[0], years[-1]):
        df = pd.read_parquet(folder / f"crsp_daily_{year}.parquet")
        assert list(df.columns) == pc.DAILY_COLUMNS
        _check_dtypes(df, int_cols={"permno"})
        assert not df.duplicated(["permno", "date"]).any(), year
        assert set(df["date"].dt.year) == {year}


def test_daily_index_data():
    df = pc.load_daily_index(DATA_DIR)
    assert list(df.columns) == pc.DAILY_INDEX_COLUMNS
    _check_dtypes(df, int_cols=set())
    assert df["date"].is_unique
    assert df["date"].max() <= pd.Timestamp(pc.END_DATE)


def test_msix_data():
    df = pc.load_msix(DATA_DIR)
    assert df["caldt"].is_unique
    assert df["caldt"].min() >= pd.Timestamp(pc.START_DATE)
    assert df["caldt"].max() <= pd.Timestamp(pc.END_DATE)
