"""Tests for ``replication_targets.py``: the checks accept the paper and reject misses.

Offline: the paper's own numbers must pass every check at both levels, and
a number just outside a tolerance must fail it.
"""

import pandas as pd
import pytest

import replication_targets as rt


@pytest.mark.parametrize("level", rt.LEVELS)
def test_paper_passes_its_own_targets(level):
    assert rt.table1_checks(rt.PAPER_TABLE1, level)["passes"].all()
    assert rt.table2_checks(rt.PAPER_TABLE2, level)["passes"].all()


def test_table1_rejects_a_share_outside_the_tolerance():
    shares = rt.PAPER_TABLE1.copy()
    shares["PC2"] += 1.1  # kozak allows 1.0 per PC; ours does not check PC2
    assert not rt.table1_checks(shares, "kozak")["passes"].all()
    assert rt.table1_checks(shares, "ours")["passes"].all()

    shares = rt.PAPER_TABLE1.copy()
    shares["PC1"] += 3.1
    assert not rt.table1_checks(shares, "ours")["passes"].all()


def test_table1_rejects_a_cumulative_share_outside_the_tolerance():
    # each PC within 1.0 but the five together 2.5 above the paper
    shares = rt.PAPER_TABLE1.copy()
    shares[["PC1", "PC2", "PC3", "PC4", "PC5"]] += 0.5
    checks = rt.table1_checks(shares, "kozak").set_index("check")["passes"]
    assert not checks["Table 1 cumulative share PC1-PC5 (%)"]
    assert checks.drop("Table 1 cumulative share PC1-PC5 (%)").all()


def test_table2_kozak_level():
    t2 = rt.PAPER_TABLE2.copy()
    t2.loc["coef", "PC5"] = -0.1  # a sign
    assert not rt.table2_checks(t2, "kozak")["passes"].all()
    assert rt.table2_checks(t2, "ours")["passes"].all()

    t2 = rt.PAPER_TABLE2.copy()
    t2.loc["t_nw", "MKT"] = 1.24 + 1.01  # t too far from the paper's
    assert not rt.table2_checks(t2, "kozak")["passes"].all()

    t2 = rt.PAPER_TABLE2.copy()
    t2.loc["oos_r2", "PC1"] = 1.9
    assert not rt.table2_checks(t2, "kozak")["passes"].all()


def test_table2_ours_level():
    t2 = rt.PAPER_TABLE2.copy()
    t2.loc["t_nw", "PC1"] = 1.9
    assert not rt.table2_checks(t2, "ours")["passes"].all()

    t2 = rt.PAPER_TABLE2.copy()
    t2.loc["coef", "MKT"] = -0.2
    assert not rt.table2_checks(t2, "ours")["passes"].all()


@pytest.mark.parametrize("level", rt.LEVELS)
def test_figure1_wants_the_largest_pcs_most_predictable(level):
    pcs = [f"PC{i}" for i in range(1, 51)]
    r2 = pd.DataFrame({"r2": 0.3, "oos_r2": -0.2}, index=["MKT", *pcs])
    r2.loc[["PC1", "PC4"], ["r2", "oos_r2"]] = 4.0
    r2.loc["MKT"] = 99.0  # the market is not a PC
    assert rt.figure1_checks(r2, level)["passes"].all()

    r2.loc["PC30", "oos_r2"] = 100.0  # one small PC lifts the rest's average
    checks = rt.figure1_checks(r2, level)
    assert checks["passes"].tolist() == [True, False]


def test_headline_targets_of_later_tables():
    assert rt.table3_checks(rt.PAPER_TABLE3_TOTAL_R2["oos"])["passes"].all()
    assert not rt.table3_checks(-0.1)["passes"].all()

    sharpe = rt.PAPER_TABLE6.loc["oos_sharpe"]
    assert rt.table6_checks(sharpe)["passes"].all()
    worse = pd.Series({"factor_timing": 0.5, "factor_investing": 0.76})
    assert not rt.table6_checks(worse)["passes"].all()

    variance = rt.PAPER_TABLE7.loc["mean_var"]
    assert rt.table7_checks(variance)["passes"].all()
    lower = {"factor_timing": 1.5, "market_timing": 1.71}
    assert not rt.table7_checks(lower)["passes"].all()


def test_unknown_level_raises():
    with pytest.raises(ValueError, match="level"):
        rt.table1_checks(rt.PAPER_TABLE1, "french")
