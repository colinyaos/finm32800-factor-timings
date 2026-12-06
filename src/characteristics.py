"""Stock-level characteristics for the anomalies of Haddad, Kozak and Santosh (2020).

Each characteristic function takes the permno-month panel of
``clean_compustat.py`` (``CRSP_Compustat_monthly.parquet``) and returns one value
per row, aligned to the **holding month**: the value in row m was known before
month m began, so it can be used to form the portfolio held in m. The
definitions follow Kozak's ``anom_doc.pdf``, which comes with his Factor Timing
data; the paper's Internet Appendix Table A.3 lists the same 50.

Timing conventions from ``anom_doc.pdf``:

- **Annual rebalancing**: returns from July of year t to June of t+1 are
  matched to accounting data of fiscal year t-1 (the panel's annual columns
  already follow this) and to December t-1 market equity, ``ME_Dec``.
- **Monthly**: returns are matched to the latest quarterly report lagged one
  month (the panel's quarterly columns), or to past returns.

``ANOMALIES`` registers each anomaly built so far: its characteristic, the
sort (``"deciles"`` or ``"binary"``) and the rebalancing frequency. The sort
direction comes from ``long_leg`` in ``data_manual/anomaly_map.csv``: decile 10
is the long leg, so an anomaly whose long leg is the low end is sorted on the
negative of its characteristic.
"""

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from portfolios import portfolio_year
from settings import config

MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
ANOMALY_MAP_CSV = "anomaly_map.csv"

MOM_WINDOW = (2, 7)  # momentum (6m): returns from t-7 to t-2


def lagged(panel, column, k):
    """``column`` from ``k`` months earlier for the same permno, NaN across gaps."""
    df = panel[["permno", "month", column]].sort_values(["permno", "month"])
    previous = df.groupby("permno")[["month", column]].shift(k)
    exact = previous["month"] == df["month"] - pd.offsets.MonthBegin(k)
    return previous[column].where(exact).reindex(panel.index)


def value_in_month(panel, column, calendar_month, year_offset):
    """Each row's ``column`` from one fixed month of its portfolio year.

    The portfolio year t runs from July t to June t+1
    (``portfolios.portfolio_year``). Every row of portfolio year t gets the
    stock's ``column`` from ``calendar_month`` of calendar year
    ``t - year_offset``: June t is ``(6, 0)``, December t-1 is ``(12, 1)``.
    """
    source = panel.loc[panel["month"].dt.month == calendar_month, ["permno", "month"]]
    source = source.assign(
        value=panel.loc[source.index, column],
        year=source["month"].dt.year + year_offset,
    ).drop(columns="month")
    keys = panel[["permno"]].assign(year=portfolio_year(panel["month"]))
    merged = keys.merge(source, on=["permno", "year"], how="left")
    return pd.Series(merged["value"].to_numpy(), index=panel.index)


def me_june(panel):
    """Market equity at the end of June t, for July t to June t+1."""
    return value_in_month(panel, "me", calendar_month=6, year_offset=0)


def me_december(panel):
    """``ME_Dec``: market equity at the end of December t-1, for July t to June t+1."""
    return value_in_month(panel, "me", calendar_month=12, year_offset=1)


def size(panel):
    """Size: June market equity (Fama and French 1993), rebalanced annually."""
    return me_june(panel)


def value(panel):
    """Value (A): book equity of fiscal year t-1 over December t-1 market equity."""
    return panel["be"] / me_december(panel)


def cumulative_log_return(panel, first, last):
    """Sum of log returns from t-``last`` to t-``first``, every month present.

    A return of -100% gives minus infinity: a compounded return of -100%.
    """
    with np.errstate(divide="ignore"):
        log_ret = np.log1p(panel["ret"])
    df = panel.assign(log_ret=log_ret)
    return sum(lagged(df, "log_ret", k) for k in range(first, last + 1))


def momentum(panel, window=MOM_WINDOW):
    """Momentum (6m): compounded return from t-7 to t-2, every month present."""
    return np.expm1(cumulative_log_return(panel, *window))


########################################################################################
## Price and return characteristics, from CRSP (Plan 12)
########################################################################################


def mom12(panel):
    """Momentum (12m): compounded return from t-12 to t-2."""
    return np.expm1(cumulative_log_return(panel, 2, 12))


def momrev(panel):
    """Momentum-reversal: compounded return from t-19 to t-14."""
    return np.expm1(cumulative_log_return(panel, 14, 19))


def lrrev(panel):
    """Long-run reversal: compounded return from t-60 to t-13."""
    return np.expm1(cumulative_log_return(panel, 13, 60))


def strev(panel):
    """Short-term reversal: last month's return."""
    return lagged(panel, "ret", 1)


def season(panel, years=5):
    """Seasonality: average return in the same calendar month over the past 5 years.

    As the doc's text says, a stock needs at least one of the five returns
    ("at least 1 year of data"). Kozak's data appears to need all five: built
    over 1974-2017, requiring all five gives a long-short correlation of 0.996
    with his and 0.99x his firm count, the doc's rule 0.912 and 1.38x. We
    follow the doc (see replication_departures.md).
    """
    same_month = pd.concat(
        [lagged(panel, "ret", 12 * y) for y in range(1, years + 1)], axis=1
    )
    return same_month.mean(axis=1)


def ciss(panel):
    """Composite issuance: log(ME t-13 / ME t-60) minus the log return, t-60 to t-13.

    The part of the change in market equity not explained by returns
    (Daniel and Titman 2006). The returns that link the two MEs are those of
    t-59 to t-13; the doc's sum also includes t-60, and Kozak's data follows
    the doc: built over 1974-2017, our long-short return correlates 0.996
    with his this way and 0.868 with the window t-59 to t-13.
    """
    growth = np.log(ratio(lagged(panel, "me", 13), lagged(panel, "me", 60)))
    return growth - cumulative_log_return(panel, 13, 60)


def price(panel):
    """Price: log of last month's share price, log(ME / shrout)."""
    prc = lagged(panel, "prc", 1).abs()
    return np.log(prc.where(prc > 0))


def shvol(panel):
    """Share volume: average volume over the last 3 months over shares outstanding."""
    volume = sum(lagged(panel, "vol", k) for k in (1, 2, 3)) / 3
    return ratio(volume, lagged(panel, "shrout", 1))


def age(panel):
    """Firm age: log(1 + months since the stock's first month in CRSP), at t-1."""
    first = panel.groupby("permno")["month"].transform("min")
    months = (panel["month"].dt.year - first.dt.year) * 12 + (
        panel["month"].dt.month - first.dt.month
    )
    return np.log1p((months - 1).where(months >= 1))


def nissm(panel):
    """Net issuance (M): split-adjusted shares at t-13 over t-1, as in the doc.

    Firms whose share count did not change are left out.
    """
    df = panel.assign(adj_shares=panel["shrout"] * panel["cfacshr"])
    out = ratio(lagged(df, "adj_shares", 13), lagged(df, "adj_shares", 1))
    return out.where(out != 1)


def add_ff49(panel, ff49_sic):
    """Add ``ff49``, the Fama-French 49 industry of each row's SIC code (NaN if none).

    ``ff49_sic`` holds the ranges ``sic_low``, ``sic_high`` -> ``ff49``.
    """
    lookup = np.full(10000, np.nan)
    for low, high, industry in ff49_sic[["sic_low", "sic_high", "ff49"]].itertuples(
        index=False
    ):
        lookup[low : high + 1] = industry
    sic = panel["siccd"]
    valid = sic.between(0, 9999)
    industry = np.full(len(panel), np.nan)
    industry[valid.to_numpy()] = lookup[sic[valid].astype("int64").to_numpy()]
    return panel.assign(ff49=industry)


def industry_returns(panel):
    """FF49 value-weighted returns (weights ``lag_me``), month x industry.

    Rows cover every calendar month in the panel, so a shift by k rows is k
    months; a month in which an industry has no stocks is NaN.
    """
    df = panel[panel["ff49"].notna() & panel["ret"].notna() & (panel["lag_me"] > 0)]
    df = df.assign(weighted=df["ret"] * df["lag_me"])
    g = df.groupby(["month", "ff49"])
    wide = (g["weighted"].sum() / g["lag_me"].sum()).unstack("ff49")
    months = pd.date_range(panel["month"].min(), panel["month"].max(), freq="MS")
    return wide.reindex(months)


def by_stock_industry(panel, wide):
    """Each row's value from ``wide`` (month x industry) at its month and ff49."""
    long = wide.stack().rename("value").reset_index()
    long.columns = ["month", "ff49", "value"]
    keys = panel[["month", "ff49"]]
    merged = keys.merge(long, on=["month", "ff49"], how="left")
    return pd.Series(merged["value"].to_numpy(), index=panel.index)


def indmom(panel, months=6):
    """Industry momentum: the stock's FF49 industry's compounded return, t-6 to t-1.

    The doc ranks the 49 industries on it and every stock takes its industry's
    value, so sorting stocks on the return itself gives the same order.
    """
    log_ret = np.log1p(industry_returns(panel))
    past = log_ret.rolling(months, min_periods=months).sum().shift(1)
    return np.expm1(by_stock_industry(panel, past))


def indrrev(panel):
    """Industry relative reversal: last month's return minus its industry's."""
    previous = by_stock_industry(panel, industry_returns(panel).shift(1))
    return lagged(panel, "ret", 1) - previous


########################################################################################
## Annual accounting characteristics, computed on the Compustat records
########################################################################################
# Many annual characteristics use the previous fiscal year (``X_-12`` in the doc).
# They are computed once per Compustat record (gvkey, fiscal year) from the
# cleaned annual file, then merged onto the panel by gvkey and ``datadate_ann``,
# so each holding month sees the record the panel already matched to it.

ANNUAL_PREFIX = "acc_"


def ratio(numerator, denominator):
    """``numerator / denominator`` where the denominator is positive, else NaN."""
    return numerator / denominator.where(denominator > 0)


def prior_year(annual, k=1):
    """Each record's values ``k`` fiscal years earlier (NaN if that year is missing)."""
    df = annual.sort_values(["gvkey", "datadate"])
    previous = df.groupby("gvkey").shift(k)
    previous.loc[previous["fyear"] != df["fyear"] - k] = np.nan
    return previous.reindex(annual.index)


def fscore(a, p, p2):
    """Piotroski's F-score (0-9) from three consecutive annual records.

    The nine signals of ``anom_doc.pdf``; a signal whose inputs are missing
    counts as 0. ROA is income over *lagged* assets, so its change needs two
    prior years. The leverage signal is read as "long-term debt to assets fell,
    or the firm has no long-term debt".
    """
    roa, roa_p = ratio(a["ib"], p["at"]), ratio(p["ib"], p2["at"])
    dta, dta_p = ratio(a["dltt"], a["at"]), ratio(p["dltt"], p["at"])
    atl, atl_p = ratio(a["act"], a["lct"]), ratio(p["act"], p["lct"])
    gm, gm_p = 1 - ratio(a["cogs"], a["revt"]), 1 - ratio(p["cogs"], p["revt"])
    ato, ato_p = ratio(a["revt"], a["at"]), ratio(p["revt"], p["at"])
    equity_issued = a["sstk"].fillna(0) - a["prstkc"].fillna(0)
    signals = [
        a["ib"] > 0,
        roa > roa_p,
        a["oancf"] > 0,
        a["oancf"] > a["ib"],
        (dta < dta_p) | (a["dltt"] == 0),
        atl > atl_p,
        equity_issued <= 0,
        gm > gm_p,
        ato > ato_p,
    ]
    return sum(s.astype(float) for s in signals).where(a["at"].notna())


# Cash flow duration (Dechow, Sloan and Soliman 2004): ROE and book equity growth
# mean-revert as AR(1)s; their parameters, the horizon and the discount rate are
# theirs (the doc gives none)
DUR_ROE_MEAN, DUR_ROE_PERSISTENCE = 0.12, 0.57
DUR_GROWTH_MEAN, DUR_GROWTH_PERSISTENCE = 0.06, 0.24
DUR_DISCOUNT = 0.12
DUR_YEARS = 10


def duration_sums(roe, growth, years=DUR_YEARS, r=DUR_DISCOUNT):
    """Discounted forecast cash flows per unit of current book equity.

    Returns ``(pv, pv_t)``: the sums over the next ``years`` years of
    CF_t / (1+r)^t and of t * CF_t / (1+r)^t, with CF_t = BE_{t-1} (ROE_t - g_t)
    from the clean surplus identity, each in units of today's book equity.
    """
    pv, pv_t, be = 0.0, 0.0, 1.0
    for t in range(1, years + 1):
        roe = DUR_ROE_MEAN + DUR_ROE_PERSISTENCE * (roe - DUR_ROE_MEAN)
        growth = DUR_GROWTH_MEAN + DUR_GROWTH_PERSISTENCE * (growth - DUR_GROWTH_MEAN)
        cash_flow = be * (roe - growth)
        pv = pv + cash_flow / (1 + r) ** t
        pv_t = pv_t + t * cash_flow / (1 + r) ** t
        be = be * (1 + growth)
    return pv, pv_t


def annual_characteristics(annual):
    """The record-level annual characteristics: ``gvkey, datadate`` and ``acc_*``.

    ``annual`` is the cleaned annual Compustat file (``clean_compustat``). The
    formulas follow ``anom_doc.pdf``; where it is ambiguous, the choice is noted.
    Items that are commonly missing for firms without them (debt in current
    liabilities, taxes payable, minority interest, preferred stock, the
    components of net operating assets) count as zero.
    """
    a = annual
    p = prior_year(annual, 1)
    z = lambda df, c: df[c].fillna(0)  # noqa: E731
    gp = a["revt"] - a["cogs"]
    avg_at = (a["at"] + p["at"]) / 2

    def change(c, fill=False):
        return (z(a, c) - z(p, c)) if fill else (a[c] - p[c])

    # Accruals (Sloan 1996), as in the doc: the change in depreciation, not its level
    accruals = ratio(
        change("act")
        - change("che")
        - change("lct")
        + change("dlc", fill=True)
        + change("txp", fill=True)
        - change("dp"),
        avg_at,
    )
    operating_assets = a["at"] - z(a, "che")
    operating_liabilities = (
        a["at"] - z(a, "dlc") - z(a, "dltt") - z(a, "mib") - z(a, "pstk") - a["ceq"]
    )
    noa_items = ["rect", "invt", "aco", "ppent", "intan", "ao"]
    noa_debits = ["ap", "lco", "lo"]

    def ltnoa(df):
        assets = sum(z(df, c) for c in noa_items) - sum(z(df, c) for c in noa_debits)
        return ratio(assets, df["at"])

    acc_gltnoa = ratio(
        change("rect", True)
        + change("invt", True)
        + change("aco", True)
        - change("ap", True)
        - change("lco", True)
        - a["dp"],
        avg_at,
    )
    out = {
        "prof": ratio(gp, a["at"]),
        # Debt issuance: the doc's formula is 1{DLTIS <= 0} (its text says the
        # opposite); the sort direction is settled against Kozak's returns
        "debtiss": (a["dltis"] <= 0).astype(float).where(a["dltis"].notna()),
        "repurch": (a["prstkc"] > 0).astype(float).where(a["prstkc"].notna()),
        "accruals": accruals,
        "growth": ratio(a["at"], p["at"]),
        "aturnover": ratio(a["sale"], a["at"]),
        "gmargins": ratio(gp, a["sale"]),
        "noa": ratio(operating_assets - operating_liabilities, p["at"]),
        "inv": ratio(change("ppegt") + change("invt", fill=True), p["at"]),
        "invcap": ratio(a["capx"], a["ppent"]),
        "igrowth": ratio(a["capx"], p["capx"]),
        "sgrowth": ratio(a["sale"], p["sale"]),
        "roaa": ratio(a["ib"], a["at"]),
        "roea": ratio(a["ib"], a["be"]),
        "gltnoa": (ltnoa(a) - ltnoa(p)) - acc_gltnoa,
        "fscore": fscore(a, p, prior_year(annual, 2)),
    }
    pv, pv_t = duration_sums(ratio(a["ib"], p["be"]), ratio(a["be"], p["be"]) - 1)
    out["dur_pv"] = pv * a["be"].where(a["be"] > 0)
    out["dur_pv_t"] = pv_t * a["be"].where(a["be"] > 0)
    chars = pd.DataFrame({f"{ANNUAL_PREFIX}{k}": v for k, v in out.items()})
    return pd.concat([a[["gvkey", "datadate"]], chars], axis=1)


def merge_annual_characteristics(panel, annual_chars):
    """Add the ``acc_*`` columns to the panel rows by gvkey and ``datadate_ann``."""
    keys = annual_chars.rename(columns={"datadate": "datadate_ann"})
    merged = panel.merge(keys, on=["gvkey", "datadate_ann"], how="left")
    merged.index = panel.index
    return merged


def annual(name):
    """A characteristic read from the merged ``acc_<name>`` column."""

    def characteristic(panel):
        return panel[f"{ANNUAL_PREFIX}{name}"]

    characteristic.__name__ = name
    characteristic.__doc__ = f"``{name}`` from the annual record (``acc_{name}``)."
    return characteristic


def per_december_me(item):
    """An annual item over December t-1 market equity (``item / ME_Dec``)."""

    def characteristic(panel):
        numerator = panel[item[0]] + (panel[item[1]] if len(item) > 1 else 0)
        return numerator / me_december(panel)

    return characteristic


def dur(panel, years=DUR_YEARS, r=DUR_DISCOUNT):
    """Cash flow duration: the PV-weighted time of a stock's cash flows, in years.

    The forecast years contribute their discounted t * CF_t; the rest of the
    price, P minus the PV of those cash flows, is a perpetuity received from
    year T + 1 on, whose duration is T + (1+r)/r. The price P is last month's
    market equity, so the measure is updated monthly.
    """
    price = panel["lag_me"].where(panel["lag_me"] > 0)
    pv, pv_t = panel[f"{ANNUAL_PREFIX}dur_pv"], panel[f"{ANNUAL_PREFIX}dur_pv_t"]
    return pv_t / price + (years + (1 + r) / r) * (price - pv) / price


def nissa(panel):
    """Net issuance (A): split-adjusted shares in June t over June t-1.

    Shares are ``shrout * cfacshr``; firms whose share count did not change
    are left out, as the doc says.
    """
    shares = panel["shrout"] * panel["cfacshr"]
    df = panel.assign(adj_shares=shares)
    now = value_in_month(df, "adj_shares", calendar_month=6, year_offset=0)
    before = value_in_month(df, "adj_shares", calendar_month=6, year_offset=1)
    out = ratio(now, before)
    return out.where(out != 1)


def rank_sum(panel, components):
    """Sum of each month's cross-sectional percentile ranks of ``components``.

    Used by the combined anomalies (value-profitability and so on). A stock
    needs every component.
    """
    frame = pd.DataFrame({i: c for i, c in enumerate(components)}, index=panel.index)
    frame = frame[frame.notna().all(axis=1)]
    months = panel.loc[frame.index, "month"]
    ranks = frame.groupby(months).rank(pct=True)
    return ranks.sum(axis=1).reindex(panel.index)


########################################################################################
## Characteristics from daily returns (Plan 13), estimated in daily_characteristics.py
########################################################################################


def ivol(panel):
    """Idiosyncratic volatility: FF3 residual volatility over the 3 months to t-1."""
    return lagged(panel, "ivol", 1)


def betaarb(panel):
    """Beta arbitrage: beta on the CRSP EW index, from daily data, 60 months to t-1."""
    return lagged(panel, "beta", 1)


def below_nyse_median(panel, values):
    """True where ``values`` is below that month's median among NYSE stocks."""
    nyse = values.where(panel["nyse"].astype(bool))
    median = nyse.groupby(panel["month"]).transform("median")
    return values < median


def indrrevlv(panel):
    """Industry relative reversal, low volatility: ``indrrev`` for the stocks
    whose idiosyncratic volatility is below the NYSE median of the month."""
    volatility = ivol(panel)
    return indrrev(panel).where(below_nyse_median(panel, volatility))


def indmomrev(panel):
    """Industry momentum-reversal: rank of ``indmom`` plus rank of ``indrrevlv``.

    Industry momentum's long leg is high and the relative reversal's is low,
    so the reversal enters with its sign flipped: high values of the sum buy
    winning industries and their stocks that lagged them last month.
    """
    return rank_sum(panel, [indmom(panel), -indrrevlv(panel)])


def shortint(panel):
    """Short interest: shares shorted over shares outstanding, from last month's
    last report (``shortint_shares``, in shares; CRSP ``shrout`` is thousands)."""
    shorted = lagged(panel, "shortint_shares", 1)
    return ratio(shorted, 1000 * lagged(panel, "shrout", 1))


########################################################################################
## Quarterly accounting characteristics, from the quarterly Compustat records (Plan 13)
########################################################################################

QUARTERLY_PREFIX = "qtr_"
SUE_QUARTERS = 8  # the standard deviation of SUE uses the prior 8 quarters ...
SUE_MIN_QUARTERS = 6  # ... of which at least 6 must be present


def month_index(dates):
    return dates.dt.year * 12 + dates.dt.month


def prior_quarter(quarterly, columns, k=1):
    """Each record's ``columns`` ``k`` quarters earlier: the gvkey's record whose
    datadate is exactly 3k months before (NaN if there is none)."""
    keys = quarterly[["gvkey"]].assign(mi=month_index(quarterly["datadate"]) - 3 * k)
    past = quarterly[["gvkey", *columns]].assign(mi=month_index(quarterly["datadate"]))
    out = keys.merge(past, on=["gvkey", "mi"], how="left")
    return out[columns].set_axis(quarterly.index)


def sue(quarterly, quarters=SUE_QUARTERS, min_quarters=SUE_MIN_QUARTERS):
    """Standardized unexpected earnings: the change in IBQ from four quarters
    earlier, over the standard deviation of that change in the prior 8 quarters.

    The doc's text and formula disagree: the text (and Foster et al. 1984)
    scales by the volatility of the four-quarter change, the formula,
    sigma(IBQ-24 : IBQ-3), by that of IBQ itself. We follow the text; built
    over 1974-2017, it matches Kozak's data less well (long-short correlation
    0.700 against 0.824; see replication_departures.md).
    """
    lags = range(1, quarters + 5)
    ibq = {k: prior_quarter(quarterly, ["ibq"], k)["ibq"] for k in lags}
    ibq[0] = quarterly["ibq"]
    changes = pd.concat([ibq[k] - ibq[k + 4] for k in range(1, quarters + 1)], axis=1)
    enough = changes.notna().sum(axis=1) >= min_quarters
    scale = changes.std(axis=1).where(enough)
    return ratio(ibq[0] - ibq[4], scale)


def quarterly_characteristics(quarterly):
    """The record-level quarterly characteristics, one row per gvkey and datadate.

    ``qtr_*`` columns follow ``anom_doc.pdf``: ROE is IBQ over the previous
    quarter's book equity (BEQ-3), ROA IBQ over the previous quarter's assets.
    """
    q = quarterly
    previous = prior_quarter(q, ["beq", "atq"])
    out = q[["gvkey", "datadate"]].copy()
    out[f"{QUARTERLY_PREFIX}roe"] = ratio(q["ibq"], previous["beq"])
    out[f"{QUARTERLY_PREFIX}roa"] = ratio(q["ibq"], previous["atq"])
    out[f"{QUARTERLY_PREFIX}sue"] = sue(q)
    return out


def merge_quarterly_characteristics(panel, quarterly_chars):
    """Add the ``qtr_*`` columns to the panel rows by gvkey and ``datadate_qtr``."""
    keys = quarterly_chars.rename(columns={"datadate": "datadate_qtr"})
    merged = panel.merge(keys, on=["gvkey", "datadate_qtr"], how="left")
    merged.index = panel.index
    return merged


def quarterly(name):
    """A characteristic read from the merged ``qtr_<name>`` column."""

    def characteristic(panel):
        return panel[f"{QUARTERLY_PREFIX}{name}"]

    characteristic.__name__ = name
    characteristic.__doc__ = f"``{name}`` from the quarterly record (``qtr_{name}``)."
    return characteristic


def valuem(panel):
    """Value (M): quarterly book equity of three months ago over last month's ME."""
    return ratio(lagged(panel, "beq", 3), panel["lag_me"])


def rome(panel):
    """Return on market equity: IBQ of the latest quarter over ME four months ago."""
    return panel["ibq"] / lagged(panel, "me", 4).where(lambda x: x > 0)


FSCORE_HIGH = 6  # F-score >= 6 is the long (decile 10) group


def fscore_group(panel, threshold=FSCORE_HIGH):
    """F-score as two groups: 1 for a score of ``threshold`` or more, else 0.

    Kozak's F-score deciles fill only p1 and p10, and ``anom_doc.pdf`` does not
    say where the split is. Over 1974-2017, a cut at 6 gives the share of firms
    in p10 closest to his (0.35 against 0.30) and the best long-short return
    correlation (0.82) of the cuts 4 to 8. His p10 share also drifts, from 9%
    in the 1970s to 44% in the 2010s, which no fixed cut reproduces: an open
    issue (``test_compare_kozak.KNOWN_FAILURES``).
    """
    score = panel[f"{ANNUAL_PREFIX}fscore"]
    return (score >= threshold).astype(float).where(score.notna())


def valprof(panel):
    """Value-profitability: rank(book-to-market) + rank(gross profitability)."""
    return rank_sum(panel, [value(panel), panel[f"{ANNUAL_PREFIX}prof"]])


def valmom(panel):
    """Value-momentum: rank(book-to-market) + rank(momentum 6m)."""
    return rank_sum(panel, [value(panel), momentum(panel)])


def valmomprof(panel):
    """Value-momentum-profitability: the sum of the three ranks."""
    return rank_sum(
        panel, [value(panel), panel[f"{ANNUAL_PREFIX}prof"], momentum(panel)]
    )


@dataclass(frozen=True)
class Anomaly:
    """How to build one anomaly's portfolios.

    ``columns`` are the panel columns the characteristic reads, beyond the
    ones every anomaly needs (``BASE_COLUMNS``). ``exclude_financials`` drops
    financial firms (SIC 6000-6999) before sorting.
    """

    characteristic: Callable[[pd.DataFrame], pd.Series]
    columns: tuple = ()
    method: str = "deciles"
    rebalance: str = "monthly"
    exclude_financials: bool = False


# Read by every anomaly: identifiers, the return, the weights and the NYSE flag,
# book equity for the deciles' book-to-market, and SIC for financial firms
BASE_COLUMNS = ("permno", "month", "ret", "me", "lag_me", "nyse", "be", "siccd")
FINANCIAL_SIC = (6000, 6999)

# Financial firms: ``anom_doc.pdf`` does not say, but Kozak's value deciles
# leave them out and his size deciles keep them. With them, our value deciles
# hold 18-30% more firms than his (1990, 2010) and the long-short returns
# correlate 0.918; without them, 2-3% more firms and 0.988. The same rule for
# size cuts our firm counts to about 80% of his. Each accounting anomaly was
# built both ways and keeps the setting whose long-short return matches
# Kozak's better; the numbers are in the notes of ``anomaly_map.csv``. Price
# and return anomalies keep financials, as size does.
EXCLUDE_FINANCIALS = frozenset(
    {
        "value", "prof", "valprof", "accruals", "growth", "aturnover", "gmargins",
        "cfp", "noa", "inv", "invcap", "igrowth", "sgrowth", "valmom", "valmomprof",
        "valuem", "dur",
    }
)  # fmt: skip
A, Q = ANNUAL_PREFIX, QUARTERLY_PREFIX
ANOMALIES = {
    "size": Anomaly(size, rebalance="annual"),
    "value": Anomaly(value, rebalance="annual"),
    "mom": Anomaly(momentum),
    # Annual accounting (Plan 11). "Rebalanced annually" in the doc: a July sort
    # held to June; "updated annually" or nothing said: re-sorted every month.
    "prof": Anomaly(annual("prof"), (f"{A}prof",), rebalance="annual"),
    "valprof": Anomaly(valprof, (f"{A}prof",)),
    "debtiss": Anomaly(annual("debtiss"), (f"{A}debtiss",), method="binary"),
    "repurch": Anomaly(annual("repurch"), (f"{A}repurch",), method="binary"),
    "nissa": Anomaly(nissa, ("shrout", "cfacshr"), rebalance="annual"),
    "accruals": Anomaly(annual("accruals"), (f"{A}accruals",), rebalance="annual"),
    "growth": Anomaly(annual("growth"), (f"{A}growth",), rebalance="annual"),
    "aturnover": Anomaly(annual("aturnover"), (f"{A}aturnover",), rebalance="annual"),
    "gmargins": Anomaly(annual("gmargins"), (f"{A}gmargins",), rebalance="annual"),
    "ep": Anomaly(per_december_me(("ib",)), ("ib",)),
    "cfp": Anomaly(per_december_me(("ib", "dp")), ("ib", "dp")),
    "noa": Anomaly(annual("noa"), (f"{A}noa",)),
    "inv": Anomaly(annual("inv"), (f"{A}inv",), rebalance="annual"),
    "invcap": Anomaly(annual("invcap"), (f"{A}invcap",)),
    "igrowth": Anomaly(annual("igrowth"), (f"{A}igrowth",)),
    "sgrowth": Anomaly(annual("sgrowth"), (f"{A}sgrowth",)),
    "lev": Anomaly(per_december_me(("at",)), ("at",)),
    "roaa": Anomaly(annual("roaa"), (f"{A}roaa",)),
    "roea": Anomaly(annual("roea"), (f"{A}roea",)),
    "sp": Anomaly(per_december_me(("sale",)), ("sale",)),
    "gltnoa": Anomaly(annual("gltnoa"), (f"{A}gltnoa",)),
    "valmom": Anomaly(valmom),
    "valmomprof": Anomaly(valmomprof, (f"{A}prof",)),
    "fscore": Anomaly(
        fscore_group, (f"{A}fscore",), method="binary", rebalance="annual"
    ),
    # Price and return based (Plan 12), all re-sorted every month
    "mom12": Anomaly(mom12),
    "momrev": Anomaly(momrev),
    "lrrev": Anomaly(lrrev),
    "strev": Anomaly(strev),
    "season": Anomaly(season),
    "ciss": Anomaly(ciss),
    "price": Anomaly(price, ("prc",)),
    "shvol": Anomaly(shvol, ("vol", "shrout")),
    "age": Anomaly(age),
    "nissm": Anomaly(nissm, ("shrout", "cfacshr")),
    "indmom": Anomaly(indmom, ("ff49",)),
    "indrrev": Anomaly(indrrev, ("ff49",)),
    # Quarterly accounting (Plan 13), re-sorted every month
    "valuem": Anomaly(valuem, ("beq",)),
    "sue": Anomaly(quarterly("sue"), (f"{Q}sue",)),
    "roe": Anomaly(quarterly("roe"), (f"{Q}roe",)),
    "rome": Anomaly(rome, ("ibq",)),
    "roa": Anomaly(quarterly("roa"), (f"{Q}roa",)),
    # From daily returns (Plan 13), re-sorted every month
    "ivol": Anomaly(ivol, ("ivol",)),
    "betaarb": Anomaly(betaarb, ("beta",)),
    "indrrevlv": Anomaly(indrrevlv, ("ff49", "ivol")),
    "indmomrev": Anomaly(indmomrev, ("ff49", "ivol")),
    "shortint": Anomaly(shortint, ("shortint_shares", "shrout")),
    "dur": Anomaly(dur, (f"{A}dur_pv", f"{A}dur_pv_t")),
}
ANOMALIES = {
    name: replace(spec, exclude_financials=name in EXCLUDE_FINANCIALS)
    for name, spec in ANOMALIES.items()
}


# Columns added at load time rather than read from the panel file
DAILY_COLUMNS = ("ivol", "beta")  # from daily_characteristics.py
DERIVED_COLUMNS = ("ff49", "shortint_shares", *DAILY_COLUMNS)


def needs_short_interest(anomalies):
    """True when any of ``anomalies`` reads Compustat short interest."""
    return any("shortint_shares" in ANOMALIES[a].columns for a in anomalies)


def needs_daily(anomalies):
    """True when any of ``anomalies`` reads a characteristic from daily returns."""
    return any(set(DAILY_COLUMNS) & set(ANOMALIES[a].columns) for a in anomalies)


def needs_ff49(anomalies):
    """True when any of ``anomalies`` sorts on a stock's FF49 industry."""
    return any("ff49" in ANOMALIES[a].columns for a in anomalies)


def needs_quarterly(anomalies):
    """True when any of ``anomalies`` reads a record-level ``qtr_*`` column."""
    return any(
        c.startswith(QUARTERLY_PREFIX) for a in anomalies for c in ANOMALIES[a].columns
    )


def needs_annual(anomalies):
    """True when any of ``anomalies`` reads a record-level ``acc_*`` column."""
    return any(
        c.startswith(ANNUAL_PREFIX) for a in anomalies for c in ANOMALIES[a].columns
    )


def panel_columns(anomalies):
    """The stock-panel columns needed to build ``anomalies`` (names in ``ANOMALIES``).

    ``acc_*`` and ``qtr_*`` columns are not in the panel file; when any is
    needed, the merge keys (``gvkey`` and ``datadate_ann`` or ``datadate_qtr``)
    are read instead.
    """
    extra = {c for name in anomalies for c in ANOMALIES[name].columns}
    extra = {
        c
        for c in extra
        if not c.startswith((ANNUAL_PREFIX, QUARTERLY_PREFIX))
        and c not in DERIVED_COLUMNS
    }
    if needs_annual(anomalies):
        extra |= {"gvkey", "datadate_ann"}
    if needs_quarterly(anomalies):
        extra |= {"gvkey", "datadate_qtr"}
    return [*BASE_COLUMNS, *sorted(extra - set(BASE_COLUMNS))]


def is_financial(panel):
    """True for financial firms, SIC codes 6000 to 6999."""
    low, high = FINANCIAL_SIC
    return panel["siccd"].between(low, high)


def load_anomaly_map(manual_data_dir=MANUAL_DATA_DIR):
    return pd.read_csv(Path(manual_data_dir) / ANOMALY_MAP_CSV)


def long_leg(anomaly, anomaly_map=None):
    """``"high"`` or ``"low"``: which end of the characteristic decile 10 holds."""
    anomaly_map = load_anomaly_map() if anomaly_map is None else anomaly_map
    leg = anomaly_map.set_index("kozak_name").loc[anomaly, "long_leg"]
    if leg not in ("high", "low"):
        raise ValueError(
            f"long_leg of {anomaly} is {leg!r}: settle it in the map first"
        )
    return leg


def sorting_characteristic(panel, anomaly, anomaly_map=None):
    """The characteristic of ``anomaly``, signed so that decile 10 is the long leg."""
    char = ANOMALIES[anomaly].characteristic(panel)
    return -char if long_leg(anomaly, anomaly_map) == "low" else char
