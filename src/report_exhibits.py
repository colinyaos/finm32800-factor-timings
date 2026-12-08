"""Report-ready panels of the replication tables, for ``reports/report.tex``.

The table scripts (``table1.py`` ... ``table8.py``) write one CSV each, with
the paper's numbers, Kozak's deciles, our build and the update side by
side. The report shows each table as panels: the paper's original (its
numbers, as typed into ``replication_targets.py``), our reproduction over
the paper's sample (Kozak's deciles and our build) and the update (our
build to 2025). This module splits each CSV into those panels and writes each
one as a bare LaTeX ``tabular`` (no float, no caption: the report adds
them), so the report's numbers always come from the latest run.

Outputs, in ``OUTPUT_DIR / "report"``: ``{table}_paper.tex`` for Tables 1, 2,
5, 6, 7 and 8; ``{table}_replication.tex`` and ``{table}_update.tex`` for
Tables 2, 5, 6, 7 and 8, ``table1_replication.tex`` (Table 1 is unchanged by
the update: its PCs use only 1974-1995) and ``table3_panels.tex`` (Table 3's
50 rows, the paper's, the reproduction and the update side by side); and
``extension_ir.tex``, ``extension_real_time.tex`` and ``leverage_caps.tex``,
the extension's tables (``constrained_timing_report.py`` and
``constrained_timing.py``), once they are built.

The data validation section and the appendix come from ``validate_data.py``
and ``replication_summary.py``: ``validation_checks.tex``,
``filter_counts.tex``, ``replication_checks.tex`` and ``anomalies.tex``
(the last two ``longtable`` bodies, as they run over several pages). Their
captions are written too, as LaTeX macros in ``captions.tex``, with every
number in them read from the results.
"""

import numpy as np
import pandas as pd

import build_anomaly_portfolios
import compare_kozak
import validate_data
from settings import REPLICATION_END, REPLICATION_START, config

DATA_DIR = config("DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
REPORT_DIR = OUTPUT_DIR / "report"

PAPER = "Paper"
KOZAK = "Kozak's deciles"
OURS = "Our build"
UPDATE = "Our build, to 2025"
TABLE8_UPDATE = "Our build, to 2019-12"
SOURCE_LABELS = {
    PAPER: "Paper",
    KOZAK: "Kozak's deciles",
    OURS: "Our build",
    UPDATE: "Our build, 1974--2025",
    TABLE8_UPDATE: "Our build, 1974--2019",
}
LATEX_SPECIAL = {
    "&": r"\&",
    "%": r"\%",
    "_": r"\_",
    "#": r"\#",
    "$": r"\$",
    "{": r"\{",
    "}": r"\}",
}


def escape(text):
    return "".join(LATEX_SPECIAL.get(c, c) for c in str(text))


def num(x, decimals=2, parens=False):
    """A number as LaTeX text; ``--`` when missing."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "--"
    if round(x, decimals) == 0:
        x = 0.0  # no "-0.00"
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


def table1_panel(table, sources=(KOZAK, OURS)):
    columns = [c for c in table.columns]
    header = [row([""] + [escape(c) for c in columns])]
    body = [
        row([SOURCE_LABELS[s]] + [num(v, 1) for v in table.loc[s, columns]])
        for s in sources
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


TABLE3_SOURCES = [
    ("Paper", "Paper"),
    ("Kozak", "Kozak's"),
    ("Ours", "Ours"),
    ("Ours, to 2025", "Ours"),
]
TABLE3_SPLIT = 27  # the paper's: anomalies 1-27 on the left, the rest on the right


def table3_panels(table, split=TABLE3_SPLIT):
    """One tabular in two halves, as the paper's: the paper's numbers, the
    reproduction, then the update.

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
                r"\multicolumn{2}{c}{Original}",
                r"\multicolumn{4}{c}{Reproduction, 1974--2017}",
                r"\multicolumn{2}{c}{Update, 1974--2025}",
            ],
            rf"\cmidrule(lr){{{c + 1}-{c + 2}}}\cmidrule(lr){{{c + 3}-{c + 6}}}"
            rf"\cmidrule(lr){{{c + 7}-{c + 8}}}",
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
    source_keys = {
        PAPER: "Paper",
        KOZAK: "Kozak",
        OURS: "Ours",
        UPDATE: "Ours, to 2025",
    }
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
    # As text, so a value written "1.10" is not shown as "1.1"
    table = pd.read_csv(ir, header=[0, 1], index_col=0, dtype=str)
    write("extension_ir", grouped_text_panel(table), report_dir)
    table = pd.read_csv(real_time, index_col=0, dtype=str)
    write("extension_real_time", flat_text_panel(table), report_dir)
    write("leverage_caps", leverage_caps_panel(*leverage_caps(output_dir)), report_dir)


# (design, source, period) of each block of the leverage-cap table, as the
# extension's main table (``constrained_timing_report.SAMPLES``)
CAP_SAMPLES = {
    "Paper's sample, Kozak's deciles, 1996--2017": ("oos", "kozak", "1996-2017"),
    "Paper's sample, our build, 1996--2017": ("oos", "ours", "1996-2017"),
    "After publication, our build, 2018--2025": (
        "post_published",
        "ours",
        "2018-2025",
    ),
}
CAP_COLUMNS = {
    "information_ratio": ("FT inf. ratio", 2),
    "mean_gross_exposure": ("Gross exp.", 1),
    "binding_share": ("Binds", 2),
}


def leverage_caps(output_dir=OUTPUT_DIR, strategy="factor_timing"):
    """Factor timing at every leverage cap and unconstrained, by sample.

    Returns ``(caps, free)``: for each of ``CAP_SAMPLES``, the rows of
    ``constrained_timing_leverage_caps.csv`` and of ``constrained_timing.csv``
    (the unconstrained portfolio) for ``strategy``, indexed by cap.
    """
    caps = read("constrained_timing_leverage_caps", output_dir)
    stats = read("constrained_timing", output_dir)
    out, free = {}, {}
    for label, (design, source, period) in CAP_SAMPLES.items():
        where = {"design": design, "source": source, "period": period}
        c, f = caps, stats
        for column, value in {**where, "strategy": strategy}.items():
            c, f = c[c[column] == value], f[f[column] == value]
        out[label] = c.set_index("cap").sort_index()
        free[label] = f[f["constraint"] == "none"].iloc[0]
    return out, free


def leverage_caps_panel(caps, free):
    """Rows: each cap, then unconstrained; per sample, the information ratio
    over factor investing (both capped), mean gross exposure and the share of
    months the cap binds."""
    n = len(CAP_COLUMNS)
    header = [
        row([""] + [rf"\multicolumn{{{n}}}{{c}}{{{label}}}" for label in caps]),
        "".join(
            rf"\cmidrule(lr){{{2 + i * n}-{1 + (i + 1) * n}}}" for i in range(len(caps))
        ),
        row(["Gross exposure cap"] + [c for c, _ in CAP_COLUMNS.values()] * len(caps)),
    ]
    body = []
    for cap in next(iter(caps.values())).index:
        cells = [
            num(block.loc[cap, column], decimals)
            for block in caps.values()
            for column, (_, decimals) in CAP_COLUMNS.items()
        ]
        body.append(row([rf"{cap:g}$\times$ capital"] + cells))
    body.append(r"\addlinespace")
    cells = [
        "--" if column == "binding_share" else num(f[column], decimals)
        for f in free.values()
        for column, (_, decimals) in CAP_COLUMNS.items()
    ]
    body.append(row(["None (C0)"] + cells))
    return tabular("l" + "r" * n * len(caps), header, body)


########################################################################################
## Data validation and the appendix
########################################################################################

UNSCORED = ("context", "diagnostic")  # validation rows with no threshold
# Plain-English names of the cleaning steps that captions mention
FILTER_NAMES = {
    "sharetype in {NS}": "non-common share types",
    "usincflg in {Y}": "firms incorporated outside the US",
    "issuertype in {ACOR, CORP}": "issuers other than corporations",
    "primaryexch in {N, A, Q}": "listings outside NYSE, AMEX and NASDAQ",
}


def math_text(text):
    """Escape, then typeset comparison operators as math."""
    text = escape(text)
    for op, sym in ((">=", r"$\geq$"), ("<=", r"$\leq$"), (">", "$>$"), ("<", "$<$")):
        text = text.replace(op, sym)
    return text.replace("+/-", r"$\pm$")


def validation_value(value):
    """A check's value: tiny gaps in scientific notation, text as is."""
    try:
        x = float(value)
    except ValueError:
        return escape(value)
    if x != 0 and abs(x) < 1e-3:
        mantissa, exponent = f"{x:.1e}".split("e")
        return rf"${mantissa} \times 10^{{{int(exponent)}}}$"
    return num(x, 4)


def result_text(passes, known=False):
    if pd.isna(passes):
        return "--"
    if str(passes) == "True":
        return "Pass"
    return "Known failure" if known else "Fail"


def validation_checks_panel(checks):
    header = [row(["Check", "Statistic", "Value", "Threshold", "Result"])]
    body = [
        row(
            [
                escape(r.check),
                math_text(r.statistic),
                validation_value(r.value),
                math_text(r.threshold),
                result_text(r.passes),
            ]
        )
        for r in checks.itertuples()
    ]
    return tabular(
        "p{0.22\\textwidth}p{0.36\\textwidth}rp{0.15\\textwidth}l", header, body
    )


def validation_checks_caption(checks):
    """What the data checks found, and what that means for our build."""
    scored = checks[~checks["threshold"].isin(UNSCORED)]
    passed = scored["passes"].astype(str) == "True"
    failed = scored.loc[~passed, "check"].unique()
    market = checks[checks["check"] == "Market vs Fama-French"]["value"].astype(float)
    identities = scored[scored["threshold"].str.startswith("<= 1e")]
    by_rules = checks[checks["check"].str.startswith("value, French")]
    ls = "long-short return correlation"
    before = float(
        checks.loc[
            (checks["check"] == "value deciles vs French")
            & (checks["statistic"] == ls),
            "value",
        ].iloc[0]
    )
    after = float(by_rules.loc[by_rules["statistic"] == ls, "value"].iloc[0])
    gap = validation_value(identities["value"].astype(float).max())
    every = "both" if len(failed) == 2 else "all"
    return (
        f"Data validation checks, {REPLICATION_START:%Y}--2017. {passed.sum()} of "
        f"{len(scored)} checks with a threshold pass: our market return matches "
        f"Fama and French's (correlation {market.iloc[0]:.4f}), our size and "
        "momentum deciles match Ken French's, and every portfolio identity holds "
        f"to within «{gap}»; the {len(failed)} failing checks are {every} on "
        f"value ({', '.join(failed)}), "
        "whose deciles follow Kozak's rules and drop financial firms, and "
        "rebuilding them with French's rules raises the long-short correlation "
        f"from {before:.2f} to {after:.2f}, so the gap is one of definition rather "
        "than of data. Thresholds were fixed before the checks were first run; "
        "context and diagnostic rows have none."
    )


def filter_counts_panel(counts):
    header = [row(["Data", "Step", "Rows before", "Removed", "Rows after"])]
    body = []
    for dataset, block in counts.groupby("dataset", sort=False):
        body.append(block_label(dataset.capitalize(), 5))
        body += [
            row(
                [
                    "",
                    escape(r.step),
                    f"{r.rows_before:,}",
                    f"{r.rows_removed:,}",
                    f"{r.rows_after:,}",
                ]
            )
            for r in block.itertuples()
        ]
    return tabular("llrrr", header, body)


def filter_counts_caption(counts):
    crsp = counts[counts["dataset"] == "crsp"]
    share = crsp["rows_removed"] / crsp["rows_before"]
    top = share.sort_values(ascending=False).index[:2]
    named = [
        f"{FILTER_NAMES.get(crsp.loc[i, 'step'], crsp.loc[i, 'step'])} ({share[i]:.0%})"
        for i in top
    ]
    others = share.drop(top).max()
    kept = crsp["rows_after"].iloc[-1] / crsp["rows_before"].iloc[0]
    panel = counts[counts["dataset"] == "panel"].set_index("step")
    have = 1 - panel["rows_removed"] / panel["rows_before"]
    return (
        "Rows removed by each cleaning step. Of "
        f"{crsp['rows_before'].iloc[0]:,} CRSP stock-months, "
        f"{crsp['rows_after'].iloc[-1]:,} ({kept:.0%}) remain; the two largest "
        f"cuts remove {named[0]} and {named[1]}, as shares of each step's input, "
        "which the paper's sample excludes by design, and no other CRSP filter "
        "removes more than "
        f"{others:.1%}. Of the remaining stock-months, "
        f"{have['rows with a valid link']:.0%} have a valid Compustat link, "
        f"{have['rows with an annual record']:.0%} an annual record and "
        f"{have['rows with a quarterly record']:.0%} a quarterly one (each "
        "relative to all of them), so the accounting anomalies rest on a "
        "smaller panel than those built from prices alone."
    )


def longtable(align, header_lines, body_lines, caption, label, continued):
    """A booktabs ``longtable`` whose header repeats on every page.

    The body is written in, not ``\\input``: a ``\\multicolumn`` must open
    its row, which an ``\\input`` there would not let it do.
    """
    head = [r"\toprule", *header_lines, r"\midrule"]
    lines = [rf"\begin{{longtable}}{{{align}}}", rf"\caption{{{caption}}}"]
    lines += [rf"\label{{{label}}} \\", *head, r"\endfirsthead"]
    lines += [rf"\caption[]{{{continued}}} \\", *head, r"\endhead"]
    lines += [r"\bottomrule", r"\endfoot", *body_lines, r"\end{longtable}"]
    return "\n".join(lines) + "\n"


ANOMALY_HEADER = [
    r" & Long & & Finan- & First full & Mean & Worst & L-S & L-S & Firm & \\",
    r"Anomaly & leg & Rebalance & cials & month & firms & decile & return & "
    r"\textit{bm} & ratio & Pass \\",
]


def anomalies_rows(summary):
    """The rows of the appendix's longtable of the 50 anomalies."""
    lines = []
    for r in summary.sort_values("order").itertuples():
        lines.append(
            row(
                [
                    escape(r.paper_name),
                    r.long_leg,
                    r.rebalance,
                    r.financials,
                    str(r.first_full_month)[:7],
                    f"{r.mean_firms:,.0f}",
                    num(r.min_decile_ret_corr),
                    num(r.ls_ret_corr),
                    num(r.ls_bm_corr),
                    num(r.firm_ratio),
                    "Yes" if str(r.passes) == "True" else "No",
                ]
            )
        )
    return lines


def anomalies_caption(summary):
    n = len(summary)
    ret_ok = (summary["ls_ret_corr"] >= compare_kozak.MIN_LS_RET_CORR).sum()
    bm_ok = (summary["ls_bm_corr"] >= compare_kozak.MIN_LS_BM_CORR).sum()
    full = pd.to_datetime(summary["first_full_month"]).max()
    return (
        f"The {n} anomalies: how each is built and how its deciles compare with "
        f"Kozak's over {REPLICATION_START:%Y}--2017. Every anomaly has all its "
        f"deciles filled by {full:%B %Y}, before the replication sample starts, "
        f"and {ret_ok} of {n} long-short returns correlate at least "
        f"{compare_kozak.MIN_LS_RET_CORR:.2f} with Kozak's, but only {bm_ok} of "
        f"{n} book-to-market spreads do, and {summary['passes'].sum()} anomalies "
        "meet all three tolerances (worst decile return correlation at least "
        f"{compare_kozak.MIN_DECILE_RET_CORR:.2f}, long-short return and "
        f"book-to-market correlations at least {compare_kozak.MIN_LS_RET_CORR:.2f}); "
        "since the paper's forecasts run on book-to-market, this is where our "
        "build departs from Kozak's. Long leg: the decile held long (high or low "
        "values); firm ratio: our average number of firms over his."
    )


def validation_figure_caption(summary, coverage):
    """``coverage``: each month, the anomalies with every decile filled."""
    n = len(summary)
    in_sample = coverage[
        (coverage.index >= REPLICATION_START) & (coverage.index <= REPLICATION_END)
    ]
    complete = (in_sample == n).mean()
    ret_ok = (summary["ls_ret_corr"] >= compare_kozak.MIN_LS_RET_CORR).sum()
    bm_ok = (summary["ls_bm_corr"] >= compare_kozak.MIN_LS_BM_CORR).sum()
    return (
        f"Our anomaly portfolios against Kozak's, {REPLICATION_START:%Y}--2017. "
        f"{ret_ok} of our {n} long-short returns correlate at least "
        f"{compare_kozak.MIN_LS_RET_CORR:.2f} with his (Panel A, circles) but only "
        f"{bm_ok} of our book-to-market spreads do (triangles), and all {n} "
        f"anomalies have every decile filled in {complete:.0%} of the replication "
        f"sample's months, never fewer than {in_sample.min()} (Panel B); our "
        "returns can be trusted more than our book-to-market ratios, which drive "
        "the forecasts, so our build should depart most where the forecasts "
        "matter, the out-of-sample value of timing in «Table~\\ref{tab:table6}»."
    )


def replication_rows(summary):
    """The rows of the appendix's longtable of replication checks."""
    sources = {"kozak": "Kozak's deciles", "ours": "Our build"}
    lines = []
    for table, block in summary.groupby("table", sort=False):
        lines.append(block_label(table, 5))
        for r in block.itertuples():
            check = r.check.removeprefix(f"{table} ")
            lines.append(
                row(
                    [
                        math_text(check).replace("R2", "$R^2$"),
                        sources[r.source],
                        num(r.value),
                        math_text(r.target),
                        result_text(r.passes, bool(r.known_failure)),
                    ]
                )
            )
    return lines


def replication_caption(summary):
    sources = {"kozak": "Kozak's deciles", "ours": "our build"}
    parts, failures = [], []
    for source, block in summary.groupby("source"):
        passed = (block["passes"].astype(str) == "True").sum()
        parts.append(f"{passed} of {len(block)} on {sources[source]}")
        failures += [
            f"{r.check} on {sources[source]}"
            for r in block[block["passes"].astype(str) != "True"].itertuples()
        ]
    known = summary["known_failure"].astype(bool).sum()
    status = (
        f"{'both' if len(failures) == 2 else 'all'} known and explained in "
        "replication_departures.md"
        if known == len(failures)
        else f"{known} of them known and explained in replication_departures.md"
    )
    return (
        "Every replication check against the paper, with tolerances fixed in "
        f"the code before any result. {' and '.join(parts)} pass; the "
        f"{len(failures)} failures ({'; '.join(failures)}) are {status}, so "
        "every other check of the paper's conclusions holds on both sources. "
        "Our build's tolerances are wider where the paper's number depends on "
        "the exact portfolios."
    )


def caption_tex(text):
    """Caption text as LaTeX: escaped, except the parts inside «», which are
    LaTeX already."""
    pieces = text.replace("»", "«").split("«")
    return "".join(p if i % 2 else math_text(p) for i, p in enumerate(pieces))


def macro(name, text):
    return rf"\newcommand{{\{name}}}{{{text}}}" + "\n"


def validation_panels(output_dir=OUTPUT_DIR, report_dir=REPORT_DIR, data_dir=DATA_DIR):
    """The data validation section's tables, the appendix and their captions."""
    tidy = build_anomaly_portfolios.load_anomaly_portfolios(data_dir)
    coverage = validate_data.coverage_by_month(tidy)
    checks = read("validation_checks", output_dir)
    counts = read("filter_counts", output_dir)
    summary = read("anomaly_summary", output_dir)
    replication = read("replication_summary", output_dir)
    write("validation_checks", validation_checks_panel(checks), report_dir)
    write("filter_counts", filter_counts_panel(counts), report_dir)
    write(
        "anomalies",
        longtable(
            "lllllrrrrrl",
            ANOMALY_HEADER,
            anomalies_rows(summary),
            r"\CapAnomalies",
            "tab:anomalies",
            "The anomalies, continued.",
        ),
        report_dir,
    )
    write(
        "replication_checks",
        longtable(
            r"p{0.31\textwidth}lrp{0.19\textwidth}l",
            [row(["Check", "Source", "Value", "Target", "Result"])],
            replication_rows(replication),
            r"\CapReplicationChecks",
            "tab:replication_checks",
            "Replication checks, continued.",
        ),
        report_dir,
    )
    captions = {
        "CapValidationChecks": validation_checks_caption(checks),
        "CapFilterCounts": filter_counts_caption(counts),
        "CapValidationFigure": validation_figure_caption(summary, coverage),
        "CapAnomalies": anomalies_caption(summary),
        "CapReplicationChecks": replication_caption(replication),
    }
    text = "".join(macro(name, caption_tex(c)) for name, c in captions.items())
    write("captions", text, report_dir)


########################################################################################
## Main
########################################################################################


def read(name, output_dir=OUTPUT_DIR, **kwargs):
    return pd.read_csv(output_dir / f"{name}.csv", **kwargs)


def main(output_dir=OUTPUT_DIR, report_dir=REPORT_DIR):
    t1 = read("table1", output_dir, index_col=0)
    write("table1_paper", table1_panel(t1, [PAPER]), report_dir)
    write("table1_replication", table1_panel(t1), report_dir)

    t2 = read("table2", output_dir, index_col=[0, 1])
    write("table2_paper", table2_panel(t2, [PAPER]), report_dir)
    write("table2_replication", table2_panel(t2, [KOZAK, OURS]), report_dir)
    write("table2_update", table2_panel(t2, [UPDATE]), report_dir)

    t3 = read("table3", output_dir, header=[0, 1], index_col=0)
    write("table3_panels", table3_panels(t3), report_dir)

    t5 = read("table5", output_dir, header=[0, 1], index_col=0)
    write("table5_paper", table5_panel(t5, [PAPER]), report_dir)
    write("table5_replication", table5_panel(t5, [KOZAK, OURS]), report_dir)
    write("table5_update", table5_panel(t5, [UPDATE]), report_dir)

    t6 = read("table6", output_dir, index_col=[0, 1])
    write("table6_paper", strategy_panel(t6, [PAPER], TABLE6_ROWS), report_dir)
    write(
        "table6_replication", strategy_panel(t6, [KOZAK, OURS], TABLE6_ROWS), report_dir
    )
    write("table6_update", strategy_panel(t6, [UPDATE], TABLE6_ROWS), report_dir)

    t7 = read("table7", output_dir, index_col=[0, 1])
    write("table7_paper", strategy_panel(t7, [PAPER], TABLE7_ROWS), report_dir)
    write(
        "table7_replication", strategy_panel(t7, [KOZAK, OURS], TABLE7_ROWS), report_dir
    )
    write("table7_update", strategy_panel(t7, [UPDATE], TABLE7_ROWS), report_dir)

    t8 = read("table8", output_dir, index_col=[0, 1])
    write("table8_paper", table8_panel(t8, [PAPER]), report_dir)
    write("table8_replication", table8_panel(t8, [KOZAK, OURS]), report_dir)
    write("table8_update", table8_panel(t8, [TABLE8_UPDATE]), report_dir)

    extension_panels(output_dir, report_dir)
    validation_panels(output_dir, report_dir)
    print(f"Report panels in {report_dir}")


if __name__ == "__main__":
    main()
