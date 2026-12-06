"""Unit tests for ``daily_characteristics.py``: the sums give the OLS estimates."""

import numpy as np
import pandas as pd
import pytest

import daily_characteristics as dc


def synthetic_daily(months=4, days=21, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2000-01-03", periods=months * days)
    dates = dates[dates < pd.Timestamp("2000-01-01") + pd.DateOffset(months=months)]
    n = len(dates)
    reg = pd.DataFrame(
        {
            "date": dates,
            "mktrf": rng.normal(0, 0.01, n),
            "smb": rng.normal(0, 0.005, n),
            "hml": rng.normal(0, 0.005, n),
            "rf": 0.0001,
            "ewretd": rng.normal(0, 0.012, n),
        }
    )
    noise = rng.normal(0, 0.02, n)
    ret = 0.0001 + 0.0005 + 1.2 * reg["mktrf"] - 0.4 * reg["smb"] + 0.3 * reg["hml"]
    daily = pd.DataFrame({"permno": 1, "date": dates, "ret": ret + noise})
    return daily, reg


def test_ivol_matches_a_direct_regression():
    daily, reg = synthetic_daily()
    sums = dc.window_sums(dc.monthly_moments(daily, reg), 3)
    ivol = dc.ivol_from_sums(sums)
    # The row of March 2000 covers January to March
    march = sums.index[sums["month"] == "2000-03-01"][0]
    window = daily["date"] < "2000-04-01"
    df = daily[window].merge(reg, on="date")
    x = np.column_stack([np.ones(len(df)), df[dc.FACTORS]])
    y = df["ret"] - df["rf"]
    resid = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    assert ivol.iloc[march] == pytest.approx(np.sqrt(resid @ resid / (len(df) - 4)))


def test_beta_matches_a_direct_regression_and_needs_enough_months():
    daily, reg = synthetic_daily()
    sums = dc.window_sums(dc.monthly_moments(daily, reg), 60)
    df = daily.merge(reg, on="date")
    expected = np.polyfit(df["ewretd"], df["ret"], 1)[0]
    april = sums.index[sums["month"] == "2000-04-01"][0]
    assert dc.beta_from_sums(sums, min_months=4).iloc[april] == pytest.approx(expected)
    assert np.isnan(dc.beta_from_sums(sums, min_months=5).iloc[april])


def test_window_sums_count_calendar_months_across_a_gap():
    daily, reg = synthetic_daily(months=4)
    daily = daily[daily["date"].dt.month != 2]  # no February data
    sums = dc.window_sums(dc.monthly_moments(daily, reg), 2)
    by_month = sums.set_index("month")["months_with_data"]
    assert by_month["2000-02-01"] == 1 and by_month["2000-03-01"] == 1
    assert by_month["2000-04-01"] == 2
