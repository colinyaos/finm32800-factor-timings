# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Factor Timing: Results
#
# A walk through the pipeline's results in the order of the written report
# (`reports/report.pdf`): data validation, the replication of Haddad, Kozak and
# Santosh (2020) with its update to 2025, the extension to constrained
# portfolios, and the appendix tables.
#
# Nothing is computed here. Every table and figure is read from `_output/`,
# where the pipeline's tasks (`doit`) wrote it, so the notebook shows exactly
# what the report shows. Where a figure's script wrote a caption, it is printed
# under the figure; for each replication table, the line under its title counts
# the replication targets that pass (from `replication_summary.csv`).
#
# Sources in the replication tables:
#
# - **Paper**: the published numbers.
# - **Kozak's deciles**: the paper's method on the authors' own anomaly deciles.
# - **Our build**: the same method on deciles we build from CRSP and Compustat,
#   1974-2017.
# - **Our build, to 2025**: the update, the same method on our build to December 2025.

# %%
import json
import re

import pandas as pd
from IPython.display import Image, Markdown, display

from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")
pd.set_option("display.max_rows", 200)
pd.set_option("display.max_columns", 50)


def table(name, header=0, index_col=None):
    """A table as the pipeline wrote it: its CSV, read as text so every number
    keeps the decimals the pipeline chose, blanks shown as blanks."""
    df = pd.read_csv(
        OUTPUT_DIR / f"{name}.csv",
        header=header,
        index_col=index_col,
        dtype=str,
        keep_default_na=False,
    )
    if index_col is not None:
        df.index.name = None
    return df


def show(df, hide_index=True):
    """Display a table with the numbers right-aligned."""
    styler = df.style.set_properties(
        **{"text-align": "right", "padding": "2px 10px", "white-space": "nowrap"}
    ).set_table_styles(
        [{"selector": "th", "props": "padding: 2px 10px; white-space: nowrap;"}]
    )
    if hide_index:
        styler = styler.hide(axis="index")
    display(styler)


def figure(name, caption=None, width=900):
    """Display one of the pipeline's PNGs, with its caption under it."""
    display(Image(filename=OUTPUT_DIR / f"{name}.png", width=width))
    if caption:
        display(Markdown(f"*{caption}*"))


def bullets(text):
    """A caption as a bulleted list, one sentence per bullet."""
    sentences = re.split(r"(?<=\.)\s+(?=[A-Z])", text.strip())
    return "\n".join(f"- {sentence}" for sentence in sentences)


def caption_file(name):
    """The caption a figure's script wrote beside it."""
    return (OUTPUT_DIR / f"{name}_caption.txt").read_text().strip()


SUMMARY = pd.read_csv(OUTPUT_DIR / "replication_summary.csv")
SOURCE_NAMES = {"kozak": "Kozak's deciles", "ours": "Our build"}


def checks(table_name):
    """How many of a table's replication targets pass, by source."""
    rows = SUMMARY[SUMMARY["table"] == table_name]
    if rows.empty:
        return
    parts = []
    for source, group in rows.groupby("source", sort=False):
        passed = group["passes"].astype(bool)
        known = group["known_failure"].astype(bool) & ~passed
        note = f", {known.sum()} known failure(s)" if known.any() else ""
        name = SOURCE_NAMES.get(source, source)
        parts.append(f"{name}: {passed.sum()} of {len(group)} pass{note}")
    display(Markdown(f"**Replication targets.** {'; '.join(parts)}."))


EXTENSION_CAPTIONS = json.loads((OUTPUT_DIR / "extension_captions.json").read_text())

# %% [markdown]
# ## 1. Data Validation
#
# Before any table is replicated, the data are checked: the CRSP market against
# the Fama-French market factor, our anomaly deciles against Kenneth French's
# and against Kozak's, coverage, and gaps.
#
# ### Table V1: Validation checks


# %%
def six_decimals(value):
    """A number to 6 decimal places; text (a range, a blank) as it is."""
    try:
        return f"{float(value):.4f}"
    except ValueError:
        return value


validation_checks = table("validation_checks")
validation_checks["value"] = validation_checks["value"].map(six_decimals)
show(validation_checks)

# %% [markdown]
# ### Table V2: Rows removed by each cleaning filter

# %%
show(table("filter_counts"))

# %% [markdown]
# ### Figure V1: Our anomaly portfolios against Kozak's

# %%
figure("validation_figure", caption_file("validation_figure"))

# %% [markdown]
# ## 2. Results
#
# ### 2.1 The factor structure of anomalies
#
# #### Table 1: Share of the anomalies' variance explained by each PC (%)

# %%
checks("Table 1")
show(table("table1"))

# %% [markdown]
# ### 2.2 Predicting the dominant components
#
# #### Table 2: The market and PC1-PC5 predicted by their own book-to-market

# %%
checks("Table 2")
show(table("table2"))

# %% [markdown]
# #### Figure 1: Predictability of each PC with its own book-to-market

# %%
figure("figure1", caption_file("figure1"))

# %% [markdown]
# ### 2.3 Predicting individual anomalies
#
# #### Table 3: Each anomaly predicted by its own book-to-market, R² (%)

# %%
checks("Table 3")
show(table("table3", header=[0, 1], index_col=0), hide_index=False)

# %% [markdown]
# ### 2.4 Alternative forecasting methods
#
# #### Table 5: Out-of-sample R² of various forecasting methods (%)

# %%
checks("Table 5")
show(
    table("table5", header=[0, 1], index_col=0).drop(columns=[("Method", "note")]),
    hide_index=False,
)

# %% [markdown]
# Row 13 (each anomaly forecast by its own characteristic) is empty for Kozak's
# deciles: Kozak only provides ranks of the characteristics, not their values.
# His decile files hold no characteristics, and his stock-level signals are
# cross-sectional ranks, whose decile spread is about the same every month
# whatever the characteristic, so they cannot stand in for it. The row is
# filled for the paper and for our build, which computes the characteristics
# from CRSP and Compustat.

# %% [markdown]
# ### 2.5 The economic value of factor timing
#
# #### Table 6: Performance of the timing strategies
#
# Sharpe ratios in and out of sample (`is_sharpe`, `oos_sharpe`), information
# ratios over factor investing (`is_ir`, `oos_ir`) and expected utility.

# %%
checks("Table 6")
show(table("table6"))

# %% [markdown]
# ### 2.6 The variance of the SDF
#
# #### Table 7: Mean and standard deviation of the SDF's conditional variance

# %%
checks("Table 7")
show(table("table7"))

# %% [markdown]
# #### Figure 2: Conditional variance of the SDF, factor timing and market timing

# %%
figure("figure2")
display(Markdown(bullets(caption_file("figure2"))))

# %% [markdown]
# #### Table 8: The SDF's variance regressed on macro variables

# %%
checks("Table 8")
show(table("table8"))

# %% [markdown]
# ## 3. Extension: Factor Timing Under Portfolio Constraints
#
# The paper's timing portfolios are unconstrained mean-variance portfolios of
# the market and the five anomaly PCs. The extension solves the same monthly
# problem, with the same expected returns and covariance, under one constraint
# at a time:
#
# - **C0**: none, the paper's portfolio;
# - **C1**: gross exposure at most 2 times capital, as under Regulation T's 50% margin;
# - **C2**: volatility fixed at 10% a year, so only the mix of factors varies;
# - **C3**: no stock sold short (the market held as an index future, and each
#   anomaly's long and short deciles with non-negative weights), with "C3's
#   assets, unconstrained" separating the change of assets from the constraint.
#
# Intervals are 95% circular block bootstrap intervals (12-month blocks,
# 5,000 draws).
#
# ### Information ratios under each constraint

# %%
show(table("extension_ir", header=[0, 1], index_col=0), hide_index=False)
figure("extension_ir", EXTENSION_CAPTIONS["extension_ir"])

# %% [markdown]
# ### Factor timing at each leverage cap
#
# For each sample: factor timing's information ratio over factor investing
# (both under the same cap), its mean gross exposure (times capital), and the
# share of months the cap binds. The last row is the unconstrained portfolio.

# %%
CAP_SAMPLES = {
    "Paper's sample, Kozak's deciles, 1996-2017": ("oos", "kozak", "1996-2017"),
    "Paper's sample, our build, 1996-2017": ("oos", "ours", "1996-2017"),
    "After publication, our build, 2018-2025": ("post_published", "ours", "2018-2025"),
}
CAP_COLUMNS = {
    "information_ratio": ("FT inf. ratio", 2),
    "mean_gross_exposure": ("Gross exp.", 1),
    "binding_share": ("Binds", 2),
}

caps = pd.read_csv(OUTPUT_DIR / "constrained_timing_leverage_caps.csv")
stats = pd.read_csv(OUTPUT_DIR / "constrained_timing.csv")


def factor_timing_rows(d, design, source, period):
    """Factor timing's rows of one sample."""
    return d[
        (d["design"] == design)
        & (d["source"] == source)
        & (d["period"] == period)
        & (d["strategy"] == "factor_timing")
    ]


blocks = []
for label, sample in CAP_SAMPLES.items():
    capped = factor_timing_rows(caps, *sample).set_index("cap").sort_index()
    capped.index = [f"{c:g}x capital" for c in capped.index]
    free = factor_timing_rows(stats, *sample)
    free = free[free["constraint"] == "none"]
    free = free.set_index(pd.Index(["None (C0)"])).assign(binding_share=float("nan"))
    block = pd.concat([capped, free])[list(CAP_COLUMNS)]
    block = block.apply(
        lambda col: col.map(
            lambda v, d=CAP_COLUMNS[col.name][1]: "--" if pd.isna(v) else f"{v:.{d}f}"
        )
    )
    block.columns = pd.MultiIndex.from_product(
        [[label], [name for name, _ in CAP_COLUMNS.values()]]
    )
    blocks.append(block)
leverage_caps = pd.concat(blocks, axis=1)
leverage_caps.index.name = "Gross exposure cap"
show(leverage_caps, hide_index=False)

# %% [markdown]
# ### Real-time factor timing, before and after 2018
#
# Re-estimated each January on every earlier month.

# %%
show(table("extension_real_time"))
figure("extension_real_time", EXTENSION_CAPTIONS["extension_real_time"])

# %% [markdown]
# ### Figure: The timing predictors after publication

# %%
figure("extension_predictors", EXTENSION_CAPTIONS["extension_predictors"])

# %% [markdown]
# ### Figure: Where the constrained portfolios invest

# %%
figure("extension_allocations", EXTENSION_CAPTIONS["extension_allocations"])

# %% [markdown]
# ## Appendix
#
# ### Table A1: Replication checks
#
# Every replication target: our value, the paper's value with its tolerance,
# whether it passes, and why a known failure fails.

# %%
show(table("replication_summary"))

# %% [markdown]
# ### Table A2: The anomalies
#
# How each anomaly is sorted and rebalanced, its first full month and mean firm
# count, and how its portfolios compare with Kozak's.

# %%
show(table("anomaly_summary"))
