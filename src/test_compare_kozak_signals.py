"""Tests for ``compare_kozak_signals.py``.

The unit tests run offline. The data-backed test checks two facts the
comparison rests on: Kozak's signals are ``rank_signal`` of something, and
the signal of month m times the return of month m is his managed return of
month m (the signal is already lagged). conftest.py skips it until
``doit pull_kozak`` has fetched the signals.
"""

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

import compare_kozak_signals as cks
import pull_kozak

N = 500


@pytest.fixture
def panel():
    rng = np.random.default_rng(0)
    months = np.repeat(pd.date_range("2000-01-01", periods=3, freq="MS"), N)
    return pd.DataFrame(
        {"month": months, "x": rng.normal(size=3 * N), "y": rng.normal(size=3 * N)}
    )


def test_rank_signal_sums_to_zero_and_its_absolute_values_to_one(panel):
    s = cks.rank_signal(panel["x"], panel["month"])
    by_month = s.groupby(panel["month"])
    assert by_month.sum().to_numpy() == pytest.approx(0, abs=1e-12)
    assert by_month.apply(lambda v: v.abs().sum()).to_numpy() == pytest.approx(1)
    # The largest signal: (N - 1) / 2 over the sum of |centered ranks|, N**2 / 4
    assert by_month.max().to_numpy() == pytest.approx(2 * (N - 1) / N**2)


def test_rank_signal_gives_ties_their_average_rank():
    months = pd.Series(pd.Timestamp("2000-01-01"), index=range(4))
    s = cks.rank_signal(pd.Series([0.0, 0.0, 0.0, 1.0]), months)
    assert s.tolist() == pytest.approx([-1 / 6, -1 / 6, -1 / 6, 1 / 2])


def test_monthly_rank_corr_is_spearman(panel):
    panel.loc[::7, "x"] = np.nan
    corr = cks.monthly_rank_corr(panel["x"], panel["y"], panel["month"])
    for month, group in panel.dropna().groupby("month"):
        assert corr[month] == pytest.approx(spearmanr(group["x"], group["y"])[0])


def test_rank_decile_spread_is_mechanical(panel):
    """The decile spread of a rank signal is about 3.6 / N whatever the values."""
    s = cks.rank_signal(panel["x"], panel["month"])
    spread = cks.decile_spread(s, panel["month"])
    assert spread.to_numpy() == pytest.approx(3.6 / N, rel=0.01)


def test_signals_rebuild_kozak_managed_returns_data():
    signals = pull_kozak.load_signals(columns=["permno", "date", "re", "value"])
    managed = pull_kozak.load_managed_portfolios()["r_value"]
    again = cks.rank_signal(signals["value"], signals["date"])
    assert again.to_numpy() == pytest.approx(
        signals["value"].to_numpy(), abs=1e-8, nan_ok=True
    )
    rebuilt = cks.managed_returns(signals["value"], signals["re"], signals["date"])
    assert rebuilt.corr(managed) > 0.999
