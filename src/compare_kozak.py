"""Compare our anomaly decile portfolios with Kozak's posted Factor Timing deciles.

Kozak's data (``pull_kozak.py``: ``ret10_<anomaly>.csv``, ``bmc10_<anomaly>.csv``)
is the authors' own construction of the same 50 anomalies. It is used here only
to validate ours; every analysis step reads our build.

For each anomaly, over the replication sample (``REPLICATION_START`` to
``REPLICATION_END``), and for every decile both sides fill:

- ``min_decile_ret_corr``: the lowest correlation, across deciles, between our
  monthly decile returns and Kozak's;
- ``ls_ret_corr``: the correlation of the long-short returns (decile 10 minus 1);
- ``ls_bm_corr``: the correlation of the log book-to-market spreads;
- mean long-short returns, ours and Kozak's, and the deciles' median bm ratio,
  ours over Kozak's (does our bm have the same level?);
- ``firm_ratio``: the median, over months, of our total number of stocks in
  the deciles over Kozak's (``n10``, its last day in the month). It checks
  the universe: which stocks are sorted at all.

The **tolerances** below were fixed before any comparison was run. An anomaly
passes when all three correlations reach them.

``bm_timing`` settles when Kozak's ``bmc10`` is measured. Our ``bm`` in month m
is at formation, known before m began (``portfolios.py``). The log bm spread is
too persistent for its level to tell a one-month shift apart, so the test
correlates monthly *changes* in the spread with Kozak's, with ours shifted by
-1, 0 and +1 months.
"""

from pathlib import Path

import pandas as pd

import build_anomaly_portfolios
import portfolios
import pull_kozak
from settings import REPLICATION_END, REPLICATION_START, config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
COMPARISON_CSV = "kozak_comparison.csv"
BM_TIMING_CSV = "kozak_bm_timing.csv"

# Fixed before the first comparison was run (Phase D, step 10)
MIN_DECILE_RET_CORR = 0.95
MIN_LS_RET_CORR = 0.90
MIN_LS_BM_CORR = 0.90

# Anomalies that miss a tolerance, each with what we know about why. The
# tolerances stay as they are; ``test_compare_kozak.py`` marks these as
# expected failures (strict, so a fix shows up), and ``validate_data.py``
# prints the reasons in the summary of the 50 anomalies.
BM_SPREAD_ONLY = (
    "returns match Kozak's but the log bm spread correlates {corr:.2f}; the "
    "same gap as value (see there), cause open"
)
_BM_SPREAD_ONLY = {
    "invcap": 0.52, "prof": 0.54, "lev": 0.76, "roe": 0.77, "sgrowth": 0.79,
    "shvol": 0.79, "repurch": 0.80, "roa": 0.82, "aturnover": 0.83,
    "gmargins": 0.83, "accruals": 0.85, "valmom": 0.85, "growth": 0.86,
    "indrrev": 0.86, "age": 0.87, "roaa": 0.87, "sp": 0.87, "igrowth": 0.88,
    "inv": 0.88, "roea": 0.88,
}  # fmt: skip
KNOWN_FAILURES = {
    name: BM_SPREAD_ONLY.format(corr=corr) for name, corr in _BM_SPREAD_ONLY.items()
}
KNOWN_FAILURES |= {
    "value": (
        "log bm spread correlates 0.87 with Kozak's: our decile-1 bm is 20-50% "
        "below his in 1990-2000 and 2012-2017 although the decile holds the same "
        "firms (return correlation 0.98). In July our decile-1 bm is 0.99x Ken "
        "French's (median, 1974-2017) and Kozak's 1.18x (validate_data.py). Not "
        "explained by book equity timing (annual, quarterly, updated monthly) or "
        "by how stock bm is aggregated (sum, all ME, equal weights)"
    ),
    "betaarb": (
        "long-short return correlates 0.91 but the worst decile only 0.84: "
        "daily betas are noisy and the middle deciles swap stocks"
    ),
    "valprof": "worst decile 0.91, log bm spread 0.74 (see value)",
    "valmomprof": "worst decile 0.93, log bm spread 0.79; 1.45x Kozak's firms",
    "dur": (
        "long-short return correlates 0.61: the doc gives no AR(1) parameters, "
        "horizon or discount rate; Dechow, Sloan and Soliman's are used, and no "
        "variant tried (sales growth, trimming) gets above 0.62"
    ),
    "shortint": (
        "long-short return correlates 0.79 with the same firm count. Kozak's "
        "deciles match ours one month later: sorting in month t on t's own "
        "report (published during t, so look-ahead) gives 0.85; we keep t-1's"
    ),
    "cfp": "long-short return 0.84, log bm spread 0.60",
    "gltnoa": (
        "long-short return 0.54 and 1.39x Kozak's firms: the doc's formula "
        "leaves the items of the accrual and NOA changes open"
    ),
    "indmom": (
        "long-short return 0.87: industries from CRSP SIC codes; the doc's "
        "window (t-6 to t-1) and value weights fit best of those tried"
    ),
    "indmomrev": "long-short return 0.83: inherits indmom and indrrevlv",
    "indrrevlv": (
        "long-short return 0.84 against 0.97 for indrrev: the low-volatility "
        "filter (our 3-month FF3 idiosyncratic volatility) differs from his"
    ),
    "sue": (
        "long-short return 0.70: we follow the doc's text (scaled by the std of "
        "the four-quarter change); its formula (std of IBQ) gives 0.82. Kozak's "
        "sue covers about a fifth of our firms (4.6x his firm count) and no data "
        "requirement tried reproduces it (replication_departures.md)"
    ),
    "season": (
        "log bm spread 0.81, 1.38x Kozak's firms: we follow the doc's text (at "
        "least 1 of the 5 years); requiring all five matches his data (0.996) "
        "(replication_departures.md)"
    ),
    "debtiss": "long-short return 0.88, log bm spread 0.16: a binary sort",
    "fscore": (
        "long-short return 0.82: Kozak's share of firms in p10 drifts over "
        "time, so no fixed F-score cut matches his binary sort"
    ),
    "noa": "long-short return 0.88, log bm spread 0.88; 1.22x Kozak's firms",
}

DECILE_COLUMNS = [f"p{k}" for k in range(1, portfolios.N_DECILES + 1)]


def in_sample(df, start=REPLICATION_START, end=REPLICATION_END):
    return df[(df["date"] >= start) & (df["date"] <= end)]


# Anomalies whose bm changes do not line up best at shift 0 (``bm_timing``)
BM_TIMING_EXCEPTIONS = {
    "shortint": "Kozak sorts on month t's own short-interest report (see above)",
    "dur": "our bm spread barely tracks Kozak's at any shift (level corr 0.21)",
}


def load_kozak_tidy(anomaly, data_dir=DATA_DIR):
    """Kozak's deciles for one anomaly, tidy: ``date, decile, ret, bm, anomaly``."""
    frames = []
    for kind, column in [("ret10", "ret"), ("bmc10", "bm")]:
        wide = pull_kozak.load_ft_portfolios(anomaly, kind, data_dir)
        long = wide.melt(id_vars="date", value_vars=DECILE_COLUMNS, var_name="decile")
        long["decile"] = long["decile"].str[1:].astype("int64")
        frames.append(
            long.rename(columns={"value": column}).set_index(["date", "decile"])
        )
    counts = pull_kozak.load_ft_portfolios(anomaly, "n10", data_dir)
    # n10 is daily: keep each month's last count, dated the first of the month
    counts = counts.groupby(counts["date"].dt.to_period("M")).last()
    counts["date"] = counts.index.to_timestamp()
    counts = counts.melt(id_vars="date", value_vars=DECILE_COLUMNS, var_name="decile")
    counts["decile"] = counts["decile"].str[1:].astype("int64")
    frames.append(
        counts.rename(columns={"value": "n_firms"}).set_index(["date", "decile"])
    )
    out = pd.concat(frames, axis=1).reset_index()
    return out.assign(anomaly=anomaly)


def paired(ours, kozak):
    """Our and Kozak's decile rows side by side, both in the replication sample."""
    return in_sample(ours).merge(
        in_sample(kozak), on=["anomaly", "date", "decile"], suffixes=("", "_kozak")
    )


def compare_anomaly(ours, kozak):
    """One row of comparison statistics for one anomaly's two decile panels."""
    both = paired(ours, kozak).dropna(subset=["ret", "ret_kozak"])
    decile_corr = both.groupby("decile").apply(
        lambda d: d["ret"].corr(d["ret_kozak"]), include_groups=False
    )
    ls = in_sample(portfolios.long_short(ours)).merge(
        in_sample(portfolios.long_short(kozak)),
        on=["anomaly", "date"],
        suffixes=("", "_kozak"),
    )
    bm_ratio = (both["bm"] / both["bm_kozak"]).median()
    firms = both.groupby("date")[["n_firms", "n_firms_kozak"]].sum(min_count=1)
    firm_ratio = (firms["n_firms"] / firms["n_firms_kozak"]).median()
    return {
        "anomaly": ours["anomaly"].iloc[0],
        "months": ls["date"].nunique(),
        "deciles_compared": len(decile_corr),
        "min_decile_ret_corr": decile_corr.min(),
        "ls_ret_corr": ls["ret"].corr(ls["ret_kozak"]),
        "ls_bm_corr": ls["bm"].corr(ls["bm_kozak"]),
        "ls_mean_ours": ls["ret"].mean(),
        "ls_mean_kozak": ls["ret_kozak"].mean(),
        "median_bm_ratio": bm_ratio,
        "firm_ratio": firm_ratio,
    }


def passes(row):
    """True when an anomaly's comparison meets every tolerance."""
    return (
        row["min_decile_ret_corr"] >= MIN_DECILE_RET_CORR
        and row["ls_ret_corr"] >= MIN_LS_RET_CORR
        and row["ls_bm_corr"] >= MIN_LS_BM_CORR
    )


def bm_timing(ours, kozak, shifts=(-1, 0, 1)):
    """Correlation of monthly changes in the log bm spread, ours shifted by each lag.

    A shift of +1 compares our spread in month m+1 with Kozak's in month m: the
    best match there means Kozak's ``bmc10`` in month m is measured at the end
    of m, our formation value for m+1.
    """
    ls_ours = portfolios.long_short(ours).set_index("date")["bm"].diff()
    ls_kozak = portfolios.long_short(kozak).set_index("date")["bm"].diff()
    ls_kozak = in_sample(ls_kozak.reset_index()).set_index("date")["bm"]
    row = {"anomaly": ours["anomaly"].iloc[0]}
    for shift in shifts:
        shifted = ls_ours.copy()
        shifted.index = shifted.index - pd.DateOffset(months=shift)
        row[f"shift_{shift:+d}"] = ls_kozak.corr(shifted)
    return row


def compare_all(tidy, data_dir=DATA_DIR):
    """The comparison table and the bm timing table, one row per anomaly."""
    comparison, timing = [], []
    for anomaly, ours in tidy.groupby("anomaly"):
        kozak = load_kozak_tidy(anomaly, data_dir)
        comparison.append(compare_anomaly(ours, kozak))
        timing.append(bm_timing(ours, kozak))
    comparison = pd.DataFrame(comparison)
    comparison["passes"] = comparison.apply(passes, axis=1)
    return comparison, pd.DataFrame(timing)


if __name__ == "__main__":
    tidy = build_anomaly_portfolios.load_anomaly_portfolios()
    comparison, timing = compare_all(tidy)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(Path(OUTPUT_DIR) / COMPARISON_CSV, index=False)
    timing.to_csv(Path(OUTPUT_DIR) / BM_TIMING_CSV, index=False)
    with pd.option_context(
        "display.width", 200, "display.float_format", "{:.3f}".format
    ):
        print(comparison.to_string(index=False))
        print(timing.to_string(index=False))
    print(f"{comparison['passes'].sum()} of {len(comparison)} anomalies pass")
