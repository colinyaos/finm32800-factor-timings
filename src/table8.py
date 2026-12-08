"""Table 8 of Haddad, Kozak and Santosh (2020): SDF variance and the macroeconomy.

Each row is a univariate regression of the monthly conditional variance of
the SDF, ``12 * w_t' Sigma w_t`` (annualized, as in Table 7), on one macro
variable, standardized over the sample (the paper: "We standardized these
variables"). The table reports the slope and its absolute t-statistic,
Newey-West with 6 lags (``predictive.slope_and_nw_t``, ``NW_LAGS``), for two
SDFs. The paper does not say which t-statistic it reports; 6 lags is
inferred from Kozak's deciles, where it matches the paper's factor timing
t-statistics best of OLS and Newey-West 6, 12 and 24 lags (Table 2 keeps
the 24 lags its footnote 14 states; ``replication_departures.md`` section 9):

- **Factor timing**: the paper's estimate (Figure 2's solid line, Table 7):
  the market and PC1-PC5 forecast by their own bm, in sample, 1974-2017.
- **Market timing**: the PCs' expected returns held at their means, the
  market's set to the fitted value of a multivariate regression of the
  excess market return on the seven predictors of Table 8's note: D/P,
  market volatility, term spread, corporate spread, cay, GDP growth and
  sentiment (Figure 2's note also lists CAPE E/P; we follow the table's).
  Same covariance matrix as Table 7, so only the expected returns differ.

Both series come from ``timing.py``'s public functions (``windows``,
``estimate``, ``expected_returns``, ``mean_variance_weights``,
``sdf_variance``). The macro variables are ``macro.py``'s, each known at
the end of the month before the row (``macro.predictors``); common
idiosyncratic volatility is orthogonalized to market volatility over the
sample, as the paper's note says.

For Kozak's deciles and our build, beside the paper's numbers, each checked
against ``replication_targets.table8_checks``, and our build again to the
last month every macro variable covers (the update, ``macro_end``: cay
ends first, so it stops before ``UPDATE_END``), checked at the "ours" level
for information only.

Outputs, in ``OUTPUT_DIR``: ``table8.csv`` and ``table8.tex``.
"""

import pandas as pd

import macro
import predictive
import preprocessing
import replication_targets
import timing
from settings import UPDATE_END, config

OUTPUT_DIR = config("OUTPUT_DIR")

TABLE8_NAME = "table8"
VARIABLES = replication_targets.TABLE8_VARIABLES
COLUMNS = replication_targets.TABLE8_COLUMNS
# Table 8's note: the predictors of the market timing SDF's market forecast
MARKET_TIMING_PREDICTORS = [
    "dp",
    "mkt_vol",
    "term_spread",
    "corp_spread",
    "cay",
    "gdp_growth",
    "sentiment",
]
VARIABLE_LABELS = {
    "dp": "D/P",
    "gdp_growth": "GDP growth",
    "mkt_vol": "Market volatility",
    "sentiment": "Sentiment",
    "civ": "Common idio. volatility",
    "cay": "cay",
    "term_spread": "Term premium",
    "inflation": "Inflation",
}
COLUMN_LABELS = {
    "ft_coef": ("Factor timing", "coef"),
    "ft_t": ("Factor timing", "|t|"),
    "mt_coef": ("Market timing", "coef"),
    "mt_t": ("Market timing", "|t|"),
}
SOURCE_LABELS = {"paper": "Paper", "kozak": "Kozak's deciles", "ours": "Our build"}
# The update ends where the macro data do (``macro_end``), not at UPDATE_END
UPDATE_LABEL = "Our build, to {end:%Y-%m}"
# Newey-West lags of the t-statistics: inferred from Kozak's deciles, not
# stated (Table 2's 24 lags, ``predictive.NW_LAGS``, are the paper's own)
NW_LAGS = 6

CAPTION = (
    "SDF variance and macroeconomic variables, as in Table 8 of Haddad, Kozak and "
    "Santosh (2020): slopes and absolute Newey-West t-statistics (6 lags) of "
    "univariate regressions of the annualized conditional SDF variance on each "
    "standardized variable, 1974-2017. Market timing sets the expected market "
    "return to its fitted value on D/P, market volatility, term spread, corporate "
    "spread, cay, GDP growth and sentiment, and the PCs' to their means. The "
    "update (our build) keeps the method and runs 1974-01 to {end:%Y-%m}, the "
    "last month every macro variable covers (cay ends first)."
)


def sdf_variance(mu, est):
    """Annualized SDF variance of the mean-variance portfolio of ``mu``."""
    weights = timing.mean_variance_weights(mu, est.sigma)
    return timing.sdf_variance(weights, est.sigma)


def in_sample_estimates(returns, predictors, first_half):
    """Table 7's estimates: own-bm forecasts and Sigma, fitted on 1974-2017."""
    estimation, _ = timing.windows(first_half, "is")
    return timing.estimate(returns, predictors, estimation)


def market_forecast(mkt_ret, X):
    """Fitted values of OLS of ``mkt_ret`` on a constant and the columns of ``X``."""
    coef = predictive.ols(mkt_ret.to_numpy(), X.to_numpy())
    return pd.Series(coef[0] + X.to_numpy() @ coef[1:], index=X.index)


def sdf_variances(returns, predictors, first_half, macro_x=None):
    """The factor timing and macro market timing SDF variances, one row per month.

    ``returns`` and ``predictors`` are ``FactorInputs.factors(5)``; ``macro_x``
    holds the ``MARKET_TIMING_PREDICTORS`` on the same rows. Without
    ``macro_x``, factor timing only (it needs no macro data).
    """
    est = in_sample_estimates(returns, predictors, first_half)
    mus = timing.expected_returns(est)
    out = {"ft": sdf_variance(mus["factor_timing"], est)}
    if macro_x is not None:
        market_timing = mus["market_timing"].copy()
        market_timing[timing.MARKET] = market_forecast(
            returns[timing.MARKET], macro_x[MARKET_TIMING_PREDICTORS]
        )
        out["mt"] = sdf_variance(market_timing, est)
    return pd.DataFrame(out)


def standardize(x):
    return (x - x.mean()) / x.std()


def univariate_regressions(variance, X, lags=NW_LAGS):
    """Slope and absolute Newey-West t (``lags``) of ``variance`` on each
    standardized column."""
    rows = {}
    for col in X:
        x = standardize(X[col]).to_numpy()
        b, t = predictive.slope_and_nw_t(variance.to_numpy(), x, lags)
        rows[col] = {"coef": b, "t": abs(t)}
    return pd.DataFrame.from_dict(rows, orient="index")


def macro_end(macro_df, end=UPDATE_END):
    """The last month, from the sample's start to ``end``, up to which every
    Table 8 variable and market timing predictor is available (lagged, as
    ``macro.predictors``): the end of the update of Table 8 and Figure 2's
    market timing line."""
    months = preprocessing.sample_months(end=end)
    X = macro.predictors(macro_df, months)
    complete = X[sorted(set(VARIABLES) | set(MARKET_TIMING_PREDICTORS))].notna()
    gaps = ~complete.all(axis=1).to_numpy()
    if gaps[0]:
        raise ValueError("macro data missing in the first month of the sample")
    return months[-1] if not gaps.any() else months[gaps.argmax() - 1]


def table8_variables(macro_df, months):
    """The macro variables on each month's row, CIV orthogonalized to volatility."""
    X = macro.predictors(macro_df, months)
    X["civ"] = macro.orthogonalize(X["civ"], X["mkt_vol"])
    missing = X[sorted(set(VARIABLES) | set(MARKET_TIMING_PREDICTORS))].isna().any()
    if missing.any():
        raise ValueError(
            f"macro data missing in the sample: {list(missing[missing].index)}"
        )
    return X


def table8(inputs, macro_df):
    """Table 8 for one source: rows ``VARIABLES``, columns ``COLUMNS``."""
    X = table8_variables(macro_df, inputs.dates)
    returns, predictors = inputs.factors(timing.N_FACTORS)
    variances = sdf_variances(returns, predictors, inputs.first_half, X)
    out = {}
    for sdf in ("ft", "mt"):
        reg = univariate_regressions(variances[sdf], X[VARIABLES])
        out[f"{sdf}_coef"], out[f"{sdf}_t"] = reg["coef"], reg["t"]
    return pd.DataFrame(out)[COLUMNS].loc[VARIABLES]


def combined_table(tables, update_end=None):
    """The paper's block, then one per source; ``"update"`` ends at ``update_end``."""
    labels = dict(SOURCE_LABELS)
    if "update" in tables:
        labels["update"] = UPDATE_LABEL.format(end=update_end)
    blocks = {"paper": replication_targets.PAPER_TABLE8} | tables
    out = pd.concat({labels[k]: v for k, v in blocks.items()})
    return out.rename_axis(["source", "variable"])


def write_table(table, update_end, output_dir=OUTPUT_DIR):
    table.to_csv(output_dir / f"{TABLE8_NAME}.csv", float_format="%.3f")
    wide = table.rename(index=VARIABLE_LABELS, level="variable")
    wide.columns = pd.MultiIndex.from_tuples([COLUMN_LABELS[c] for c in wide])
    latex = wide.to_latex(
        float_format="{:.2f}".format,
        na_rep="--",
        caption=CAPTION.format(end=update_end),
        label=f"tab:{TABLE8_NAME}",
        position="htbp",
        escape=True,
        multicolumn_format="c",
    )
    (output_dir / f"{TABLE8_NAME}.tex").write_text(latex, encoding="utf-8")


def main():
    macro_df = macro.load_macro()
    tables, checks = {}, []
    for source in ("kozak", "ours"):  # the paper's portfolios first
        tables[source] = table8(preprocessing.build_inputs(source), macro_df)
        level_checks = replication_targets.table8_checks(tables[source], source)
        checks.append(level_checks.assign(source=source))
    # the update: our build to the last month the macro data cover, same
    # method (checked at the "ours" level for information, not as a target)
    end = macro_end(macro_df)
    tables["update"] = table8(preprocessing.build_inputs("ours", end=end), macro_df)
    update_checks = replication_targets.table8_checks(tables["update"], "ours")
    table = combined_table(tables, end)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    write_table(table, end)
    with pd.option_context("display.width", 200):
        print(table.round(2).to_string())
        print()
        print(pd.concat(checks, ignore_index=True).round(2).to_string(index=False))
        print()
        print(f"Update to {end:%Y-%m}, for information (not a target):")
        print(update_checks.round(2).to_string(index=False))
    for (source, name), (reason, where) in replication_targets.KNOWN_FAILURES.items():
        if name.startswith("Table 8"):
            print(f"\nKnown failure ({source}): {name}\n  {reason} ({where})")


if __name__ == "__main__":
    main()
