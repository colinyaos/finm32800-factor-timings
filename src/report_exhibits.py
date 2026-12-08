"""Report-ready panels of the replication tables, for ``reports/report.tex``.

The table scripts (``table1.py`` ... ``table8.py``) write one CSV each, with
the paper's numbers, Kozak's deciles, our build and the update side by
side. The report shows each table as panels: the paper's original (an
image of the published table, ``assets/paper``), our reproduction over the
paper's sample (Kozak's deciles and our build) and the update (our build
to 2025). This module splits each CSV into those panels and writes each
one as a bare LaTeX ``tabular`` (no float, no caption: the report adds
them), so the report's numbers always come from the latest run.

Outputs, in ``OUTPUT_DIR / "report"``: ``{table}_replication.tex`` and
``{table}_update.tex`` for Tables 2, 5, 6, 7 and 8, ``table1_replication.tex``
(Table 1 is unchanged by the update: its PCs use only 1974-1995) and
``table3_panels.tex`` (Table 3's 50 rows, both panels side by side); and
``extension_ir.tex`` and ``extension_real_time.tex``, the extension's two
tables (``constrained_timing_report.py``), once they are built.
"""

import numpy as np
import pandas as pd

from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")
REPORT_DIR = OUTPUT_DIR / "report"

KOZAK = "Kozak's deciles"
OURS = "Our build"
UPDATE = "Our build, to 2025"
TABLE8_UPDATE = "Our build, to 2019-12"
SOURCE_LABELS = {
    KOZAK: "Kozak's deciles",
    OURS: "Our build",
    UPDATE: "Our build, 1974--2025",
    TABLE8_UPDATE: "Our build, 1974--2019",
}
LATEX_SPECIAL = {"&": r"\&", "%": r"\%", "_": r"\_", "#": r"\#", "$": r"\$"}


def escape(text):
    return "".join(LATEX_SPECIAL.get(c, c) for c in str(text))


def num(x, decimals=2, parens=False):
    """A number as LaTeX text; ``--`` when missing."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "--"
    text = f"{x:.{decimals}f}".replace("-", "$-$")
    return f"({text})" if parens else text


def tabular(align, header_lines, body_lines):
    """A booktabs ``tabular`` from ready-made header and body lines."""
    lines = [rf"\begin{{tabular}}{{{align}}}", r"\toprule"]
    lines += header_lines + [r"\midrule"] + body_lines
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def row(cells):
    return " & ".join(cells) + r" \\"


def block_label(label, n_columns):
    return rf"\multicolumn{{{n_columns}}}{{l}}{{\textit{{{escape(label)}}}}} \\"


def write(name, text, report_dir=REPORT_DIR):
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / f"{name}.tex").write_text(text, encoding="utf-8")


########################################################################################
## Table 1: variance explained by the PCs
########################################################################################


def table1_panel(table):
    columns = [c for c in table.columns]
    header = [row([""] + [escape(c) for c in columns])]
    body = [
        row([SOURCE_LABELS[s]] + [num(v, 1) for v in table.loc[s, columns]])
        for s in (KOZAK, OURS)
    ]
    return tabular("l" + "r" * len(columns), header, body)


########################################################################################
## Table 2: the market and PC1-PC5 on their own bm
########################################################################################

TABLE2_ROWS = [
    ("coef", r"Own \textit{bm}", 2),
    ("t_nw", "", 2),
    ("bias", "bias", 2),
    ("p_value", r"\textit{p}-value", 2),
    ("r2", r"$R^2$", 2),
    ("oos_r2", r"OOS $R^2$", 2),
    ("p90", r"OOS $R^2$, 90th pct.", 2),
    ("p95", r"OOS $R^2$, 95th pct.", 2),
    ("p99", r"OOS $R^2$, 99th pct.", 2),
]


def table2_panel(table, sources):
    columns = list(table.columns)
    header = [row([""] + [escape(c) for c in columns])]
    body = []
    for source in sources:
        if len(sources) > 1:
            body.append(block_label(SOURCE_LABELS[source], len(columns) + 1))
        block = table.loc[source]
        for stat, label, decimals in TABLE2_ROWS:
            cells = [num(v, decimals, parens=stat == "t_nw") for v in block.loc[stat]]
            body.append(row([label] + cells))
        if source != sources[-1]:
            body.append(r"\addlinespace")
    return tabular("l" + "r" * len(columns), header, body)


########################################################################################
## Table 3: each anomaly's R2 from the PC forecasts
########################################################################################


TABLE3_SOURCES = [("Kozak", "Kozak's"), ("Ours", "Ours"), ("Ours, to 2025", "Ours")]
TABLE3_SPLIT = 27  # the paper's: anomalies 1-27 on the left, the rest on the right


def table3_panels(table, split=TABLE3_SPLIT):
    """One tabular in two halves, as the paper's: reproduction, then update.

    The left half holds anomalies 1 to ``split``, the right half the rest
    and the summary rows.
    """
    sources = TABLE3_SOURCES
    k = 1 + 2 * len(sources)  # columns per half

    def half_header(offset):
        c = offset + 1
        return (
            [
                "",
                r"\multicolumn{4}{c}{Reproduction, 1974--2017}",
                r"\multicolumn{2}{c}{Update, 1974--2025}",
            ],
            rf"\cmidrule(lr){{{c + 1}-{c + 4}}}\cmidrule(lr){{{c + 5}-{c + 6}}}",
            [""] + [rf"\multicolumn{{2}}{{c}}{{{label}}}" for _, label in sources],
            "".join(
                rf"\cmidrule(lr){{{c + 1 + 2 * i}-{c + 2 + 2 * i}}}"
                for i in range(len(sources))
            ),
            ["Anomaly"] + ["IS", "OOS"] * len(sources),
        )

    left, right = half_header(0), half_header(k)
    header = [
        row(left[0] + right[0]),
        left[1] + right[1],
        row(left[2] + right[2]),
        left[3] + right[3],
        row(left[4] + right[4]),
    ]

    def cells(anomaly, values):
        numbers = [num(values[(s, c)], 1) for s, _ in sources for c in ("IS", "OOS")]
        return [escape(anomaly)] + numbers

    lines = list(table.iterrows())
    anomalies = [(a, v) for a, v in lines if a not in ("Mean", "Median", "SD", "Total")]
    summary = [(a, v) for a, v in lines if a in ("Mean", "Median", "SD", "Total")]
    left_rows = [cells(a, v) for a, v in anomalies[:split]]
    right_rows = [cells(a, v) for a, v in anomalies[split:]]
    summary_start = len(right_rows)
    right_rows += [cells(a, v) for a, v in summary]
    blank = [""] * k
    body = []
    for i in range(max(len(left_rows), len(right_rows))):
        if i == summary_start:
            body.append(rf"\cmidrule(lr){{{k + 1}-{2 * k}}}")
        lhs = left_rows[i] if i < len(left_rows) else blank
        rhs = right_rows[i] if i < len(right_rows) else blank
        body.append(row(lhs + rhs))
    align = "l" + "r" * (k - 1) + "@{\\hspace{14pt}}l" + "r" * (k - 1)
    return tabular(align, header, body)


########################################################################################
## Table 5: OOS R2 of the forecasting methods
########################################################################################

TABLE5_STATS = ["OOS total R2", "Mean", "Median", "SD"]
TABLE5_STAT_LABELS = [r"Total $R^2$", "Mean", "Median", "SD"]


def table5_panel(table, sources):
    method = table["Method"]
    labels = (
        method.index.astype(str)
        + ". "
        + method["targets"]
        + ", "
        + method["predictors"]
        + ", "
        + method["method"]
    )
    n = len(TABLE5_STATS)
    header = []
    if len(sources) > 1:
        header += [
            row(
                [""]
                + [rf"\multicolumn{{{n}}}{{c}}{{{SOURCE_LABELS[s]}}}" for s in sources]
            ),
            "".join(
                rf"\cmidrule(lr){{{2 + i * n}-{1 + (i + 1) * n}}}"
                for i in range(len(sources))
            ),
        ]
    header.append(row(["Method"] + TABLE5_STAT_LABELS * len(sources)))
    source_keys = {KOZAK: "Kozak", OURS: "Ours", UPDATE: "Ours, to 2025"}
    body = []
    for r, label in zip(table.index, labels):
        cells = [
            num(table.loc[r, (source_keys[s], stat)])
            for s in sources
            for stat in TABLE5_STATS
        ]
        body.append(row([escape(label)] + cells))
        if r in (2, 7, 12):  # the paper's groups of rows
            body.append(r"\addlinespace")
    return tabular("l" + "r" * n * len(sources), header, body)


########################################################################################
## Tables 6 and 7: strategies
########################################################################################

TABLE6_ROWS = {
    "is_sharpe": "IS Sharpe ratio",
    "oos_sharpe": "OOS Sharpe ratio",
    "is_ir": "IS inf. ratio",
    "oos_ir": "OOS inf. ratio",
    "expected_utility": "Expected utility",
}
TABLE7_ROWS = {
    "mean_var": r"$E[\mathrm{var}_t(m_{t+1})]$",
    "std_var": r"$\mathrm{std}[\mathrm{var}_t(m_{t+1})]$",
}
STRATEGY_LABELS = {
    "factor_investing": "Factor investing",
    "market_timing": "Market timing",
    "factor_timing": "Factor timing",
    "anomaly_timing": "Anomaly timing",
    "pure_anomaly_timing": "Pure anom. timing",
}


def strategy_panel(table, sources, row_labels):
    columns = list(table.columns)
    header = [row([""] + [STRATEGY_LABELS[c] for c in columns])]
    body = []
    for source in sources:
        if len(sources) > 1:
            body.append(block_label(SOURCE_LABELS[source], len(columns) + 1))
        block = table.loc[source]
        for stat, label in row_labels.items():
            body.append(row([label] + [num(v) for v in block.loc[stat]]))
        if source != sources[-1]:
            body.append(r"\addlinespace")
    return tabular("l" + "r" * len(columns), header, body)


########################################################################################
## Table 8: SDF variance on the macro variables
########################################################################################

TABLE8_LABELS = {
    "dp": r"$D/P$",
    "gdp_growth": "GDP growth",
    "mkt_vol": "Market volatility",
    "sentiment": "Sentiment",
    "civ": "Common idio. volatility",
    "cay": r"\textit{cay}",
    "term_spread": "Term premium",
    "inflation": "Inflation",
}


def table8_panel(table, sources):
    n = 4
    header = []
    if len(sources) > 1:
        header += [
            row(
                [""]
                + [rf"\multicolumn{{{n}}}{{c}}{{{SOURCE_LABELS[s]}}}" for s in sources]
            ),
            "".join(
                rf"\cmidrule(lr){{{2 + i * n}-{1 + (i + 1) * n}}}"
                for i in range(len(sources))
            ),
        ]
    header.append(
        row(
            [""]
            + [
                r"\multicolumn{2}{c}{Factor timing}",
                r"\multicolumn{2}{c}{Market timing}",
            ]
            * len(sources)
        )
    )
    body = []
    for variable, label in TABLE8_LABELS.items():
        cells = []
        for s in sources:
            v = table.loc[(s, variable)]
            cells += [
                num(v["ft_coef"]),
                num(v["ft_t"], parens=True),
                num(v["mt_coef"]),
                num(v["mt_t"], parens=True),
            ]
        body.append(row([label] + cells))
    return tabular("l" + "r" * n * len(sources), header, body)


########################################################################################
## The extension: factor timing under constraints (constrained_timing_report.py)
########################################################################################

EXTENSION_TABLES = ("extension_ir", "extension_real_time")


def text_cell(value):
    """A cell already formatted as text by ``constrained_timing_report``."""
    if isinstance(value, float) and np.isnan(value):
        return "--"
    return escape(value).replace("-", "$-$").replace("$-$$-$", "--")


def grouped_text_panel(table):
    """A text table with two header levels: groups over their columns."""
    groups = list(dict.fromkeys(table.columns.get_level_values(0)))
    widths = [sum(table.columns.get_level_values(0) == g) for g in groups]
    header = [
        row(
            [""]
            + [
                rf"\multicolumn{{{w}}}{{c}}{{{escape(g)}}}"
                for g, w in zip(groups, widths)
            ]
        )
    ]
    rules, start = [], 2
    for w in widths:
        rules.append(rf"\cmidrule(lr){{{start}-{start + w - 1}}}")
        start += w
    header += ["".join(rules), row(["Constraint"] + [escape(c) for _, c in table])]
    body = [
        row([escape(label)] + [text_cell(v) for v in values])
        for label, values in table.iterrows()
    ]
    return tabular("l" + "c" * table.shape[1], header, body)


def flat_text_panel(table):
    header = [row(["Constraint"] + [escape(c) for c in table.columns])]
    body = [
        row([escape(label)] + [text_cell(v) for v in values])
        for label, values in table.iterrows()
    ]
    return tabular("l" + "c" * table.shape[1], header, body)


def extension_panels(output_dir=OUTPUT_DIR, report_dir=REPORT_DIR):
    """The extension's two tables as panels, when its outputs exist."""
    ir = output_dir / "extension_ir.csv"
    real_time = output_dir / "extension_real_time.csv"
    if not (ir.exists() and real_time.exists()):
        print("Extension outputs not built yet: run doit constrained_timing_report")
        return
    table = pd.read_csv(ir, header=[0, 1], index_col=0)
    write("extension_ir", grouped_text_panel(table), report_dir)
    table = pd.read_csv(real_time, index_col=0)
    write("extension_real_time", flat_text_panel(table), report_dir)


########################################################################################
## Main
########################################################################################


def read(name, output_dir=OUTPUT_DIR, **kwargs):
    return pd.read_csv(output_dir / f"{name}.csv", **kwargs)


def main(output_dir=OUTPUT_DIR, report_dir=REPORT_DIR):
    t1 = read("table1", output_dir, index_col=0)
    write("table1_replication", table1_panel(t1), report_dir)

    t2 = read("table2", output_dir, index_col=[0, 1])
    write("table2_replication", table2_panel(t2, [KOZAK, OURS]), report_dir)
    write("table2_update", table2_panel(t2, [UPDATE]), report_dir)

    t3 = read("table3", output_dir, header=[0, 1], index_col=0)
    write("table3_panels", table3_panels(t3), report_dir)

    t5 = read("table5", output_dir, header=[0, 1], index_col=0)
    write("table5_replication", table5_panel(t5, [KOZAK, OURS]), report_dir)
    write("table5_update", table5_panel(t5, [UPDATE]), report_dir)

    t6 = read("table6", output_dir, index_col=[0, 1])
    write(
        "table6_replication", strategy_panel(t6, [KOZAK, OURS], TABLE6_ROWS), report_dir
    )
    write("table6_update", strategy_panel(t6, [UPDATE], TABLE6_ROWS), report_dir)

    t7 = read("table7", output_dir, index_col=[0, 1])
    write(
        "table7_replication", strategy_panel(t7, [KOZAK, OURS], TABLE7_ROWS), report_dir
    )
    write("table7_update", strategy_panel(t7, [UPDATE], TABLE7_ROWS), report_dir)

    t8 = read("table8", output_dir, index_col=[0, 1])
    write("table8_replication", table8_panel(t8, [KOZAK, OURS]), report_dir)
    write("table8_update", table8_panel(t8, [TABLE8_UPDATE]), report_dir)

    extension_panels(output_dir, report_dir)
    print(f"Report panels in {report_dir}")


if __name__ == "__main__":
    main()
