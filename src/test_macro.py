"""Tests for ``macro.py``.

The builders run offline on small synthetic frames. The data-backed test
reads ``macro_monthly.parquet``; it is skipped until it exists (see
``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import macro
from settings import REPLICATION_END, REPLICATION_START


def months(start, n):
    return pd.date_range(start, periods=n, freq="MS")


def test_dividend_yield_is_last_years_dividends_over_the_price():
    # price index at 100, dividends of 0.5 each month (vwretd - vwretx = 0.005)
    n = 14
    msix = pd.DataFrame(
        {
            "caldt": months("2000-01-01", n) + pd.offsets.MonthEnd(0),
            "vwretd": 0.005,
            "vwretx": 0.0,
            "vwindx": 100.0,
        }
    )
    dp = macro.dividend_yield(msix)
    # month 1 has no previous price; 12 dividends from month 2 to month 13
    assert dp.iloc[:12].isna().all()
    assert dp.iloc[12:].to_numpy() == pytest.approx([0.06, 0.06])
    assert dp.index[0] == pd.Timestamp("2000-01-01")


def test_market_volatility_is_the_annualized_daily_sd_within_each_month():
    daily = pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2000-01-03", "2000-01-04", "2000-02-01", "2000-02-02"]
            ),
            "vwretd": [0.01, -0.01, 0.02, 0.02],
        }
    )
    vol = macro.market_volatility(daily)
    assert vol[pd.Timestamp("2000-01-01")] == pytest.approx(
        np.sqrt(252) * np.std([0.01, -0.01], ddof=1)
    )
    assert vol[pd.Timestamp("2000-02-01")] == 0.0


def test_quarterly_values_fill_their_quarter_and_no_further():
    q = pd.Series([1.0, 2.0], index=pd.to_datetime(["2000-03-01", "2000-06-01"]))
    m = macro.quarterly_to_monthly(q)
    assert m.index.tolist() == list(months("2000-03-01", 6))
    assert m.tolist() == [1.0, 1.0, 1.0, 2.0, 2.0, 2.0]


def test_fred_variables_date_gdp_at_the_quarters_last_month():
    dates = months("1999-01-01", 24)
    fred = pd.DataFrame(
        {
            "date": dates,
            "gdp": [
                100.0 * 1.01 ** (i // 3) if i % 3 == 0 else np.nan for i in range(24)
            ],
            "cpi": 100 * 1.002 ** np.arange(24),
            "gs10": 6.0,
            "tb3ms": 5.0,
            "baa": 8.0,
            "aaa": 7.0,
            "recession": [0.0] * 12 + [1.0] * 12,
        }
    )
    out = macro.fred_variables(fred)
    # 1999Q1 (dated 1999-01 by FRED) to 2000Q1: four quarters at 1%
    assert out.loc["2000-03-01", "gdp_growth"] == pytest.approx(1.01**4 - 1)
    assert np.isnan(out.loc["2000-01-01", "gdp_growth"])  # 2000Q1 not yet ended
    assert out.loc["2000-01-01", "inflation"] == pytest.approx(1.002**12 - 1)
    # the last quarter (2000Q4, dated 2000-12) fills two months past FRED's rows
    assert out.index[-1] == pd.Timestamp("2001-02-01")
    monthly = out.loc[: dates[-1]]
    assert monthly["term_spread"].eq(1.0).all() and monthly["corp_spread"].eq(1.0).all()
    assert monthly["recession"].tolist() == [0.0] * 12 + [1.0] * 12


def test_orthogonalize_leaves_a_residual_uncorrelated_with_x():
    rng = np.random.default_rng(0)
    x = pd.Series(rng.normal(size=200))
    y = 2 * x + pd.Series(rng.normal(size=200))
    y.iloc[0] = np.nan
    resid = macro.orthogonalize(y, x)
    assert np.isnan(resid.iloc[0])
    assert resid.corr(x) == pytest.approx(0, abs=1e-12)
    assert resid.mean() == pytest.approx(0, abs=1e-12)


def test_predictors_move_each_value_one_month_later():
    m = pd.DataFrame({"dp": [1.0, 2.0, 3.0]}, index=months("2000-01-01", 3))
    out = macro.predictors(m, months("2000-02-01", 3))
    # the February row holds January's value, March February's, April March's
    assert out["dp"].tolist() == [1.0, 2.0, 3.0]
    assert out.index.tolist() == list(months("2000-02-01", 3))


def test_recessions_are_not_lagged():
    m = pd.DataFrame({"recession": [0.0, 1.0, 0.0]}, index=months("2000-01-01", 3))
    out = macro.recessions(m, months("2000-01-01", 3))
    # unlike the predictors, row m holds month m's own indicator
    assert out.tolist() == [0.0, 1.0, 0.0]


def test_macro_monthly_data():
    m = macro.load_macro()
    assert m.columns.tolist() == macro.MACRO_COLUMNS
    # every variable is known at the end of each month before a sample return
    first = REPLICATION_START - pd.DateOffset(months=1)
    last = REPLICATION_END.replace(day=1) - pd.DateOffset(months=1)
    sample = m.loc[first:last]
    assert len(sample) == 528
    assert sample.notna().all().all()
    assert sample["dp"].between(0.005, 0.10).all()
    assert sample["mkt_vol"].between(0.02, 1.5).all()
    assert set(sample["recession"].unique()) == {0.0, 1.0}
