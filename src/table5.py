"""Table 5 of Haddad, Kozak and Santosh (2020): OOS R2 of other forecasting methods.

Every row forecasts the 50 market-adjusted, rescaled anomaly returns out
of sample (fitted on 1974-1995, evaluated on 1996-2017) and reports their
total R2 and the mean, median and SD of the 50 R2 (``predictive``, in %).
A row is a choice of:

- **targets**: the 50 anomalies directly ("50 Anom"), or PC1-PC5 ("5 PCs"),
  whose forecasts imply the anomalies' through their loadings (Table 3);
- **predictors**: each target's own bm ("Own BM"); the five PCs' bm for
  every target ("BM of PCs"); the five largest PCs of the 50 anomaly bm
  spreads, from their first-half covariance ("PCs of BM"); all 50 anomaly
  bm spreads ("BM of Anom"); each anomaly's own characteristic spread
  ("Own Characteristic", ``preprocessing.characteristic_spreads``: the
  ME-weighted average characteristic, winsorized monthly at 1%/99%, of
  decile 10 minus decile 1, logs for size, raw otherwise; for the three
  binary anomalies, debtiss, repurch and fscore, the spread is always
  1 - 0, so their forecast is their fitted mean and their R2 zero); or
  factor momentum, an indicator that the target's average return over the
  previous 12 months is positive (Ehsani and Linnainmaa 2019; the first
  12 months have none and are not fitted);
- **method**: OLS, ridge, Lasso, OLS post-Lasso, the three-pass regression
  filter (``predictive.FORECASTERS``), or a pooled regression with one
  slope and an intercept per anomaly ("Pooled", row 11).

Rows left empty: row 13 for Kozak's deciles, and rows 14-15 for both
sources, which need the Baker and Wurgler (2006) sentiment index. Kozak's
decile files hold no characteristics, and his stock-level signals are
cross-sectional ranks, whose decile spread is about 3.6 / N every month
whatever the characteristic (``compare_kozak_signals.py``).

Outputs, in ``OUTPUT_DIR``: ``table5.csv`` (paper, Kozak's deciles and our
build, per row) and ``table5.tex``.
"""

import numpy as np
import pandas as pd

import predictive
import preprocessing
import replication_targets
import table3
from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE5_NAME = "table5"
MOMENTUM_MONTHS = 12
CHARACTERISTIC_ROW = 13
NOT_AVAILABLE = {
    CHARACTERISTIC_ROW: "Kozak: his files hold ranks, not characteristics",
    14: "needs the Baker-Wurgler sentiment index",
    15: "needs the Baker-Wurgler sentiment index",
}
SOURCE_LABELS = {"paper": "Paper", "kozak": "Kozak", "ours": "Ours"}
STAT_LABELS = {"total": "OOS total R2", "mean": "Mean", "median": "Median", "sd": "SD"}
CAPTION = (
    "Monthly OOS R2 (%) of various forecasting methods, as in Table 5 of Haddad, "
    "Kozak and Santosh (2020): the total R2 of the 50 anomaly returns and the "
    "mean, median and SD of their individual R2, fitted on 1974-1995 and "
    "evaluated on 1996-2017. Row 13 needs characteristic values; Kozak's "
    "files hold only their ranks. Rows 14-15 need the Baker-Wurgler sentiment "
    "index."
)


def bm_pcs(inputs, k=preprocessing.N_FACTORS):
    """The ``k`` largest PCs of the anomaly bm spreads (first-half covariance)."""
    _, vectors = preprocessing.pca(inputs.bm_adj, inputs.first_half)
    return inputs.bm_adj @ vectors.iloc[:, :k]


def factor_momentum(returns, months=MOMENTUM_MONTHS):
    """1 if the average return of the previous ``months`` rows is positive, else 0."""
    past = returns.rolling(months).mean().shift(1)
    return (past > 0).astype(float).where(past.notna())


def pooled_forecasts(returns, predictors, fit_rows):
    """One slope for all columns, an intercept per column, fitted on ``fit_rows``."""
    y, x = returns[fit_rows], predictors[fit_rows]
    xd, yd = x - x.mean(), y - y.mean()
    slope = (xd * yd).to_numpy().sum() / (xd**2).to_numpy().sum()
    intercept = y.mean() - slope * x.mean()
    return intercept + slope * predictors


def forecasts(forecaster, returns, predictors_of, fit_rows):
    """Forecast each column of ``returns`` with ``forecaster`` on its predictors."""
    return pd.DataFrame(
        {
            c: predictive.forecast(forecaster, predictors_of(c), returns[c], fit_rows)
            for c in returns
        },
        index=returns.index,
    )


def method_forecasts(inputs, targets, predictors, method, fit_rows):
    """Anomaly forecasts for one row of the table (before evaluation)."""
    k = preprocessing.N_FACTORS
    pcs = [f"PC{i}" for i in range(1, k + 1)]
    returns = inputs.pc_ret[pcs] if targets == "5 PCs" else inputs.ret_adj
    own_bm = inputs.pc_bm[pcs] if targets == "5 PCs" else inputs.bm_adj
    predictor_sets = {
        "Own BM": lambda c: own_bm[c],
        "BM of PCs": lambda c: inputs.pc_bm[pcs],
        "PCs of BM": lambda c: bm_pcs(inputs, k),
        "BM of Anom": lambda c: inputs.bm_adj,
        "Own Characteristic": lambda c: inputs.char[c],
        "Factor Momentum": lambda c: factor_momentum(returns)[c],
    }
    if method == "Pooled":
        out = pooled_forecasts(returns, own_bm, fit_rows)
    else:
        predictors_of = predictor_sets[predictors]
        if predictors in ("PCs of BM", "Factor Momentum"):  # compute once
            fixed = {c: predictors_of(c) for c in returns}
            predictors_of = fixed.__getitem__
        method_fn = predictive.FORECASTERS[method]
        out = forecasts(method_fn, returns, predictors_of, fit_rows)
    if targets == "5 PCs":
        out = table3.implied_anomaly_forecasts(inputs, out)
    return out


def unavailable_rows(inputs):
    """The rows ``inputs`` cannot fill: row 13 needs characteristic spreads."""
    rows = set(NOT_AVAILABLE)
    if inputs.char is not None:
        rows.discard(CHARACTERISTIC_ROW)
    return rows


def table5(inputs):
    """Table 5 for one source: one row per paper row, the four statistics."""
    fh = inputs.first_half.to_numpy()
    y = inputs.ret_adj[~fh]
    skip = unavailable_rows(inputs)
    rows = {}
    for row, spec in replication_targets.PAPER_TABLE5.iterrows():
        if row in skip:
            rows[row] = dict.fromkeys(replication_targets.TABLE5_STATS, np.nan)
            continue
        y_hat = method_forecasts(
            inputs, spec["targets"], spec["predictors"], spec["method"], fh
        )
        rows[row] = predictive.summarize_r2(y, y_hat[~fh])
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("row")


def combined_table(tables):
    """Row spec, then ``(source, statistic)`` columns for the paper and each source."""
    paper = replication_targets.PAPER_TABLE5
    spec = paper[["targets", "predictors", "method"]]
    blocks = {SOURCE_LABELS["paper"]: paper[replication_targets.TABLE5_STATS]}
    blocks.update({SOURCE_LABELS[s]: t for s, t in tables.items()})
    stats = pd.concat(blocks, axis=1).rename(columns=STAT_LABELS, level=1)
    spec.columns = pd.MultiIndex.from_product([["Method"], spec.columns])
    note = pd.Series(NOT_AVAILABLE, name=("Method", "note")).reindex(paper.index)
    return pd.concat([spec, note, stats], axis=1)


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE5_NAME}.csv", float_format="%.3f")
    method = table["Method"]
    label = (
        method.index.astype(str)
        + ". "
        + method["targets"]
        + ", "
        + method["predictors"]
        + ", "
        + method["method"]
    )
    stats = table.drop(columns="Method", level=0).set_axis(label).rename_axis(None)
    latex = stats.to_latex(
        float_format="{:.2f}".format,
        caption=CAPTION,
        label=f"tab:{TABLE5_NAME}",
        position="htbp",
        escape=True,
        multicolumn_format="c",
        na_rep="--",
    )
    (output_dir / f"{TABLE5_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    tables = {s: table5(preprocessing.build_inputs(s)) for s in ("kozak", "ours")}
    table = combined_table(tables)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(table.round(2).to_string())


if __name__ == "__main__":
    main()
