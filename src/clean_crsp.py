"""Clean the CRSP monthly stock file into a common-stock permno-month panel.

The market side of the stock-level data for the 50 anomalies of Haddad, Kozak
and Santosh (2020). Reads the raw ``crsp.msf_v2`` pull (``pull_crsp.load_monthly``)
and returns one row per stock and month, ready to merge with Compustat
(``clean_compustat.py``), the Fama-French factors and Kozak's files. Cleaning
only: no characteristics and no portfolios.

Conventions:

- **Month key.** ``month`` is the first day of the calendar month, the date
  convention of the Fama-French factors on WRDS and of Kozak's ``MM/YYYY``
  files. CRSP's own last-trading-day ``date`` is kept beside it.
- **Row = holding month.** In row (permno, m), ``ret`` is the return earned in
  month m, ``me`` is market equity at the end of m and ``lag_me`` is market
  equity at the end of m-1, the weight for a value-weighted return in m.
- **Universe: the CIZ equivalent of share codes 10/11 on NYSE, AMEX and
  NASDAQ** (legacy ``shrcd in (10, 11)`` and ``exchcd in (1, 2, 3)``). The
  mapping is the one in hw1 (``shared_portfolio_sorts.
  subset_CRSP_to_common_stock_and_exchanges``), taken from the "Replicating
  Common Tasks" section of the WRDS CIZ FAQ
  (https://wrds-www.wharton.upenn.edu/pages/support/manuals-and-overviews/crsp/stocks-and-indices/crsp-stock-and-indexes-version-2/crsp-ciz-faq/#replicating-common-tasks):

  ====================  ================  ===================================
  field                 kept              meaning
  ====================  ================  ===================================
  ``sharetype``         NS                no special share type (no ADRs,
                                          SBIs, units)
  ``securitytype``      EQTY              equity
  ``securitysubtype``   COM               common stock
  ``usincflg``          Y                 incorporated in the US
  ``issuertype``        ACOR, CORP        corporations (no REITs, funds)
  ``primaryexch``       N, A, Q           NYSE, NYSE American (AMEX), NASDAQ
  ``conditionaltype``   RW                regular-way trading
  ``tradingstatusflg``  A                 actively trading
  ====================  ================  ===================================

  The filters are applied one at a time, in this order, and the rows each one
  removes are logged. Delisting months pass them (they keep
  ``tradingstatusflg = 'A'``), so delisting returns are not lost.
- **Market equity** is ``|prc| * shrout / 1000``, in millions of dollars
  (``shrout`` is in thousands of shares; CIZ prices are never negative, the
  absolute value only guards the legacy sign convention).
- **One row per company, the Fama-French way** (as in hw1's
  ``calculate_market_equity``, after Drechsler's FF replication). A company
  (permco) can have several share classes (permnos) in a month. ``me`` is the
  sum of their market equity, and it is put on the permno with the largest
  security-level market equity (ties: the lowest permno); the other share
  classes are dropped. That permno's own ``ret``, ``prc``, ``shrout`` and so on
  are kept. If no share class has a market equity, ``me`` is NaN and the row
  stays, since its return is still valid.
- **Lagged ME.** ``lag_me`` is the same permno's ``me`` in the previous row,
  only when that row is the previous calendar month; after a gap it is NaN.
- **NYSE flag.** ``nyse`` is True when ``primaryexch == 'N'``, for NYSE
  breakpoints.
- **Delisting returns** are already in ``ret`` (see the ``pull_crsp.py``
  docstring), so nothing is added here.

The full history is kept (no date cut): firm age, long-run reversals and
composite issuance look back up to 60 months before the paper's 1974 start.

The filter log, one row per step with the rows it removed, is saved to
``OUTPUT_DIR / FILTER_LOG_CSV`` for the data-validation step.
"""

from pathlib import Path

import pandas as pd

import pull_crsp
from settings import config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")

CLEAN_PARQUET = "CRSP_monthly_clean.parquet"
FILTER_LOG_CSV = "filter_log_crsp.csv"

UNIVERSE = {
    "sharetype": ["NS"],
    "securitytype": ["EQTY"],
    "securitysubtype": ["COM"],
    "usincflg": ["Y"],
    "issuertype": ["ACOR", "CORP"],
    "primaryexch": ["N", "A", "Q"],
    "conditionaltype": ["RW"],
    "tradingstatusflg": ["A"],
}
NYSE_CODE = "N"

CLEAN_COLUMNS = [
    "permno", "permco", "month", "date", "ret", "retx", "prc", "shrout", "vol",
    "cfacshr", "me", "lag_me", "nyse", "primaryexch", "siccd",
]  # fmt: skip
LOG_COLUMNS = ["dataset", "step", "rows_before", "rows_removed", "rows_after"]


def log_step(log, dataset, step, rows_before, rows_after):
    """Append one row to a filter log: the rows ``step`` removed from ``dataset``."""
    log.append(
        {
            "dataset": dataset,
            "step": step,
            "rows_before": rows_before,
            "rows_removed": rows_before - rows_after,
            "rows_after": rows_after,
        }
    )


def month_start(dates):
    """The first day of each date's month (NaT stays NaT)."""
    return dates.dt.to_period("M").dt.to_timestamp()


def filter_universe(df, log):
    """Keep the common-stock universe, one ``UNIVERSE`` filter at a time."""
    for column, kept in UNIVERSE.items():
        before = len(df)
        df = df[df[column].isin(kept)]
        log_step(log, "crsp", f"{column} in {{{', '.join(kept)}}}", before, len(df))
    return df


def aggregate_me_by_permco(df, log):
    """Sum market equity over a permco's share classes onto its largest permno."""
    df = df.assign(permno_me=df["prc"].abs() * df["shrout"] / 1000)
    df["me"] = df.groupby(["permco", "month"])["permno_me"].transform(
        "sum", min_count=1
    )
    df = df.sort_values(
        ["permco", "month", "permno_me", "permno"],
        ascending=[True, True, False, True],
        na_position="last",
    )
    before = len(df)
    df = df.drop_duplicates(["permco", "month"])
    log_step(
        log, "crsp", "other share classes of a permco (ME summed)", before, len(df)
    )
    return df.drop(columns="permno_me")


def add_lag_me(df):
    """``lag_me``: the permno's ``me`` last month, NaN unless it is the month before."""
    df = df.sort_values(["permno", "month"])
    previous = df.groupby("permno")[["month", "me"]].shift(1)
    consecutive = previous["month"] == df["month"] - pd.offsets.MonthBegin(1)
    return df.assign(lag_me=previous["me"].where(consecutive))


def clean_crsp(raw):
    """The cleaned permno-month panel and its filter log, from the raw monthly pull."""
    log = []
    df = raw.assign(month=month_start(raw["date"]))
    df = filter_universe(df, log)
    df = aggregate_me_by_permco(df, log)
    df = add_lag_me(df)
    df["nyse"] = df["primaryexch"] == NYSE_CODE
    log = pd.DataFrame(log, columns=LOG_COLUMNS)
    return df[CLEAN_COLUMNS].reset_index(drop=True), log


def load_clean_crsp(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / CLEAN_PARQUET)


if __name__ == "__main__":
    panel, log = clean_crsp(pull_crsp.load_monthly())
    panel.to_parquet(DATA_DIR / CLEAN_PARQUET)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    log.to_csv(OUTPUT_DIR / FILTER_LOG_CSV, index=False)
    print(log.to_string(index=False))
    print(
        f"Saved {len(panel):,} rows, {panel['permno'].nunique():,} permnos to "
        f"{CLEAN_PARQUET} ({panel['month'].min().date()} to "
        f"{panel['month'].max().date()}); log in {FILTER_LOG_CSV}"
    )
