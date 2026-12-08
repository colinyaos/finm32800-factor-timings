"""Monthly macroeconomic variables for Table 8 and Figure 2.

Haddad, Kozak and Santosh (2020), Table 8, regress the SDF's variance on
measures of economic conditions, and its note lists the predictors of their
macro "market timing" estimate; Figure 2 shades NBER recessions. This
module builds them, one row per month (first of the month), from the raw
files of ``pull_macro.py``, the sentiment index of ``pull_sentiment.py``
and our CRSP index pulls (``pull_crsp.py``):

- ``dp``: aggregate dividend/price of the CRSP value-weighted index: the
  dividends of the last 12 months over the index level. A month's dividend
  is ``(vwretd - vwretx)`` times the previous month's price index ``vwindx``.
- ``mkt_vol``: realized volatility of the market within the month: the SD
  of the daily CRSP value-weighted returns, annualized (times sqrt(252)).
- ``gdp_growth``: real GDP growth over the last four quarters (the paper:
  "following years of lower GDP growth").
- ``inflation``: CPI inflation over the last 12 months ("last year's
  inflation rate").
- ``term_spread``: 10-year minus 3-month Treasury yield (the paper's "term
  premium"), in percent.
- ``corp_spread``: Moody's BAA minus AAA yield, in percent.
- ``cape_ep``: Shiller's 10-year smoothed earnings over price, 1 / CAPE
  (built for completeness: footnote 25 and Figure 2's note use it; Table
  8's note does not).
- ``sentiment``: the Baker and Wurgler index Table 5 uses
  (``table5.SENTIMENT_INDEX``, ``SENT``), from ``pull_sentiment.py``, as
  of the end of each month.
- ``cay``: Lettau and Ludvigson's cay, current vintage.
- ``civ``: Herskovic et al.'s common idiosyncratic volatility, raw. Table 8
  uses it orthogonalized to market volatility; ``orthogonalize`` does that
  over the sample of the regression (``table8.py``).
- ``recession``: the NBER recession indicator (FRED ``USREC``), 1 in a
  recession month. Not a predictor: Figure 2 shades the months it marks,
  unlagged (``recessions``).

Quarterly series (GDP, cay) are dated at the quarter's last month and
carried forward through the next two months, until the next quarter's
value. No publication lag is added (the paper states none).

Timing: a row holds the value **for** that month. ``predictors`` moves every
variable one month later, so row m holds what is known at the end of m-1,
when the month-m portfolio is formed; it pairs with row m of every
``preprocessing`` frame. ``recessions`` does not lag: the SDF variance in
row m is the conditional variance for month m, so it is shaded when month
m is a recession month.

Output, in ``DATA_DIR``: ``macro_monthly.parquet``.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import preprocessing
import pull_crsp
import pull_macro
import pull_sentiment
import table5
from settings import config

DATA_DIR = config("DATA_DIR")
MACRO_PARQUET = "macro_monthly.parquet"

TRADING_DAYS = 252
MACRO_COLUMNS = [
    "dp",
    "mkt_vol",
    "gdp_growth",
    "inflation",
    "term_spread",
    "corp_spread",
    "cape_ep",
    "sentiment",
    "cay",
    "civ",
    "recession",
]
QUARTER_MONTHS = 3


def month_start(dates):
    return pd.to_datetime(dates).dt.to_period("M").dt.to_timestamp()


def dividend_yield(msix, months=12):
    """``dp``: the last ``months`` dividends of the VW index over its level."""
    df = msix.assign(date=month_start(msix["caldt"])).set_index("date").sort_index()
    dividends = (df["vwretd"] - df["vwretx"]) * df["vwindx"].shift(1)
    total = dividends.rolling(months, min_periods=months).sum()
    return (total / df["vwindx"]).rename("dp")


def market_volatility(daily_index):
    """``mkt_vol``: annualized SD of the daily VW returns within each month."""
    df = daily_index.dropna(subset=["vwretd"])
    sd = df.groupby(month_start(df["date"]))["vwretd"].std()
    return (np.sqrt(TRADING_DAYS) * sd).rename("mkt_vol").rename_axis("date")


def quarterly_to_monthly(quarterly):
    """A Series dated at each quarter's last month, carried forward two months."""
    months = pd.date_range(
        quarterly.index.min(),
        quarterly.index.max() + pd.DateOffset(months=QUARTER_MONTHS - 1),
        freq="MS",
    )
    return quarterly.reindex(months).ffill(limit=QUARTER_MONTHS - 1)


def fred_variables(fred):
    """``gdp_growth``, ``inflation``, ``term_spread``, ``corp_spread`` and
    ``recession``."""
    fred = fred.set_index("date").sort_index()
    gdp = fred["gdp"].dropna()
    # FRED dates a quarter at its first month; move it to the last
    gdp.index = gdp.index + pd.DateOffset(months=QUARTER_MONTHS - 1)
    gdp_growth = quarterly_to_monthly(gdp.pct_change(4, fill_method=None))
    cpi = fred["cpi"].dropna()
    return pd.DataFrame(
        {
            "gdp_growth": gdp_growth,
            "inflation": cpi.pct_change(12, fill_method=None),
            "term_spread": fred["gs10"] - fred["tb3ms"],
            "corp_spread": fred["baa"] - fred["aaa"],
            "recession": fred["recession"],
        }
    )


def build_macro(msix, daily_index, fred, sentiment, cay, civ, shiller):
    """All ``MACRO_COLUMNS``, one row per month (first of the month).

    Inputs are the frames of ``pull_crsp.load_msix``,
    ``pull_crsp.load_daily_index``, ``pull_macro.load_fred`` and the
    ``pull_macro.read_*`` parsers; ``sentiment`` is a Series indexed by
    month (``sentiment_index``).
    """
    parts = [
        dividend_yield(msix),
        market_volatility(daily_index),
        fred_variables(fred),
        (1 / shiller.set_index("date")["cape"]).rename("cape_ep"),
        sentiment.rename("sentiment"),
        quarterly_to_monthly(cay.set_index("date")["cay"]).rename("cay"),
        civ.set_index("date")["civ"],
    ]
    out = pd.concat(parts, axis=1).sort_index()
    return out[MACRO_COLUMNS].rename_axis("date")


def orthogonalize(y, x):
    """The residual of ``y`` on a constant and ``x`` (rows where both exist)."""
    ok = y.notna() & x.notna()
    xd = x[ok] - x[ok].mean()
    slope = (xd * (y[ok] - y[ok].mean())).sum() / (xd**2).sum()
    return (y - y[ok].mean() - slope * (x - x[ok].mean())).where(ok)


def predictors(macro, months):
    """The macro variables known at the end of m-1, on the row of month m."""
    return preprocessing.lag_predictors(macro).reindex(months)


def recessions(macro, months):
    """1 where month m itself is an NBER recession month (not lagged)."""
    return macro["recession"].reindex(months)


def sentiment_index(data_dir=DATA_DIR):
    """The sentiment index Table 5 uses, by month (``pull_sentiment.py``)."""
    return pull_sentiment.load_sentiment(data_dir)[table5.SENTIMENT_INDEX]


def load_macro(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / MACRO_PARQUET)


def main():
    macro = build_macro(
        pull_crsp.load_msix(),
        pull_crsp.load_daily_index(),
        pull_macro.load_fred(),
        sentiment_index(),
        pull_macro.read_cay(),
        pull_macro.read_civ(),
        pull_macro.read_shiller(),
    )
    macro.to_parquet(DATA_DIR / MACRO_PARQUET)
    coverage = pd.DataFrame(
        {
            "first": macro.apply(lambda s: s.first_valid_index()),
            "last": macro.apply(lambda s: s.last_valid_index()),
            "months": macro.notna().sum(),
        }
    )
    print(f"Saved {MACRO_PARQUET}:")
    print(coverage.to_string())


if __name__ == "__main__":
    main()
