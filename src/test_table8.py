"""Tests for ``table8.py`` and ``replication_targets.table8_checks``.

The method and check tests run offline on synthetic data. The data-backed
test builds the table for both sources; it is skipped until the data it
needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import macro
import preprocessing
import replication_targets as rt
import table7
import table8
import timing
from settings import UPDATE_END


def synthetic_factors(n=240, seed=0):
    """Six factor returns predictable by their own predictor, and a split."""
    rng = np.random.default_rng(seed)
    cols = [timing.MARKET] + [f"PC{i}" for i in range(1, 6)]
    idx = pd.date_range("1974-01-01", periods=n, freq="MS")
    predictors = pd.DataFrame(rng.normal(size=(n, 6)), index=idx, columns=cols)
    returns = 0.01 + 0.005 * predictors + 0.04 * rng.normal(size=(n, 6))
    first_half = pd.Series(np.arange(n) < n // 2, index=idx)
    return returns, predictors, first_half


def test_factor_timing_variance_is_table7s():
    returns, predictors, first_half = synthetic_factors()
    macro_x = pd.DataFrame(
        np.random.default_rng(1).normal(size=(len(returns), 7)),
        index=returns.index,
        columns=table8.MARKET_TIMING_PREDICTORS,
    )
    v = table8.sdf_variances(returns, predictors, first_half, macro_x)
    stats = timing.evaluate_strategies(returns, predictors, first_half, "is")
    assert v["ft"].mean() == pytest.approx(
        stats.loc["factor_timing", "sdf_variance_mean"]
    )
    assert v["ft"].std() == pytest.approx(stats.loc["factor_timing", "sdf_variance_sd"])


def test_market_timing_on_the_markets_own_bm_is_table7s_market_timing():
    # with the market's bm as the only macro predictor, the macro forecast is
    # the own-bm forecast, so the SDF variance is Table 7's market timing
    returns, predictors, first_half = synthetic_factors()
    est = timing.estimate(returns, predictors, np.ones(len(returns), dtype=bool))
    fitted = table8.market_forecast(returns[timing.MARKET], predictors[[timing.MARKET]])
    assert fitted.to_numpy() == pytest.approx(est.forecasts[timing.MARKET].to_numpy())
    stats = timing.evaluate_strategies(returns, predictors, first_half, "is")
    mu = timing.expected_returns(est)["market_timing"]
    assert table8.sdf_variance(mu, est).mean() == pytest.approx(
        stats.loc["market_timing", "sdf_variance_mean"]
    )


def test_univariate_regressions_recover_a_known_slope():
    rng = np.random.default_rng(2)
    X = pd.DataFrame({"a": rng.normal(size=500) * 3, "b": rng.normal(size=500)})
    y = pd.Series(2.0 + 0.5 * (X["a"] - X["a"].mean()) / X["a"].std())
    y += 0.01 * rng.normal(size=500)
    reg = table8.univariate_regressions(y, X)
    assert reg.loc["a", "coef"] == pytest.approx(0.5, abs=0.01)  # per SD of a
    assert reg.loc["a", "t"] > 10 and reg.loc["b", "t"] < 3
    assert (reg["t"] >= 0).all()  # absolute t, as the paper reports


def test_table8_variables_orthogonalize_civ_and_need_every_month():
    idx = pd.date_range("1999-12-01", periods=61, freq="MS")
    rng = np.random.default_rng(3)
    m = pd.DataFrame(
        rng.normal(size=(61, len(macro.MACRO_COLUMNS))),
        index=idx,
        columns=macro.MACRO_COLUMNS,
    )
    m["civ"] += 3 * m["mkt_vol"]
    sample = idx[1:]
    X = table8.table8_variables(m, sample)
    assert X["civ"].corr(X["mkt_vol"]) == pytest.approx(0, abs=1e-12)
    m.loc[idx[10], "cay"] = np.nan
    with pytest.raises(ValueError, match="cay"):
        table8.table8_variables(m, sample)


@pytest.mark.parametrize("level", rt.LEVELS)
def test_paper_passes_its_own_table8_checks(level):
    checks = rt.table8_checks(rt.PAPER_TABLE8, level)
    assert checks["passes"].all()
    # Kozak: 4 significant factor timing + 6 market timing coefficients
    assert len(checks) == {"kozak": 10, "ours": 4}[level]


def test_table8_checks_test_only_significant_signs():
    t8 = rt.PAPER_TABLE8.copy()
    t8.loc["dp", "ft_coef"] = 0.5  # |t| 0.03 in the paper: not checked
    t8.loc["civ", "mt_coef"] = 0.5  # |t| 0.97: not checked
    assert rt.table8_checks(t8, "kozak")["passes"].all()

    t8 = rt.PAPER_TABLE8.copy()
    t8.loc["inflation", "ft_coef"] = -0.1  # |t| 3.26: checked at both levels
    assert not rt.table8_checks(t8, "kozak")["passes"].all()
    assert not rt.table8_checks(t8, "ours")["passes"].all()

    t8 = rt.PAPER_TABLE8.copy()
    t8.loc["gdp_growth", "mt_coef"] = 0.1  # market timing: Kozak level only
    assert not rt.table8_checks(t8, "kozak")["passes"].all()
    assert rt.table8_checks(t8, "ours")["passes"].all()


def test_combined_table_layout():
    one = pd.DataFrame(1.0, index=table8.VARIABLES, columns=table8.COLUMNS)
    table = table8.combined_table({"ours": one})
    assert table.loc[("Paper", "inflation"), "ft_coef"] == 0.75
    assert table.loc[("Our build", "dp"), "mt_t"] == 1.0


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table8_meets_targets_data(source):
    inputs = preprocessing.build_inputs(source)
    table = table8.table8(inputs, macro.load_macro())
    assert np.isfinite(table.to_numpy()).all()
    checks = rt.table8_checks(table, source)
    failed = set(checks.loc[~checks["passes"], "check"])
    known = rt.known_failures(checks, source)
    assert failed == known, f"\n{checks.to_string(index=False)}"
    # the factor timing series is Table 7's
    t7 = table7.sdf_table(inputs)
    X = table8.table8_variables(macro.load_macro(), inputs.dates)
    returns, predictors = inputs.factors(timing.N_FACTORS)
    v = table8.sdf_variances(returns, predictors, inputs.first_half, X)
    assert v["ft"].mean() == pytest.approx(t7.loc["mean_var", "factor_timing"])


def test_combined_table_labels_the_update_with_its_end():
    one = pd.DataFrame(1.0, index=table8.VARIABLES, columns=table8.COLUMNS)
    table = table8.combined_table({"ours": one, "update": one}, pd.Timestamp("2019-12"))
    sources = table.index.get_level_values("source").unique().tolist()
    assert sources == ["Paper", "Our build", "Our build, to 2019-12"]


def complete_macro():
    months = pd.date_range("1973-12-01", UPDATE_END, freq="MS")
    return pd.DataFrame(1.0, index=months, columns=macro.MACRO_COLUMNS)


def test_macro_end_is_the_last_month_every_variable_covers():
    df = complete_macro()
    assert table8.macro_end(df) == pd.Timestamp(UPDATE_END).replace(day=1)
    # cay's last value is 2019-11: known at the end of 2019-11, so it
    # predicts 2019-12 and nothing after
    df.loc["2019-12-01":, "cay"] = np.nan
    assert table8.macro_end(df) == pd.Timestamp("2019-12-01")
    # an earlier gap in a variable that is still reported later ends it too
    df.loc["2000-05-01", "civ"] = np.nan
    assert table8.macro_end(df) == pd.Timestamp("2000-05-01")
    df.loc["1973-12-01", "dp"] = np.nan
    with pytest.raises(ValueError, match="first month"):
        table8.macro_end(df)


def test_table8_update_data():
    macro_df = macro.load_macro()
    end = table8.macro_end(macro_df)
    assert end < pd.Timestamp(UPDATE_END)
    # the month after the end lacks cay, the variable that ends first
    after = macro.predictors(macro_df, [end + pd.DateOffset(months=1)])
    assert after["cay"].isna().all()
    table = table8.table8(preprocessing.build_inputs("ours", end=end), macro_df)
    assert np.isfinite(table.to_numpy()).all()
