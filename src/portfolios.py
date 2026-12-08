"""Sort stocks into anomaly decile portfolios and measure the deciles each month.

The portfolio layer of Haddad, Kozak and Santosh (2020): "We use the universe
of CRSP and Compustat stocks and sort them into ten value-weighted portfolios
for each of the fifty characteristics [...] Portfolios include all NYSE, AMEX,
and NASDAQ firms; however, the breakpoints use only NYSE firms" (Section 2.1).
This module is generic: it takes a stock-month panel that already holds one
characteristic and knows nothing about any particular anomaly. The
characteristics themselves are computed elsewhere.

Input: one row per stock (``permno``) and holding month (``month``, the first
of the month), as built by ``clean_crsp.py`` and ``clean_compustat.py``:

- ``char``: the sorting characteristic, already lagged so that it was known
  before ``month`` began. It is oriented so that **decile 10 is the long leg**
  (Kozak's ``p10``); for an anomaly whose long leg is the low end, pass the
  negative of the characteristic.
- ``ret``: the stock's return in ``month``.
- ``lag_me``: market equity at the end of the previous month, the
  value weight and the formation-date ME.
- ``nyse``: True for NYSE stocks, whose characteristics set the breakpoints.
- ``be`` (optional): book equity, for the deciles' book-to-market ratio.
- ``raw_char`` (optional): the characteristic before it is signed, for the
  deciles' average characteristic (Table 5, row 13); see
  ``winsorize_by_month``.

Rules:

- **Universe.** A stock is sorted in a month only if it has a characteristic
  and a positive ``lag_me``.
- **Breakpoints.** Each month, the 10th, 20th, ..., 90th percentiles of
  ``char`` across the NYSE stocks in the universe. A month with fewer than
  ``min_nyse`` such stocks gets no portfolios. Percentiles use the averaged
  empirical distribution function (``numpy`` method
  ``averaged_inverted_cdf``, Hyndman-Fan definition 2), the default of SAS
  ``PROC UNIVARIATE`` (``PCTLDEF=5``).
- **Ties.** Decile k holds stocks with ``bp(k-1) < char <= bp(k)``: a stock
  equal to a breakpoint goes to the lower decile. With a discrete
  characteristic, a cluster of equal values lands in the first decile whose
  breakpoint equals that value, and the deciles after it whose breakpoints
  are the same value stay empty. Kozak's posted decile counts show the same
  pattern (for example ``nissa`` in 1975: a large decile 6, an empty decile 7).
- **Binary characteristics** (``method="binary"``): a 0/1 characteristic has
  no meaningful deciles. Stocks with 0 go to decile 1 and stocks with 1 to
  decile 10, the only two deciles Kozak's files fill for these anomalies.
- **Rebalancing.** ``rebalance="monthly"`` sorts every month.
  ``rebalance="annual"`` sorts once a year, in July, with the July row's
  characteristic and ``lag_me`` (end of June), and holds that assignment from
  July to the next June, the Fama-French convention. A stock that leaves
  drops out; a stock that enters after July waits for the next July.
- **Portfolio statistics**, for the stocks of a decile with a return that
  month:

  - ``ret``: value-weighted return, weights ``lag_me``;
  - ``me``: total ``lag_me``, the decile's market equity at formation;
  - ``bm``: total positive book equity over the total market equity of all
    the decile's stocks, as the paper's footnote 12 says ("the sum of book
    equity relative to the total market capitalization of all firms in that
    portfolio"); a stock with no positive ``be`` adds its ME and no book
    equity. Equivalently the ME-weighted average of the stocks' bm, counting
    such a stock's bm as zero. It is measured at formation,
    so ``bm`` in month m was known before m began and predicts ``ret`` in
    the same row;
  - ``n_firms``: the number of stocks;
  - ``char``: the ``lag_me``-weighted average ``raw_char`` (``char`` if
    there is no ``raw_char``), in the holding month's row. Under annual
    rebalancing it is each month's current value, so it is "at time t" as
    the paper's example (``log ME_1,t - log ME_10,t``) has it.

Output, the tidy portfolio panel that every later step reads:
``date | anomaly | decile | ret | bm | me | n_firms | char``, with ``date`` the first
of the holding month. ``long_short`` turns it into the paper's long-short
anomaly returns (decile 10 minus decile 1) and log book-to-market spreads.
"""

import numpy as np
import pandas as pd

N_DECILES = 10
PERCENTILES = np.arange(10, 100, 10)
PERCENTILE_METHOD = "averaged_inverted_cdf"
MIN_NYSE = 10
BP_COLUMNS = [f"bp{k}" for k in range(1, N_DECILES)]
TIDY_COLUMNS = ["date", "anomaly", "decile", "ret", "bm", "me", "n_firms", "char"]
FORMATION_MONTH = 7  # annual rebalancing: sort in July, hold July to June
CHAR_WINSOR = 0.01  # tails clipped before averaging characteristics


def winsorize_by_month(values, months, q=CHAR_WINSOR):
    """Clip ``values`` each month at its ``q`` and ``1 - q`` quantiles.

    For averaging characteristics only, never for sorting: a few stocks can
    have absurd values (cash-flow duration compounds a book-equity growth
    rate over 15 years and reaches 1e18 when prior book equity is tiny),
    which leave ranks alone but swamp a decile's average.
    """
    grouped = values.groupby(months)
    low, high = grouped.transform("quantile", q), grouped.transform("quantile", 1 - q)
    return values.clip(low, high)


def sort_universe(panel):
    """The rows that can be sorted: a characteristic and a positive ``lag_me``."""
    keep = panel["char"].notna() & (panel["lag_me"] > 0)
    return panel[keep]


def nyse_breakpoints(panel, min_nyse=MIN_NYSE, method=PERCENTILE_METHOD):
    """Decile breakpoints from NYSE stocks: one row per month, ``bp1``-``bp9``.

    ``panel`` is the sort universe. Months with fewer than ``min_nyse`` NYSE
    stocks are left out.
    """
    nyse = panel.loc[panel["nyse"].astype(bool), ["month", "char"]]
    counts = nyse.groupby("month")["char"].size()
    nyse = nyse[nyse["month"].isin(counts.index[counts >= min_nyse])]
    bps = nyse.groupby("month")["char"].apply(
        lambda x: np.percentile(x.to_numpy(), PERCENTILES, method=method)
    )
    if bps.empty:
        return pd.DataFrame(columns=["month", *BP_COLUMNS])
    return pd.DataFrame(bps.tolist(), index=bps.index, columns=BP_COLUMNS).reset_index()


def assign_deciles(panel, min_nyse=MIN_NYSE, method=PERCENTILE_METHOD):
    """Each stock's decile (1-10) in the months that have breakpoints.

    Decile k holds ``bp(k-1) < char <= bp(k)``: one plus the number of
    breakpoints strictly below the characteristic.
    """
    universe = sort_universe(panel)
    bps = nyse_breakpoints(universe, min_nyse=min_nyse, method=method)
    df = universe.merge(bps, on="month", how="inner")
    above = df[BP_COLUMNS].lt(df["char"], axis=0).sum(axis=1)
    return df.drop(columns=BP_COLUMNS).assign(decile=(1 + above).astype("int64"))


def assign_binary(panel):
    """Decile 1 for a characteristic of 0, decile 10 for 1."""
    universe = sort_universe(panel)
    values = set(universe["char"].unique())
    if not values <= {0, 1}:
        raise ValueError(f"binary characteristic must be 0 or 1, got {sorted(values)}")
    decile = np.where(universe["char"] == 1, N_DECILES, 1)
    return universe.assign(decile=decile.astype("int64"))


def portfolio_year(month):
    """The year a July-to-June holding period starts in (July 1990-June 1991: 1990)."""
    return month.dt.year - (month.dt.month < FORMATION_MONTH)


def hold_annually(panel, formed):
    """Carry each July assignment in ``formed`` to the rows of the next 12 months."""
    formed = formed[formed["month"].dt.month == FORMATION_MONTH]
    keys = formed[["permno", "decile"]].assign(year=portfolio_year(formed["month"]))
    held = panel.assign(year=portfolio_year(panel["month"]))
    return held.merge(keys, on=["permno", "year"], how="inner").drop(columns="year")


def form_portfolios(panel, method="deciles", rebalance="monthly", min_nyse=MIN_NYSE):
    """The panel rows that are in a portfolio, with their ``decile``.

    ``method`` is ``"deciles"`` (NYSE breakpoints) or ``"binary"``;
    ``rebalance`` is ``"monthly"`` or ``"annual"`` (see the module docstring).
    """
    if method == "deciles":
        sorter = lambda df: assign_deciles(df, min_nyse=min_nyse)  # noqa: E731
    elif method == "binary":
        sorter = assign_binary
    else:
        raise ValueError(f"method must be 'deciles' or 'binary', not {method!r}")

    if rebalance == "monthly":
        return sorter(panel)
    if rebalance == "annual":
        july = panel[panel["month"].dt.month == FORMATION_MONTH]
        return hold_annually(panel, sorter(july))
    raise ValueError(f"rebalance must be 'monthly' or 'annual', not {rebalance!r}")


def decile_statistics(members):
    """Value-weighted return, ME, book-to-market, firm count and characteristic.

    ``members`` are the panel rows in a portfolio (``form_portfolios``). Only
    stocks with a return and a positive ``lag_me`` count.
    """
    df = members[members["ret"].notna() & (members["lag_me"] > 0)]
    be = df["be"] if "be" in df else pd.Series(np.nan, index=df.index)
    char = df["raw_char"] if "raw_char" in df else df["char"]
    df = df.assign(
        weighted_ret=df["ret"] * df["lag_me"],
        be_pos=be.where(be > 0, 0.0),
        weighted_char=char * df["lag_me"],
    )
    stats = df.groupby(["month", "decile"]).agg(
        weighted_ret=("weighted_ret", "sum"),
        me=("lag_me", "sum"),
        be=("be_pos", "sum"),
        n_firms=("permno", "size"),
        weighted_char=("weighted_char", "sum"),
    )
    stats["ret"] = stats["weighted_ret"] / stats["me"]
    # NaN, not zero, when no stock has positive BE: its log is undefined
    stats["bm"] = (stats["be"] / stats["me"]).where(stats["be"] > 0)
    stats["char"] = stats["weighted_char"] / stats["me"]
    return stats[["ret", "bm", "me", "n_firms", "char"]].reset_index()


def build_portfolios(
    panel, anomaly, method="deciles", rebalance="monthly", min_nyse=MIN_NYSE
):
    """The tidy decile panel of one anomaly, in ``TIDY_COLUMNS`` order."""
    members = form_portfolios(
        panel, method=method, rebalance=rebalance, min_nyse=min_nyse
    )
    stats = decile_statistics(members)
    tidy = stats.rename(columns={"month": "date"}).assign(anomaly=anomaly)
    tidy["n_firms"] = tidy["n_firms"].astype("int64")
    return tidy[TIDY_COLUMNS].sort_values(["date", "decile"]).reset_index(drop=True)


def long_short(tidy):
    """Long-short return (decile 10 minus 1) and log bm spread per anomaly and date.

    The paper's anomaly returns and their ``bm`` predictor: "the difference in
    log book-to-market ratios of portfolio 10 and portfolio 1". A date missing
    either decile is dropped.
    """
    ends = tidy[tidy["decile"].isin([1, N_DECILES])]
    wide = ends.pivot(index=["anomaly", "date"], columns="decile", values=["ret", "bm"])
    if ("ret", 1) not in wide or ("ret", N_DECILES) not in wide:
        return pd.DataFrame(columns=["anomaly", "date", "ret", "bm"])
    wide = wide.dropna(subset=[("ret", 1), ("ret", N_DECILES)])
    out = pd.DataFrame(
        {
            "ret": wide[("ret", N_DECILES)] - wide[("ret", 1)],
            "bm": np.log(wide[("bm", N_DECILES)]) - np.log(wide[("bm", 1)]),
        }
    )
    return out.reset_index()
