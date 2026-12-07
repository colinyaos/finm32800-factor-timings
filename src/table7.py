"""Table 7 of Haddad, Kozak and Santosh (2020): the variance of the SDF.

The SDF is ``m_{t+1} = 1 - w_t' (Z_{t+1} - E_t[Z_{t+1}])`` with ``w_t`` the
optimal portfolio of ``timing.py``, so its conditional variance is
``w_t' Sigma w_t`` (the paper's Equation 16), annualized here. The table
reports its average over 1974-2017 and its standard deviation for factor
investing (constant: the SD is not defined), market timing and factor
timing. For Kozak's deciles and our build, beside the paper's numbers, and
our build again over 1974-2025 (the update);
each source is checked against ``replication_targets.table7_checks``
(factor timing's average above market timing's).

Outputs, in ``OUTPUT_DIR``: ``table7.csv`` and ``table7.tex``.
"""

import numpy as np
import pandas as pd

import preprocessing
import replication_targets
import timing
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE7_NAME = "table7"
ESTIMATES = replication_targets.TABLE7_ESTIMATES
ROW_LABELS = {"mean_var": "E[var_t(m)]", "std_var": "std[var_t(m)]"}
SOURCE_LABELS = {
    "paper": "Paper",
    "kozak": "Kozak's deciles",
    "ours": "Our build",
    "update": "Our build, to 2025",
}
CAPTION = (
    "Variance of the SDF, as in Table 7 of Haddad, Kozak and Santosh (2020): the "
    "time-series average and standard deviation of the annualized conditional "
    "variance of the SDF implied by each strategy, 1974-2017 (the update, our "
    "build to 2025: 1974-2025)."
)


def sdf_table(inputs):
    """Rows ``mean_var`` and ``std_var``, columns ``ESTIMATES``, for one source."""
    returns, predictors = inputs.factors(timing.N_FACTORS)
    stats = timing.evaluate_strategies(returns, predictors, inputs.first_half, "is")
    stats = stats.loc[ESTIMATES]
    table = pd.DataFrame(
        {"mean_var": stats["sdf_variance_mean"], "std_var": stats["sdf_variance_sd"]}
    ).T
    table.loc["std_var", "factor_investing"] = np.nan  # constant over time
    return table


def combined_table(tables):
    blocks = {"paper": replication_targets.PAPER_TABLE7} | tables
    out = pd.concat({SOURCE_LABELS[k]: v for k, v in blocks.items()})
    return out.rename_axis(["source", "statistic"])


def write_table(table, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE7_NAME}.csv", float_format="%.3f")
    latex = table.rename(index=ROW_LABELS, level="statistic").to_latex(
        float_format="{:.2f}".format,
        na_rep="--",
        caption=CAPTION,
        label=f"tab:{TABLE7_NAME}",
        position="htbp",
        escape=True,
    )
    (output_dir / f"{TABLE7_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    tables, checks = {}, []
    for source in ("kozak", "ours"):  # the paper's portfolios first
        tables[source] = sdf_table(preprocessing.build_inputs(source))
        mean_var = tables[source].loc["mean_var"]
        checks.append(replication_targets.table7_checks(mean_var).assign(source=source))
    # the update: our build to UPDATE_END, same method and split (not a
    # replication target, so not checked)
    update = preprocessing.build_inputs("ours", end=UPDATE_END)
    tables["update"] = sdf_table(update)
    table = combined_table(tables)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    print(table.round(2).to_string())
    print()
    print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
