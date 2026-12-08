"""Shared pytest configuration.

Most tests run offline: SQL queries against in-memory SQLite, and the
committed files in data_manual. The tests that read pulled data are skipped,
with a message saying what to run, until that data exists (as in GitHub
Actions, where there is none). Every data-backed test is registered here, so
they all skip the same way.
"""

from pathlib import Path

import pytest

import build_anomaly_portfolios
import clean_compustat
import clean_crsp
import macro
import pull_compustat
import pull_crsp
import pull_fama_french
import pull_kozak
import pull_macro
import pull_sentiment
import validate_data
from settings import config

DATA_DIR = Path(config("DATA_DIR"))
OUTPUT_DIR = Path(config("OUTPUT_DIR"))
FT_SIZE = DATA_DIR / pull_kozak.FT_DIRNAME / pull_kozak.FT_CSV_SUBDIR / "ret10_size.csv"
KOZAK_SIGNALS = [
    DATA_DIR / pull_kozak.SIGNALS_PARQUET,
    DATA_DIR / pull_kozak.MANAGED_DIRNAME / pull_kozak.MANAGED_CSV,
]

# What preprocessing.build_inputs reads, for both sources
REPLICATION_INPUTS = [
    DATA_DIR / build_anomaly_portfolios.PORTFOLIOS_PARQUET,
    FT_SIZE,
    DATA_DIR / clean_crsp.CLEAN_PARQUET,
    DATA_DIR / pull_fama_french.FF_PARQUETS["monthly"],
]

MACRO_RAW = [pull_macro.macro_dir(DATA_DIR) / name for name in pull_macro.RAW_FILES]
MACRO_MONTHLY = DATA_DIR / macro.MACRO_PARQUET

# The files each data-backed test needs and the command that produces them.
# A key is a test module ("file.py", every test in it) or one test
# ("file.py::test_name").
REQUIRED_DATA = {
    "test_pull_kozak.py": ([FT_SIZE], "doit pull_kozak"),
    "test_anomaly_map.py::test_kozak_names_exist": ([FT_SIZE], "doit pull_kozak"),
    "test_compare_kozak_signals.py::test_signals_rebuild_kozak_managed_returns_data": (
        KOZAK_SIGNALS,
        "doit pull_kozak",
    ),
    "test_pull_compustat.py::test_annual_data": (
        [DATA_DIR / pull_compustat.ANNUAL_PARQUET],
        "doit pull:compustat",
    ),
    "test_pull_compustat.py::test_quarterly_data": (
        [DATA_DIR / pull_compustat.QUARTERLY_PARQUET],
        "doit pull:compustat",
    ),
    "test_pull_compustat.py::test_short_interest_data": (
        [DATA_DIR / pull_compustat.SHORTINT_PARQUET],
        "doit pull:compustat",
    ),
    "test_pull_compustat.py::test_link_table_data": (
        [DATA_DIR / pull_compustat.LINK_PARQUET],
        "doit pull:compustat",
    ),
    "test_pull_crsp.py::test_monthly_data": (
        [DATA_DIR / pull_crsp.MONTHLY_PARQUET],
        "doit pull:crsp",
    ),
    "test_pull_crsp.py::test_daily_data": (
        [DATA_DIR / pull_crsp.DAILY_DIRNAME / pull_crsp.DAILY_COMPLETE],
        "doit pull:crsp",
    ),
    "test_pull_crsp.py::test_daily_index_data": (
        [DATA_DIR / pull_crsp.DAILY_INDEX_PARQUET],
        "doit pull:crsp",
    ),
    "test_pull_crsp.py::test_msix_data": (
        [DATA_DIR / pull_crsp.MSIX_PARQUET],
        "doit pull:crsp",
    ),
    "test_pull_fama_french.py::test_ff_factors_data": (
        [DATA_DIR / name for name in pull_fama_french.FF_PARQUETS.values()],
        "doit pull:fama_french",
    ),
    "test_pull_fama_french.py::test_ff49_data": (
        [DATA_DIR / pull_fama_french.FF49_PARQUET],
        "doit pull:fama_french",
    ),
    "test_clean_crsp.py::test_clean_crsp_data": (
        [DATA_DIR / clean_crsp.CLEAN_PARQUET],
        "doit clean_crsp",
    ),
    "test_clean_compustat.py::test_panel_data": (
        [DATA_DIR / clean_compustat.PANEL_PARQUET],
        "doit clean_compustat",
    ),
    "test_clean_compustat.py::test_clean_records_data": (
        [
            DATA_DIR / clean_compustat.ANNUAL_CLEAN_PARQUET,
            DATA_DIR / clean_compustat.QUARTERLY_CLEAN_PARQUET,
        ],
        "doit clean_compustat",
    ),
    "test_compare_kozak.py::test_anomaly_matches_kozak_data": (
        [DATA_DIR / build_anomaly_portfolios.PORTFOLIOS_PARQUET, FT_SIZE],
        "doit build_anomaly_portfolios pull_kozak",
    ),
    "test_compare_kozak.py::test_bm_is_measured_at_formation_data": (
        [DATA_DIR / build_anomaly_portfolios.PORTFOLIOS_PARQUET, FT_SIZE],
        "doit build_anomaly_portfolios pull_kozak",
    ),
    "test_pull_fama_french.py::test_french_data": (
        [
            DATA_DIR / pull_fama_french.FRENCH_DECILES_PARQUET,
            DATA_DIR / pull_fama_french.FRENCH_VALUE_BM_PARQUET,
        ],
        "doit pull:fama_french",
    ),
    "test_validate_data.py::test_validation_checks_pass_data": (
        [OUTPUT_DIR / f"{validate_data.CHECKS_NAME}.csv"],
        "doit validate_data",
    ),
    # Both sources need the market: our cleaned CRSP and FF's risk-free rate
    **{
        test: (
            REPLICATION_INPUTS,
            "doit clean_crsp build_anomaly_portfolios pull_kozak pull:fama_french",
        )
        for test in (
            "test_table1.py::test_table1_meets_targets_data",
            "test_figure1.py::test_figure1_meets_targets_data",
            "test_table2.py::test_table2_meets_targets_data",
            "test_table3.py::test_table3_meets_targets_data",
            "test_table6.py::test_table6_meets_targets_data",
            "test_table7.py::test_table7_meets_targets_data",
            "test_table2.py::test_table2_update_data",
            "test_table3.py::test_table3_update_data",
            "test_figure1.py::test_figure1_update_data",
            "test_constrained_timing.py::test_unconstrained_runs_reproduce_table6_data",
        )
    },
    **{
        test: (
            [*REPLICATION_INPUTS, DATA_DIR / pull_sentiment.SENTIMENT_PARQUET],
            "doit clean_crsp build_anomaly_portfolios pull_kozak pull:fama_french"
            " pull_sentiment",
        )
        for test in (
            "test_table5.py::test_table5_data",
            "test_table5.py::test_table5_update_data",
        )
    },
    "test_pull_sentiment.py::test_sentiment_data": (
        [DATA_DIR / pull_sentiment.SENTIMENT_PARQUET],
        "doit pull_sentiment",
    ),
    "test_pull_macro.py::test_raw_macro_data": (MACRO_RAW, "doit pull:macro"),
    "test_macro.py::test_macro_monthly_data": ([MACRO_MONTHLY], "doit macro"),
    # Table 8, Figure 2 and the replication summary also need the macro variables
    **{
        test: (
            [*REPLICATION_INPUTS, MACRO_MONTHLY],
            "doit clean_crsp build_anomaly_portfolios pull_kozak pull:fama_french"
            " macro",
        )
        for test in (
            "test_table8.py::test_table8_meets_targets_data",
            "test_figure2.py::test_figure2_meets_targets_data",
            "test_replication_summary.py::test_every_failure_is_a_known_failure_data",
            "test_table8.py::test_table8_update_data",
            "test_figure2.py::test_figure2_update_data",
        )
    },
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        module = Path(str(item.fspath)).name
        required = REQUIRED_DATA.get(f"{module}::{item.originalname}")
        required = required or REQUIRED_DATA.get(module)
        if not required:
            continue
        paths, command = required
        missing = [p.name for p in paths if not p.exists()]
        if missing:
            reason = f"needs {', '.join(missing)}: run `{command}` first"
            item.add_marker(pytest.mark.skip(reason=reason))
