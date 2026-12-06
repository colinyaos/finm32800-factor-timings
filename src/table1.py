"""Table 1 of Haddad, Kozak and Santosh (2020): variance explained by the anomaly PCs.

The percentage of the first-half (1974-01 to 1995-12) variance of the 50
market-adjusted, rescaled anomaly returns explained by each of PC1-PC10
(``preprocessing.py``), for Kozak's deciles and for our build, beside the
paper's row. Each source is checked against ``replication_targets.py``
at its own level ("kozak" tests the code, "ours" tests the data).

Outputs, in ``OUTPUT_DIR``:

- ``table1.csv``: one row per source (paper, Kozak's deciles, our build),
  the share of PC1-PC10 and the cumulative shares at PC5 and PC10, in %;
- ``table1.tex``: the same table, a LaTeX ``table`` for the report
  (``\\input`` it).
"""

import pandas as pd

import preprocessing
import replication_targets
from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE1_NAME = "table1"
N_PCS = 10
CUMULATIVE_AT = (5, 10)
SOURCE_LABELS = {"kozak": "Kozak's deciles", "ours": "Our build"}
PAPER_LABEL = "Paper"
CAPTION = (
    "Percentage of variance explained by anomaly PCs, as in Table 1 of Haddad, "
    "Kozak and Santosh (2020). PCs of the 50 market-adjusted, rescaled long-short "
    "anomaly returns, estimated on 1974-01 to 1995-12. Kozak's deciles are the "
    "paper's own portfolios; our build is from CRSP and Compustat."
)


def table_row(shares, cumulative):
    """One row: the share of PC1-PC10 and the cumulative shares, in %."""
    pcs = shares.index[:N_PCS]
    row = shares[pcs].to_dict()
    for k in CUMULATIVE_AT:
        row[f"Cum. {k}"] = cumulative.iloc[k - 1]
    return row


def variance_table(shares_by_source):
    """Table 1: the paper's row, then one row per source.

    ``shares_by_source`` maps a source to its % variance explained per PC.
    The paper's cumulative shares are its own printed row.
    """
    rows = {
        PAPER_LABEL: table_row(
            replication_targets.PAPER_TABLE1,
            replication_targets.PAPER_TABLE1_CUMULATIVE,
        )
    }
    for source, shares in shares_by_source.items():
        rows[SOURCE_LABELS[source]] = table_row(shares, shares.cumsum())
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("Source")


def write_table(table, output_dir=OUTPUT_DIR):
    """``table1.csv`` and ``table1.tex`` in ``output_dir``."""
    table.to_csv(output_dir / f"{TABLE1_NAME}.csv", float_format="%.2f")
    latex = table.reset_index().to_latex(
        index=False,
        float_format="{:.1f}".format,
        caption=CAPTION,
        label=f"tab:{TABLE1_NAME}",
        position="htbp",
        escape=True,
    )
    (output_dir / f"{TABLE1_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    shares, checks = {}, []
    for source in ("kozak", "ours"):
        shares[source] = preprocessing.build_inputs(source).variance_explained
        result = replication_targets.table1_checks(shares[source], level=source)
        checks.append(result.assign(source=source))
    table = variance_table(shares)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table)
    print(table.round(1).to_string())
    print()
    print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
