"""Tables and figures of the extension: factor timing under constraints.

Reads the outputs of ``constrained_timing.py`` and ``timing_bootstrap.py``
and writes, in ``OUTPUT_DIR``:

- ``extension_ir.tex``: Sharpe ratios and the information ratio of factor
  timing over factor investing, by constraint, in the paper's sample (both
  sources) and after publication (the published model held fixed);
- ``extension_real_time.tex``: the information ratio before and after 2018
  when the model is re-estimated each January, and its change;
- ``extension_ir.png``/``.pdf``: the first table as a figure, with 95%
  bootstrap intervals;
- ``extension_real_time.png``/``.pdf``: cumulative returns of factor
  investing and factor timing under each constraint, 1996-2025;
- ``extension_predictors.png``/``.pdf``: how far each predictor moved from
  its 1974-2017 range after 2018;
- ``extension_allocations.png``/``.pdf``: what each constraint changes in
  the factor timing portfolio: its size over time, its mix of anomalies, and
  what C3 holds instead of short positions;
- ``extension_captions.json``: every table's and figure's caption, each
  claim computed here from the results.
"""

import json

import numpy as np
import pandas as pd

import constrained_timing as ct
import preprocessing
import timing
import timing_bootstrap as tb
from settings import PUBLICATION_DATE, UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

CONSTRAINT_LABELS = {
    "none": "C0 None",
    "leverage": "C1 Gross exposure at most 2",
    "vol_target": "C2 Volatility fixed at 10%",
    "no_short_legs": "C3 No stock shorted",
    "legs_unconstrained": "C3's assets, unconstrained",
}
# (design, source, period) of each column block of extension_ir
SAMPLES = {
    "kozak_oos": ("oos", "kozak", "1996-2017"),
    "ours_oos": ("oos", "ours", "1996-2017"),
    "ours_post": ("post_published", "ours", "2018-2025"),
}
SAMPLE_LABELS = {
    "kozak_oos": "Paper's sample, Kozak's deciles, 1996-2017",
    "ours_oos": "Paper's sample, our build, 1996-2017",
    "ours_post": "After publication, our build, 2018-2025",
}
FOCUS = "factor_timing"
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
SERIES = ("#257de0", "#f47230", "#00b894")  # categorical slots 1-3
# one color per constraint, in every panel (C0, C1, C2, C3)
CONSTRAINT_COLORS = {
    "none": "#257de0",
    "leverage": "#f47230",
    "vol_target": "#00b894",
    "no_short_legs": "#f2a600",
}
ALLOCATION_RUN = ("real_time", "ours", "1996-2025")  # spans publication
TOP_POSITIONS = 12
MARKERS = ("o", "s", "^")


########################################################################################
## Loading
########################################################################################


def load_results(output_dir=OUTPUT_DIR):
    stats = pd.read_csv(output_dir / f"{ct.RESULTS_NAME}.csv")
    boot = pd.read_csv(output_dir / f"{tb.BOOTSTRAP_NAME}.csv")
    monthly = pd.read_parquet(output_dir / f"{ct.RESULTS_NAME}_monthly.parquet")
    weights = pd.read_parquet(output_dir / f"{ct.RESULTS_NAME}_allocations.parquet")
    return stats, boot, monthly, weights


def pick(table, design, source, period, **where):
    rows = table[
        (table["design"] == design)
        & (table["source"] == source)
        & (table["period"] == period)
    ]
    for column, value in where.items():
        rows = rows[rows[column] == value]
    return rows


def ci_text(row):
    if np.isnan(row["estimate"]):
        return "--"
    return f"{row['estimate']:.2f} [{row['lower']:.2f}, {row['upper']:.2f}]"


########################################################################################
## Tables
########################################################################################


def ir_table(stats, boot, strategy=FOCUS):
    """By constraint: Sharpe of factor investing and of ``strategy``, and its
    information ratio over factor investing with its 95% interval, for each
    of ``SAMPLES``."""
    blocks = {}
    for key, (design, source, period) in SAMPLES.items():
        s = pick(stats, design, source, period).set_index(["constraint", "strategy"])
        b = pick(boot, design, source, period, statistic="ir", strategy=strategy)
        b = b.set_index("constraint")
        blocks[SAMPLE_LABELS[key]] = pd.DataFrame(
            {
                "FI Sharpe": s.xs(timing.STRATEGIES[0], level="strategy")["sharpe"]
                .round(2)
                .map("{:.2f}".format),
                "FT Sharpe": s.xs(strategy, level="strategy")["sharpe"]
                .round(2)
                .map("{:.2f}".format),
                "FT inf. ratio [95% CI]": b.apply(ci_text, axis=1),
            }
        ).reindex(list(CONSTRAINT_LABELS))
    table = pd.concat(blocks, axis=1)
    return table.rename(index=CONSTRAINT_LABELS)


def real_time_table(stats, boot, strategy=FOCUS):
    """Re-estimated each January: the information ratio of ``strategy`` over
    factor investing before and after 2018, its change, and the change
    relative to the unconstrained portfolio's (our build); and the same
    procedure on Kozak's deciles, 1996-2017."""
    ours = pick(boot, "real_time", "ours", "1996-2025", strategy=strategy)
    columns = {}
    for period in ("1996-2017", "2018-2025"):
        b = pick(boot, "real_time", "ours", period, strategy=strategy, statistic="ir")
        columns[f"Inf. ratio {period}"] = b.set_index("constraint").apply(
            ci_text, axis=1
        )
    for statistic, label in (
        ("ir_post_minus_pre", "Change after 2018"),
        ("decay_minus_none", "Change minus C0's"),
    ):
        b = ours[ours["statistic"] == statistic].set_index("constraint")
        columns[label] = b.apply(ci_text, axis=1)
    k = pick(boot, "real_time", "kozak", "1996-2017", strategy=strategy, statistic="ir")
    columns["Kozak's deciles 1996-2017"] = k.set_index("constraint").apply(
        ci_text, axis=1
    )
    table = pd.DataFrame(columns).reindex(list(CONSTRAINT_LABELS)).fillna("--")
    return table.rename(index=CONSTRAINT_LABELS)


def write_tex(table, name, caption, output_dir=OUTPUT_DIR):
    latex = table.to_latex(
        caption=caption,
        label=f"tab:{name}",
        position="htbp",
        escape=True,
        multicolumn_format="c",
    )
    (output_dir / f"{name}.tex").write_text(latex, encoding="utf-8")


########################################################################################
## Figures
########################################################################################


def plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot

    return matplotlib.pyplot


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_axisbelow(True)


def save(fig, name, output_dir=OUTPUT_DIR):
    fig.savefig(output_dir / f"{name}.png", dpi=200)
    fig.savefig(output_dir / f"{name}.pdf")
    plt().close(fig)


def ir_figure(boot, strategy=FOCUS, name="extension_ir"):
    """Dot and whisker: the information ratio by constraint and sample."""
    pyplot = plt()
    constraints = list(CONSTRAINT_LABELS)
    fig, ax = pyplot.subplots(figsize=(8, 5.2))
    offsets = (-0.24, 0.0, 0.24)
    for (key, (design, source, period)), color, marker, dy in zip(
        SAMPLES.items(), SERIES, MARKERS, offsets, strict=True
    ):
        b = pick(boot, design, source, period, statistic="ir", strategy=strategy)
        b = b.set_index("constraint").reindex(constraints)
        y = np.arange(len(constraints)) + dy
        ax.hlines(y, b["lower"], b["upper"], color=color, linewidth=2)
        ax.scatter(
            b["estimate"], y, s=48, color=color, marker=marker, zorder=3,
            edgecolor="white", linewidth=1.5, label=SAMPLE_LABELS[key],
        )  # fmt: skip
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(range(len(constraints)), [CONSTRAINT_LABELS[c] for c in constraints])
    ax.tick_params(axis="y", labelcolor=INK, labelsize=9)
    ax.invert_yaxis()
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel(
        "Information ratio of factor timing over factor investing (95% interval)",
        color=INK,
        fontsize=9,
    )
    ax.legend(
        loc="lower center", bbox_to_anchor=(0.4, 1.0), ncol=1, frameon=False,
        fontsize=8,
    )  # fmt: skip
    style(ax)
    ax.tick_params(axis="y", colors=INK)
    fig.tight_layout()
    save(fig, name)


def scaled_cumulative(r, vol=ct.VOL_TARGET):
    """Cumulative return in percent, ``r`` scaled to ``vol`` over its span."""
    scaled = r * (vol / np.sqrt(timing.MONTHS_PER_YEAR)) / r.std()
    return 100 * scaled.cumsum()


def real_time_figure(monthly, name="extension_real_time"):
    """Small multiples: cumulative returns of factor investing and factor
    timing under each constraint, re-estimated each January, our build."""
    pyplot = plt()
    run = ct.main_runs(monthly)
    run = run[(run["design"] == "real_time") & (run["source"] == "ours")]
    constraints = list(CONSTRAINT_LABELS)
    ncols = 3
    nrows = -(-len(constraints) // ncols)
    fig, axes = pyplot.subplots(
        nrows, ncols, figsize=(11, 3.1 * nrows), sharex=True, sharey=True
    )
    publication = pd.Timestamp(PUBLICATION_DATE)
    pairs = (("factor_investing", "Factor investing"), (FOCUS, "Factor timing"))
    for ax, constraint in zip(axes.flat, constraints, strict=False):
        part = run[run["constraint"] == constraint]
        wide = part.pivot(index="month", columns="strategy", values="ret")
        for (strategy, label), color in zip(pairs, SERIES, strict=False):
            line = scaled_cumulative(wide[strategy])
            ax.plot(line.index, line.values, color=color, linewidth=2, label=label)
        ax.axvline(publication, color=MUTED, linestyle="--", linewidth=1)
        ax.set_title(CONSTRAINT_LABELS[constraint], loc="left", fontsize=9, color=INK)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        style(ax)
    first = axes.flat[0]
    first.text(
        publication, first.get_ylim()[1], " 2018", color=MUTED, fontsize=8, va="top"
    )
    for ax in axes[:, 0]:
        ax.set_ylabel("Cumulative return, %", color=INK, fontsize=9)
    handles, labels = first.get_legend_handles_labels()
    spare = axes.flat[len(constraints) :]
    for ax in spare:
        ax.set_visible(False)
    for i in range(len(constraints) - ncols, len(axes.flat) - ncols):
        axes.flat[i].tick_params(labelbottom=True)  # above an empty panel
    if len(spare):  # the legend in the first empty panel
        spare[0].set_visible(True)
        spare[0].axis("off")
        spare[0].legend(handles, labels, loc="center", frameon=False, fontsize=9)
        fig.tight_layout()
    else:
        fig.legend(
            handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=9
        )
        fig.tight_layout(rect=(0, 0, 1, 0.95))
    save(fig, name)


def allocation_frames(monthly, weights, run=ALLOCATION_RUN, strategy=FOCUS):
    """The three pieces of the allocation figure, for ``strategy`` in ``run``.

    Returns ``(gross, mix, legs)``: monthly gross exposure by constraint; the
    signed share of gross exposure (positive: held in the documented
    direction) of the ``TOP_POSITIONS`` largest anomaly positions under C0,
    under C0, C1 and C2; and C3's average weight on the market, the long
    legs (decile 10) and the short legs (decile 1), all held long.
    """
    design, source, period = run
    m = ct.main_runs(monthly)
    m = m[(m["design"] == design) & (m["source"] == source)]
    m = m[m["strategy"] == strategy]
    gross = m.pivot(index="month", columns="constraint", values="gross")
    gross = gross[[c for c in CONSTRAINT_COLORS if c in gross.columns]]

    w = pick(weights, design, source, period, strategy=strategy)
    signed = w.assign(signed_share=np.sign(w["mean_weight"]) * w["mean_share_of_gross"])
    factor_space = ["none", "leverage", "vol_target"]
    mix = signed[signed["constraint"].isin(factor_space)].pivot(
        index="asset", columns="constraint", values="signed_share"
    )[factor_space]
    mix = mix.drop(index=timing.MARKET)
    mix = mix.loc[mix["none"].abs().sort_values(ascending=False).index]
    mix = mix.head(TOP_POSITIONS)

    c3 = w[w["constraint"] == "no_short_legs"].set_index("asset")["mean_weight"]
    legs = pd.Series(
        {
            "Market": c3[timing.MARKET],
            "Long legs (decile 10)": c3[c3.index.str.endswith("_p10")].sum(),
            "Short legs (decile 1)": c3[c3.index.str.endswith("_p1")].sum(),
        }
    )
    return gross, mix, legs


def allocation_figure(gross, mix, legs, name="extension_allocations"):
    pyplot = plt()
    fig = pyplot.figure(figsize=(11, 8))
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.25], width_ratios=[1.4, 1])
    publication = pd.Timestamp(PUBLICATION_DATE)

    ax = fig.add_subplot(grid[0, :])
    for constraint in gross.columns:
        ax.plot(
            gross.index, gross[constraint], linewidth=2,
            color=CONSTRAINT_COLORS[constraint],
            label=CONSTRAINT_LABELS[constraint],
        )  # fmt: skip
    ax.axvline(publication, color=MUTED, linestyle="--", linewidth=1)
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"])
    ax.set_ylabel("Gross exposure, x capital", color=INK, fontsize=9)
    ax.set_title(
        "A. How big: gross exposure each month", loc="left", fontsize=10, color=INK
    )
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.legend(loc="lower center", ncol=4, frameon=False, fontsize=8)
    style(ax)

    ax = fig.add_subplot(grid[1, 0])
    y = np.arange(len(mix))
    for (constraint, marker), dy in zip(
        (("none", "o"), ("leverage", "s"), ("vol_target", "^")),
        (-0.22, 0.0, 0.22),
        strict=True,
    ):
        ax.scatter(
            100 * mix[constraint], y + dy, s=40, marker=marker, zorder=3,
            color=CONSTRAINT_COLORS[constraint], edgecolor="white", linewidth=1,
            label=CONSTRAINT_LABELS[constraint],
        )  # fmt: skip
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(y, mix.index)
    ax.invert_yaxis()
    ax.set_xlabel(
        "Share of gross exposure, % (negative: against the documented direction)",
        color=INK,
        fontsize=8,
    )
    ax.set_title(
        "B. What: the largest anomaly positions", loc="left", fontsize=10, color=INK
    )
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    style(ax)
    ax.tick_params(axis="y", colors=INK)

    ax = fig.add_subplot(grid[1, 1])
    ax.barh(
        range(len(legs)), legs.to_numpy(), height=0.5,
        color=CONSTRAINT_COLORS["no_short_legs"],
    )  # fmt: skip
    for i, value in enumerate(legs):
        ax.text(
            value, i, f" {value:.1f} ", color=INK, fontsize=8, va="center",
            ha="left" if value >= 0 else "right",
        )  # fmt: skip
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(range(len(legs)), legs.index)
    ax.invert_yaxis()
    ax.set_xlabel("Average weight, x capital", color=INK, fontsize=9)
    ax.set_title("C. What C3 holds instead", loc="left", fontsize=10, color=INK)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    style(ax)
    ax.tick_params(axis="y", colors=INK)
    low, high = ax.get_xlim()
    ax.set_xlim(low * 1.3, high * 1.3)

    fig.tight_layout()
    save(fig, name)


def allocation_caption(gross, mix, weights, legs, run=ALLOCATION_RUN):
    design, source, period = run
    w = pick(weights, design, source, period, strategy=FOCUS)
    share = w.pivot_table(
        index="asset", columns="constraint", values="mean_share_of_gross"
    )
    corr = {c: share["none"].corr(share[c]) for c in ("leverage", "vol_target")}
    c0 = gross["none"]
    c3_market_share = share.loc[timing.MARKET, "no_short_legs"]
    return (
        f"What the constraints change in the factor timing portfolio "
        f"(re-estimated each January, our build, {period}). Unconstrained, "
        f"its gross exposure ranges from {c0.min():.1f} to {c0.max():.1f} times "
        f"capital. C1 holds it at {gross['leverage'].median():.0f} and C2 fixes "
        f"its volatility, but neither changes the mix: the correlation of each "
        f"asset's share of gross exposure with C0's is "
        f"{corr['leverage']:.2f} under C1 and {corr['vol_target']:.2f} under C2. "
        f"Both remove the month-to-month sizing and keep the rotation. C3 "
        f"shorts no stock: it holds both legs of the anomalies long and sells "
        f"the market, on average {abs(legs['Market']):.1f} times capital and "
        f"{c3_market_share:.0%} of its gross exposure. Shares of gross count an "
        f"anomaly position twice (a long and a short leg)."
    )


def predictor_drift(inputs, before=PUBLICATION_DATE):
    """Each predictor of the published model (the bm of MKT and PC1-PC5, PCs
    from 1974-1995) in standard deviations from its mean over the months
    before ``before``, the window its forecasts were fitted on."""
    _, predictors = inputs.factors(ct.N_FACTORS)
    window = predictors[predictors.index < pd.Timestamp(before)]
    return (predictors - window.mean()) / window.std()


def predictor_figure(drift, name="extension_predictors"):
    pyplot = plt()
    fig, axes = pyplot.subplots(2, 3, figsize=(11, 5.6), sharex=True, sharey=True)
    publication = pd.Timestamp(PUBLICATION_DATE)
    for ax, column in zip(axes.flat, drift.columns, strict=True):
        ax.axhspan(-2, 2, color=GRID, zorder=0)
        ax.plot(drift.index, drift[column], color=SERIES[0], linewidth=1.5)
        ax.axvline(publication, color=MUTED, linestyle="--", linewidth=1)
        label = "Market" if column == timing.MARKET else column
        ax.set_title(f"{label} bm", loc="left", fontsize=9, color=INK)
        style(ax)
    for ax in axes[:, 0]:
        ax.set_ylabel("SDs from 1974-2017 mean", color=INK, fontsize=9)
    axes.flat[0].text(
        drift.index[0], 2, " within 2 SDs", color=MUTED, fontsize=8, va="bottom"
    )
    fig.tight_layout()
    save(fig, name)


########################################################################################
## Captions: every claim read from the results
########################################################################################


def captions(stats, boot, drift):
    def ir(design, source, period, constraint, strategy=FOCUS):
        b = pick(boot, design, source, period, statistic="ir", strategy=strategy)
        return b.set_index("constraint").loc[constraint]

    kozak = {c: ir(*SAMPLES["kozak_oos"], c) for c in CONSTRAINT_LABELS}
    post = {c: ir(*SAMPLES["ours_post"], c) for c in CONSTRAINT_LABELS}
    base = kozak["none"]["estimate"]
    raised = [
        CONSTRAINT_LABELS[c].split()[0]
        for c in ("leverage", "vol_target", "no_short_legs")
        if kozak[c]["estimate"] > base
    ]
    imposed = [c for c in CONSTRAINT_LABELS if c != "legs_unconstrained"]
    negative = [c for c in imposed if post[c]["estimate"] < 0]
    positive = [CONSTRAINT_LABELS[c].split()[0] for c in imposed if c not in negative]
    excluded = [
        CONSTRAINT_LABELS[c].split()[0] for c in imposed if post[c]["upper"] < 0
    ]
    raised_text = " and ".join(raised) if raised else "none of the constraints"
    sign_text = f"negative in {len(negative)} of {len(imposed)} cases"
    if positive:
        sign_text += f" (all but {' and '.join(positive)})"
    excluded_text = (
        f"its interval lies below zero for {' and '.join(excluded)}"
        if excluded
        else "no interval lies entirely below zero"
    )

    after = drift[drift.index >= pd.Timestamp(PUBLICATION_DATE)]
    outside = (after.abs() > 2).mean()
    most = outside.idxmax()

    common = (
        "Information ratio: annualized alpha over residual volatility of factor "
        "timing regressed on factor investing under the same constraint. 95% "
        "intervals: circular block bootstrap, 12-month blocks, 5,000 draws."
    )
    return {
        "extension_ir": (
            f"Factor timing under constraints. In the paper's sample on Kozak's "
            f"deciles, out of sample, {raised_text} raise timing's information "
            f"ratio above the unconstrained {base:.2f}. After publication (our "
            f"build, the published model held fixed), it is {sign_text}, and "
            f"{excluded_text}. " + common
        ),
        "extension_real_time": (
            "Re-estimated each January on every earlier month (our build; "
            "Kozak's deciles stop in 2017). Change after 2018: the 2018-2025 "
            "information ratio minus the 1996-2017 one, each period resampled "
            "on its own; change minus C0's: the same, relative to the "
            "unconstrained portfolio (above zero: the constraint held up "
            "better). Cumulative returns are scaled to 10% annual volatility "
            "over 1996-2025. " + common
        ),
        "extension_predictors": (
            f"Each predictor in standard deviations from its 1974-2017 mean "
            f"(our build). After 2018, {most} bm is more than 2 SDs away in "
            f"{outside[most]:.0%} of months; the shaded band is within 2 SDs. "
            f"Forecasts after publication extrapolate beyond the range the "
            f"model was fitted on."
        ),
    }


def main():
    stats, boot, monthly, weights = load_results()
    drift = predictor_drift(preprocessing.build_inputs("ours", end=UPDATE_END))
    gross, mix, legs = allocation_frames(monthly, weights)
    text = captions(stats, boot, drift)
    text["extension_allocations"] = allocation_caption(gross, mix, weights, legs)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = {
        "extension_ir": ir_table(stats, boot),
        "extension_real_time": real_time_table(stats, boot),
    }
    for name, table in tables.items():
        write_tex(table, name, text[name])
        table.to_csv(OUTPUT_DIR / f"{name}.csv")
    ir_figure(boot)
    real_time_figure(monthly)
    predictor_figure(drift)
    allocation_figure(gross, mix, legs)
    (OUTPUT_DIR / "extension_captions.json").write_text(
        json.dumps(text, indent=2), encoding="utf-8"
    )
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        for name, table in tables.items():
            print(f"\n== {name}\n{table.to_string()}")
    print(json.dumps(text, indent=2))


if __name__ == "__main__":
    main()
