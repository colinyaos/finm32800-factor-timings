"""Figure 2 of Haddad, Kozak and Santosh (2020): the conditional variance of the SDF.

Two monthly series, 1974-01 to 2017-12, as ``table8.py`` builds them (the
same series Table 8 regresses on the macro variables):

- **Factor timing** (solid): the paper's estimate, the market and PC1-PC5
  forecast by their own bm, in sample; Table 7's series.
- **Market timing** (dashed): the PCs' expected returns at their means, the
  market's forecast by the seven predictors of Table 8's note
  (``table8.MARKET_TIMING_PREDICTORS``).

Both are ``12 * w_t' Sigma w_t``, annualized, with Table 7's Sigma. NBER
recession months (FRED ``USREC``, ``macro.recessions``) are shaded: the
variance in row m is the conditional variance for month m, so it is shaded
when month m is a recession month (not lagged, unlike the predictors).

The layout follows the paper's figure, one panel per source (Kozak's
deciles, our build) with a shared vertical scale, in ``figure1.py``'s style.
The paper reads the figure as: the variance "averages 4.9 during recessions
while only being 2.7 during expansions", and the market timing SDF's is
"much less volatile" (SD 0.29 against 2.17);
``replication_targets.figure2_checks`` tests both claims for each source.

Outputs, in ``OUTPUT_DIR``:

- ``figure2.csv``: the plotted numbers, one row per source and month
  (``source | date | ft | mt | recession``);
- ``figure2.png`` / ``.pdf`` and ``figure2_caption.txt``: the figure and its
  takeaway.
"""

import numpy as np
import pandas as pd

import macro
import preprocessing
import replication_targets
import table8
import timing
from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")

FIGURE2_NAME = "figure2"
SOURCE_LABELS = {"kozak": "Kozak's deciles", "ours": "Our build"}
COLUMNS = ["ft", "mt", "recession"]
# validate_data.figure's palette, as in figure1.py
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#1f1f1f", "#6b6b6b", "#e6e6e6"
RECESSION_SHADE = "#d9d9d9"
MARGIN = 0.05  # headroom above the highest line, as a share of the range


def figure2_table(inputs, macro_df):
    """The two SDF variance series and the recession indicator, one row a month."""
    X = table8.table8_variables(macro_df, inputs.dates)
    returns, predictors = inputs.factors(timing.N_FACTORS)
    variances = table8.sdf_variances(returns, predictors, inputs.first_half, X)
    variances["recession"] = macro.recessions(macro_df, inputs.dates)
    if variances["recession"].isna().any():
        raise ValueError("the recession indicator is missing in the sample")
    return variances[COLUMNS].rename_axis("date")


def recession_spans(recession):
    """``(start, end)`` of each run of recession months; ``end`` is the first
    day after the run's last month, so a span covers whole months."""
    flags = recession.astype(bool)
    starts = flags & ~flags.shift(1, fill_value=False)
    ends = flags & ~flags.shift(-1, fill_value=False)
    return [
        (start, end + pd.DateOffset(months=1))
        for start, end in zip(flags.index[starts], flags.index[ends])
    ]


def long_table(tables):
    """The per-source tables stacked: ``source | date | ft | mt | recession``."""
    return pd.concat(tables, names=["source"]).reset_index()


def figure(tables, path):
    """One panel per source: both variance series, recessions shaded."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    both = pd.concat(tables.values())
    hi = (1 + MARGIN) * both[["ft", "mt"]].max().max()

    fig, axes = plt.subplots(len(tables), 1, figsize=(13, 4.2 * len(tables)))
    axes = np.atleast_1d(axes)
    for letter, ax, (source, df) in zip("ABCD", axes, tables.items()):
        for i, (start, end) in enumerate(recession_spans(df["recession"])):
            label = "NBER recession" if i == 0 else None
            ax.axvspan(start, end, color=RECESSION_SHADE, linewidth=0, label=label)
        ax.plot(df.index, df["ft"], color=BLUE, linewidth=1.2, label="Factor timing")
        ax.plot(
            df.index, df["mt"], color=ORANGE, linewidth=1.2, linestyle="--",
            label="Market timing (macro predictors)",
        )  # fmt: skip
        ax.set_xlim(df.index[0], df.index[-1] + pd.DateOffset(months=1))
        ax.set_ylim(0, hi)
        ax.set_ylabel("Conditional SDF variance", color=INK, fontsize=9)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        title = f"{letter}. {SOURCE_LABELS.get(source, source)}"
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.legend(loc="upper right", frameon=False, fontsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(MUTED)
        ax.tick_params(colors=MUTED, labelsize=8)
    fig.tight_layout()
    fig.savefig(path.with_suffix(".png"), dpi=200)
    fig.savefig(path.with_suffix(".pdf"))
    plt.close(fig)


def summary(df):
    """Factor timing's mean in recessions and expansions, and both SDs."""
    in_recession = df["recession"].astype(bool)
    return {
        "ft_recession_mean": df.loc[in_recession, "ft"].mean(),
        "ft_expansion_mean": df.loc[~in_recession, "ft"].mean(),
        "ft_sd": df["ft"].std(),
        "mt_sd": df["mt"].std(),
    }


def caption(tables, checks):
    """The figure's takeaway, every number read from the results."""
    paper = replication_targets.PAPER_FIGURE2
    parts = []
    for source, df in tables.items():
        s = summary(df)
        parts.append(
            f"{SOURCE_LABELS[source]}: factor timing averages "
            f"{s['ft_recession_mean']:.2f} in recessions and "
            f"{s['ft_expansion_mean']:.2f} in expansions; SD {s['ft_sd']:.2f} "
            f"against {s['mt_sd']:.2f} for market timing"
        )
    passed = checks["passes"].sum()
    claim = (
        "as in the paper, the SDF's variance is higher in recessions and timing the "
        "factors makes it far more volatile than timing the market"
        if passed == len(checks)
        else "only part of the paper's reading holds: "
        + "; ".join(
            f"{row.check} ({row.source}) fails"
            for row in checks[~checks["passes"]].itertuples()
        )
    )
    return (
        f"Takeaway: {claim}. {'; '.join(parts)} (paper: "
        f"{paper['ft_recession_mean']} and {paper['ft_expansion_mean']}; SD "
        f"{paper['ft_sd']} against {paper['mt_sd']}; {passed} of {len(checks)} "
        "checks pass). "
        "Lines: the annualized conditional variance of the SDF, 12 w_t' Sigma w_t, "
        "each month from 1974-01 to 2017-12, in sample. Solid: factor timing (the "
        "market and PC1-PC5 forecast by their own bm). Dashed: market timing (the "
        "PCs' expected returns constant, the market's forecast by D/P, market "
        "volatility, term spread, corporate spread, cay, GDP growth and sentiment). "
        "Shaded: NBER recession months. Panel A uses Kozak's deciles, panel B our "
        "CRSP/Compustat build."
    )


def main():
    macro_df = macro.load_macro()
    tables, checks = {}, []
    for source in preprocessing.SOURCES[::-1]:  # kozak first
        df = figure2_table(preprocessing.build_inputs(source), macro_df)
        tables[source] = df
        result = replication_targets.figure2_checks(df, df["recession"], source)
        checks.append(result.assign(source=source))
    checks = pd.concat(checks, ignore_index=True)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    long_table(tables).to_csv(
        OUTPUT_DIR / f"{FIGURE2_NAME}.csv", index=False, float_format="%.4f"
    )
    figure(tables, OUTPUT_DIR / FIGURE2_NAME)
    text = caption(tables, checks)
    (OUTPUT_DIR / f"{FIGURE2_NAME}_caption.txt").write_text(text, encoding="utf-8")
    with pd.option_context("display.width", 120):
        print(pd.DataFrame({s: summary(df) for s, df in tables.items()}).round(2))
        print()
        print(checks.round(2).to_string(index=False))
    print(text)


if __name__ == "__main__":
    main()
