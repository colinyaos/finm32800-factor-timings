"""Pull the CRSP monthly and daily stock files and the CRSP indexes from WRDS.

These are the market inputs for the 50 anomalies of Haddad, Kozak and Santosh
(2020): the ``crsp_monthly``, ``crsp_daily`` and ``crsp_daily_index`` inputs
in ``data_manual/anomaly_map.csv``. This module only pulls raw data; the
common-stock universe, market equity and every other cleaning step live in
separate files.

Four datasets, all in CRSP's CIZ (version 2) format:

- ``crsp.msf_v2`` (monthly stock file), 1925 on: returns, price, shares,
  volume and the cumulative share adjustment factor (for net issuance), with
  the security fields cleaning needs to select common stock on NYSE, AMEX and
  NASDAQ (sharetype, securitytype, securitysubtype, usincflg, issuertype,
  primaryexch, conditionaltype, tradingstatusflg) and the SIC code for the
  Fama-French 49 industries. The full history is kept because firm age counts
  months since a stock's first CRSP month and the reversal and issuance
  characteristics look back 60 months.
- ``crsp.dsf_v2`` (daily stock file), 1963 on: permno, date and return, for
  idiosyncratic volatility and beta. About 86M rows, so it is pulled one
  calendar year at a time and saved as one parquet per year in
  ``DATA_DIR / "crsp_daily"``. ``_complete.txt`` in that folder, written only
  after every year is saved, marks a finished pull.
- ``crsp.inddlyseriesdata``, the CIZ daily index series: the value-weighted
  (indno 1000200) and equal-weighted (1000201) NYSE/AMEX/NASDAQ/Arca market
  index returns, as ``vwretd`` and ``ewretd``, for beta arbitrage. The legacy
  ``crsp.dsi`` stops at 2024-12; this series matches it (correlation 1.0)
  and runs on.
- ``crsp_a_indexes.msix``, the monthly index file, kept as it was for the
  ``crsp_index`` ChartBook dataframe.

Notes on the CIZ fields:

- Delisting returns are already in ``mthret``. Checked against the legacy
  ``crsp.msf`` and ``crsp.msedelist`` (delistings 1990-2020 with
  ``|dlret| > 2%``): in delisting months with a regular return, ``mthret``
  equals ``(1 + ret)(1 + dlret) - 1`` in 819 of 883 cases, and where there is
  no regular return it equals ``dlret`` in 9,334 of 10,022. So no delisting
  table is pulled.
- ``shrout`` is in thousands of shares. Prices are never negative (the old
  bid/ask-average sign convention is gone).
- Both stock files keep every equity security (``securitytype = 'EQTY'``);
  the common-stock filter is applied once, in cleaning, so the daily rows are
  a superset of the stocks cleaning keeps.

The query builders return SQL strings so that they can be tested against a
small in-memory database without a WRDS connection.

- CIZ transition FAQ: https://wrds-www.wharton.upenn.edu/pages/support/manuals-and-overviews/crsp/stocks-and-indices/crsp-stock-and-indexes-version-2/crsp-ciz-faq/
- Cross-reference guide: https://www.crsp.org/wp-content/uploads/guides/CRSP_Cross_Reference_Guide_1.0_to_2.0.pdf
"""

import time
from pathlib import Path

import pandas as pd

from settings import END_DATE as _END_DATE
from settings import START_DATE as _START_DATE
from settings import config

DATA_DIR = config("DATA_DIR")
WRDS_USERNAME = config("WRDS_USERNAME", default="")

MSF_TABLE = "crsp.msf_v2"
DSF_TABLE = "crsp.dsf_v2"
INDEX_TABLE = "crsp.inddlyseriesdata"
MSIX_TABLE = "crsp_a_indexes.msix"
VW_INDNO = 1000200
EW_INDNO = 1000201

MONTHLY_PARQUET = "CRSP_monthly_stock.parquet"
DAILY_INDEX_PARQUET = "CRSP_daily_index.parquet"
MSIX_PARQUET = "CRSP_MSIX.parquet"
DAILY_DIRNAME = "crsp_daily"
DAILY_COMPLETE = "_complete.txt"

START_DATE = _START_DATE.strftime("%Y-%m-%d")
END_DATE = _END_DATE.strftime("%Y-%m-%d")
DAILY_START_YEAR = 1963

MONTHLY_COLUMNS = [
    "permno", "permco", "date", "ret", "retx", "prc", "shrout", "vol", "cfacshr",
    "siccd", "primaryexch", "securitytype", "securitysubtype", "sharetype",
    "usincflg", "issuertype", "conditionaltype", "tradingstatusflg",
]  # fmt: skip
DAILY_COLUMNS = ["permno", "date", "ret"]
DAILY_INDEX_COLUMNS = ["date", "vwretd", "ewretd"]


def build_monthly_query(start_date=START_DATE, end_date=END_DATE):
    """SQL for the monthly file: every equity security between two dates."""
    return f"""
        SELECT permno, permco, mthcaldt AS date, mthret AS ret, mthretx AS retx,
               mthprc AS prc, shrout, mthvol AS vol, mthcumfacshr AS cfacshr,
               siccd, primaryexch, securitytype, securitysubtype, sharetype,
               usincflg, issuertype, conditionaltype, tradingstatusflg
        FROM {MSF_TABLE}
        WHERE securitytype = 'EQTY'
          AND mthcaldt BETWEEN '{start_date}' AND '{end_date}'
    """


def build_daily_query(year, end_date=END_DATE):
    """SQL for one calendar year of daily returns, capped at ``end_date``."""
    last = min(f"{year}-12-31", end_date)
    return f"""
        SELECT permno, dlycaldt AS date, dlyret AS ret
        FROM {DSF_TABLE}
        WHERE securitytype = 'EQTY'
          AND dlycaldt BETWEEN '{year}-01-01' AND '{last}'
    """


def build_daily_index_query(start_date=START_DATE, end_date=END_DATE):
    """SQL for the daily VW and EW market index returns, one row per date."""
    return f"""
        SELECT vw.dlycaldt AS date, vw.dlytotret AS vwretd, ew.dlytotret AS ewretd
        FROM {INDEX_TABLE} AS vw
        JOIN {INDEX_TABLE} AS ew
          ON ew.dlycaldt = vw.dlycaldt AND ew.indno = {EW_INDNO}
        WHERE vw.indno = {VW_INDNO}
          AND vw.dlycaldt BETWEEN '{start_date}' AND '{end_date}'
    """


def build_msix_query(start_date=START_DATE, end_date=END_DATE):
    """SQL for the monthly index file, every column."""
    return f"""
        SELECT *
        FROM {MSIX_TABLE}
        WHERE caldt BETWEEN '{start_date}' AND '{end_date}'
    """


def _connect(wrds_username=WRDS_USERNAME):
    import wrds

    return wrds.Connection(wrds_username=wrds_username)


def _raw_sql(query, date_cols, db=None):
    """Run one query, on ``db`` if given, otherwise on a connection of its own."""
    own = db is None
    db = db or _connect()
    try:
        return db.raw_sql(query, date_cols=date_cols)
    finally:
        if own:
            db.close()


def pull_monthly(start_date=START_DATE, end_date=END_DATE, db=None):
    df = _raw_sql(build_monthly_query(start_date, end_date), ["date"], db)
    df[["permno", "permco"]] = df[["permno", "permco"]].astype("int64")
    return df


def pull_daily_year(year, end_date=END_DATE, db=None):
    df = _raw_sql(build_daily_query(year, end_date), ["date"], db)
    df["permno"] = df["permno"].astype("int64")
    return df


def pull_daily_index(start_date=START_DATE, end_date=END_DATE, db=None):
    return _raw_sql(build_daily_index_query(start_date, end_date), ["date"], db)


def pull_msix(start_date=START_DATE, end_date=END_DATE, db=None):
    return _raw_sql(build_msix_query(start_date, end_date), ["caldt"], db)


def load_monthly(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / MONTHLY_PARQUET)


def load_daily(data_dir=DATA_DIR, **kwargs):
    """All the daily year files; pass ``columns=`` or ``filters=`` to read less."""
    return pd.read_parquet(Path(data_dir) / DAILY_DIRNAME, **kwargs)


def load_daily_index(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / DAILY_INDEX_PARQUET)


def load_msix(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / MSIX_PARQUET)


def _report(df, filename, date_col):
    print(
        f"Saved {len(df):,} rows to {filename} ({date_col} "
        f"{df[date_col].min().date()} to {df[date_col].max().date()})",
        flush=True,
    )


if __name__ == "__main__":
    if not WRDS_USERNAME:
        raise SystemExit("WRDS_USERNAME is not set. Copy .env.example to .env.")
    started = time.time()
    daily_dir = DATA_DIR / DAILY_DIRNAME
    daily_dir.mkdir(parents=True, exist_ok=True)
    (daily_dir / DAILY_COMPLETE).unlink(missing_ok=True)
    db = _connect()
    try:
        for pull, filename, date_col in [
            (pull_monthly, MONTHLY_PARQUET, "date"),
            (pull_daily_index, DAILY_INDEX_PARQUET, "date"),
            (pull_msix, MSIX_PARQUET, "caldt"),
        ]:
            df = pull(db=db)
            df.to_parquet(DATA_DIR / filename)
            _report(df, filename, date_col)

        counts = {}
        for year in range(DAILY_START_YEAR, _END_DATE.year + 1):
            t0 = time.time()
            df = pull_daily_year(year, db=db)
            if df.empty:
                print(f"[daily] {year}: no rows, skipped", flush=True)
                continue
            df.to_parquet(daily_dir / f"crsp_daily_{year}.parquet")
            counts[year] = len(df)
            print(
                f"[daily] {year}: {len(df):,} rows, {time.time() - t0:.1f}s", flush=True
            )
    finally:
        db.close()

    lines = [f"{year} {n}" for year, n in counts.items()]
    (daily_dir / DAILY_COMPLETE).write_text("\n".join(lines) + "\n")
    size = sum(f.stat().st_size for f in daily_dir.glob("*.parquet")) / 1e6
    print(
        f"Saved {sum(counts.values()):,} daily rows, {min(counts)}-{max(counts)}, "
        f"{size:,.0f} MB in {daily_dir}. Total runtime {time.time() - started:.0f}s."
    )
