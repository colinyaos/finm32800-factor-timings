"""Build the anomaly decile portfolios: the tidy panel every analysis step reads.

For each anomaly registered in ``characteristics.ANOMALIES``, compute its
characteristic on the permno-month panel of ``clean_compustat.py``, sort stocks
into deciles with ``portfolios.build_portfolios`` and stack the results:

``date | anomaly | decile | ret | bm | me | n_firms``

in ``DATA_DIR / PORTFOLIOS_PARQUET``. See ``portfolios.py`` for what each
column means and when it is measured (``bm`` at formation, ``ret`` over the
holding month).

Characteristics are computed on the panel's full history, since some look back
up to five years, but portfolios start in ``FIRST_MONTH`` (July 1963, where
Kozak's data starts) and end at the pipeline's ``END_DATE``.
"""

from pathlib import Path

import pandas as pd

import characteristics
import clean_compustat
import daily_characteristics
import portfolios
import pull_compustat
import pull_fama_french
from settings import END_DATE, config

DATA_DIR = config("DATA_DIR")

PORTFOLIOS_PARQUET = "anomaly_portfolios.parquet"
FIRST_MONTH = pd.Timestamp("1963-07-01")
FF49_SIC_PARQUET = pull_fama_french.FF49_PARQUET
CURRENT_SHORTINT_TABLE = pull_compustat.SHORTINT_TABLES[-1]  # comp.sec_shortint


def short_interest_by_permno(short_interest, link):
    """Shares shorted per permno and month: each issue's last report of the month.

    Reports (mid-month and month-end) come from Compustat by gvkey and issue
    (``iid``); where the legacy and current tables both have a report, the
    current one is kept. Issues map to permnos through the CCM links the panel
    uses (``clean_compustat.LINK_TYPES`` and ``LINK_PRIMS``), matched on
    ``liid``.
    """
    si = short_interest.dropna(subset=["shortint"])
    si = si.assign(current=si["source"] == CURRENT_SHORTINT_TABLE)
    si = si.sort_values(["gvkey", "iid", "datadate", "current"])  # current table last
    si = si.drop_duplicates(["gvkey", "iid", "datadate"], keep="last")
    si = si.assign(month=si["datadate"].dt.to_period("M").dt.to_timestamp())
    si = si.drop_duplicates(["gvkey", "iid", "month"], keep="last")
    usable = link["linktype"].isin(clean_compustat.LINK_TYPES) & link["linkprim"].isin(
        clean_compustat.LINK_PRIMS
    )
    link = link[usable].rename(columns={"liid": "iid"})
    df = si.merge(link, on=["gvkey", "iid"])
    start = df["linkdt"].dt.to_period("M").dt.to_timestamp()
    end = df["linkenddt"].fillna(pd.Timestamp.max).dt.to_period("M").dt.to_timestamp()
    df = df[(start <= df["month"]) & (df["month"] <= end)]
    df = df.sort_values(["permno", "month", "linkprim"], ascending=[True, True, False])
    df = df.drop_duplicates(["permno", "month"])  # linkprim P before C
    return df[["permno", "month", "shortint"]].rename(
        columns={"shortint": "shortint_shares"}
    )


def load_stock_panel(anomalies, data_dir=DATA_DIR):
    """The permno-month panel columns that ``anomalies`` need.

    When an anomaly reads a record-level annual or quarterly characteristic,
    those are computed from the cleaned Compustat files and merged on, and so
    are the estimates from daily returns (``daily_characteristics.py``); when
    one sorts on industries, each stock's FF49 industry is added from its SIC.
    """
    path = Path(data_dir) / clean_compustat.PANEL_PARQUET
    panel = pd.read_parquet(path, columns=characteristics.panel_columns(anomalies))
    if characteristics.needs_annual(anomalies):
        annual = clean_compustat.load_annual_clean(data_dir)
        chars = characteristics.annual_characteristics(annual)
        panel = characteristics.merge_annual_characteristics(panel, chars)
    if characteristics.needs_quarterly(anomalies):
        quarterly = clean_compustat.load_quarterly_clean(data_dir)
        chars = characteristics.quarterly_characteristics(quarterly)
        panel = characteristics.merge_quarterly_characteristics(panel, chars)
    if characteristics.needs_daily(anomalies):
        daily = daily_characteristics.load_daily_characteristics(data_dir)
        panel = panel.merge(daily, on=["permno", "month"], how="left")
    if characteristics.needs_short_interest(anomalies):
        shorted = short_interest_by_permno(
            pull_compustat.load_short_interest(data_dir),
            pull_compustat.load_link_table(data_dir),
        )
        panel = panel.merge(shorted, on=["permno", "month"], how="left")
    if characteristics.needs_ff49(anomalies):
        ff49_sic = pd.read_parquet(Path(data_dir) / FF49_SIC_PARQUET)
        panel = characteristics.add_ff49(panel, ff49_sic)
    return panel


def build_anomaly(panel, anomaly, anomaly_map=None, sign=None):
    """The tidy decile panel of one anomaly, from ``FIRST_MONTH`` to ``END_DATE``.

    The characteristic is signed by the anomaly's ``long_leg`` in the map;
    ``sign`` (+1 or -1) overrides it, to compare both directions while the long
    leg is being settled.
    """
    spec = characteristics.ANOMALIES[anomaly]
    raw = spec.characteristic(panel)
    if sign is None:
        low = characteristics.long_leg(anomaly, anomaly_map) == "low"
        sign = -1 if low else 1
    keep = (panel["month"] >= FIRST_MONTH) & (panel["month"] <= END_DATE)
    if spec.exclude_financials:
        # Out of the sort, the breakpoints and the portfolios alike
        keep &= ~characteristics.is_financial(panel)
    sortable = panel.assign(char=sign * raw, raw_char=raw)[keep]
    in_sort = sortable["char"].notna() & (sortable["lag_me"] > 0)
    sortable.loc[in_sort, "raw_char"] = portfolios.winsorize_by_month(
        sortable.loc[in_sort, "raw_char"], sortable.loc[in_sort, "month"]
    )
    return portfolios.build_portfolios(
        sortable, anomaly, method=spec.method, rebalance=spec.rebalance
    )


def build_all(panel, anomalies=None, anomaly_map=None):
    """The tidy panel of every anomaly in ``anomalies`` (default: all registered)."""
    anomalies = list(characteristics.ANOMALIES) if anomalies is None else anomalies
    frames = [build_anomaly(panel, a, anomaly_map) for a in anomalies]
    return pd.concat(frames, ignore_index=True)


def load_anomaly_portfolios(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / PORTFOLIOS_PARQUET)


if __name__ == "__main__":
    anomalies = list(characteristics.ANOMALIES)
    panel = load_stock_panel(anomalies)
    tidy = build_all(panel, anomalies)
    tidy.to_parquet(DATA_DIR / PORTFOLIOS_PARQUET)
    summary = tidy.groupby("anomaly").agg(
        first=("date", "min"), last=("date", "max"), rows=("date", "size")
    )
    print(summary.to_string())
    print(f"Saved {len(tidy):,} rows to {PORTFOLIOS_PARQUET}")
