"""Figure 1 of Haddad, Kozak and Santosh (2020): every PC on its own bm.

For the excess market return (on the log market bm) and each of the 50
anomaly PCs (on the PC's own bm, ``preprocessing.py``), over 1974-01 to
2017-12, the in-sample R2 and the out-of-sample R2 on 1996-2017 from
first-half coefficients, computed exactly as in Table 2
(``table2.regression_stats``), and each PC's share of the first-half
variance (Table 1's ``variance_explained``).

The layout follows the paper's figure: grouped bars, IS and OOS, for MKT
and PC1-PC50 on the left axis, the variance share as a dotted gray line on
the right axis. One panel per source (Kozak's deciles, our build). Units
depart from the paper's in one way: both axes are in percent (the paper's
are fractions), as in our tables.

The paper reads the figure as "only large PCs are strongly predictable",
the reason it times only PC1-PC5; ``replication_targets.figure1_checks``
tests that claim for each source.

A third panel is the update: our build again to ``UPDATE_END``, same method
and split (in sample 1974-2025, out of sample 1996-2025), checked at the
"ours" level for information, not as a target.

Outputs, in ``OUTPUT_DIR``:

- ``figure1.csv``: the plotted numbers, one row per source and series
  (``source | series | r2 | oos_r2 | variance_share``, in %);
- ``figure1.png`` / ``.pdf`` and ``figure1_caption.txt``: the figure and
  its takeaway.
"""

import numpy as np
import pandas as pd

import preprocessing
import replication_targets
import table2
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

FIGURE1_NAME = "figure1"
SOURCE_LABELS = {
    "kozak": "Kozak's deciles",
    "ours": "Our build",
    "update": "Our build, to 2025",
}
COLUMNS = ["r2", "oos_r2", "variance_share"]
TOP = replication_targets.FIGURE1_TOP_PCS
# validate_data.figure's palette
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#e6e6e6"
SHARE_LINE = "#a8a8a8"  # lighter than MUTED, so the line stays behind the bars
MARGIN = 0.05  # headroom around the bars, as a share of their range


def figure1_table(inputs):
    """IS R2, OOS R2 and variance share (%) of MKT and every PC, one row each.

    The market has no variance share (it is not one of the PCs): NaN.
    """
    returns, predictors = inputs.factors(len(inputs.pc_ret.columns))
    stats = table2.regression_stats(returns, predictors, inputs.first_half).T
    stats["variance_share"] = inputs.variance_explained
    return stats[COLUMNS].astype(float).rename_axis("series")


def long_table(tables):
    """The per-source tables stacked: ``source | series | r2 | oos_r2 | ...``."""
    return pd.concat(tables, names=["source"]).reset_index()


def figure(tables, path):
    """One panel per source: IS and OOS R2 bars, variance share on the right.

    Both panels share their scales: the R2 axis spans every source's bars and
    the variance-share axis every source's largest share, its zero on the R2
    zero line, as in the paper.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    both = pd.concat(tables.values())
    lo = min(both[["r2", "oos_r2"]].min().min(), 0)
    hi = both[["r2", "oos_r2"]].max().max()
    pad = MARGIN * (hi - lo)
    lo, hi = lo - pad, hi + pad
    top = (1 + MARGIN) * both["variance_share"].max()

    fig, axes = plt.subplots(len(tables), 1, figsize=(13, 4.2 * len(tables)))
    axes = np.atleast_1d(axes)
    for letter, ax, (source, df) in zip("ABCD", axes, tables.items()):
        x = np.arange(len(df))
        width = 0.4
        ax.bar(x - width / 2, df["r2"], width, color=BLUE, label="IS R2")
        ax.bar(x + width / 2, df["oos_r2"], width, color=ORANGE, label="OOS R2")
        ax.axhline(0, color=MUTED, linewidth=0.8)
        ax.set_xticks(x, df.index, rotation=90, fontsize=7, color=INK)
        ax.set_xlim(-0.8, len(df) - 0.2)
        ax.set_ylim(lo, hi)
        ax.set_ylabel("R2 (%)", color=INK, fontsize=9)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        title = f"{letter}. {SOURCE_LABELS.get(source, source)}"
        ax.set_title(title, loc="left", fontsize=10, color=INK)

        ax2 = ax.twinx()
        ax2.plot(
            x, df["variance_share"], color=SHARE_LINE, linestyle=":", linewidth=1.2,
            label="Variance share (right)",
        )  # fmt: skip
        # zero on the R2 zero line; no negative shares on the axis
        ax2.set_ylim(top * lo / hi, top)
        ax2.set_yticks([t for t in ax2.get_yticks() if 0 <= t <= top])
        ax2.set_ylabel("Share of variance (%)", color=INK, fontsize=9)

        handles = [h for a in (ax, ax2) for h in a.get_legend_handles_labels()[0]]
        ax.legend(handles=handles, loc="upper right", frameon=False, fontsize=8)
        for a in (ax, ax2):
            a.spines["top"].set_visible(False)
            for side in ("left", "bottom", "right"):
                a.spines[side].set_color(MUTED)
            a.tick_params(colors=MUTED, labelsize=8)
        ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=200)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)


def top_and_rest_means(df):
    """Mean IS and OOS R2 of PC1-PC{TOP} and of the other PCs: ``(top, rest)``."""
    r2 = df.loc[df.index.str.startswith("PC"), ["r2", "oos_r2"]]
    return r2.iloc[:TOP].mean(), r2.iloc[TOP:].mean()


def caption(tables, checks):
    """The figure's takeaway, every number read from the results.

    The takeaway rests on the replication's checks; the update's (source
    ``"update"``) are reported for information, not as targets.
    """
    is_update = checks["source"] == "update"
    targets, update = checks[~is_update], checks[is_update]
    parts = []
    for source, df in tables.items():
        top, rest = top_and_rest_means(df)
        n = (df.index.str.startswith("PC")).sum()
        parts.append(
            f"{SOURCE_LABELS[source]}: PC1-PC{TOP} average {top['r2']:.2f}% IS and "
            f"{top['oos_r2']:.2f}% OOS, PC{TOP + 1}-PC{n} {rest['r2']:.2f}% and "
            f"{rest['oos_r2']:.2f}%"
        )
    passed = targets["passes"].sum()
    claim = (
        "as in the paper, predictability by own bm is concentrated in the largest PCs"
        if passed == len(targets)
        else "unlike the paper, predictability by own bm is not concentrated in the "
        "largest PCs for every source"
    )
    text = (
        f"Takeaway: {claim}. {'; '.join(parts)} ({passed} of {len(targets)} checks "
        "pass). "
        "Bars: in-sample (blue) and out-of-sample (orange) monthly R2, in percent, "
        "of the excess market return on the log market bm and of each anomaly PC on "
        "its own bm, 1974-01 to 2017-12; OOS R2 on 1996-2017 from coefficients "
        "fitted on 1974-1995. Dotted line (right axis): each PC's share of the "
        "first-half variance of the 50 anomalies, in percent. Panel A uses Kozak's "
        "deciles, panel B our CRSP/Compustat build."
    )
    if "update" in tables:
        text += (
            " Panel C, the update: our build, same method and split, 1974-01 to "
            f"{UPDATE_END:%Y-%m}, OOS R2 on 1996-{UPDATE_END:%Y}. Its checks, for "
            f"information: {update['passes'].sum()} of {len(update)} hold."
        )
    return text


def main():
    tables, checks = {}, []
    for source in preprocessing.SOURCES[::-1]:  # kozak first
        tables[source] = figure1_table(preprocessing.build_inputs(source))
        result = replication_targets.figure1_checks(tables[source], level=source)
        checks.append(result.assign(source=source))
    # the update: our build to UPDATE_END, same method and split (checked at
    # the "ours" level for information, not as a target)
    tables["update"] = figure1_table(preprocessing.build_inputs("ours", end=UPDATE_END))
    result = replication_targets.figure1_checks(tables["update"], level="ours")
    checks.append(result.assign(source="update"))
    checks = pd.concat(checks, ignore_index=True)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    long_table(tables).to_csv(
        OUTPUT_DIR / f"{FIGURE1_NAME}.csv", index=False, float_format="%.4f"
    )
    figure(tables, OUTPUT_DIR / FIGURE1_NAME)
    text = caption(tables, checks)
    (OUTPUT_DIR / f"{FIGURE1_NAME}_caption.txt").write_text(text, encoding="utf-8")
    with pd.option_context("display.width", 120):
        print(long_table(tables).round(2).to_string(index=False))
        print()
        print(checks.round(2).to_string(index=False))
    print(text)


if __name__ == "__main__":
    main()
