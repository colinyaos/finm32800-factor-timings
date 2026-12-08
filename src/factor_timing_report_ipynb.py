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
# # Factor Timing: A Tour of the Data and the Results
#
# A tour of the project in the order of the written report
# (`reports/report.pdf`). Sections 1 and 2 load the cleaned data and run the
# analysis code on them, step by step: the stocks, their fundamentals, the 50
# anomaly portfolios and the macro predictors, then the factors built from the
# portfolios and the regression at the heart of the paper. Sections 3 to 5 show
# the results as the report does: data validation, the replication of Haddad,
# Kozak and Santosh (2020) with its update to 2025, and the extension to
# constrained portfolios, followed by the appendix tables.
#
# Sections 3 to 5 compute nothing. Every table and figure there is read from
# `_output/`, where the pipeline's tasks (`doit`) wrote it, so they show exactly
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

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import Image, Markdown, display

import build_anomaly_portfolios
import clean_compustat
import clean_crsp
import macro
import portfolios
import preprocessing
import table2
from settings import REPLICATION_END, REPLICATION_START, SPLIT_DATE, config

DATA_DIR = config("DATA_DIR")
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
# ## 1. A Tour of the Cleaned Data
#
# The raw pulls (CRSP, Compustat, Kenneth French's library, Kozak's files,
# FRED and the macro series) are cleaned into a few tidy datasets that every
# later step reads. Each one's page on this site gives its sources and the
# script that builds it. All of them live in `DATA_DIR` (`_data/` unless your
# `.env` says otherwise).
#
# ### 1.1 Stocks: the cleaned CRSP monthly panel
#
# `clean_crsp.py` keeps common shares on the NYSE, AMEX and Nasdaq, one row per
# stock and month, and adds market equity (`me`, in $ millions), its value at
# the end of the previous month (`lag_me`, the weight in every portfolio) and a
# flag for NYSE stocks, whose deciles set the breakpoints.

# %%
crsp = pd.read_parquet(
    DATA_DIR / clean_crsp.CLEAN_PARQUET,
    columns=["permno", "month", "ret", "me", "lag_me", "nyse"],
)
print(
    f"{len(crsp):,} stock-months, {crsp['permno'].nunique():,} stocks, "
    f"{crsp['month'].min():%Y-%m} to {crsp['month'].max():%Y-%m}"
)
crsp.head()

# %%
by_month = crsp.groupby("month").agg(
    stocks=("permno", "size"), nyse=("nyse", "sum"), me=("me", "sum")
)
fig, axes = plt.subplots(1, 2, figsize=(12, 3.5))
by_month[["stocks", "nyse"]].rename(
    columns={"stocks": "All stocks", "nyse": "NYSE stocks"}
).plot(ax=axes[0], title="Stocks in the panel each month")
(by_month["me"] / 1e6).plot(
    ax=axes[1], title="Total market equity ($ trillions)", legend=False
)
for ax in axes:
    ax.axvspan(REPLICATION_START, REPLICATION_END, color="grey", alpha=0.15)
    ax.set_xlabel("")
plt.tight_layout()
plt.show()

# %% [markdown]
# The shaded span is the paper's sample, 1974-2017. Nasdaq's entry in December
# 1972 roughly doubles the number of stocks; the count peaks in the late 1990s
# and has fallen by about half since, while the number of NYSE stocks, which
# set the breakpoints, moves far less.
#
# ### 1.2 Fundamentals: CRSP and Compustat merged
#
# `clean_compustat.py` computes Fama-French book equity and attaches to each
# stock-month the latest annual (and quarterly) report that was public at the
# time. Book equity is what the paper's predictor, book-to-market, needs.

# %%
merged = pd.read_parquet(
    DATA_DIR / clean_compustat.PANEL_PARQUET, columns=["month", "me", "be"]
)
merged = merged[merged["month"] >= "1963-01-01"]
has_be = merged["be"] > 0
coverage = pd.DataFrame(
    {
        "Share of stocks": has_be.groupby(merged["month"]).mean(),
        "Share of market equity": (merged["me"] * has_be).groupby(merged["month"]).sum()
        / merged.groupby("month")["me"].sum(),
    }
)
ax = (100 * coverage).plot(
    figsize=(8, 3.5), title="Stock-months with positive book equity (%)"
)
ax.set_xlabel("")
plt.show()
(100 * coverage.resample("YE").last()).iloc[::10].round(1)

# %% [markdown]
# Coverage starts in the 1960s, when about half the stocks, but most of the
# market's value, have a book equity. From the paper's start in 1974, most
# stocks and nearly all of the market's value do, so a decile's bm, a ratio of
# sums, is measured on almost the whole decile.
#
# ### 1.3 The 50 anomaly portfolios
#
# `build_anomaly_portfolios.py` sorts stocks into value-weighted deciles on each
# of the 50 anomaly characteristics, with NYSE breakpoints. The result is one
# tidy table: a row per month, anomaly and decile, with its return, its
# book-to-market (`bm`: total book equity over total market equity), its market
# equity, its number of firms and its average characteristic.

# %%
tidy = build_anomaly_portfolios.load_anomaly_portfolios(DATA_DIR)
print(
    f"{len(tidy):,} rows: {tidy['anomaly'].nunique()} anomalies x 10 deciles, "
    f"{tidy['date'].min():%Y-%m} to {tidy['date'].max():%Y-%m}"
)
tidy.head(10)

# %%
names = pd.read_csv(OUTPUT_DIR / "anomaly_summary.csv").set_index("anomaly")
per_anomaly = (
    tidy.groupby("anomaly")
    .agg(
        first_month=("date", "min"),
        mean_firms_per_decile=("n_firms", "mean"),
        mean_bm=("bm", "mean"),
    )
    .join(names[["order", "paper_name"]])
    .sort_values("order")
    .drop(columns="order")
)
per_anomaly["first_month"] = per_anomaly["first_month"].dt.strftime("%Y-%m")
per_anomaly.round(2).head(15)

# %% [markdown]
# Value, the paper's leading example: the decile returns rise, if not at every
# step, from growth (decile 1) to value (decile 10), and the long-short
# portfolio's log bm spread, the predictor of its return, moves slowly over
# decades.

# %%
in_sample = tidy[tidy["date"].between(REPLICATION_START, REPLICATION_END)]
value = in_sample[in_sample["anomaly"] == "value"]
long_short = portfolios.long_short(tidy[tidy["anomaly"] == "value"]).set_index("date")

fig, axes = plt.subplots(1, 3, figsize=(15, 3.5))
(12 * 100 * value.groupby("decile")["ret"].mean()).plot.bar(
    ax=axes[0], title="Value deciles: mean return, 1974-2017 (% a year)"
)
long_short["ret"].cumsum().plot(
    ax=axes[1], title="Value, decile 10 minus 1: cumulative return"
)
long_short["bm"].plot(ax=axes[2], title="Value: log bm spread, decile 10 minus 1")
for ax in axes[1:]:
    ax.axvspan(REPLICATION_START, REPLICATION_END, color="grey", alpha=0.15)
    ax.set_xlabel("")
plt.tight_layout()
plt.show()

# %% [markdown]
# ### 1.4 The macro predictors
#
# `macro.py` collects the market-timing predictors of Table 8 and Figure 2 into
# one monthly table, each series as it was known at the end of the month.

# %%
macro_monthly = pd.read_parquet(DATA_DIR / macro.MACRO_PARQUET)
window = macro_monthly.loc["1974-01-01":"2025-12-01"]
window.describe().T[["count", "mean", "std", "min", "max"]].round(3)

# %%
shown = ["dp", "term_spread", "corp_spread", "sentiment"]
z = (window[shown] - window[shown].mean()) / window[shown].std()
ax = z.plot(figsize=(12, 3.5), title="Macro predictors, standardized, 1974-2025")
recession = window["recession"].fillna(0) > 0
for start, group in window[recession].groupby((~recession).cumsum()[recession]):
    ax.axvspan(group.index[0], group.index[-1], color="grey", alpha=0.25)
ax.set_xlabel("")
plt.show()

# %% [markdown]
# Shaded: NBER recessions. cay and CIV end in 2019 and 2020
# (`count` above), which is why Table 8's update stops in 2019.
#
# ## 2. From Portfolios to Timing Factors: the Analysis in Code
#
# Everything in the replication starts from `preprocessing.build_inputs`, which
# follows Sections 2.1-2.2 of the paper. For each anomaly it takes the
# long-short return and log bm spread; adjusts both for the market with a beta
# estimated on the first half (1974-1995); rescales them to equal first-half
# variance; and takes principal components of the first-half covariance of the
# returns. Each PC's return and its own bm (the same combination of the bm
# spreads) are what the paper predicts and times.

# %%
inputs = preprocessing.build_inputs("ours")
print(
    f"{len(inputs.dates)} months, {inputs.dates.min():%Y-%m} to "
    f"{inputs.dates.max():%Y-%m}; estimation half: {int(inputs.first_half.sum())} "
    f"months, before {SPLIT_DATE:%Y-%m}"
)

table1_ours = table("table1").set_index("Source").loc["Our build"]
pd.DataFrame(
    {
        "Computed here": inputs.variance_explained.iloc[:10].round(2),
        "Table 1, our build": table1_ours.iloc[:10].astype(float),
    }
).T

# %% [markdown]
# The share of variance of each PC, computed here, is Table 1's. Which anomalies
# make up PC1? Its largest loadings, positive and negative:

# %%
loadings = inputs.eigenvectors["PC1"].rename("PC1 loading").to_frame()
loadings["anomaly"] = names["paper_name"].reindex(loadings.index)
loadings = loadings.sort_values("PC1 loading")
pd.concat([loadings.head(5), loadings.tail(5)]).round(3)

# %% [markdown]
# PC1 sets value-type anomalies (book-to-market, sales-to-price, long-run
# reversals) against profitability (return on equity and on assets): the
# dominant source of common variation among the anomalies is the value
# against profitability trade.

# %%
returns, predictors = inputs.factors(5)
fig, axes = plt.subplots(1, 2, figsize=(12, 3.5))
returns["PC1"].cumsum().plot(ax=axes[0], title="PC1: cumulative return")
predictors["PC1"].plot(ax=axes[1], title="PC1: its own bm (the predictor)")
for ax in axes:
    ax.axvline(SPLIT_DATE, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("")
plt.tight_layout()
plt.show()

# %% [markdown]
# The dashed line splits the estimation half (1974-1995) from the
# out-of-sample half (1996-2017). The paper's central regression predicts each
# month's return of the market and of PC1-PC5 with its own bm at the start of
# the month. `table2.regression_stats` runs it: the slope and its Newey-West t
# over the full sample, the in-sample R2, and the out-of-sample R2 on 1996-2017
# from coefficients fitted on 1974-1995 only.

# %%
stats = table2.regression_stats(returns, predictors, inputs.first_half)
published = table("table2").set_index(["Source", "Statistic"]).loc["Our build"]
comparison = pd.concat(
    {
        "Computed here": stats.loc[["t_nw", "r2", "oos_r2"]],
        "Table 2, our build": published.loc[["t_nw", "r2", "oos_r2"]].astype(float),
    }
)
comparison.round(2)

# %% [markdown]
# The same function, on the same inputs, gives Table 2's numbers (its
# coefficients are in the paper's units, so they are left out here). PC1 is the
# most predictable component: its own bm forecasts it with a t above 4 and an
# out-of-sample R2 near 4% a month, the result the timing strategies of Tables 6
# and 7 are built on.

# %% [markdown]
# ## 3. Data Validation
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
# ## 4. Results
#
# ### 4.1 The factor structure of anomalies
#
# #### Table 1: Share of the anomalies' variance explained by each PC (%)

# %%
checks("Table 1")
show(table("table1"))

# %% [markdown]
# ### 4.2 Predicting the dominant components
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
# ### 4.3 Predicting individual anomalies
#
# #### Table 3: Each anomaly predicted by its own book-to-market, R² (%)

# %%
checks("Table 3")
show(table("table3", header=[0, 1], index_col=0), hide_index=False)

# %% [markdown]
# ### 4.4 Alternative forecasting methods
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
# ### 4.5 The economic value of factor timing
#
# #### Table 6: Performance of the timing strategies
#
# Sharpe ratios in and out of sample (`is_sharpe`, `oos_sharpe`), information
# ratios over factor investing (`is_ir`, `oos_ir`) and expected utility.

# %%
checks("Table 6")
show(table("table6"))

# %% [markdown]
# ### 4.6 The variance of the SDF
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
# ## 5. Extension: Factor Timing Under Portfolio Constraints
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
