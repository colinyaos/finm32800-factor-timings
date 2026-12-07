"""Compare our stock-level characteristics with Kozak's characteristic signals.

Kozak posts, per ``permno`` and month, a signal for each anomaly
(``pull_kozak.py``, ``kozak_signals.parquet``): the stock's cross-sectional
rank of the characteristic, centered and divided by the sum of the absolute
centered ranks (``rank_signal``). His universe is about 1,100 of the larger
stocks a month. The signal of month m was known before m began, the same
timing as our ``char`` (``portfolios.py``), so the two line up row by row.

A signal is a rank, not the characteristic's value, so these files do not
give the characteristic spread of Table 5, row 13. The spread of a rank
across fixed quantiles is the same every month up to the number of stocks:
for N stocks, deciles 10 and 1 average about +-0.45 N centered ranks over a
total of about N**2 / 4, a spread of about 3.6 / N.
``spread_corr_inverse_n`` shows it.

For each anomaly, over the replication sample (``REPLICATION_START`` to
``REPLICATION_END``), on the stock-months where Kozak has a signal:

- ``coverage``: the share of them where we have the characteristic, in our
  sort universe (characteristic, positive ``lag_me``, financials out where
  the anomaly excludes them);
- ``rank_corr``: the mean, over months, of the cross-sectional rank
  correlation of our raw (unsigned) characteristic with his signal, on the
  stocks both have. Positive when his signal rises with the characteristic;
  ``kozak_rises_with`` says which way, next to our ``long_leg``;
- ``managed_corr``: the correlation over months of his managed return
  (``sum(signal * re)``) with ours, the same construction on our
  characteristic and our universe (all our sorted stocks), signed by the
  sign of ``rank_corr``;
- ``managed_corr_his_universe``: the same, with our characteristic ranked
  only among his stocks and his ``re``, so that only the definition differs;
- ``spread_corr_inverse_n``: the correlation over months, of Kozak's decile
  10 minus decile 1 average signal (deciles of his signal across his
  stocks), with 1 / N, N his number of stocks with a signal.

No tolerances: this is a diagnostic next to ``compare_kozak.py``, whose
decile-return tolerances decide whether an anomaly matches.

Output: ``OUTPUT_DIR / "kozak_signal_comparison.csv"`` and ``.tex``.
"""

import numpy as np
import pandas as pd

import build_anomaly_portfolios
import characteristics
import pull_kozak
from settings import REPLICATION_END, REPLICATION_START, config

OUTPUT_DIR = config("OUTPUT_DIR")
COMPARISON_NAME = "kozak_signal_comparison"
KEYS = ["permno", "month"]
CAPTION = (
    "Our stock-level characteristics against Kozak's characteristic signals "
    "(cross-sectional ranks), 1974-2017, on the stock-months where he has a "
    "signal: our coverage of them, the mean monthly rank correlation, and the "
    "correlation of the rank-weighted managed returns, ours (our universe, "
    "and his) with his."
)


def rank_signal(values, months):
    """Kozak's signal: centered cross-sectional rank over the sum of |centered rank|.

    Ties get their average rank. Missing values stay missing and are not
    ranked. Each month's signals sum to 0 and their absolute values to 1.
    """
    ranks = values.groupby(months).rank(method="average")
    n = ranks.groupby(months).transform("count")
    centered = ranks - (n + 1) / 2
    return centered / centered.abs().groupby(months).transform("sum")


def monthly_rank_corr(x, y, months):
    """The cross-sectional rank correlation of ``x`` and ``y`` in each month."""
    ok = x.notna() & y.notna()
    x, y, months = x[ok], y[ok], months[ok]
    rx, ry = x.groupby(months).rank(), y.groupby(months).rank()
    dx = rx - rx.groupby(months).transform("mean")
    dy = ry - ry.groupby(months).transform("mean")
    sums = pd.DataFrame({"xy": dx * dy, "xx": dx**2, "yy": dy**2}).groupby(months)
    s = sums.sum()
    return s["xy"] / np.sqrt(s["xx"] * s["yy"])


def managed_returns(signal, ret, months):
    """``sum(signal * ret)`` per month: the rank-weighted long-short return."""
    return (signal * ret).groupby(months).sum(min_count=1)


def decile_spread(signal, months, n_deciles=10):
    """Average ``signal`` of its top decile minus its bottom decile, per month."""
    ok = signal.notna()
    signal, months = signal[ok], months[ok]
    pct = signal.groupby(months).rank(pct=True)
    top = signal[pct > 1 - 1 / n_deciles].groupby(months[pct > 1 - 1 / n_deciles])
    bottom = signal[pct <= 1 / n_deciles].groupby(months[pct <= 1 / n_deciles])
    return top.mean() - bottom.mean()


def our_characteristic(panel, anomaly):
    """Our raw characteristic over our sort universe: ``permno, month, char, ret``."""
    spec = characteristics.ANOMALIES[anomaly]
    out = panel[KEYS + ["ret", "lag_me"]].assign(char=spec.characteristic(panel))
    keep = out["char"].notna() & (out["lag_me"] > 0)
    if spec.exclude_financials:
        keep &= ~characteristics.is_financial(panel)
    return out.loc[keep, KEYS + ["char", "ret"]]


def compare_anomaly(ours, kozak, kozak_managed, long_leg):
    """The comparison row of one anomaly; ``kozak``: ``permno, month, signal, re``."""
    kozak = kozak.dropna(subset=["signal"])
    both = kozak.merge(ours, on=KEYS, how="left")
    have = both["char"].notna()
    rank_corr = monthly_rank_corr(both["char"], both["signal"], both["month"]).mean()
    sign = np.sign(rank_corr)

    own = managed_returns(
        sign * rank_signal(ours["char"], ours["month"]), ours["ret"], ours["month"]
    )
    common = both[have]
    his_universe = managed_returns(
        sign * rank_signal(common["char"], common["month"]),
        common["re"],
        common["month"],
    )
    spread = decile_spread(kozak["signal"], kozak["month"])
    inverse_n = 1 / kozak.groupby("month").size()
    return {
        "long_leg": long_leg,
        "kozak_rises_with": "high" if rank_corr > 0 else "low",
        "kozak_stock_months": len(kozak),
        "coverage": have.mean(),
        "rank_corr": rank_corr,
        "managed_corr": own.corr(kozak_managed),
        "managed_corr_his_universe": his_universe.corr(kozak_managed),
        "spread_corr_inverse_n": spread.corr(inverse_n),
    }


def in_sample(df, column="month", start=REPLICATION_START, end=REPLICATION_END):
    return df[(df[column] >= pd.Timestamp(start)) & (df[column] <= pd.Timestamp(end))]


def compare_all(panel, signals, managed, anomalies, anomaly_map=None):
    """One row per anomaly in ``anomalies`` that Kozak's signals also hold."""
    anomaly_map = (
        characteristics.load_anomaly_map() if anomaly_map is None else anomaly_map
    )
    signals = in_sample(signals.rename(columns={"date": "month"}))
    managed = in_sample(managed.rename_axis("month").reset_index()).set_index("month")
    rows = {}
    for anomaly in anomalies:
        if anomaly not in signals:
            continue
        kozak = signals[KEYS + ["re", anomaly]].rename(columns={anomaly: "signal"})
        ours = in_sample(our_characteristic(panel, anomaly))
        leg = characteristics.long_leg(anomaly, anomaly_map)
        rows[anomaly] = compare_anomaly(ours, kozak, managed[f"r_{anomaly}"], leg)
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("anomaly")


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{COMPARISON_NAME}.csv", float_format="%.4f")
    columns = ["coverage", "rank_corr", "managed_corr", "managed_corr_his_universe"]
    latex = table[columns].to_latex(
        float_format="{:.2f}".format,
        caption=CAPTION,
        label=f"tab:{COMPARISON_NAME}",
        position="htbp",
        escape=True,
        longtable=True,
    )
    (output_dir / f"{COMPARISON_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    anomalies = list(characteristics.ANOMALIES)
    panel = build_anomaly_portfolios.load_stock_panel(anomalies)
    table = compare_all(
        panel,
        pull_kozak.load_signals(),
        pull_kozak.load_managed_portfolios(),
        anomalies,
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    with pd.option_context("display.width", 200, "display.max_rows", 100):
        print(table.round(3).to_string())
        print(table.describe().round(3).to_string())


if __name__ == "__main__":
    main()
