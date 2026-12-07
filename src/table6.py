"""Table 6 of Haddad, Kozak and Santosh (2020): factor timing portfolio performance.

The five strategies of ``timing.py`` (factor investing, market timing,
factor timing, anomaly timing, pure anomaly timing) on the market and the
first five anomaly PCs: Sharpe ratios and information ratios against factor
investing, in sample (1974-2017) and out of sample (estimated 1974-1995,
evaluated 1996-2017), and the full-sample expected utility. For Kozak's
deciles and our build, beside the paper's numbers, and our build again to
``UPDATE_END`` (the update: same method and split, in sample 1974-2025,
out of sample 1996-2025); each source is checked
against ``replication_targets.table6_checks`` (factor timing's
out-of-sample Sharpe ratio above factor investing's).

Outputs, in ``OUTPUT_DIR``: ``table6.csv`` (one block of rows per source)
and ``table6.tex``.
"""

import pandas as pd

import preprocessing
import replication_targets
import timing
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE6_NAME = "table6"
ROWS = ["is_sharpe", "oos_sharpe", "is_ir", "oos_ir", "expected_utility"]
ROW_LABELS = {
    "is_sharpe": "IS Sharpe ratio",
    "oos_sharpe": "OOS Sharpe ratio",
    "is_ir": "IS inf. ratio",
    "oos_ir": "OOS inf. ratio",
    "expected_utility": "Expected utility",
}
SOURCE_LABELS = {
    "paper": "Paper",
    "kozak": "Kozak's deciles",
    "ours": "Our build",
    "update": "Our build, to 2025",
}
CAPTION = (
    "Performance of the factor timing strategies, as in Table 6 of Haddad, Kozak "
    "and Santosh (2020): unconditional Sharpe ratio, information ratio against "
    "factor investing, and expected utility (full sample, risk aversion 1/2). "
    "In sample: 1974-2017; out of sample: estimated on 1974-1995, evaluated on "
    "1996-2017. The update (our build, to 2025) keeps the method and the split: "
    "in sample 1974-2025, out of sample evaluated on 1996-2025."
)


def strategy_table(inputs):
    """``ROWS`` by strategy for one source (the layout of ``PAPER_TABLE6``)."""
    returns, predictors = inputs.factors(timing.N_FACTORS)
    stats = {
        sample: timing.evaluate_strategies(
            returns, predictors, inputs.first_half, sample
        )
        for sample in timing.SAMPLES
    }
    table = pd.DataFrame(
        {
            "is_sharpe": stats["is"]["sharpe"],
            "oos_sharpe": stats["oos"]["sharpe"],
            "is_ir": stats["is"]["information_ratio"],
            "oos_ir": stats["oos"]["information_ratio"],
            "expected_utility": stats["is"]["expected_utility"],
        }
    )
    return table.T.loc[ROWS, list(timing.STRATEGIES)]


def combined_table(tables):
    """The paper's block, then one block per source: rows (source, statistic)."""
    blocks = {"paper": replication_targets.PAPER_TABLE6.loc[ROWS]} | tables
    out = pd.concat({SOURCE_LABELS[k]: v for k, v in blocks.items()})
    return out.rename_axis(["source", "statistic"])


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE6_NAME}.csv", float_format="%.3f")
    latex = table.rename(index=ROW_LABELS, level="statistic").to_latex(
        float_format="{:.2f}".format,
        na_rep="--",
        caption=CAPTION,
        label=f"tab:{TABLE6_NAME}",
        position="htbp",
        escape=True,
    )
    (output_dir / f"{TABLE6_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    tables, checks = {}, []
    for source in ("kozak", "ours"):  # the paper's portfolios first
        tables[source] = strategy_table(preprocessing.build_inputs(source))
        oos_sharpe = tables[source].loc["oos_sharpe"]
        checks.append(
            replication_targets.table6_checks(oos_sharpe).assign(source=source)
        )
    # the update: our build to UPDATE_END, same method and split (not a
    # replication target, so not checked)
    update = preprocessing.build_inputs("ours", end=UPDATE_END)
    tables["update"] = strategy_table(update)
    table = combined_table(tables)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    print(table.round(2).to_string())
    print()
    print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
