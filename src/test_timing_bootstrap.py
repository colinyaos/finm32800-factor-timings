"""Unit tests for ``timing_bootstrap.py`` on synthetic returns (no data)."""

import numpy as np
import pandas as pd
import pytest

import timing
import timing_bootstrap as tb
from test_constrained_timing import synthetic_monthly


def test_block_indices_are_circular_blocks():
    rng = np.random.default_rng(0)
    idx = tb.block_indices(30, 50, 12, rng)
    assert idx.shape == (50, 30)
    assert idx.min() >= 0 and idx.max() < 30
    # within a block, each index follows the last (mod n)
    steps = (np.diff(idx[:, :12], axis=1)) % 30
    assert (steps == 1).all()


def test_vectorized_ratios_match_timing():
    rng = np.random.default_rng(1)
    r, b = rng.normal(0.01, 0.04, 200), rng.normal(0.005, 0.03, 200)
    assert tb.sharpe(r) == pytest.approx(timing.sharpe_ratio(pd.Series(r)))
    assert tb.information_ratio(r, b) == pytest.approx(
        timing.information_ratio(pd.Series(r), pd.Series(b))
    )
    # and row by row on a 2-d array
    stacked = tb.information_ratio(np.vstack([r, b]), np.vstack([b, r]))
    assert stacked[1] == pytest.approx(
        timing.information_ratio(pd.Series(b), pd.Series(r))
    )


def test_interval_covers_its_draws():
    draws = np.linspace(-1, 3, 4001)
    out = tb.interval(1.0, draws)
    assert out["lower"] == pytest.approx(-0.9, abs=1e-3)
    assert out["upper"] == pytest.approx(2.9, abs=1e-3)
    assert out["share_at_or_below_zero"] == pytest.approx(0.25, abs=1e-3)


def test_bootstrap_is_reproducible_and_matches_the_summary():
    monthly = synthetic_monthly()
    a = tb.bootstrap(monthly, draws=200)
    b = tb.bootstrap(monthly, draws=200)
    pd.testing.assert_frame_equal(a, b)
    stats = tb.ct.summary(monthly).set_index(["constraint", "period", "strategy"])[
        "information_ratio"
    ]
    ir = a[a["statistic"] == "ir"].set_index(["constraint", "period", "strategy"])
    for key, row in ir.iterrows():
        assert row["estimate"] == pytest.approx(stats[key])
        assert row["lower"] <= row["upper"]


def test_decay_rows_only_when_the_span_crosses_publication():
    crossing = tb.bootstrap(synthetic_monthly(), draws=50)
    assert set(crossing["statistic"]) >= {"ir_post_minus_pre", "decay_minus_none"}
    before = tb.bootstrap(synthetic_monthly(end="2017-12-01"), draws=50)
    assert "ir_post_minus_pre" not in set(before["statistic"])
