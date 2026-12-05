"""Clean Compustat, link it to CRSP and build the permno-month stock panel.

The accounting side of the stock-level data for the 50 anomalies of Haddad,
Kozak and Santosh (2020). Reads the raw pulls of ``pull_compustat.py`` (annual
``comp.funda``, quarterly ``comp.fundq``, the CCM link table) and the cleaned
CRSP panel of ``clean_crsp.py``, and produces one tidy permno-month panel: ME,
lagged ME, return, NYSE flag and SIC from CRSP, with the annual and quarterly
Compustat items that were public before each month began. Cleaning only: no
characteristics and no portfolios. Short interest is left to the
characteristic step, which chooses between its two source tables.

Book equity, the Fama-French definition:

- stockholders' equity ``se``: ``seq``, else ``ceq + pstk``, else ``at - lt``;
- preferred stock ``ps``: ``pstkrv``, else ``pstkl``, else ``pstk``, else 0;
- ``be = se + txditc - ps``, with a missing ``txditc`` taken as 0, and NaN
  where it is not positive, so that it can be used in ratios. ``se`` and
  ``ps`` are kept beside it.

Quarterly book equity ``beq`` uses the same rule on ``seqq``, ``ceqq``,
``pstkq``, ``atq``, ``ltq`` and ``txditcq`` (components ``se_q``, ``ps_q``);
fundq has no redemption or liquidating value, so preferred stock is
``pstkq``, else 0.

CCM link: link types LU and LC, primary links P and C. A link is valid in
month m when ``linkdt <= m <= linkenddt``, both taken at monthly resolution
(the month of the start date counts), and a missing ``linkenddt`` means the
link is still active. When a permno-month has more than one valid link, P is
preferred to C, then LC to LU, then the most recent ``linkdt``.

Point-in-time availability. A row of the panel is a holding month (see
``clean_crsp.py``): accounting data may enter row m only if it was public
before m began. Each record gets ``avail_month``, the first holding month it
may be used for, and is matched to month m only if ``avail_month <= m``:

- **Annual: the Fama-French/Kozak June convention.** Kozak's
  ``anom_doc.pdf``: "returns from July of year t to June of t+1 are matched
  to variables in December of t-1". The record with fiscal year-end
  (``datadate``) in calendar year t-1 is used for the holding months July t
  to June t+1: ``avail_month`` is July of year(datadate) + 1, and the match
  ends after 12 months even when the next year's record is missing. A
  December year-end is public at least 6 months before it is used. If a
  gvkey has two year-ends in one calendar year (a fiscal-year change), the
  later one is kept. The December or June market equity that value, size and
  the other price-scaled annual characteristics pair with this record is
  computed in the characteristic code.
- **Quarterly: the report date.** Kozak matches returns "to the latest
  quarterly report lagged one month": ``avail_month`` is the month after
  ``rdq``, the date the quarter was announced. When ``rdq`` is missing (35%
  of rows, mostly before 2000) or before ``datadate``, the report is assumed
  to come 3 months after the quarter ends, so the quarter is used from the
  4th month after ``datadate`` (``rdq_fallback`` flags these rows). A quarter
  is used for at most 6 months after its ``datadate`` (as in Hou, Xue and
  Zhang 2015), so a firm that stops filing does not keep its last report.
- fundq repeats a gvkey and datadate when a firm changes its fiscal year
  end; the row with the latest ``fyearq`` and ``fqtr`` is kept. A quarter
  that becomes public after a later quarter of the same firm is dropped, so
  the panel always holds the most recent quarter that is public.

Matching is a ``merge_asof`` by gvkey: each linked permno-month takes the
latest record with ``avail_month <= month``. Every CRSP row is kept; a stock
with no link or no public record has NaN accounting columns, so size and
momentum still see it.

Outputs, in ``DATA_DIR``:

- ``ANNUAL_CLEAN_PARQUET``, ``QUARTERLY_CLEAN_PARQUET``: the cleaned
  Compustat records by gvkey, with book equity and ``avail_month``.
- ``PANEL_PARQUET``: one row per permno and month, the CRSP columns, then
  ``gvkey``, the annual items (``datadate_ann``, ``avail_ann``, ``be``, ...)
  and the quarterly items (``datadate_qtr``, ``avail_qtr``, ``beq``, ...).

The filter log (``OUTPUT_DIR / FILTER_LOG_CSV``) has one row per step and the
rows it removed. The ``panel`` rows record how many CRSP rows have a link, an
annual record and a quarterly record; there ``rows_removed`` counts rows left
without a match, which stay in the panel with NaN accounting columns.
"""

from pathlib import Path

import pandas as pd

import clean_crsp
import pull_compustat
from clean_crsp import log_step, month_start
from settings import config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")

ANNUAL_CLEAN_PARQUET = "Compustat_annual_clean.parquet"
QUARTERLY_CLEAN_PARQUET = "Compustat_quarterly_clean.parquet"
PANEL_PARQUET = "CRSP_Compustat_monthly.parquet"
FILTER_LOG_CSV = "filter_log_compustat.csv"

# Arguments of book_equity() for the annual and the quarterly items
ANNUAL_BE = {
    "seq": "seq", "ceq": "ceq", "pstk": "pstk", "at": "at", "lt": "lt",
    "txditc": "txditc", "preferred": ["pstkrv", "pstkl", "pstk"],
}  # fmt: skip
QUARTERLY_BE = {
    "seq": "seqq", "ceq": "ceqq", "pstk": "pstkq", "at": "atq", "lt": "ltq",
    "txditc": "txditcq", "preferred": ["pstkq"],
}  # fmt: skip

ANNUAL_START_MONTH = 7  # fiscal year t-1 is used from July of t ...
ANNUAL_WINDOW_MONTHS = 12  # ... to June of t+1
RDQ_FALLBACK_MONTHS = 3  # assumed report date when rdq is missing: datadate + 3m
QUARTERLY_LAG_MONTHS = 1  # a quarter is used from the month after its report
QUARTERLY_MAX_AGE = 6  # and for at most 6 months after its datadate

# In order of preference
LINK_TYPES = ["LC", "LU"]
LINK_PRIMS = ["P", "C"]


def book_equity(df, seq, ceq, pstk, at, lt, txditc, preferred):
    """Fama-French book equity from the named columns: ``se, ps, be`` Series.

    ``preferred`` lists the preferred-stock items in order of precedence. ``be``
    is NaN where it is not positive.
    """
    se = df[seq].fillna(df[ceq] + df[pstk]).fillna(df[at] - df[lt])
    ps = df[preferred[0]]
    for column in preferred[1:]:
        ps = ps.fillna(df[column])
    ps = ps.fillna(0)
    be = se + df[txditc].fillna(0) - ps
    return se, ps, be.where(be > 0)


def clean_annual(funda, log):
    """Annual records with book equity and ``avail_month``, one per fiscal year."""
    se, ps, be = book_equity(funda, **ANNUAL_BE)
    df = funda.assign(se=se, ps=ps, be=be)
    df["avail_month"] = pd.to_datetime(
        pd.DataFrame(
            {"year": df["datadate"].dt.year + 1, "month": ANNUAL_START_MONTH, "day": 1}
        )
    )
    df = df.sort_values(["gvkey", "datadate"])
    before = len(df)
    df = df.drop_duplicates(["gvkey", "avail_month"], keep="last")
    log_step(log, "annual", "two year-ends in one calendar year", before, len(df))
    return df.reset_index(drop=True)


def drop_superseded(df, dataset, log):
    """Drop records not newer than one the gvkey had already made public."""
    df = df.sort_values(["gvkey", "avail_month", "datadate"])
    newest = df.groupby("gvkey")["datadate"].cummax()
    newest_before = newest.groupby(df["gvkey"]).shift(1)
    keep = newest_before.isna() | (df["datadate"] > newest_before)
    log_step(log, dataset, "public after a later record", len(df), keep.sum())
    return df[keep]


def clean_quarterly(fundq, log):
    """Quarterly records with book equity and ``avail_month``, one per datadate."""
    df = fundq.sort_values(["gvkey", "datadate", "fyearq", "fqtr"])
    before = len(df)
    df = df.drop_duplicates(["gvkey", "datadate"], keep="last")
    log_step(log, "quarterly", "duplicate gvkey-datadate", before, len(df))

    se, ps, be = book_equity(df, **QUARTERLY_BE)
    df = df.assign(se_q=se, ps_q=ps, beq=be)
    df["rdq_fallback"] = ~(df["rdq"] >= df["datadate"])
    fallback = month_start(df["datadate"]) + pd.offsets.MonthBegin(RDQ_FALLBACK_MONTHS)
    report_month = month_start(df["rdq"]).where(~df["rdq_fallback"], fallback)
    df["avail_month"] = report_month + pd.offsets.MonthBegin(QUARTERLY_LAG_MONTHS)
    return drop_superseded(df, "quarterly", log).reset_index(drop=True)


def clean_link_table(link, log):
    """The usable CCM links, with ``link_start`` and ``link_end`` months."""
    before = len(link)
    df = link[link["linktype"].isin(LINK_TYPES)]
    log_step(log, "link", f"linktype in {{{', '.join(LINK_TYPES)}}}", before, len(df))
    before = len(df)
    df = df[df["linkprim"].isin(LINK_PRIMS)]
    log_step(log, "link", f"linkprim in {{{', '.join(LINK_PRIMS)}}}", before, len(df))
    return df.assign(
        link_start=month_start(df["linkdt"]),
        link_end=month_start(df["linkenddt"].fillna(pd.Timestamp.max)),
    )


def link_permno_months(panel, link, log):
    """Add ``gvkey`` to each panel row from the link valid that month (NaN if none)."""
    keys = panel[["permno", "month"]].merge(link, on="permno")
    valid = (keys["link_start"] <= keys["month"]) & (keys["month"] <= keys["link_end"])
    keys = keys[valid]
    keys = keys.assign(
        prim_rank=keys["linkprim"].map({p: i for i, p in enumerate(LINK_PRIMS)}),
        type_rank=keys["linktype"].map({t: i for i, t in enumerate(LINK_TYPES)}),
    ).sort_values(
        ["permno", "month", "prim_rank", "type_rank", "linkdt"],
        ascending=[True, True, True, True, False],
    )
    before = len(keys)
    keys = keys.drop_duplicates(["permno", "month"])
    log_step(log, "link", "other valid links of a permno-month", before, len(keys))
    keys = keys[["permno", "month", "gvkey"]]
    return panel.merge(keys, on=["permno", "month"], how="left")


def _latest_public(keys, records, suffix):
    """For each permno-month in ``keys``, the gvkey's latest public record."""
    records = records.rename(
        columns={"datadate": f"datadate_{suffix}", "avail_month": f"avail_{suffix}"}
    ).sort_values([f"avail_{suffix}", f"datadate_{suffix}"])  # ties: newest last
    merged = pd.merge_asof(
        keys.sort_values("month"),
        records,
        left_on="month",
        right_on=f"avail_{suffix}",
        by="gvkey",
    )
    return merged.dropna(subset=[f"avail_{suffix}"]).drop(columns="gvkey")


def merge_fundamentals(panel, annual, quarterly, log):
    """Add the annual and quarterly records public in each month to the panel."""
    keys = panel.loc[panel["gvkey"].notna(), ["permno", "month", "gvkey"]]

    ann = _latest_public(keys, annual, "ann")
    in_window = ann["month"] < ann["avail_ann"] + pd.offsets.MonthBegin(
        ANNUAL_WINDOW_MONTHS
    )
    log_step(log, "panel", "annual match after June of t+1", len(ann), in_window.sum())
    ann = ann[in_window]

    qtr = _latest_public(keys, quarterly, "qtr")
    fresh = qtr["month"] <= month_start(qtr["datadate_qtr"]) + pd.offsets.MonthBegin(
        QUARTERLY_MAX_AGE
    )
    log_step(log, "panel", "quarterly match older than 6 months", len(qtr), fresh.sum())
    qtr = qtr[fresh]

    panel = panel.merge(ann, on=["permno", "month"], how="left")
    return panel.merge(qtr, on=["permno", "month"], how="left")


def build_panel(crsp, funda, fundq, link):
    """The permno-month panel, the cleaned annual and quarterly records and the log."""
    log = []
    annual = clean_annual(funda, log)
    quarterly = clean_quarterly(fundq, log)
    link = clean_link_table(link, log)
    panel = link_permno_months(crsp, link, log)
    panel = merge_fundamentals(panel, annual, quarterly, log)
    panel = panel.sort_values(["permno", "month"]).reset_index(drop=True)

    n = len(panel)
    for step, column in [
        ("rows with a valid link", "gvkey"),
        ("rows with an annual record", "avail_ann"),
        ("rows with a quarterly record", "avail_qtr"),
    ]:
        log_step(log, "panel", step, n, panel[column].notna().sum())
    log = pd.DataFrame(log, columns=clean_crsp.LOG_COLUMNS)
    return panel, annual, quarterly, log


def load_annual_clean(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / ANNUAL_CLEAN_PARQUET)


def load_quarterly_clean(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / QUARTERLY_CLEAN_PARQUET)


def load_panel(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / PANEL_PARQUET)


if __name__ == "__main__":
    panel, annual, quarterly, log = build_panel(
        clean_crsp.load_clean_crsp(),
        pull_compustat.load_annual(),
        pull_compustat.load_quarterly(),
        pull_compustat.load_link_table(),
    )
    for df, filename in [
        (annual, ANNUAL_CLEAN_PARQUET),
        (quarterly, QUARTERLY_CLEAN_PARQUET),
        (panel, PANEL_PARQUET),
    ]:
        df.to_parquet(DATA_DIR / filename)
        print(f"Saved {len(df):,} rows to {filename}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    log.to_csv(OUTPUT_DIR / FILTER_LOG_CSV, index=False)
    print(log.to_string(index=False))
