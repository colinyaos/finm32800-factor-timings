"""Unit tests for the decile builder in ``portfolios.py``, on small hand-made panels.

Every expected number here can be checked by hand. No data is needed, so these
tests run in GitHub Actions.
"""

import numpy as np
import pandas as pd
import pytest

import portfolios

JAN = pd.Timestamp("2000-01-01")


def make_panel(chars, month=JAN, nyse=True, ret=0.01, lag_me=1.0, be=np.nan):
    """One row per characteristic value, permnos 1, 2, ...; scalars are broadcast."""
    n = len(chars)
    return pd.DataFrame(
        {
            "permno": np.arange(1, n + 1),
            "month": month,
            "char": chars,
            "nyse": np.broadcast_to(nyse, n),
            "ret": np.broadcast_to(ret, n).astype(float),
            "lag_me": np.broadcast_to(lag_me, n).astype(float),
            "be": np.broadcast_to(be, n).astype(float),
        }
    )


def deciles_by_permno(panel, **kwargs):
    out = portfolios.assign_deciles(panel, **kwargs)
    return dict(zip(out["permno"], out["decile"]))


def test_one_stock_per_decile():
    # Ten NYSE stocks with characteristics 1..10: stock k lands in decile k
    panel = make_panel(np.arange(1.0, 11.0))
    assert deciles_by_permno(panel) == {k: k for k in range(1, 11)}


def test_breakpoints_use_only_nyse():
    # NYSE stocks 1..10; a non-NYSE stock at 1000 must not move the breakpoints
    nyse = make_panel(np.arange(1.0, 11.0))
    other = make_panel([1000.0, 0.5], nyse=False).assign(permno=[11, 12])
    panel = pd.concat([nyse, other], ignore_index=True)
    bps = portfolios.nyse_breakpoints(portfolios.sort_universe(panel))
    # Averaged percentiles of 1..10: the 10th is halfway between 1 and 2, and so on
    np.testing.assert_allclose(
        bps[portfolios.BP_COLUMNS].iloc[0], np.arange(1.5, 10.0, 1.0)
    )
    deciles = deciles_by_permno(panel)
    assert deciles[11] == 10  # above every breakpoint
    assert deciles[12] == 1  # below every breakpoint
    assert all(deciles[k] == k for k in range(1, 11))


def test_value_on_a_breakpoint_goes_to_the_lower_decile():
    # Nine NYSE stocks 1..9 give breakpoints exactly 1..9 (no averaging needed);
    # a non-NYSE stock at exactly 3 belongs to decile 3, not 4
    panel = pd.concat(
        [
            make_panel(np.arange(1.0, 10.0)),
            make_panel([3.0], nyse=False).assign(permno=10),
        ],
        ignore_index=True,
    )
    bps = portfolios.nyse_breakpoints(portfolios.sort_universe(panel), min_nyse=5)
    np.testing.assert_allclose(bps[portfolios.BP_COLUMNS].iloc[0], np.arange(1, 10))
    assert deciles_by_permno(panel, min_nyse=5)[10] == 3


def test_tied_cluster_fills_one_decile_and_empties_the_next():
    # 20 NYSE stocks: 1..8, then twelve 9s. Breakpoints: 2.5, 4.5, 6.5, 8.5, then
    # 9 five times. The 9s all go to decile 5 (the first breakpoint equal to 9);
    # deciles 6-10 stay empty.
    chars = np.r_[np.arange(1.0, 9.0), np.full(12, 9.0)]
    deciles = deciles_by_permno(make_panel(chars))
    assert {deciles[p] for p in range(9, 21)} == {5}
    assert set(deciles.values()) == {1, 2, 3, 4, 5}


def test_missing_characteristic_or_weight_is_not_sorted():
    panel = make_panel(np.arange(1.0, 11.0))
    panel.loc[panel["permno"] == 1, "char"] = np.nan
    panel.loc[panel["permno"] == 2, "lag_me"] = np.nan
    panel.loc[panel["permno"] == 3, "lag_me"] = 0.0
    out = portfolios.assign_deciles(panel, min_nyse=5)
    assert set(out["permno"]) == set(range(4, 11))


def test_month_with_too_few_nyse_stocks_is_skipped():
    feb = JAN + pd.offsets.MonthBegin(1)
    panel = pd.concat(
        [make_panel(np.arange(1.0, 11.0)), make_panel([1.0, 2.0], month=feb)],
        ignore_index=True,
    )
    out = portfolios.assign_deciles(panel, min_nyse=10)
    assert set(out["month"]) == {JAN}


def test_binary_characteristic():
    panel = make_panel([0, 1, 0, 1, 1])
    out = portfolios.assign_binary(panel)
    assert dict(zip(out["permno"], out["decile"])) == {1: 1, 2: 10, 3: 1, 4: 10, 5: 10}
    with pytest.raises(ValueError):
        portfolios.assign_binary(make_panel([0, 1, 2]))


def test_decile_statistics():
    # Decile 1 holds stocks A (ME 1, ret 10%, BE 2) and B (ME 3, ret -2%, BE -1)
    members = pd.DataFrame(
        {
            "permno": [1, 2],
            "month": JAN,
            "decile": 1,
            "ret": [0.10, -0.02],
            "lag_me": [1.0, 3.0],
            "be": [2.0, -1.0],
            "char": [-5.0, -9.0],  # signed: the long leg is the low end
            "raw_char": [5.0, 9.0],
        }
    )
    stats = portfolios.decile_statistics(members).iloc[0]
    assert stats["ret"] == pytest.approx((1 * 0.10 + 3 * -0.02) / 4)
    assert stats["me"] == pytest.approx(4.0)
    # the paper's footnote 12: B adds its ME but no book equity
    assert stats["bm"] == pytest.approx(2.0 / 4.0)
    assert stats["n_firms"] == 2
    # the ME-weighted average of the unsigned characteristic
    assert stats["char"] == pytest.approx((1 * 5.0 + 3 * 9.0) / 4)
    without_raw = portfolios.decile_statistics(members.drop(columns="raw_char"))
    assert without_raw["char"].iloc[0] == pytest.approx((1 * -5.0 + 3 * -9.0) / 4)


def test_winsorize_by_month_clips_each_month_separately():
    values = pd.Series([1.0, 2.0, 3.0, 1e18, 10.0, 20.0, 30.0, 40.0])
    months = pd.Series([JAN] * 4 + [JAN + pd.offsets.MonthBegin()] * 4)
    out = portfolios.winsorize_by_month(values, months, q=0.25)
    first = values[:4].quantile([0.25, 0.75])
    assert out[:4].tolist() == pytest.approx(values[:4].clip(*first).tolist())
    assert out[3] < 1e18
    assert out[4:].min() > 10.0 and out[4:].max() < 40.0


def test_stock_without_return_is_left_out_of_the_statistics():
    members = make_panel([1.0, 2.0], ret=[0.05, np.nan], lag_me=[2.0, 8.0]).assign(
        decile=1
    )
    stats = portfolios.decile_statistics(members).iloc[0]
    assert stats["ret"] == pytest.approx(0.05)
    assert stats["me"] == pytest.approx(2.0)
    assert stats["n_firms"] == 1
    assert np.isnan(stats["bm"])  # no book equity at all


def test_annual_rebalancing_holds_july_assignment_to_june():
    months = pd.date_range("2000-06-01", "2001-07-01", freq="MS")
    rows = []
    for m in months:
        for permno in range(1, 11):
            # Characteristic flips sign every month: monthly sorting would reshuffle
            sign = 1 if m.month % 2 else -1
            rows.append((permno, m, sign * permno))
    panel = pd.DataFrame(rows, columns=["permno", "month", "char"]).assign(
        nyse=True, ret=0.01, lag_me=1.0
    )
    # Stock 11 enters in August 2000: not in a portfolio until July 2001
    late = panel[(panel["permno"] == 1) & (panel["month"] >= "2000-08-01")]
    panel = pd.concat([panel, late.assign(permno=11)], ignore_index=True)

    held = portfolios.form_portfolios(panel, rebalance="annual", min_nyse=10)
    year_2000 = held[(held["month"] >= "2000-07-01") & (held["month"] <= "2001-06-01")]
    # July (an odd month) has the positive sign, so stock k is in decile k all year
    assert (year_2000["decile"] == year_2000["permno"]).all()
    assert year_2000.groupby("month").size().eq(10).all()  # stock 11 waits
    assert 11 in set(held.loc[held["month"] == "2001-07-01", "permno"])
    assert pd.Timestamp("2000-06-01") not in set(held["month"])  # before first July


def test_build_portfolios_output_format():
    panel = make_panel(np.arange(1.0, 11.0), ret=np.linspace(0.01, 0.10, 10), be=1.0)
    tidy = portfolios.build_portfolios(panel, "test")
    assert list(tidy.columns) == portfolios.TIDY_COLUMNS
    assert tidy["decile"].tolist() == list(range(1, 11))
    assert (tidy["anomaly"] == "test").all()
    np.testing.assert_allclose(tidy["ret"], np.linspace(0.01, 0.10, 10))


def test_long_short():
    tidy = pd.DataFrame(
        {
            "date": JAN,
            "anomaly": "test",
            "decile": [1, 5, 10],
            "ret": [0.01, 0.02, 0.04],
            "bm": [0.5, 1.0, 2.0],
            "me": 1.0,
            "n_firms": 1,
        }
    )
    ls = portfolios.long_short(tidy).iloc[0]
    assert ls["ret"] == pytest.approx(0.03)
    assert ls["bm"] == pytest.approx(np.log(2.0) - np.log(0.5))
    # A date without decile 10 is dropped
    assert portfolios.long_short(tidy[tidy["decile"] < 10]).empty
