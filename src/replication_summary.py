"""Every replication check, for Kozak's deciles and our build, in one table.

Calls each table's and figure's own function and its ``*_checks`` from
``replication_targets.py`` (as each data test does); nothing is computed
here. Each row is one check: table, check, source, value, target, whether
it passes, and for a failure, whether it is a known failure
(``replication_targets.KNOWN_FAILURES``), why, and where
``replication_departures.md`` explains it.

Table 5 has no checks (its rows against the paper are discussed in
``replication_departures.md`` section 8), so it is not here. Table 2 runs
with a short bootstrap and placebo: its checks use the coefficient, the
Newey-West t and the OOS R2, which the simulations do not change.

Outputs, in ``OUTPUT_DIR``: ``replication_summary.csv`` and
``replication_summary.tex``; prints a scorecard.
"""

import pandas as pd

import figure1
import figure2
import macro
import preprocessing
import replication_targets as rt
import table2
import table3
import table6
import table7
import table8
from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")
SUMMARY_NAME = "replication_summary"
SOURCES = ("kozak", "ours")
SOURCE_LABELS = {"kozak": "Kozak's deciles", "ours": "Our build"}
TABLE2_SIMULATIONS = {"n_bootstrap": 200, "n_placebo": 100}  # as test_table2


def figure2_checks(inputs, macro_df, source):
    df = figure2.figure2_table(inputs, macro_df)
    return rt.figure2_checks(df, df["recession"], source)


# (table, function of (inputs, macro data, source) returning its checks)
CHECKS = [
    ("Table 1", lambda i, m, s: rt.table1_checks(i.variance_explained, s)),
    (
        "Table 2",
        lambda i, m, s: rt.table2_checks(table2.table2(i, **TABLE2_SIMULATIONS), s),
    ),
    ("Figure 1", lambda i, m, s: rt.figure1_checks(figure1.figure1_table(i), s)),
    ("Table 3", lambda i, m, s: rt.table3_checks(table3.anomaly_r2(i)[1]["oos"])),
    (
        "Table 6",
        lambda i, m, s: rt.table6_checks(table6.strategy_table(i).loc["oos_sharpe"]),
    ),
    ("Table 7", lambda i, m, s: rt.table7_checks(table7.sdf_table(i).loc["mean_var"])),
    ("Table 8", lambda i, m, s: rt.table8_checks(table8.table8(i, m), s)),
    ("Figure 2", figure2_checks),
]


def with_known_failures(checks):
    """Add ``known_failure``, ``reason`` and ``section`` from ``KNOWN_FAILURES``.

    A check is a known failure only if it fails and is listed for its source.
    """
    keys = list(zip(checks["source"], checks["check"]))
    listed = pd.Series([rt.KNOWN_FAILURES.get(k) for k in keys], index=checks.index)
    known = ~checks["passes"] & listed.notna()
    return checks.assign(
        known_failure=known,
        reason=listed.where(known).str[0].fillna(""),
        section=listed.where(known).str[1].fillna(""),
    )


def summary():
    """One row per check, for both sources."""
    macro_df = macro.load_macro()
    rows = []
    for source in SOURCES:
        inputs = preprocessing.build_inputs(source)
        for table, checks_of in CHECKS:
            checks = checks_of(inputs, macro_df, source)
            rows.append(checks.assign(table=table, source=source))
    checks = pd.concat(rows, ignore_index=True)
    columns = ["table", "check", "source", "value", "target", "passes"]
    return with_known_failures(checks[columns])


def latex_escape(text):
    for char in "\\&%$#_{}":
        text = text.replace(char, f"\\{char}")
    return text


def caption(df):
    known = df[df["known_failure"]]
    notes = " ".join(
        f"Known failure ({SOURCE_LABELS[r.source]}): {r.check}: {r.reason} "
        f"({r.section})."
        for r in known.itertuples()
    )
    return latex_escape(
        "Every replication check of Haddad, Kozak and Santosh (2020), for Kozak's "
        "deciles and our build, against the tolerances fixed in "
        "replication_targets.py before any result. Percentages in percent. " + notes
    )


def write_summary(df, output_dir=OUTPUT_DIR):
    df.to_csv(output_dir / f"{SUMMARY_NAME}.csv", index=False, float_format="%.4f")
    passes = df["passes"].map({True: "yes", False: "no"})
    passes = passes.where(~df["known_failure"], "no (known)")
    table = pd.DataFrame(
        {
            "Check": df["check"],
            "Source": df["source"].map(SOURCE_LABELS),
            "Value": df["value"],
            "Target": df["target"],
            "Pass": passes,
        }
    )
    latex = table.to_latex(
        index=False,
        float_format="{:.2f}".format,
        caption=caption(df),
        label=f"tab:{SUMMARY_NAME}",
        escape=True,
        longtable=True,
    )
    (output_dir / f"{SUMMARY_NAME}.tex").write_text(latex, encoding="utf-8")


def scorecard(df):
    lines = []
    for source in SOURCES:
        rows = df[df["source"] == source]
        lines.append(
            f"{SOURCE_LABELS[source]}: {rows['passes'].sum()} of {len(rows)} "
            f"checks pass, {rows['known_failure'].sum()} known failures, "
            f"{(~rows['passes'] & ~rows['known_failure']).sum()} unexplained"
        )
    for r in df[~df["passes"]].itertuples():
        status = "known" if r.known_failure else "UNEXPLAINED"
        lines.append(
            f"  {status} ({r.source}): {r.check} = {r.value:.2f}, "
            f"target {r.target}; {r.reason} [{r.section}]"
        )
    return "\n".join(lines)


def main():
    df = summary()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_summary(df)
    with pd.option_context("display.width", 200, "display.max_rows", 100):
        print(df.drop(columns=["reason", "section"]).round(2).to_string(index=False))
    print()
    print(scorecard(df))


if __name__ == "__main__":
    main()
