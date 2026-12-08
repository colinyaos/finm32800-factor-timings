"""Table 3 of Haddad, Kozak and Santosh (2020): predicting each anomaly from the PCs.

Each of PC1-PC5 is forecast with its own bm (Table 2); the forecast of
the 50 market-adjusted, rescaled anomaly returns is implied by their
loadings on the five PCs, ``F_hat = Q_5 @ PC_hat`` (step 4 of the paper's
approach). The R2 of each anomaly (``predictive.r2``, in %) is in sample
(coefficients fitted on 1974-2017) and out of sample (fitted on 1974-1995,
evaluated on 1996-2017), with the mean, median and SD across anomalies
and the total R2 (footnote 17).

The R2 is of the market-adjusted anomalies, the factors the PCs span;
adding the market's forecast back to raw anomaly returns gives a total
R2 0.2-0.3 points higher on Kozak's deciles.

The update: our build again to ``UPDATE_END``, same method and split (IS
1974-2025, OOS 1996-2025), checked at the "ours" level for information, not
as a target.

Outputs, in ``OUTPUT_DIR``: ``table3.csv`` (one row per anomaly then the
summary rows; IS and OOS R2 for the paper, Kozak's deciles, our build and
the update) and ``table3.tex``.
"""

import numpy as np
import pandas as pd

import characteristics
import predictive
import preprocessing
import replication_targets
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE3_NAME = "table3"
SUMMARY_ROWS = ["Mean", "Median", "SD", "Total"]
SOURCE_LABELS = {
    "paper": "Paper",
    "kozak": "Kozak",
    "ours": "Ours",
    "update": "Ours, to 2025",
}
CAPTION = (
    "Monthly predictive R2 (%) of individual anomaly returns, as in Table 3 of "
    "Haddad, Kozak and Santosh (2020): forecasts implied by the own-bm forecasts "
    "of PC1-PC5. IS: coefficients fitted on 1974-2017; OOS: fitted on 1974-1995, "
    "evaluated on 1996-2017. Total is the trace R2 of footnote 17 (the paper "
    "reports it in the text: 1.03 IS, 0.93 OOS). The update (ours, to 2025) "
    "keeps the method and the split: IS 1974-2025, OOS evaluated on 1996-2025."
)


def pc_forecasts(returns, predictors, fit_rows):
    """Each column forecast with its own predictor by OLS fitted on ``fit_rows``."""
    return pd.DataFrame(
        {
            c: predictive.forecast(
                predictive.ols_forecaster, predictors[c], returns[c], fit_rows
            )
            for c in returns
        },
        index=returns.index,
    )


def implied_anomaly_forecasts(inputs, pc_forecast):
    """Anomaly forecasts from PC forecasts: ``PC_hat @ Q_k'`` over the PCs given."""
    q = inputs.eigenvectors[pc_forecast.columns]
    return pc_forecast @ q.T


def anomaly_r2(inputs, k=preprocessing.N_FACTORS):
    """IS and OOS R2 (%) of each anomaly, and the total, from the first ``k`` PCs.

    Returns ``(per_anomaly, total)``: a frame with columns ``is`` and ``oos``
    indexed by anomaly, and a dict of the two total R2.
    """
    pcs = [f"PC{i}" for i in range(1, k + 1)]
    returns, predictors = inputs.pc_ret[pcs], inputs.pc_bm[pcs]
    fh = inputs.first_half.to_numpy()
    full = np.ones_like(fh)
    y = inputs.ret_adj
    per, total = {}, {}
    for name, fit_rows, rows in (("is", full, full), ("oos", fh, ~fh)):
        y_hat = implied_anomaly_forecasts(
            inputs, pc_forecasts(returns, predictors, fit_rows)
        )
        per[name] = pd.Series(predictive.r2(y[rows], y_hat[rows]), index=y.columns)
        total[name] = predictive.total_r2(y[rows], y_hat[rows])
    return pd.DataFrame(per), total


def with_summary(per_anomaly, total):
    """Per-anomaly R2, then the mean, median, SD (across anomalies) and total."""
    summary = pd.DataFrame(
        [
            per_anomaly.mean(),
            per_anomaly.median(),
            per_anomaly.std(),
            pd.Series(total),
        ],
        index=SUMMARY_ROWS,
    )
    return pd.concat([per_anomaly, summary])


def paper_table(names):
    """The paper's Table 3 with our row labels and its total R2 from the text."""
    per = replication_targets.PAPER_TABLE3.set_axis(names)
    total = replication_targets.PAPER_TABLE3_TOTAL_R2
    table = with_summary(per, total)
    table.loc[["Mean", "Median", "SD"]] = (
        replication_targets.PAPER_TABLE3_SUMMARY.to_numpy()
    )
    return table


def combined_table(tables):
    """Columns ``(source, IS|OOS)``; rows: the 50 anomalies, then the summary."""
    anomaly_map = characteristics.load_anomaly_map()
    labels = [
        f"{o}. {n}"
        for o, n in zip(anomaly_map["paper_order"], anomaly_map["paper_name"])
    ]
    names = anomaly_map["kozak_name"].tolist()
    blocks = {SOURCE_LABELS["paper"]: paper_table(names)}
    blocks.update({SOURCE_LABELS[s]: t for s, t in tables.items()})
    table = pd.concat(blocks, axis=1, names=["Source", "Sample"])
    table.columns = table.columns.set_levels(["IS", "OOS"], level="Sample")
    return table.set_axis(labels + SUMMARY_ROWS).rename_axis("Anomaly")


def agreement(table):
    """Per source, correlation and mean absolute gap of anomaly R2 with the paper."""
    anomalies = table.index[: -len(SUMMARY_ROWS)]
    paper = table.loc[anomalies, SOURCE_LABELS["paper"]]
    rows = []
    for source in table.columns.get_level_values("Source").unique()[1:]:
        ours = table.loc[anomalies, source]
        for sample in ("IS", "OOS"):
            rows.append(
                {
                    "source": source,
                    "sample": sample,
                    "corr_with_paper": ours[sample].corr(paper[sample]),
                    "mean_abs_gap": (ours[sample] - paper[sample]).abs().mean(),
                }
            )
    return pd.DataFrame(rows)


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE3_NAME}.csv", float_format="%.3f")
    latex = table.to_latex(
        float_format="{:.1f}".format,
        caption=CAPTION,
        label=f"tab:{TABLE3_NAME}",
        position="htbp",
        escape=True,
        multicolumn_format="c",
    )
    (output_dir / f"{TABLE3_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    tables, checks = {}, []
    for source in preprocessing.SOURCES[::-1]:  # kozak first
        per, total = anomaly_r2(preprocessing.build_inputs(source))
        tables[source] = with_summary(per, total)
        result = replication_targets.table3_checks(total["oos"])
        checks.append(result.assign(source=source))
    # the update: our build to UPDATE_END, same method and split (checked for
    # information, not as a target)
    per, total = anomaly_r2(preprocessing.build_inputs("ours", end=UPDATE_END))
    tables["update"] = with_summary(per, total)
    update_checks = replication_targets.table3_checks(total["oos"])
    table = combined_table(tables)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    with pd.option_context("display.width", 140, "display.max_rows", 100):
        print(table.round(1).to_string())
        print()
        print(agreement(table).round(2).to_string(index=False))
        print()
        print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))
        print()
        print("Update to 2025, for information (not a target):")
        print(update_checks.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
