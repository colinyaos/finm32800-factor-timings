"""Bootstrap intervals for the constrained timing results.

Reads ``constrained_timing_monthly.parquet`` (``constrained_timing.py``) and
resamples months with a circular block bootstrap: blocks of ``BLOCK``
months, so autocorrelation and volatility clusters survive, and ``DRAWS``
draws with a fixed seed. Within one design, source and evaluation period,
every series is resampled with the same months, so differences between
constraints and strategies keep their correlation. All settings were fixed
before the results (README, Extension).

Statistics, for every timing strategy (all but factor investing), each run
at the main leverage cap:

- ``ir``: the information ratio over factor investing under the same
  constraint (the primary criterion);
- ``ir_minus_none``: that information ratio minus the unconstrained one
  (below zero: the constraint "weakens" timing);
- ``sharpe_minus_none``: the Sharpe ratio minus the unconstrained one;
- ``ir_minus_legs_unconstrained`` (C3 only): the information ratio minus
  that of the same strategy on the same legs without the constraint;
- ``ir_post_minus_pre`` (``real_time``, when it spans 2018): the
  information ratio after 2018 minus before, the two periods resampled
  independently;
- ``decay_minus_none``: that change minus the unconstrained one (above
  zero: timing under the constraint holds up better after publication).

Output: ``OUTPUT_DIR / "timing_bootstrap.csv"``: one row per statistic,
with the point estimate, the 95% percentile interval and the share of
draws at or below zero.
"""

import zlib

import numpy as np
import pandas as pd

import constrained_timing as ct
import timing
from settings import PUBLICATION_DATE, config

OUTPUT_DIR = config("OUTPUT_DIR")

BLOCK = 12  # months
DRAWS = 5000
SEED = 0
LEVEL = 0.95
CHUNK = 500  # draws computed at once
BOOTSTRAP_NAME = "timing_bootstrap"
NONE = "none"
LEGS_FREE = "legs_unconstrained"
BENCHMARK = "factor_investing"
TIMING = [s for s in timing.STRATEGIES if s != BENCHMARK]


########################################################################################
## Resampling
########################################################################################


def block_indices(n, draws, block, rng):
    """``(draws, n)`` row indices: circular blocks of ``block`` months."""
    blocks = -(-n // block)
    starts = rng.integers(0, n, size=(draws, blocks))
    idx = (starts[:, :, None] + np.arange(block)) % n
    return idx.reshape(draws, -1)[:, :n]


def sharpe(r):
    """Annualized Sharpe ratio along the last axis."""
    return np.sqrt(timing.MONTHS_PER_YEAR) * r.mean(-1) / r.std(-1, ddof=1)


def information_ratio(r, b):
    """``timing.information_ratio`` along the last axis."""
    rc = r - r.mean(-1, keepdims=True)
    bc = b - b.mean(-1, keepdims=True)
    slope = (rc * bc).sum(-1) / (bc * bc).sum(-1)
    alpha = r.mean(-1) - slope * b.mean(-1)
    residual = r - slope[..., None] * b
    return np.sqrt(timing.MONTHS_PER_YEAR) * alpha / residual.std(-1, ddof=1)


def statistics(returns, empty):
    """Every statistic of one resample, from ``(..., n)`` arrays.

    ``returns`` maps ``(constraint, strategy)`` to returns, ``empty`` is the
    set of series that hold nothing (their statistics are NaN). Returns a
    dict from ``(constraint, strategy, statistic)`` to an array.
    """
    out = {}
    constraints = {c for c, _ in returns}
    for c in constraints:
        b = returns[(c, BENCHMARK)]
        for s in TIMING:
            bad = (c, s) in empty or (c, BENCHMARK) in empty
            r = returns[(c, s)]
            nan = np.full(r.shape[:-1], np.nan)
            out[(c, s, "ir")] = nan if bad else information_ratio(r, b)
            out[(c, s, "sharpe")] = nan if (c, s) in empty else sharpe(r)
    for c in constraints - {NONE}:
        for s in TIMING:
            out[(c, s, "ir_minus_none")] = out[(c, s, "ir")] - out[(NONE, s, "ir")]
            out[(c, s, "sharpe_minus_none")] = (
                out[(c, s, "sharpe")] - out[(NONE, s, "sharpe")]
            )
            if c == "no_short_legs" and LEGS_FREE in constraints:
                out[(c, s, "ir_minus_legs_unconstrained")] = (
                    out[(c, s, "ir")] - out[(LEGS_FREE, s, "ir")]
                )
    return {k: v for k, v in out.items() if k[2] != "sharpe"}


def wide(run_group):
    """``{(constraint, strategy): returns}`` and the empty series of a group."""
    table = run_group.pivot_table(
        index="month", columns=["constraint", "strategy"], values="ret"
    )
    gross = run_group.groupby(["constraint", "strategy"])["gross"].mean()
    empty = set(gross[gross < ct.EMPTY_EXPOSURE].index)
    return {k: table[k].to_numpy() for k in table.columns}, empty


def resample(returns, empty, seed, draws=DRAWS, block=BLOCK):
    """Point estimates and ``(draws,)`` resampled values of every statistic."""
    point = statistics(returns, empty)
    n = len(next(iter(returns.values())))
    rng = np.random.default_rng(seed)
    parts = {k: [] for k in point}
    for start in range(0, draws, CHUNK):
        idx = block_indices(n, min(CHUNK, draws - start), block, rng)
        stats = statistics({k: v[idx] for k, v in returns.items()}, empty)
        for k, v in stats.items():
            parts[k].append(v)
    return point, {k: np.concatenate(v) for k, v in parts.items()}


def seed_for(*labels):
    """A seed that depends only on the labels, so runs are reproducible."""
    return zlib.crc32("|".join(map(str, (SEED, *labels))).encode())


def interval(point, draws, level=LEVEL):
    low, high = np.nanquantile(draws, [(1 - level) / 2, (1 + level) / 2])
    if np.isnan(point):
        low = high = np.nan
    return {
        "estimate": point,
        "lower": low,
        "upper": high,
        "share_at_or_below_zero": np.nan if np.isnan(point) else np.mean(draws <= 0),
    }


########################################################################################
## Every design, source and period
########################################################################################


def bootstrap(monthly, draws=DRAWS, block=BLOCK):
    """The table described in the module docstring, from the monthly frame."""
    monthly = ct.main_runs(monthly)
    rows = []
    for (design, source), group in monthly.groupby(["design", "source"], sort=False):
        months = pd.DatetimeIndex(sorted(group["month"].unique()))
        spans = ct.periods(months)
        samples = {}
        for period, mask in spans.items():
            part = group[group["month"].isin(months[mask])]
            returns, empty = wide(part)
            seed = seed_for(design, source, period)
            point, values = resample(returns, empty, seed, draws, block)
            samples[period] = (point, values)
            for (c, s, stat), v in values.items():
                rows.append(
                    {"design": design, "source": source, "period": period}
                    | {"constraint": c, "strategy": s, "statistic": stat}
                    | interval(point[(c, s, stat)], v)
                )
        rows += decay(design, source, months, samples)
    order = ["design", "source", "period", "constraint", "strategy", "statistic"]
    return pd.DataFrame(rows).sort_values(order, kind="stable", ignore_index=True)


def decay(design, source, months, samples):
    """``ir_post_minus_pre`` and ``decay_minus_none``, if the span has both
    parts. The parts were resampled independently, so their draws pair up."""
    labels = list(samples)
    if len(labels) < 3:
        return []
    whole, pre, post = labels  # periods() order: whole span, before, after
    rows = []
    change = {}
    for key in samples[pre][1]:
        c, s, stat = key
        if stat != "ir":
            continue
        point = samples[post][0][key] - samples[pre][0][key]
        values = samples[post][1][key] - samples[pre][1][key]
        change[(c, s)] = (point, values)
    for (c, s), (point, values) in change.items():
        rows.append(
            {"design": design, "source": source, "period": whole}
            | {"constraint": c, "strategy": s, "statistic": "ir_post_minus_pre"}
            | interval(point, values)
        )
        if c != NONE:
            p0, v0 = change[(NONE, s)]
            rows.append(
                {"design": design, "source": source, "period": whole}
                | {"constraint": c, "strategy": s, "statistic": "decay_minus_none"}
                | interval(point - p0, values - v0)
            )
    return rows


def main():
    monthly = pd.read_parquet(OUTPUT_DIR / f"{ct.RESULTS_NAME}_monthly.parquet")
    table = bootstrap(monthly)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUTPUT_DIR / f"{BOOTSTRAP_NAME}.csv", index=False)
    primary = table[
        (table["statistic"].isin(["ir", "ir_minus_none", "decay_minus_none"]))
        & (table["strategy"] == "factor_timing")
    ]
    with pd.option_context("display.width", 200, "display.max_rows", 500):
        print(f"Publication date: {PUBLICATION_DATE:%Y-%m}")
        print(primary.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
