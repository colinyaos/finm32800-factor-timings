"""Data validation suite: checks of our stock data and anomaly portfolios.

Every threshold below was fixed before the checks were first run. Over the
replication sample (``REPLICATION_START`` to ``REPLICATION_END``):

1. Market: our value-weighted CRSP market return in excess of the risk-free
   rate against Fama-French's ``mktrf``.
2. Ken French's decile portfolios: our size, value and 12-month momentum
   deciles against his (``pull_fama_french.FRENCH_DECILE_FILES``), with the
   tolerances of the Kozak comparison; and our value deciles' book-to-market
   at formation (sum of BE over sum of December ME, his definition) against
   his, year by year.
   Our value deciles follow Kozak's rules (no financial firms); rows marked
   diagnostic, added after the first run, rebuild them with French's.
3. Identities: in every decile-month the value weights (lagged ME over the
   decile's total) sum to one, and the return, ME and firm count recomputed
   from the stocks equal the stored panel's (rows added after the suite's
   first run; their outcome is set by the algebra, so the tolerance is only
   numerical); each decile holds about 10% of the NYSE stocks at formation;
   a portfolio's bm (sum of positive BE over the sum of all its stocks' ME)
   equals the ME-weighted average of its stocks' bm, a stock without
   positive BE counting zero.
4. Kozak: the comparison of ``compare_kozak.py``, one row per anomaly.

Outputs, in ``OUTPUT_DIR``:

- ``validation_checks.csv`` / ``.tex``: one row per check, with the
  statistic, the threshold and whether it passes;
- ``anomaly_summary.csv`` / ``.tex``: the 50 anomalies, how each is built,
  its coverage and its match with Kozak's deciles;
- ``filter_counts.csv``: the CRSP and Compustat filter logs, stacked;
- ``validation_figure.png`` / ``.pdf`` and ``validation_figure_caption.txt``:
  each anomaly's match with Kozak, and coverage over time.
"""

import dataclasses
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

import build_anomaly_portfolios
import characteristics
import clean_compustat
import clean_crsp
import compare_kozak
import portfolios
import pull_fama_french
from settings import REPLICATION_END, REPLICATION_START, config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")

CHECKS_NAME = "validation_checks"
SUMMARY_NAME = "anomaly_summary"
FILTERS_CSV = "filter_counts.csv"
FIGURE_NAME = "validation_figure"

# Thresholds, fixed before the checks were first run
MARKET_MIN_CORR = 0.99
MARKET_MAX_MEAN_ABS_DIFF = 0.002  # 0.2% a month
NYSE_SHARE_RANGE = (0.08, 0.12)  # median share of NYSE stocks in each decile
IDENTITY_TOLERANCE = 1e-9
# French's deciles: the Kozak tolerances (compare_kozak.py)
FRENCH_DECILE_MIN_CORR = compare_kozak.MIN_DECILE_RET_CORR
FRENCH_LS_MIN_CORR = compare_kozak.MIN_LS_RET_CORR
FRENCH_BM_MIN_CORR = compare_kozak.MIN_LS_BM_CORR

# French numbers size deciles from small to large; our decile 10 is small
FRENCH_REVERSED = {"size"}
# The anomalies whose decile identities are checked on stock-level data
IDENTITY_ANOMALIES = ["size", "value", "mom"]


def in_sample(df, date="date"):
    return df[(df[date] >= REPLICATION_START) & (df[date] <= REPLICATION_END)]


UNSCORED = ("context", "diagnostic")  # rows with no threshold

# Checks that fail, with the reason; the thresholds stay as they are
KNOWN_CHECK_FAILURES = {
    "value deciles vs French": (
        "our value deciles follow Kozak's rules and leave out financial firms, "
        "which French keeps; rebuilt with French's rules they pass (the "
        "diagnostic rows)"
    ),
    "value bm vs French": (
        "the yearly log bm spread correlates 0.88 under our rules and 0.90 under "
        "French's (diagnostic); the decile-1 level is 0.99x his at the median"
    ),
}


def check(name, statistic, value, threshold, passes):
    """One row of the checks table; ``passes`` is None for unscored rows."""
    return {
        "check": name,
        "statistic": statistic,
        "value": value,
        "threshold": threshold,
        "passes": None if threshold in UNSCORED else bool(passes),
    }


########################################################################################
## 1. Market
########################################################################################


def market_return(crsp):
    """Value-weighted return of the CRSP universe each month (weights ``lag_me``)."""
    df = crsp[crsp["ret"].notna() & (crsp["lag_me"] > 0)]
    df = df.assign(weighted=df["ret"] * df["lag_me"])
    g = df.groupby("month")
    return (g["weighted"].sum() / g["lag_me"].sum()).rename("market")


def market_checks(crsp, ff):
    ours = market_return(crsp)
    ours = ours.rename_axis("date").reset_index()
    both = in_sample(ff[["date", "mktrf", "rf"]].merge(ours, on="date"))
    excess = both["market"] - both["rf"]
    corr = excess.corr(both["mktrf"])
    gap = (excess - both["mktrf"]).abs().mean()
    return [
        check(
            "Market vs Fama-French",
            "correlation of monthly excess returns",
            corr,
            f">= {MARKET_MIN_CORR}",
            corr >= MARKET_MIN_CORR,
        ),
        check(
            "Market vs Fama-French",
            "mean absolute difference, per month",
            gap,
            f"<= {MARKET_MAX_MEAN_ABS_DIFF}",
            gap <= MARKET_MAX_MEAN_ABS_DIFF,
        ),
    ]


########################################################################################
## 2. Ken French's deciles
########################################################################################


def oriented_french(french, anomaly):
    """French's deciles of ``anomaly`` numbered as ours (decile 10 = long leg)."""
    df = french[french["anomaly"] == anomaly].copy()
    if anomaly in FRENCH_REVERSED:
        df["decile"] = 11 - df["decile"]
    return df.assign(bm=np.nan)


def french_return_checks(tidy, french):
    rows = []
    for anomaly in pull_fama_french.FRENCH_DECILE_FILES:
        ours = tidy[tidy["anomaly"] == anomaly]
        with warnings.catch_warnings():
            # French's return files have no bm: its median ratio is all-NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            stats = compare_kozak.compare_anomaly(
                ours, oriented_french(french, anomaly)
            )
        label = f"{anomaly} deciles vs French"
        rows += [
            check(
                label,
                "lowest decile return correlation",
                stats["min_decile_ret_corr"],
                f">= {FRENCH_DECILE_MIN_CORR}",
                stats["min_decile_ret_corr"] >= FRENCH_DECILE_MIN_CORR,
            ),
            check(
                label,
                "long-short return correlation",
                stats["ls_ret_corr"],
                f">= {FRENCH_LS_MIN_CORR}",
                stats["ls_ret_corr"] >= FRENCH_LS_MIN_CORR,
            ),
        ]
    return rows


def formation_bm_french_style(members):
    """Each July's decile bm as French defines it: sum of BE over sum of
    December ME (``me_dec``), stocks with positive BE. One row per year and
    decile."""
    july = members[members["month"].dt.month == portfolios.FORMATION_MONTH]
    july = july[(july["be"] > 0) & (july["me_dec"] > 0)]
    g = july.groupby([july["month"].dt.year.rename("year"), "decile"])
    return (g["be"].sum() / g["me_dec"].sum()).rename("bm").reset_index()


def french_bm_checks(ours_bm, french_bm, kozak_tidy, tidy):
    years = (REPLICATION_START.year, REPLICATION_END.year)
    both = ours_bm.merge(french_bm, on=["year", "decile"], suffixes=("", "_french"))
    both = both[both["year"].between(*years)]
    wide = both.pivot(index="year", columns="decile", values=["bm", "bm_french"])
    spread = np.log(wide["bm"][10] / wide["bm"][1])
    spread_french = np.log(wide["bm_french"][10] / wide["bm_french"][1])
    corr = spread.corr(spread_french)
    rows = [
        check(
            "value bm vs French",
            "log bm spread (p10/p1) correlation, yearly",
            corr,
            f">= {FRENCH_BM_MIN_CORR}",
            corr >= FRENCH_BM_MIN_CORR,
        )
    ]
    # Context for the open Kozak bm issue: decile-1 bm in July, ours and
    # Kozak's (both over current ME), relative to French's
    d1 = french_bm[french_bm["decile"] == 1].set_index("year")["bm"]
    for source, frame in [
        ("ours", tidy[tidy["anomaly"] == "value"]),
        ("Kozak", kozak_tidy),
    ]:
        july = frame[(frame["date"].dt.month == 7) & (frame["decile"] == 1)]
        ratio = july.set_index(july["date"].dt.year)["bm"] / d1
        ratio = ratio[(ratio.index >= years[0]) & (ratio.index <= years[1])]
        rows.append(
            check(
                "value bm vs French",
                f"decile-1 bm in July, {source} over French's (median)",
                ratio.median(),
                "context",
                True,
            )
        )
    return rows


def french_rules_value_checks(panel, french, french_bm):
    """Diagnostic rows, added after the first run showed our value deciles
    missing French's: value rebuilt with his rules (financial firms kept;
    ours follow Kozak's and leave them out). No threshold: they say where the
    difference comes from, and do not replace the checks above."""
    spec = characteristics.ANOMALIES["value"]
    french_spec = dataclasses.replace(spec, exclude_financials=False)
    characteristics.ANOMALIES["value"] = french_spec
    try:
        tidy = build_anomaly_portfolios.build_anomaly(panel, "value")
        members = formation_members(panel, "value")
    finally:
        characteristics.ANOMALIES["value"] = spec
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # no bm in French's files
        stats = compare_kozak.compare_anomaly(tidy, oriented_french(french, "value"))
    ours = formation_bm_french_style(members)
    years = (REPLICATION_START.year, REPLICATION_END.year)
    both = ours.merge(french_bm, on=["year", "decile"], suffixes=("", "_french"))
    both = both[both["year"].between(*years)]
    wide = both.pivot(index="year", columns="decile", values=["bm", "bm_french"])
    spread = np.log(wide["bm"][10] / wide["bm"][1])
    spread_french = np.log(wide["bm_french"][10] / wide["bm_french"][1])
    label = "value, French's rules (diagnostic)"
    return [
        check(label, "lowest decile return correlation", stats["min_decile_ret_corr"],
              "diagnostic", True),
        check(label, "long-short return correlation", stats["ls_ret_corr"],
              "diagnostic", True),
        check(label, "log bm spread (p10/p1) correlation, yearly",
              spread.corr(spread_french), "diagnostic", True),
    ]  # fmt: skip


########################################################################################
## 3. Identities
########################################################################################


def nyse_share_by_decile(members):
    """The median, over formation months, of each decile's share of NYSE stocks."""
    nyse = members[members["nyse"].astype(bool)]
    counts = nyse.groupby(["month", "decile"]).size().unstack(fill_value=0)
    shares = counts.div(counts.sum(axis=1), axis=0)
    return shares.median()


def bm_identity_gap(members):
    """Largest gap, over decile-months, between sum(BE) / sum(ME) and the
    ME-weighted average of the stocks' BE / ME: as ``decile_statistics``,
    every stock with a return and a positive ME, a stock without positive BE
    counting zero book equity."""
    df = members[members["ret"].notna() & (members["lag_me"] > 0)]
    be = df["be"].where(df["be"] > 0, 0.0)
    df = df.assign(be=be, stock_bm=be / df["lag_me"])
    g = df.groupby(["month", "decile"])
    aggregate = g["be"].sum() / g["lag_me"].sum()
    weights = df["lag_me"] / g["lag_me"].transform("sum")
    weighted = (weights * df["stock_bm"]).groupby([df["month"], df["decile"]]).sum()
    return (aggregate - weighted).abs().max()


def portfolio_members(panel, anomaly):
    """Stock-level members of ``anomaly``'s deciles, every month of the sample."""
    spec = characteristics.ANOMALIES[anomaly]
    keep = panel["month"] >= build_anomaly_portfolios.FIRST_MONTH
    if spec.exclude_financials:
        keep &= ~characteristics.is_financial(panel)
    char = characteristics.sorting_characteristic(panel, anomaly)
    sortable = panel.assign(char=char)[keep]
    members = portfolios.form_portfolios(
        sortable, method=spec.method, rebalance=spec.rebalance
    )
    return in_sample(members, "month")


def formation_members(panel, anomaly):
    """Stock-level members of ``anomaly``'s deciles in its formation months."""
    members = portfolio_members(panel, anomaly)
    if characteristics.ANOMALIES[anomaly].rebalance == "annual":
        members = members[members["month"].dt.month == portfolios.FORMATION_MONTH]
    return members


def weight_gaps(members, stored):
    """Value weights recomputed from the stocks in each decile-month, against
    the stored decile panel ``stored`` (one anomaly's rows of the tidy panel).

    Weights are lagged ME over the decile's total, among the stocks with a
    return that month, as in ``portfolios.decile_statistics``. Returns the
    largest gap of the weights' sum from one; the largest gap between the
    recomputed value-weighted return and the stored ``ret``, and between total
    lagged ME and the stored ``me`` (relative); and the number of decile-months
    whose firm count differs or that only one side has.
    """
    df = members[members["ret"].notna() & (members["lag_me"] > 0)]
    total = df.groupby(["month", "decile"])["lag_me"].transform("sum")
    df = df.assign(weight=df["lag_me"] / total)
    df = df.assign(weighted_ret=df["weight"] * df["ret"])
    ours = (
        df.groupby(["month", "decile"])
        .agg(
            weight_sum=("weight", "sum"),
            ret=("weighted_ret", "sum"),
            me=("lag_me", "sum"),
            n_firms=("permno", "size"),
        )
        .reset_index()
        .rename(columns={"month": "date"})
    )
    stored = stored[["date", "decile", "ret", "me", "n_firms"]]
    both = ours.merge(
        stored,
        on=["date", "decile"],
        how="outer",
        suffixes=("", "_stored"),
        indicator=True,
    )
    matched = both[both["_merge"] == "both"]
    return {
        "weight_sum": (matched["weight_sum"] - 1).abs().max(),
        "ret": (matched["ret"] - matched["ret_stored"]).abs().max(),
        "me": ((matched["me"] - matched["me_stored"]) / matched["me_stored"])
        .abs()
        .max(),
        "mismatches": int(
            (both["_merge"] != "both").sum()
            + (matched["n_firms"] != matched["n_firms_stored"]).sum()
        ),
    }


def identity_checks(panel, tidy):
    rows = []
    for anomaly in IDENTITY_ANOMALIES:
        stored = in_sample(tidy[tidy["anomaly"] == anomaly])
        gaps = weight_gaps(portfolio_members(panel, anomaly), stored)
        rows.append(
            check(
                f"{anomaly}: value weights",
                "max |sum of weights - 1|, every decile-month",
                gaps["weight_sum"],
                f"<= {IDENTITY_TOLERANCE}",
                gaps["weight_sum"] <= IDENTITY_TOLERANCE,
            )
        )
        gap = max(gaps["ret"], gaps["me"])
        rows.append(
            check(
                f"{anomaly}: stored panel vs its stocks",
                "max gap, recomputed return or ME (relative) vs stored",
                gap,
                f"<= {IDENTITY_TOLERANCE}; counts all equal",
                gap <= IDENTITY_TOLERANCE and gaps["mismatches"] == 0,
            )
        )
        members = formation_members(panel, anomaly)
        shares = nyse_share_by_decile(members)
        low, high = NYSE_SHARE_RANGE
        rows.append(
            check(
                f"{anomaly}: NYSE stocks per decile",
                "median share at formation, smallest to largest",
                f"{shares.min():.3f} to {shares.max():.3f}",
                f"{low} to {high}",
                shares.between(low, high).all(),
            )
        )
        gap = bm_identity_gap(members)
        rows.append(
            check(
                f"{anomaly}: portfolio bm identity",
                "max |sum BE / sum ME - ME-weighted stock bm|",
                gap,
                f"<= {IDENTITY_TOLERANCE}",
                gap <= IDENTITY_TOLERANCE,
            )
        )
    return rows


########################################################################################
## 4. The 50 anomalies and coverage
########################################################################################


def coverage(tidy):
    """Per anomaly: first month with every decile filled, and mean firms a month."""
    full = tidy.groupby(["anomaly", "date"])["n_firms"].agg(["size", "sum"])
    n_deciles = {
        a: 2 if spec.method == "binary" else portfolios.N_DECILES
        for a, spec in characteristics.ANOMALIES.items()
    }
    full["complete"] = full["size"] == full.index.get_level_values(0).map(n_deciles)
    first = full[full["complete"]].reset_index().groupby("anomaly")["date"].min()
    sample = in_sample(full.reset_index())
    firms = sample.groupby("anomaly")["sum"].mean()
    return pd.DataFrame({"first_full_month": first, "mean_firms": firms})


def anomaly_summary(tidy, comparison, anomaly_map):
    """One row per anomaly: how it is built, its coverage, its match with Kozak."""
    specs = characteristics.ANOMALIES
    m = anomaly_map.set_index("kozak_name")
    out = pd.DataFrame(
        {
            "order": m["paper_order"],
            "anomaly": m.index,
            "paper_name": m["paper_name"],
            "long_leg": m["long_leg"],
            "sort": [specs[a].method for a in m.index],
            "rebalance": [specs[a].rebalance for a in m.index],
            "financials": [
                "excluded" if specs[a].exclude_financials else "kept" for a in m.index
            ],
        }
    ).set_index("anomaly")
    out = out.join(coverage(tidy))
    cols = ["min_decile_ret_corr", "ls_ret_corr", "ls_bm_corr", "firm_ratio", "passes"]
    out = out.join(comparison.set_index("anomaly")[cols])
    out["known_failure"] = out.index.map(
        lambda a: compare_kozak.KNOWN_FAILURES.get(a, "")
    )
    return out.sort_values("order").reset_index()


def coverage_by_month(tidy):
    """Each month, the number of anomalies with every decile filled."""
    n_deciles = tidy.groupby(["anomaly", "date"]).size()
    expected = n_deciles.index.get_level_values(0).map(
        lambda a: (
            2
            if characteristics.ANOMALIES[a].method == "binary"
            else portfolios.N_DECILES
        )
    )
    complete = (n_deciles == expected).groupby(level="date").sum()
    return complete.rename("complete_anomalies")


########################################################################################
## Outputs
########################################################################################


def figure(summary, by_month, path):
    """Left: each anomaly's correlations with Kozak; right: coverage over time."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blue, orange, ink, muted, grid = (
        "#257de0",
        "#f47230",
        "#1f1f1f",
        "#6b6b6b",
        "#e6e6e6",
    )
    df = summary.sort_values("ls_ret_corr")
    y = np.arange(len(df))
    fig = plt.figure(figsize=(11, 10))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.1, 1], height_ratios=[1, 1.4])
    ax = fig.add_subplot(gs[:, 0])
    for value, color, marker, label in [
        ("ls_ret_corr", blue, "o", "Long-short return"),
        ("ls_bm_corr", orange, "^", "Long-short log bm spread"),
    ]:
        ax.scatter(
            df[value], y, s=36, color=color, marker=marker, label=label,
            edgecolor="white", linewidth=1, zorder=3,
        )  # fmt: skip
    ax.axvline(compare_kozak.MIN_LS_RET_CORR, color=muted, linestyle="--", linewidth=1)
    ax.text(
        compare_kozak.MIN_LS_RET_CORR, len(df) + 0.3, " tolerance 0.90",
        color=muted, fontsize=8, va="bottom",
    )  # fmt: skip
    ax.set_yticks(y, df["anomaly"], fontsize=7.5, color=ink)
    ax.set_xlim(0, 1.02)
    ax.set_ylim(-1, len(df) + 1.5)
    ax.set_xlabel("Correlation with Kozak's deciles, 1974-2017", color=ink)
    ax.grid(axis="x", color=grid, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title("A. Match with Kozak, by anomaly", loc="left", fontsize=10, color=ink)

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.plot(by_month.index, by_month.values, color=blue, linewidth=2)
    ax2.axvspan(REPLICATION_START, REPLICATION_END, color=grid, zorder=0)
    ax2.text(
        REPLICATION_START,
        1,
        " replication sample",
        color=muted,
        fontsize=8,
        va="bottom",
    )
    ax2.set_ylim(0, len(summary) + 2)
    ax2.set_ylabel("Anomalies with every decile filled", color=ink, fontsize=9)
    ax2.set_title("B. Coverage over time", loc="left", fontsize=10, color=ink)
    ax2.grid(axis="y", color=grid, linewidth=0.8)
    ax2.set_axisbelow(True)
    for a in (ax, ax2):
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
        a.spines["left"].set_color(muted)
        a.spines["bottom"].set_color(muted)
        a.tick_params(colors=muted, labelsize=8)
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=200)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)


def caption(summary, checks):
    """The figure's takeaway, every claim read from the results."""
    n = len(summary)
    ret_ok = (summary["ls_ret_corr"] >= compare_kozak.MIN_LS_RET_CORR).sum()
    bm_ok = (summary["ls_bm_corr"] >= compare_kozak.MIN_LS_BM_CORR).sum()
    scored = checks[~checks["threshold"].isin(UNSCORED)]
    failed = scored.loc[~scored["passes"].astype(bool), "check"].unique()
    checks_text = f"{scored['passes'].sum()} of {len(scored)} data checks pass"
    if len(failed):
        checks_text += f" (failing: {', '.join(failed)})"
    return (
        f"Takeaway: our long-short returns track Kozak's ({ret_ok} of {n} anomalies "
        f"correlate at least {compare_kozak.MIN_LS_RET_CORR}), but our book-to-market "
        f"spreads match less often ({bm_ok} of {n}); {summary['passes'].sum()} of {n} "
        f"anomalies meet all three tolerances. {checks_text}. Panel A: correlations "
        "of each anomaly's long-short return (circles) and log book-to-market spread "
        "(triangles) with Kozak's, 1974-2017; dashed line: the 0.90 tolerance. "
        "Panel B: the number of anomalies with every decile filled each month; "
        "shaded: the replication sample."
    )


def format_number(x, fixed="{:.3f}"):
    """Fixed decimals, but scientific notation for tiny nonzero numbers (the
    identity gaps), which fixed decimals would show as zero."""
    if x != 0 and abs(x) < 1e-3:
        return f"{x:.1e}"
    return fixed.format(x)


def write_table(df, name, caption_text, float_format="{:.3f}"):
    df.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)
    latex = df.to_latex(
        index=False,
        float_format=lambda x: format_number(x, float_format),
        caption=caption_text,
        label=f"tab:{name}",
        longtable=len(df) > 30,
        escape=True,
    )
    (OUTPUT_DIR / f"{name}.tex").write_text(latex, encoding="utf-8")


def filter_counts(output_dir=OUTPUT_DIR):
    logs = [clean_crsp.FILTER_LOG_CSV, clean_compustat.FILTER_LOG_CSV]
    return pd.concat(
        [pd.read_csv(Path(output_dir) / f) for f in logs], ignore_index=True
    )


def main():
    tidy = build_anomaly_portfolios.load_anomaly_portfolios()
    comparison = pd.read_csv(OUTPUT_DIR / compare_kozak.COMPARISON_CSV)
    crsp = pd.read_parquet(DATA_DIR / clean_crsp.CLEAN_PARQUET)
    ff = pull_fama_french.load_ff_factors("monthly")
    french = pull_fama_french.load_french_deciles()
    french_bm = pull_fama_french.load_french_value_bm()
    panel = build_anomaly_portfolios.load_stock_panel(IDENTITY_ANOMALIES)
    panel = panel.assign(me_dec=characteristics.me_december(panel))

    checks = pd.DataFrame(
        market_checks(crsp, ff)
        + french_return_checks(tidy, french)
        + french_bm_checks(
            formation_bm_french_style(formation_members(panel, "value")),
            french_bm,
            compare_kozak.load_kozak_tidy("value"),
            tidy,
        )
        + identity_checks(panel, tidy)
        + french_rules_value_checks(panel, french, french_bm)
    )
    summary = anomaly_summary(tidy, comparison, characteristics.load_anomaly_map())

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(
        checks,
        CHECKS_NAME,
        "Data validation checks over 1974-2017. Thresholds were fixed before the "
        "checks were run; rows marked context or diagnostic have none (the "
        "diagnostic rows were added after the first run).",
        float_format="{:.4f}",
    )
    write_table(
        summary.drop(columns="known_failure"),
        SUMMARY_NAME,
        "The 50 anomalies: how each is built, its coverage and its match with "
        "Kozak's deciles over 1974-2017.",
    )
    summary.to_csv(OUTPUT_DIR / f"{SUMMARY_NAME}.csv", index=False)
    filter_counts().to_csv(OUTPUT_DIR / FILTERS_CSV, index=False)
    figure(summary, coverage_by_month(tidy), OUTPUT_DIR / FIGURE_NAME)
    text = caption(summary, checks)
    (OUTPUT_DIR / f"{FIGURE_NAME}_caption.txt").write_text(text, encoding="utf-8")
    with pd.option_context("display.width", 200, "display.max_colwidth", 60):
        print(checks.to_string(index=False))
    print(text)


if __name__ == "__main__":
    main()
