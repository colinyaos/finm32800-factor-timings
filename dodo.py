"""Run or update the project. This file uses the `doit` Python package. It works
like a Makefile, but is Python-based

"""

#######################################
## Configuration and Helpers for PyDoit
#######################################
## Make sure the src folder is in the path
import sys

sys.path.insert(1, "./src/")

import inspect
import shutil
from os import environ
from pathlib import Path

from settings import config

# Which tasks `doit` runs on its own is set at the end of this file
DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite"}


BASE_DIR = config("BASE_DIR")
DATA_DIR = config("DATA_DIR")
MANUAL_DATA_DIR = config("MANUAL_DATA_DIR")
OUTPUT_DIR = config("OUTPUT_DIR")
OS_TYPE = config("OS_TYPE")

## Helpers for handling Jupyter Notebook tasks
environ["PYDEVD_DISABLE_FILE_VALIDATION"] = "1"

# fmt: off
## Helper functions for automatic execution of Jupyter notebooks. Each path is quoted, for a
## project in a folder whose name has a space ("C:\Users\Jane Doe\...", "My Drive").
def jupyter_execute_notebook(notebook_path):
    return f'jupyter nbconvert --execute --to notebook --ClearMetadataPreprocessor.enabled=True --inplace "{notebook_path}"'
def jupyter_to_html(notebook_path, output_dir=OUTPUT_DIR):
    return f'jupyter nbconvert --to html --output-dir="{output_dir}" "{notebook_path}"'
def jupyter_to_md(notebook_path, output_dir=OUTPUT_DIR):
    """Requires jupytext"""
    return f'jupytext --to markdown --output-dir="{output_dir}" "{notebook_path}"'
def jupyter_clear_output(notebook_path):
    """Clear the output of a notebook"""
    return f'jupyter nbconvert --ClearOutputPreprocessor.enabled=True --ClearMetadataPreprocessor.enabled=True --inplace "{notebook_path}"'
# fmt: on


def mv(from_path, to_path):
    """Move a file to a folder"""
    from_path = Path(from_path)
    to_path = Path(to_path)
    to_path.mkdir(parents=True, exist_ok=True)
    if OS_TYPE == "nix":
        command = f'mv "{from_path}" "{to_path}"'
    else:
        command = f'move "{from_path}" "{to_path}"'
    return command


def copy_file(origin_path, destination_path, mkdir=True):
    """Create a Python action for copying a file."""

    def _copy_file():
        origin = Path(origin_path)
        dest = Path(destination_path)
        if mkdir:
            dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(origin, dest)

    return _copy_file


##################################
## Begin rest of PyDoit tasks here
##################################


def task_config():
    """Create empty directories for data and output if they don't exist"""
    return {
        "actions": ["python ./src/settings.py"],
        "targets": [DATA_DIR, OUTPUT_DIR],
        "file_dep": ["./src/settings.py"],
        "clean": [],
    }


def task_pull():
    """Pull data from external sources"""
    yield {
        "name": "crsp",
        "doc": "Pull CRSP monthly and daily stock files and the indexes from WRDS",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_crsp.py",
        ],
        "targets": [
            DATA_DIR / "CRSP_monthly_stock.parquet",
            DATA_DIR / "CRSP_daily_index.parquet",
            DATA_DIR / "CRSP_MSIX.parquet",
            # Written only once every daily year file is saved
            DATA_DIR / "crsp_daily" / "_complete.txt",
        ],
        "file_dep": ["./src/settings.py", "./src/pull_crsp.py"],
        "clean": [],
    }
    yield {
        "name": "fama_french",
        "doc": "Pull the FF factors (WRDS), FF49 SIC codes and French's deciles",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_fama_french.py",
        ],
        "targets": [
            DATA_DIR / "FF_FACTORS.parquet",
            DATA_DIR / "FF_FACTORS_daily.parquet",
            DATA_DIR / "Siccodes49.txt",
            DATA_DIR / "FF49_SIC.parquet",
            DATA_DIR / "French_deciles.parquet",
            DATA_DIR / "French_value_bm.parquet",
        ],
        "file_dep": ["./src/settings.py", "./src/pull_fama_french.py"],
        "clean": [],
    }
    yield {
        "name": "compustat",
        "doc": "Pull Compustat fundamentals, short interest and CCM links from WRDS",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_compustat.py",
        ],
        "targets": [
            DATA_DIR / "Compustat.parquet",
            DATA_DIR / "Compustat_quarterly.parquet",
            DATA_DIR / "Compustat_short_interest.parquet",
            DATA_DIR / "CRSP_Comp_Link_Table.parquet",
        ],
        "file_dep": ["./src/settings.py", "./src/pull_compustat.py"],
        "clean": [],
    }
    yield {
        "name": "macro",
        "doc": "Pull FRED (incl. NBER recessions), cay, CIV and CAPE (no key needed)",
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_macro.py",
        ],
        "targets": [
            DATA_DIR / "macro" / name
            for name in [
                "fred_macro.parquet",
                "cay_current.csv",
                "civ_time_series.xlsx",
                "ie_data.xls",
            ]
        ],
        "file_dep": ["./src/settings.py", "./src/pull_macro.py"],
        "clean": [],
    }


def task_macro():
    """Monthly macro variables and NBER recessions for Table 8 and Figure 2"""
    return {
        "actions": ["python ./src/macro.py"],
        "targets": [DATA_DIR / "macro_monthly.parquet"],
        "file_dep": [
            "./src/settings.py",
            "./src/preprocessing.py",
            "./src/pull_crsp.py",
            "./src/pull_macro.py",
            "./src/pull_sentiment.py",
            "./src/table5.py",  # its SENTIMENT_INDEX picks the series
            "./src/macro.py",
            DATA_DIR / "CRSP_MSIX.parquet",
            DATA_DIR / "CRSP_daily_index.parquet",
            DATA_DIR / "bw_sentiment.parquet",
            DATA_DIR / "macro" / "fred_macro.parquet",
            DATA_DIR / "macro" / "cay_current.csv",
            DATA_DIR / "macro" / "civ_time_series.xlsx",
            DATA_DIR / "macro" / "ie_data.xls",
        ],
        "clean": True,
    }


def task_pull_sentiment():
    """Pull the Baker-Wurgler investor sentiment index (pinned GitHub commit)"""
    return {
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_sentiment.py",
        ],
        "targets": [DATA_DIR / "bw_sentiment.parquet"],
        "file_dep": ["./src/settings.py", "./src/pull_sentiment.py"],
        "clean": [],
    }


def task_pull_kozak():
    """Pull Kozak's SCS repo and the Haddad-Kozak-Santosh Factor Timing monthly data"""
    ft_dir = DATA_DIR / "kozak_ft_monthly"
    return {
        "actions": [
            "python ./src/settings.py",
            "python ./src/pull_kozak.py",
        ],
        "targets": [
            DATA_DIR / "kozak_scs" / "README.MD",
            DATA_DIR / "FT-17APR19-monthly.7z",
            ft_dir / "readme.txt",
            ft_dir / "FT-17APR19-monthly" / "ret10_size.csv",
            ft_dir / "FT-17APR19-monthly" / "bmc10_size.csv",
            DATA_DIR / "kozak_signals.parquet",
            DATA_DIR / "kozak_managed" / "managed_portfolios_anom_55.csv",
        ],
        "file_dep": ["./src/settings.py", "./src/pull_kozak.py"],
        "clean": [],
    }


def task_clean_crsp():
    """Clean CRSP monthly: common-stock universe, firm ME, lagged ME, NYSE flag"""
    return {
        "actions": ["python ./src/clean_crsp.py"],
        "targets": [
            DATA_DIR / "CRSP_monthly_clean.parquet",
            OUTPUT_DIR / "filter_log_crsp.csv",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/pull_crsp.py",
            "./src/clean_crsp.py",
            DATA_DIR / "CRSP_monthly_stock.parquet",
        ],
        "clean": True,
    }


def task_clean_compustat():
    """Clean Compustat, link it to CRSP and build the permno-month stock panel"""
    return {
        "actions": ["python ./src/clean_compustat.py"],
        "targets": [
            DATA_DIR / "Compustat_annual_clean.parquet",
            DATA_DIR / "Compustat_quarterly_clean.parquet",
            DATA_DIR / "CRSP_Compustat_monthly.parquet",
            OUTPUT_DIR / "filter_log_compustat.csv",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/pull_compustat.py",
            "./src/clean_crsp.py",
            "./src/clean_compustat.py",
            DATA_DIR / "Compustat.parquet",
            DATA_DIR / "Compustat_quarterly.parquet",
            DATA_DIR / "CRSP_Comp_Link_Table.parquet",
            DATA_DIR / "CRSP_monthly_clean.parquet",
        ],
        "clean": True,
    }


def task_daily_characteristics():
    """Estimate idiosyncratic volatility and beta from daily CRSP returns"""
    return {
        "actions": ["python ./src/daily_characteristics.py"],
        "targets": [DATA_DIR / "daily_characteristics.parquet"],
        "file_dep": [
            "./src/settings.py",
            "./src/daily_characteristics.py",
            DATA_DIR / "crsp_daily" / "_complete.txt",
            DATA_DIR / "CRSP_daily_index.parquet",
            DATA_DIR / "FF_FACTORS_daily.parquet",
        ],
        "clean": True,
    }


def task_build_anomaly_portfolios():
    """Build the anomaly decile portfolios (the tidy panel) from the stock panel"""
    return {
        "actions": ["python ./src/build_anomaly_portfolios.py"],
        "targets": [DATA_DIR / "anomaly_portfolios.parquet"],
        "file_dep": [
            "./src/settings.py",
            "./src/portfolios.py",
            "./src/characteristics.py",
            "./src/daily_characteristics.py",
            "./src/build_anomaly_portfolios.py",
            "./data_manual/anomaly_map.csv",
            DATA_DIR / "CRSP_Compustat_monthly.parquet",
            DATA_DIR / "Compustat_annual_clean.parquet",
            DATA_DIR / "Compustat_quarterly_clean.parquet",
            DATA_DIR / "Compustat_short_interest.parquet",
            DATA_DIR / "CRSP_Comp_Link_Table.parquet",
            DATA_DIR / "FF49_SIC.parquet",
            DATA_DIR / "daily_characteristics.parquet",
        ],
        "clean": True,
    }


def task_compare_kozak():
    """Compare our anomaly deciles with Kozak's posted deciles (validation)"""
    ft_dir = DATA_DIR / "kozak_ft_monthly" / "FT-17APR19-monthly"
    return {
        "actions": ["python ./src/compare_kozak.py"],
        "targets": [
            OUTPUT_DIR / "kozak_comparison.csv",
            OUTPUT_DIR / "kozak_bm_timing.csv",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/portfolios.py",
            "./src/pull_kozak.py",
            "./src/build_anomaly_portfolios.py",
            "./src/compare_kozak.py",
            DATA_DIR / "anomaly_portfolios.parquet",
            ft_dir / "ret10_size.csv",
        ],
        "clean": True,
    }


def task_compare_kozak_signals():
    """Compare our stock-level characteristics with Kozak's signals (diagnostic)"""
    return {
        "actions": ["python ./src/compare_kozak_signals.py"],
        "targets": [
            OUTPUT_DIR / "kozak_signal_comparison.csv",
            OUTPUT_DIR / "kozak_signal_comparison.tex",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/pull_kozak.py",
            "./src/characteristics.py",
            "./src/build_anomaly_portfolios.py",
            "./src/compare_kozak_signals.py",
            DATA_DIR / "kozak_signals.parquet",
            DATA_DIR / "kozak_managed" / "managed_portfolios_anom_55.csv",
            DATA_DIR / "anomaly_portfolios.parquet",
        ],
        "clean": True,
    }


def task_validate_data():
    """Data validation suite: market, French's deciles, identities, the 50 anomalies"""
    return {
        "actions": ["python ./src/validate_data.py"],
        "targets": [
            OUTPUT_DIR / "validation_checks.csv",
            OUTPUT_DIR / "validation_checks.tex",
            OUTPUT_DIR / "anomaly_summary.csv",
            OUTPUT_DIR / "anomaly_summary.tex",
            OUTPUT_DIR / "filter_counts.csv",
            OUTPUT_DIR / "validation_figure.png",
            OUTPUT_DIR / "validation_figure.pdf",
            OUTPUT_DIR / "validation_figure_caption.txt",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/validate_data.py",
            "./src/compare_kozak.py",
            "./src/characteristics.py",
            "./src/portfolios.py",
            "./src/pull_fama_french.py",
            DATA_DIR / "anomaly_portfolios.parquet",
            DATA_DIR / "CRSP_monthly_clean.parquet",
            DATA_DIR / "FF_FACTORS.parquet",
            DATA_DIR / "French_deciles.parquet",
            DATA_DIR / "French_value_bm.parquet",
            OUTPUT_DIR / "kozak_comparison.csv",
            OUTPUT_DIR / "filter_log_crsp.csv",
            OUTPUT_DIR / "filter_log_compustat.csv",
        ],
        "clean": True,
    }


def task_table1():
    """Table 1: variance explained by the anomaly PCs, Kozak's deciles and ours"""
    ft_dir = DATA_DIR / "kozak_ft_monthly" / "FT-17APR19-monthly"
    return {
        "actions": ["python ./src/table1.py"],
        "targets": [
            OUTPUT_DIR / "table1.csv",
            OUTPUT_DIR / "table1.tex",
        ],
        "file_dep": [
            "./src/settings.py",
            "./src/preprocessing.py",
            "./src/replication_targets.py",
            "./src/table1.py",
            "./src/portfolios.py",
            "./src/pull_kozak.py",
            "./src/validate_data.py",
            "./data_manual/anomaly_map.csv",
            DATA_DIR / "anomaly_portfolios.parquet",
            DATA_DIR / "CRSP_monthly_clean.parquet",
            DATA_DIR / "FF_FACTORS.parquet",
            ft_dir / "ret10_size.csv",
            ft_dir / "bmc10_size.csv",
        ],
        "clean": True,
    }


REPLICATION_FILE_DEP = [
    "./src/settings.py",
    "./src/preprocessing.py",
    "./src/predictive.py",
    "./src/replication_targets.py",
    "./src/portfolios.py",
    "./src/pull_kozak.py",
    "./src/validate_data.py",
    "./data_manual/anomaly_map.csv",
    DATA_DIR / "anomaly_portfolios.parquet",
    DATA_DIR / "CRSP_monthly_clean.parquet",
    DATA_DIR / "FF_FACTORS.parquet",
    DATA_DIR / "kozak_ft_monthly" / "FT-17APR19-monthly" / "ret10_size.csv",
    DATA_DIR / "kozak_ft_monthly" / "FT-17APR19-monthly" / "bmc10_size.csv",
]


def task_table2():
    """Table 2: the market and PC1-PC5 on their own bm, with bootstrap and placebo"""
    return {
        "actions": ["python ./src/table2.py"],
        "targets": [OUTPUT_DIR / "table2.csv", OUTPUT_DIR / "table2.tex"],
        "file_dep": [*REPLICATION_FILE_DEP, "./src/table2.py"],
        "clean": True,
    }


def task_figure1():
    """Figure 1: IS and OOS R2 of MKT and all 50 PCs on their own bm, variance shares"""
    return {
        "actions": ["python ./src/figure1.py"],
        "targets": [
            OUTPUT_DIR / "figure1.csv",
            OUTPUT_DIR / "figure1.png",
            OUTPUT_DIR / "figure1.pdf",
            OUTPUT_DIR / "figure1_caption.txt",
        ],
        "file_dep": [*REPLICATION_FILE_DEP, "./src/table2.py", "./src/figure1.py"],
        "clean": True,
    }


def task_table3():
    """Table 3: each anomaly's IS and OOS R2 from the PC forecasts"""
    return {
        "actions": ["python ./src/table3.py"],
        "targets": [OUTPUT_DIR / "table3.csv", OUTPUT_DIR / "table3.tex"],
        "file_dep": [*REPLICATION_FILE_DEP, "./src/table3.py"],
        "clean": True,
    }


def task_table5():
    """Table 5: OOS R2 of alternative forecasting methods"""
    return {
        "actions": ["python ./src/table5.py"],
        "targets": [OUTPUT_DIR / "table5.csv", OUTPUT_DIR / "table5.tex"],
        "file_dep": [
            *REPLICATION_FILE_DEP,
            "./src/table3.py",
            "./src/table5.py",
            "./src/pull_sentiment.py",
            DATA_DIR / "bw_sentiment.parquet",
        ],
        "clean": True,
    }


def task_table6():
    """Table 6: performance of the factor timing strategies, Kozak's deciles and ours"""
    return {
        "actions": ["python ./src/table6.py"],
        "targets": [OUTPUT_DIR / "table6.csv", OUTPUT_DIR / "table6.tex"],
        "file_dep": [*REPLICATION_FILE_DEP, "./src/timing.py", "./src/table6.py"],
        "clean": True,
    }


def task_table7():
    """Table 7: variance of the SDF, Kozak's deciles and ours"""
    return {
        "actions": ["python ./src/table7.py"],
        "targets": [OUTPUT_DIR / "table7.csv", OUTPUT_DIR / "table7.tex"],
        "file_dep": [*REPLICATION_FILE_DEP, "./src/timing.py", "./src/table7.py"],
        "clean": True,
    }


MACRO_FILE_DEP = [
    "./src/timing.py",
    "./src/macro.py",
    "./src/table8.py",
    DATA_DIR / "macro_monthly.parquet",
]


def task_table8():
    """Table 8: SDF variance on the macro variables, Kozak's deciles and ours"""
    return {
        "actions": ["python ./src/table8.py"],
        "targets": [OUTPUT_DIR / "table8.csv", OUTPUT_DIR / "table8.tex"],
        "file_dep": [*REPLICATION_FILE_DEP, *MACRO_FILE_DEP],
        "clean": True,
    }


def task_figure2():
    """Figure 2: conditional SDF variance, factor and market timing, recessions"""
    return {
        "actions": ["python ./src/figure2.py"],
        "targets": [
            OUTPUT_DIR / "figure2.csv",
            OUTPUT_DIR / "figure2.png",
            OUTPUT_DIR / "figure2.pdf",
            OUTPUT_DIR / "figure2_caption.txt",
        ],
        "file_dep": [*REPLICATION_FILE_DEP, *MACRO_FILE_DEP, "./src/figure2.py"],
        "clean": True,
    }


def task_replication_summary():
    """Every replication check, both sources, with the known failures"""
    return {
        "actions": ["python ./src/replication_summary.py"],
        "targets": [
            OUTPUT_DIR / "replication_summary.csv",
            OUTPUT_DIR / "replication_summary.tex",
        ],
        "file_dep": [
            *REPLICATION_FILE_DEP,
            *MACRO_FILE_DEP,
            "./src/table2.py",
            "./src/figure1.py",
            "./src/table3.py",
            "./src/table6.py",
            "./src/table7.py",
            "./src/figure2.py",
            "./src/replication_summary.py",
        ],
        "clean": True,
    }


def task_constrained_timing():
    """Extension: factor timing under leverage, risk and short-sale limits"""
    return {
        "actions": ["python ./src/constrained_timing.py"],
        "targets": [
            OUTPUT_DIR / "constrained_timing.csv",
            OUTPUT_DIR / "constrained_timing_leverage_caps.csv",
            OUTPUT_DIR / "constrained_timing_monthly.parquet",
            OUTPUT_DIR / "constrained_timing_allocations.parquet",
        ],
        "file_dep": [
            *REPLICATION_FILE_DEP,
            "./src/timing.py",
            "./src/build_anomaly_portfolios.py",
            "./src/pull_fama_french.py",
            "./src/constrained_timing.py",
        ],
        "clean": True,
    }


def task_timing_bootstrap():
    """Extension: block-bootstrap intervals for the constrained timing results"""
    return {
        "actions": ["python ./src/timing_bootstrap.py"],
        "targets": [OUTPUT_DIR / "timing_bootstrap.csv"],
        "file_dep": [
            "./src/settings.py",
            "./src/timing.py",
            "./src/constrained_timing.py",
            "./src/timing_bootstrap.py",
            OUTPUT_DIR / "constrained_timing_monthly.parquet",
        ],
        "clean": True,
    }


def task_constrained_timing_report():
    """Extension: tables, figures and captions of factor timing under constraints"""
    names = [
        "extension_ir",
        "extension_real_time",
        "extension_predictors",
        "extension_allocations",
    ]
    return {
        "actions": ["python ./src/constrained_timing_report.py"],
        "targets": [OUTPUT_DIR / "extension_captions.json"]
        + [OUTPUT_DIR / f"{n}.{ext}" for n in names for ext in ("png", "pdf")]
        + [OUTPUT_DIR / f"{n}.{ext}" for n in names[:2] for ext in ("tex", "csv")],
        "file_dep": [
            "./src/settings.py",
            "./src/preprocessing.py",
            "./src/timing.py",
            "./src/constrained_timing.py",
            "./src/timing_bootstrap.py",
            "./src/constrained_timing_report.py",
            OUTPUT_DIR / "constrained_timing.csv",
            OUTPUT_DIR / "constrained_timing_monthly.parquet",
            OUTPUT_DIR / "constrained_timing_allocations.parquet",
            OUTPUT_DIR / "timing_bootstrap.csv",
            DATA_DIR / "anomaly_portfolios.parquet",
            DATA_DIR / "CRSP_monthly_clean.parquet",
            DATA_DIR / "FF_FACTORS.parquet",
        ],
        "clean": True,
    }


###############################################################
## Notebooks
###############################################################

# Each is a jupytext script, src/<name>.py. run_notebooks turns it into
# src/<name>.ipynb, executes it, writes an HTML copy to OUTPUT_DIR, and moves the
# executed notebook to OUTPUT_DIR, where chartbook.toml's [notebooks] finds it.
NOTEBOOKS = {
    "factor_timing_report_ipynb": [
        OUTPUT_DIR / f"{name}.csv"
        for name in [
            "validation_checks",
            "filter_counts",
            "anomaly_summary",
            "table1",
            "table2",
            "table3",
            "table5",
            "table6",
            "table7",
            "table8",
            "replication_summary",
            "extension_ir",
            "extension_real_time",
            "constrained_timing",
            "constrained_timing_leverage_caps",
        ]
    ]
    + [
        OUTPUT_DIR / f"{name}.png"
        for name in [
            "validation_figure",
            "figure1",
            "figure2",
            "extension_ir",
            "extension_real_time",
            "extension_predictors",
            "extension_allocations",
        ]
    ]
    + [
        OUTPUT_DIR / f"{name}_caption.txt"
        for name in ["validation_figure", "figure1", "figure2"]
    ]
    + [OUTPUT_DIR / "extension_captions.json"],
}


def move_file(origin_path, destination_path):
    """Create a Python action for moving a file (overwriting), on any OS."""

    def _move_file():
        Path(destination_path).unlink(missing_ok=True)
        shutil.move(origin_path, destination_path)

    return _move_file


def task_run_notebooks():
    """Execute the notebooks on the pipeline's outputs, keeping them in OUTPUT_DIR"""
    for name, inputs in NOTEBOOKS.items():
        script = Path("./src") / f"{name}.py"
        notebook = Path("./src") / f"{name}.ipynb"
        yield {
            "name": name,
            "actions": [
                f'jupytext --to notebook --output "{notebook}" "{script}"',
                jupyter_execute_notebook(notebook),
                jupyter_to_html(notebook),
                move_file(notebook, OUTPUT_DIR / notebook.name),
            ],
            "file_dep": [script, "./src/settings.py", *inputs],
            "targets": [OUTPUT_DIR / f"{name}.ipynb", OUTPUT_DIR / f"{name}.html"],
            "clean": True,
        }


###############################################################
## Task below is for LaTeX compilation
###############################################################


REPORT_PANELS = [
    "table1_paper",
    "table2_paper",
    "table5_paper",
    "table6_paper",
    "table7_paper",
    "table8_paper",
    "table1_replication",
    "table2_replication",
    "table2_update",
    "table3_panels",
    "table5_replication",
    "table5_update",
    "table6_replication",
    "table6_update",
    "table7_replication",
    "table7_update",
    "table8_replication",
    "table8_update",
    "extension_ir",
    "extension_real_time",
    "leverage_caps",
    "validation_checks",
    "filter_counts",
    "anomalies",
    "replication_checks",
    "captions",
]


def task_report_exhibits():
    """The report's table panels and generated captions, from the pipeline's CSVs"""
    tables = ["table1", "table2", "table3", "table5", "table6", "table7", "table8"]
    checks = ["validation_checks", "filter_counts", "anomaly_summary"]
    return {
        "actions": ["python ./src/report_exhibits.py"],
        "targets": [OUTPUT_DIR / "report" / f"{name}.tex" for name in REPORT_PANELS],
        "file_dep": [
            "./src/settings.py",
            "./src/report_exhibits.py",
            "./src/validate_data.py",
            "./src/compare_kozak.py",
            *[OUTPUT_DIR / f"{name}.csv" for name in tables],
            OUTPUT_DIR / "extension_ir.csv",
            OUTPUT_DIR / "extension_real_time.csv",
            OUTPUT_DIR / "constrained_timing.csv",
            OUTPUT_DIR / "constrained_timing_leverage_caps.csv",
            *[OUTPUT_DIR / f"{name}.csv" for name in checks],
            OUTPUT_DIR / "replication_summary.csv",
            DATA_DIR / "anomaly_portfolios.parquet",
        ],
        "clean": True,
    }


def task_report_captions():
    """The Results section's captions and in-text numbers, from the results"""
    tables = ["table1", "table2", "table3", "table5", "table6", "table7", "table8"]
    return {
        "actions": ["python ./src/report_captions.py"],
        "targets": [OUTPUT_DIR / "report" / "results_captions.tex"],
        "file_dep": [
            "./src/settings.py",
            "./src/report_captions.py",
            "./src/report_exhibits.py",
            "./src/replication_targets.py",
            "./src/constrained_timing.py",
            "./src/constrained_timing_report.py",
            "./src/timing_bootstrap.py",
            "./src/preprocessing.py",
            *[OUTPUT_DIR / f"{name}.csv" for name in tables],
            OUTPUT_DIR / "figure1.csv",
            OUTPUT_DIR / "figure2.csv",
            OUTPUT_DIR / "constrained_timing.csv",
            OUTPUT_DIR / "constrained_timing_leverage_caps.csv",
            OUTPUT_DIR / "constrained_timing_monthly.parquet",
            OUTPUT_DIR / "constrained_timing_allocations.parquet",
            OUTPUT_DIR / "timing_bootstrap.csv",
            OUTPUT_DIR / "kozak_signal_comparison.csv",
            DATA_DIR / "anomaly_portfolios.parquet",
            DATA_DIR / "CRSP_monthly_clean.parquet",
            DATA_DIR / "FF_FACTORS.parquet",
        ],
        "clean": True,
    }


def task_compile_latex_docs():
    """Compile the LaTeX documents to PDFs"""
    file_dep = [
        "./reports/report.tex",
        "./reports/my_article_header.sty",
        "./reports/my_common_header.sty",
        "./reports/bibliography.bib",
        *[OUTPUT_DIR / "report" / f"{name}.tex" for name in REPORT_PANELS],
        OUTPUT_DIR / "report" / "results_captions.tex",
        OUTPUT_DIR / "figure1.png",
        OUTPUT_DIR / "figure2.png",
        OUTPUT_DIR / "validation_figure.png",
        *[
            OUTPUT_DIR / f"{name}.png"
            for name in [
                "extension_ir",
                "extension_real_time",
                "extension_predictors",
                "extension_allocations",
            ]
        ],
    ]
    targets = ["./reports/report.pdf"]

    if shutil.which("latexmk") is None:
        # Without TeX, the rest of the project still builds
        def say_latex_not_found():
            print(
                "latexmk was not found, so the reports in ./reports are not compiled. "
                "Install TeX Live (https://tug.org/texlive/), then run `doit compile_latex_docs`.",
                file=sys.stderr,
            )

        return {
            "actions": [say_latex_not_found],
            "targets": targets,
            "file_dep": file_dep,
        }

    return {
        "actions": [
            "latexmk -xelatex -halt-on-error -cd ./reports/report.tex",  # Compile
            "latexmk -xelatex -halt-on-error -c -cd ./reports/report.tex",  # Clean
        ],
        "targets": targets,
        "file_dep": file_dep,
        "clean": True,
    }


def task_run_pytest():
    """Run pytest and save results to OUTPUT_DIR"""
    src_py_files = list(Path("./src").glob("*.py"))
    test_output = OUTPUT_DIR / "pytest_results.xml"

    def run_pytest():
        import subprocess

        result = subprocess.run(
            ["pytest", f"--junitxml={test_output}"],
        )
        if result.returncode != 0:
            # Remove the XML so doit won't consider the target up-to-date
            Path(test_output).unlink(missing_ok=True)
            raise RuntimeError(f"pytest failed with exit code {result.returncode}")

    return {
        "actions": [run_pytest],
        "targets": [test_output],
        "file_dep": src_py_files,
        "clean": True,
        "verbosity": 2,
    }



def task_chart_html():
    """Wrap each chart PNG in a self-contained HTML page, the form ChartBook embeds"""
    import chart_html

    return {
        "actions": ["python ./src/chart_html.py"],
        "targets": [OUTPUT_DIR / f"{name}.html" for name in chart_html.CHARTS],
        "file_dep": [
            "./src/settings.py",
            "./src/chart_html.py",
            *[OUTPUT_DIR / f"{name}.png" for name in chart_html.CHARTS],
        ],
        "clean": True,
    }


def task_chartbook_docs():
    """Render the pipeline site after its data and charts have been built."""
    return {
        "actions": ["chartbook docs build -f"],
        "task_dep": [name for name in _doit_tasks(globals()) if name not in ("chartbook_docs", "run_pytest")],
        "verbosity": 2,
    }




## `doit` on its own (and so `chartbook run`) runs every task in this file
## but the tests, which run with `doit run_pytest`.
##
## This block must stay the last thing in the file. It lists the tasks
## defined above it, as the file is read, so a task added below it is not
## in the list: plain `doit` and `chartbook run` do not run it, and what
## it makes is not built. A task is what doit takes for one: a function whose
## name starts with `task_` (or a method), defined here or imported, or
## anything with a `create_doit_tasks`; but not doit's own `task_params`.
try:
    from doit import task_params as _doit_task_params
except ImportError:
    _doit_task_params = None


def _doit_tasks(namespace):
    """The names of the tasks doit finds in this file, by its own rule."""
    for name, value in list(namespace.items()):
        if value is _doit_task_params:
            continue
        if name.startswith("task_") and (inspect.isfunction(value) or inspect.ismethod(value)):
            yield name.removeprefix("task_")
        elif hasattr(value, "create_doit_tasks"):
            yield getattr(value.create_doit_tasks, "basename", name)


DOIT_CONFIG["default_tasks"] = [name for name in _doit_tasks(globals()) if name != "run_pytest"]
