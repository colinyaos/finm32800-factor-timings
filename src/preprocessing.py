"""Shared preprocessing for the replication: anomalies, market, timing, PCA.

Every replication table after Table 1 (Tables 2, 3, 5, 6 and 7 of Haddad,
Kozak and Santosh 2020) starts from the same inputs, built here once:

    from preprocessing import build_inputs
    inputs = build_inputs("ours")    # or build_inputs("kozak")
    returns, predictors = inputs.factors(5)   # MKT, PC1-PC5 and their own bm

Sources. ``"kozak"`` reads Kozak's posted deciles (``pull_kozak.py``), the
paper's own portfolios; ``"ours"`` reads our tidy panel
(``build_anomaly_portfolios.py``). Everything else is the same for both.

Steps (paper Sections 2.1-2.2), over the replication sample
``REPLICATION_START`` to ``REPLICATION_END`` (1974-01 to 2017-12, 528
months), with every estimate taken from the first half (1974-01 to
1995-12, before ``SPLIT_DATE``) so the second half is truly out of sample:

1. **Anomalies.** For each of the 50 anomalies of ``anomaly_map.csv``,
   the long-short return (decile 10 minus decile 1) and the log bm spread
   (log bm of decile 10 minus log bm of decile 1).
2. **Market.** The excess market return is the value-weighted return of
   our cleaned CRSP panel (``validate_data.market_return``) minus the
   Fama-French risk-free rate, for both sources, so the series can be
   extended past the paper's sample. The market bm is the log of the
   ME-weighted average bm of the ten size deciles (Kozak's ``bmc10_size``
   and ``totalme10_size``, or our size deciles), that is the total book
   equity of the market over its total market equity.
3. **Timing.** The predictor of the return in month m is the bm of month
   m-1. In both datasets the bm in month m's row is measured when the
   month-m portfolio is formed (end of m-1), so the bm in the same row is
   already known before the return; the paper's numbers, however, are
   reproduced only with one more month of lag. On Kozak's deciles the
   market's Newey-West t is 1.22 with the lag and 0.99 without (paper:
   1.24) and its OOS R2 1.01% against 0.65% (paper: 1.00%); PC1, PC3 and
   PC4 move toward the paper too. This is inferred from the data, not
   stated in the paper (``replication_departures.md``). The lag is applied
   here, once, to the raw bm series on their full history, so the 1974-01
   return is paired with the 1973-12 bm and all 528 months are used. In
   every frame below, **row m holds the return of month m and its
   predictor**: downstream code regresses a row on the same row.
4. **Market adjustment.** Each anomaly's beta on the market return over
   the first half; returns become ``F - beta * MKT`` and bm spreads
   ``bm - beta * bm_mkt``, with the same beta, as the paper says.
5. **Rescaling.** Adjusted returns and adjusted bm spreads are each divided
   by their own first-half standard deviation, so all anomalies have equal
   variance.
6. **PCA.** Eigenvalues and eigenvectors of the first-half covariance of
   the rescaled returns, largest first. Each eigenvector is signed so its
   PC has a positive first-half mean return. Over the full sample, PC j's
   return is ``q_j' F`` and its own bm predictor ``q_j' bm``, for all 50
   PCs. Flipping a sign flips both, so no regression result depends on it.

The market itself is neither adjusted nor rescaled: Table 2 predicts the
excess market return with the log market bm.

Characteristic spreads (Table 5, row 13), for ``"ours"`` only: each
anomaly's ME-weighted average characteristic of decile 10 minus decile 1
(``portfolios.decile_statistics``), in logs of the two averages for size,
as in the paper's example (``log ME_1,t - log ME_10,t``, up to sign), raw
for the rest; lagged as the bm spreads are, neither market-adjusted (there
is no market characteristic) nor rescaled (OLS forecasts do not depend on
scale). Kozak's decile files have no characteristics (his stock-level signals
are ranks, ``compare_kozak_signals.py``), so ``char`` is None there.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

import build_anomaly_portfolios
import characteristics
import clean_crsp
import portfolios
import pull_fama_french
import pull_kozak
import validate_data
from settings import REPLICATION_END, REPLICATION_START, SPLIT_DATE, config

DATA_DIR = config("DATA_DIR")

SOURCES = ("ours", "kozak")
PREDICTOR_LAG = 1  # months between a bm row and the return it predicts
MARKET = "MKT"
SIZE_ANOMALY = "size"  # its deciles give the market bm
LOG_CHAR_SPREAD = (SIZE_ANOMALY,)  # spread of the log averages, not raw
N_FACTORS = 5  # PCs in the paper's main analysis
MARKET_COLUMNS = ["month", "ret", "lag_me"]


@dataclass(frozen=True)
class FactorInputs:
    """Everything the replication tables need, for one source.

    All frames are indexed by the month of the return (first of the month),
    1974-01 to 2017-12. Anomaly columns follow ``anomaly_map.csv``; PC
    columns are ``PC1`` ... ``PC50``, largest first. Every ``bm`` frame is
    already lagged: row m holds the predictor of row m's return.

    Attributes:
        source: ``"ours"`` or ``"kozak"``.
        first_half: True for the estimation months (1974-01 to 1995-12).
        ret: long-short anomaly returns, decile 10 minus 1.
        bm: log bm spreads, log bm10 minus log bm1, lagged.
        mkt_ret: excess market return.
        mkt_bm: log market bm, lagged.
        beta: each anomaly's first-half market beta.
        ret_scale: first-half SD of each market-adjusted return.
        bm_scale: first-half SD of each market-adjusted bm spread.
        ret_adj: market-adjusted, rescaled anomaly returns.
        bm_adj: market-adjusted, rescaled bm spreads.
        eigenvalues: of the first-half covariance of ``ret_adj``.
        eigenvectors: one column per PC, one row per anomaly.
        pc_ret: PC returns, ``ret_adj @ eigenvectors``.
        pc_bm: each PC's own bm, ``bm_adj @ eigenvectors``.
        char: characteristic spreads, decile 10 minus 1, lagged; None for
            ``"kozak"``.
    """

    source: str
    first_half: pd.Series
    ret: pd.DataFrame
    bm: pd.DataFrame
    mkt_ret: pd.Series
    mkt_bm: pd.Series
    beta: pd.Series
    ret_scale: pd.Series
    bm_scale: pd.Series
    ret_adj: pd.DataFrame
    bm_adj: pd.DataFrame
    eigenvalues: pd.Series
    eigenvectors: pd.DataFrame
    pc_ret: pd.DataFrame
    pc_bm: pd.DataFrame
    char: pd.DataFrame | None = None

    @property
    def dates(self):
        return self.ret.index

    @property
    def variance_explained(self):
        """Percentage of the first-half variance explained by each PC (Table 1)."""
        return 100 * self.eigenvalues / self.eigenvalues.sum()

    def factors(self, k=N_FACTORS):
        """The market and the first ``k`` PCs: ``(returns, predictors)``.

        Two frames with columns ``MKT, PC1, ..., PCk``, row-aligned: row m of
        ``predictors`` is the own-bm predictor of row m of ``returns``.
        """
        pcs = [f"PC{i}" for i in range(1, k + 1)]
        returns = pd.concat([self.mkt_ret.rename(MARKET), self.pc_ret[pcs]], axis=1)
        predictors = pd.concat([self.mkt_bm.rename(MARKET), self.pc_bm[pcs]], axis=1)
        return returns, predictors


########################################################################################
## The method (pure functions on in-memory data)
########################################################################################


def lag_predictors(bm, lag=PREDICTOR_LAG):
    """Move each bm ``lag`` months later, onto the row of the return it predicts.

    Shifts dates, not rows, so a gap in the index cannot misalign months.
    """
    return bm.shift(lag, freq="MS")


def sample_months(start=REPLICATION_START, end=REPLICATION_END):
    """The first of every month from ``start`` to ``end``."""
    return pd.date_range(start, end, freq="MS")


def first_half_betas(ret, mkt_ret, first_half):
    """Each column's OLS slope on the market return, over the first half."""
    r, m = ret[first_half], mkt_ret[first_half]
    return r.apply(lambda col: col.cov(m) / m.var())


def market_adjust(x, x_mkt, beta):
    """``x - beta * x_mkt``, column by column (returns or bm spreads)."""
    return x - np.outer(x_mkt.to_numpy(), beta.to_numpy())


def first_half_std(x, first_half):
    """Each column's standard deviation over the first half."""
    return x[first_half].std()


def pca(ret, first_half):
    """Eigenvalues and eigenvectors of the first-half covariance, largest first.

    Each eigenvector is signed so its PC's first-half mean return is
    positive. Returns ``(eigenvalues, eigenvectors)``: a Series and a frame
    (one row per column of ``ret``), both labelled ``PC1``, ``PC2``, ...
    """
    values, vectors = np.linalg.eigh(ret[first_half].cov().to_numpy())
    order = np.argsort(values)[::-1]
    names = [f"PC{i}" for i in range(1, len(order) + 1)]
    eigenvalues = pd.Series(values[order], index=names)
    eigenvectors = pd.DataFrame(vectors[:, order], index=ret.columns, columns=names)
    sign = np.sign((ret[first_half] @ eigenvectors).mean()).replace(0, 1)
    return eigenvalues, eigenvectors * sign


def in_sample(x, months, name):
    """``x`` on exactly ``months``; raises if any value there is missing."""
    x = x.reindex(months)
    missing = x.isna()
    if missing.to_numpy().any():
        if isinstance(x, pd.DataFrame):
            cols = list(x.columns[missing.any()])
            raise ValueError(f"{name}: missing values in the sample for {cols}")
        raise ValueError(f"{name}: {int(missing.sum())} missing months in the sample")
    return x


def preprocess(
    ret,
    bm,
    mkt_ret,
    mkt_bm,
    source,
    start=REPLICATION_START,
    split=SPLIT_DATE,
    end=REPLICATION_END,
    lag=PREDICTOR_LAG,
    char=None,
):
    """Steps 3-6 of the module docstring on in-memory series.

    ``ret`` and ``bm`` are frames of long-short returns and log bm spreads
    (one column per anomaly), ``mkt_ret`` and ``mkt_bm`` Series, all indexed
    by month (first of the month) with ``bm`` and ``mkt_bm`` *not yet
    lagged* and covering the month before ``start``. ``char`` (optional)
    holds characteristic spreads, not yet lagged, like ``bm``.
    """
    months = sample_months(start, end)
    ret = in_sample(ret, months, "anomaly returns")
    bm = in_sample(lag_predictors(bm, lag), months, "anomaly bm spreads")
    mkt_ret = in_sample(mkt_ret, months, "market return")
    mkt_bm = in_sample(lag_predictors(mkt_bm, lag), months, "market bm")
    if char is not None:
        char = in_sample(lag_predictors(char, lag), months, "characteristic spreads")
    first_half = pd.Series(months < pd.Timestamp(split), index=months)

    beta = first_half_betas(ret, mkt_ret, first_half)
    ret_adj = market_adjust(ret, mkt_ret, beta)
    bm_adj = market_adjust(bm, mkt_bm, beta)
    ret_scale = first_half_std(ret_adj, first_half)
    bm_scale = first_half_std(bm_adj, first_half)
    ret_adj, bm_adj = ret_adj / ret_scale, bm_adj / bm_scale

    eigenvalues, eigenvectors = pca(ret_adj, first_half)
    return FactorInputs(
        source=source,
        first_half=first_half,
        ret=ret,
        bm=bm,
        mkt_ret=mkt_ret.rename(MARKET),
        mkt_bm=mkt_bm.rename(MARKET),
        beta=beta,
        ret_scale=ret_scale,
        bm_scale=bm_scale,
        ret_adj=ret_adj,
        bm_adj=bm_adj,
        eigenvalues=eigenvalues,
        eigenvectors=eigenvectors,
        pc_ret=ret_adj @ eigenvectors,
        pc_bm=bm_adj @ eigenvectors,
        char=char,
    )


########################################################################################
## Loading the two sources
########################################################################################


def anomaly_names():
    """The paper's 50 anomalies, by Kozak's names, in the paper's order."""
    return characteristics.load_anomaly_map()["kozak_name"].tolist()


def market_log_bm(size_deciles):
    """Log of the ME-weighted average bm of the size deciles, per date.

    ``size_deciles`` has columns ``date``, ``bm`` and ``me``: the market's
    total book equity over its total market equity.
    """
    df = size_deciles.assign(bme=size_deciles["bm"] * size_deciles["me"])
    totals = df.groupby("date")[["bme", "me"]].sum()
    return np.log(totals["bme"] / totals["me"]).rename(MARKET)


def characteristic_spreads(tidy, anomalies):
    """Decile 10 minus decile 1 average characteristic, per date and anomaly.

    Logs of the two averages for ``LOG_CHAR_SPREAD``, raw differences for
    the rest.
    """
    ends = tidy[tidy["decile"].isin([1, portfolios.N_DECILES])]
    wide = ends.pivot_table(index="date", columns=["anomaly", "decile"], values="char")
    low, high = wide.xs(1, axis=1, level="decile"), wide.xs(10, axis=1, level="decile")
    logged = [a for a in LOG_CHAR_SPREAD if a in high]
    spread = high - low
    spread[logged] = np.log(high[logged]) - np.log(low[logged])
    return spread[anomalies]


def kozak_deciles(anomaly, kind, data_dir=DATA_DIR):
    """One of Kozak's files as a frame: one row per date, columns 1-10."""
    df = pull_kozak.load_ft_portfolios(anomaly, kind, data_dir).set_index("date")
    df.columns = [int(c.removeprefix("p")) for c in df.columns]
    return df


def load_kozak(anomalies, data_dir=DATA_DIR):
    """Kozak's long-short returns, log bm spreads and market log bm; no char."""
    ret, bm = {}, {}
    for anomaly in anomalies:
        r = kozak_deciles(anomaly, "ret10", data_dir)
        b = kozak_deciles(anomaly, "bmc10", data_dir)
        ret[anomaly] = r[10] - r[1]
        bm[anomaly] = np.log(b[10]) - np.log(b[1])
    size = pd.concat(
        {
            "bm": kozak_deciles(SIZE_ANOMALY, "bmc10", data_dir).stack(),
            "me": kozak_deciles(SIZE_ANOMALY, "totalme10", data_dir).stack(),
        },
        axis=1,
    )
    size = size.rename_axis(["date", "decile"]).reset_index()
    return pd.DataFrame(ret), pd.DataFrame(bm), market_log_bm(size), None


def load_ours(anomalies, data_dir=DATA_DIR):
    """Our long-short returns, log bm spreads, market log bm and char spreads."""
    tidy = build_anomaly_portfolios.load_anomaly_portfolios(data_dir)
    ls = portfolios.long_short(tidy[tidy["anomaly"].isin(anomalies)])
    ret = ls.pivot(index="date", columns="anomaly", values="ret")[anomalies]
    bm = ls.pivot(index="date", columns="anomaly", values="bm")[anomalies]
    size = tidy[tidy["anomaly"] == SIZE_ANOMALY]
    return ret, bm, market_log_bm(size), characteristic_spreads(tidy, anomalies)


def load_market_return(data_dir=DATA_DIR):
    """Excess market return: our CRSP value-weighted return minus FF's rf."""
    path = Path(data_dir) / clean_crsp.CLEAN_PARQUET
    crsp = pd.read_parquet(path, columns=MARKET_COLUMNS)
    market = validate_data.market_return(crsp)
    rf = pull_fama_french.load_ff_factors("monthly", data_dir).set_index("date")["rf"]
    return (market - rf).dropna().rename(MARKET)


def build_inputs(source, data_dir=DATA_DIR, split=SPLIT_DATE, end=REPLICATION_END):
    """The replication inputs for ``source`` (``"ours"`` or ``"kozak"``).

    ``split`` and ``end`` default to the paper's. The update and the
    post-publication extension move ``end`` to ``UPDATE_END`` (our build
    only: Kozak's deciles stop in 2017), and one of the extension's checks
    moves ``split``.
    """
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}, not {source!r}")
    anomalies = anomaly_names()
    load = load_kozak if source == "kozak" else load_ours
    ret, bm, mkt_bm, char = load(anomalies, data_dir)
    market = load_market_return(data_dir)
    return preprocess(
        ret, bm, market, mkt_bm, source=source, split=split, end=end, char=char
    )
