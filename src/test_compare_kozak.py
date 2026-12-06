"""Tests for ``compare_kozak.py``.

The first tests run offline on synthetic panels. The data-backed tests check
our built anomalies against Kozak's deciles with the tolerances fixed in
``compare_kozak.py`` before any comparison was run; they are skipped until
``doit build_anomaly_portfolios`` and ``doit pull_kozak`` have run (see
``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import build_anomaly_portfolios
import compare_kozak

# Known failures and their reasons live in compare_kozak.py. A test marked
# there still runs and is reported; it is expected to fail until fixed.
KNOWN_FAILURES = compare_kozak.KNOWN_FAILURES


def synthetic_tidy(anomaly="test", seed=0, months=60):
    """A random decile panel in the replication sample."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("1990-01-01", periods=months, freq="MS")
    rows = [
        (d, anomaly, k, rng.normal(0.01, 0.05), np.exp(rng.normal(0, 0.3)) * k)
        for d in dates
        for k in range(1, 11)
    ]
    tidy = pd.DataFrame(rows, columns=["date", "anomaly", "decile", "ret", "bm"])
    return tidy.assign(n_firms=100)


def test_identical_panels_match_perfectly():
    tidy = synthetic_tidy()
    row = compare_kozak.compare_anomaly(tidy, tidy.copy())
    assert row["min_decile_ret_corr"] == pytest.approx(1.0)
    assert row["ls_ret_corr"] == pytest.approx(1.0)
    assert row["ls_bm_corr"] == pytest.approx(1.0)
    assert row["median_bm_ratio"] == pytest.approx(1.0)
    assert row["firm_ratio"] == pytest.approx(1.0)
    assert compare_kozak.passes(row)


def test_bm_timing_finds_a_one_month_shift():
    ours = synthetic_tidy()
    # Kozak's bm in month m equals ours in month m+1: the +1 shift must match
    kozak = ours.copy()
    kozak["date"] = kozak["date"] - pd.offsets.MonthBegin(1)
    timing = compare_kozak.bm_timing(ours, kozak)
    assert timing["shift_+1"] == pytest.approx(1.0)
    assert abs(timing["shift_+0"]) < 0.5


def anomaly_params():
    """One test per built anomaly, with known failures marked."""
    try:
        anomalies = sorted(
            build_anomaly_portfolios.load_anomaly_portfolios()["anomaly"].unique()
        )
    except FileNotFoundError:
        return ["data-missing"]
    return [
        pytest.param(a, marks=pytest.mark.xfail(reason=KNOWN_FAILURES[a], strict=True))
        if a in KNOWN_FAILURES
        else a
        for a in anomalies
    ]


@pytest.fixture(scope="module")
def comparison():
    tidy = build_anomaly_portfolios.load_anomaly_portfolios()
    table, timing = compare_kozak.compare_all(tidy)
    return table.set_index("anomaly"), timing.set_index("anomaly")


@pytest.mark.parametrize("anomaly", anomaly_params())
def test_anomaly_matches_kozak_data(comparison, anomaly):
    row = comparison[0].loc[anomaly]
    assert row["min_decile_ret_corr"] >= compare_kozak.MIN_DECILE_RET_CORR
    assert row["ls_ret_corr"] >= compare_kozak.MIN_LS_RET_CORR
    assert row["ls_bm_corr"] >= compare_kozak.MIN_LS_BM_CORR


def test_bm_is_measured_at_formation_data(comparison):
    # Kozak's bmc10 changes match ours best with no shift: both at formation.
    # The exceptions are documented in compare_kozak.py; strict both ways.
    timing = comparison[1]
    best = (timing["shift_+0"] > timing["shift_-1"]) & (
        timing["shift_+0"] > timing["shift_+1"]
    )
    assert set(best.index[~best]) == set(compare_kozak.BM_TIMING_EXCEPTIONS)
