"""Pull the Compustat fundamentals, short interest and CCM link table from WRDS.

These are the accounting inputs for the 50 anomalies of Haddad, Kozak and
Santosh (2020), as listed in the ``inputs`` column of
``data_manual/anomaly_map.csv``. This module only pulls raw data; book equity,
linking, lagging and every other cleaning step live in separate files.

Four datasets, five WRDS tables:

- ``comp.funda`` (annual fundamentals): every ``comp_annual`` item in the map
  plus the Fama-French book-equity items (seq, ceq, pstk, pstkrv, pstkl, at,
  lt, txditc). One row per gvkey and datadate.
- ``comp.fundq`` (quarterly fundamentals): every ``comp_quarterly`` item, with
  ``rdq`` (the report date, when the numbers became public) and ``fyearq``,
  ``fqtr``. A gvkey and datadate can repeat when a firm changes its fiscal
  year end; gvkey, datadate, fyearq and fqtr are unique.
- ``comp.sec_shortint_legacy`` and ``comp.sec_shortint`` (short interest,
  twice a month, by security ``gvkey`` and ``iid``). The current table starts
  in 2006-07, but the paper's sample starts in 1974, so the legacy table
  (1973 to 2024) is needed too. Where the two overlap they mostly disagree,
  so both are kept raw, tagged by ``source``, and the choice is left to
  cleaning.
- ``crsp.ccmxpf_linktable`` (CRSP-Compustat Merged links): gvkey to permno,
  with ``linkdt`` and ``linkenddt`` for date-valid links and ``liid`` to link
  short interest by security. Kept broad (link types starting with L,
  primary links P and C); cleaning picks the link types.

The Compustat tables use the standard filters (industrial format,
standardized data, domestic population source, consolidated statements) and
start in 1959, so that characteristics lagged by several years exist when the
paper's sample starts in 1974. ``END_DATE`` is the pipeline's cutoff from
``settings.py``.

The query builders return SQL strings so that they can be tested against a
small in-memory database without a WRDS connection.

For Compustat variables, see
https://wrds-www.wharton.upenn.edu/documents/1583/Compustat_Data_Guide.pdf
and for the link table
https://wrds-www.wharton.upenn.edu/pages/wrds-research/database-linking-matrix/linking-crsp-with-compustat/
"""

from pathlib import Path

import pandas as pd

from settings import END_DATE as _END_DATE
from settings import config

DATA_DIR = config("DATA_DIR")
WRDS_USERNAME = config("WRDS_USERNAME", default="")

FUNDA_TABLE = "comp.funda"
FUNDQ_TABLE = "comp.fundq"
SHORTINT_TABLES = ("comp.sec_shortint_legacy", "comp.sec_shortint")
LINK_TABLE = "crsp.ccmxpf_linktable"

ANNUAL_PARQUET = "Compustat.parquet"
QUARTERLY_PARQUET = "Compustat_quarterly.parquet"
SHORTINT_PARQUET = "Compustat_short_interest.parquet"
LINK_PARQUET = "CRSP_Comp_Link_Table.parquet"

START_DATE = "1959-01-01"
END_DATE = _END_DATE.strftime("%Y-%m-%d")

COMP_FILTERS = "indfmt = 'INDL' AND datafmt = 'STD' AND popsrc = 'D' AND consol = 'C'"

BE_ITEMS = ["seq", "ceq", "pstk", "pstkrv", "pstkl", "at", "lt", "txditc"]
FUNDA_COLUMNS = [
    "gvkey", "datadate", "fyear",
    *BE_ITEMS,
    "revt", "cogs", "ib", "oancf", "dltt", "act", "lct", "sstk", "prstkc",
    "dltis", "che", "dlc", "txp", "dp", "sale", "mib", "ppegt", "invt", "capx",
    "ppent", "rect", "aco", "intan", "ao", "ap", "lco", "lo",
]  # fmt: skip
FUNDQ_COLUMNS = [
    "gvkey", "datadate", "fyearq", "fqtr", "rdq",
    "seqq", "ceqq", "pstkq", "txditcq", "atq", "ltq", "ibq",
]  # fmt: skip
SHORTINT_COLUMNS = ["gvkey", "iid", "datadate", "shortint", "source"]
LINK_COLUMNS = [
    "gvkey", "permno", "liid", "linktype", "linkprim", "linkdt", "linkenddt",
]  # fmt: skip


def build_annual_query(start_date=START_DATE, end_date=END_DATE):
    """SQL for the annual fundamentals between two ``YYYY-MM-DD`` dates."""
    return f"""
        SELECT {", ".join(FUNDA_COLUMNS)}
        FROM {FUNDA_TABLE}
        WHERE {COMP_FILTERS}
          AND datadate BETWEEN '{start_date}' AND '{end_date}'
    """


def build_quarterly_query(start_date=START_DATE, end_date=END_DATE):
    """SQL for the quarterly fundamentals between two ``YYYY-MM-DD`` dates."""
    return f"""
        SELECT {", ".join(FUNDQ_COLUMNS)}
        FROM {FUNDQ_TABLE}
        WHERE {COMP_FILTERS}
          AND datadate BETWEEN '{start_date}' AND '{end_date}'
    """


def build_short_interest_query(table, start_date=START_DATE, end_date=END_DATE):
    """SQL for one short interest table, tagged with its name in ``source``."""
    return f"""
        SELECT gvkey, iid, datadate, shortint, '{table}' AS source
        FROM {table}
        WHERE datadate BETWEEN '{start_date}' AND '{end_date}'
    """


def build_link_table_query():
    """SQL for the CCM links: link types starting with L, primary links P or C."""
    return f"""
        SELECT gvkey, lpermno AS permno, liid, linktype, linkprim, linkdt, linkenddt
        FROM {LINK_TABLE}
        WHERE substr(linktype, 1, 1) = 'L'
          AND linkprim IN ('P', 'C')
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


def pull_annual(start_date=START_DATE, end_date=END_DATE, db=None):
    df = _raw_sql(build_annual_query(start_date, end_date), ["datadate"], db)
    df["fyear"] = df["fyear"].astype("Int64")
    return df


def pull_quarterly(start_date=START_DATE, end_date=END_DATE, db=None):
    query = build_quarterly_query(start_date, end_date)
    df = _raw_sql(query, ["datadate", "rdq"], db)
    df[["fyearq", "fqtr"]] = df[["fyearq", "fqtr"]].astype("Int64")
    return df


def pull_short_interest(start_date=START_DATE, end_date=END_DATE, db=None):
    """Pull both short interest tables and stack them."""
    own = db is None
    db = db or _connect()
    try:
        frames = [
            _raw_sql(
                build_short_interest_query(t, start_date, end_date), ["datadate"], db
            )
            for t in SHORTINT_TABLES
        ]
    finally:
        if own:
            db.close()
    return pd.concat(frames, ignore_index=True)


def pull_link_table(db=None):
    df = _raw_sql(build_link_table_query(), ["linkdt", "linkenddt"], db)
    df["permno"] = df["permno"].astype("int64")
    return df


def load_annual(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / ANNUAL_PARQUET)


def load_quarterly(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / QUARTERLY_PARQUET)


def load_short_interest(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / SHORTINT_PARQUET)


def load_link_table(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / LINK_PARQUET)


if __name__ == "__main__":
    if not WRDS_USERNAME:
        raise SystemExit(
            "WRDS_USERNAME is not set. Copy .env.example to .env and add it."
        )
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db = _connect()
    try:
        for pull, filename, date_col in [
            (pull_annual, ANNUAL_PARQUET, "datadate"),
            (pull_quarterly, QUARTERLY_PARQUET, "datadate"),
            (pull_short_interest, SHORTINT_PARQUET, "datadate"),
            (pull_link_table, LINK_PARQUET, "linkdt"),
        ]:
            df = pull(db=db)
            df.to_parquet(DATA_DIR / filename)
            print(
                f"Saved {len(df):,} rows to {filename} ({date_col} "
                f"{df[date_col].min().date()} to {df[date_col].max().date()})",
                flush=True,
            )
    finally:
        db.close()
