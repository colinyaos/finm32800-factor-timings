"""Replication targets: the paper's numbers and the tolerances we hold ourselves to.

Haddad, Kozak and Santosh (2020), "Factor Timing", Review of Financial
Studies 33(5). The numbers below are read from the published PDF; the
tolerances were fixed before any replication step (Tables 1-8) produced a
result, from the paper and the economics, not from our output.

Two levels, because the replication tests two different things:

- ``"kozak"``: our code on Kozak's posted deciles (``pull_kozak.py``), the
  paper's own portfolios. This **tests the code**. The inputs are the
  paper's, so the only slack is rounding in the published tables and
  numerical detail the paper does not state. Table 1 must match within
  one percentage point per PC (the paper rounds to 0.1, and a PC's share
  moves by a point or so if one of 50 anomalies is defined a little
  differently), and the cumulative five-PC share within two. Table 2 must
  reproduce the qualitative results: every coefficient with the paper's
  sign, the market and PC1 t-statistics within 1.0 of the paper's (a
  Newey-West t moves by a few tenths when a handful of months or the
  lag convention change, so 1.0 says "same inference"), and PC1 predictable
  out of sample (OOS R2 above 2%, half the paper's 4.8%).
- ``"ours"``: our code on our own CRSP/Compustat build. This **tests the
  data**. Our build uses today's data vintages and matches Kozak's
  long-short returns for 39 of 50 anomalies but his bm spreads for only 14
  (``replication_departures.md``), so the bar is the paper's economic
  claims, not its digits. Table 1: a dominant first PC of about a quarter
  of the variance (within 3 points) and a moderately strong factor
  structure, five PCs explaining about 60% (within 5 points). Table 2: the
  market and PC1 are predicted with the right (positive) sign, and PC1 is
  significantly predictable by its own bm (|t| > 2).

Headline targets of the later tables, one qualitative claim each, for
their owners to test (the paper's numbers are recorded beside them):

- Figure 1: predictability is concentrated in the largest PCs (the
  average IS and OOS R2 of PC1-PC5 above those of PC6-PC50).
- Table 3: the anomalies are predictable out of sample in total (total
  OOS R2 above zero; the paper has 0.93%).
- Table 6: factor timing beats factor investing out of sample (OOS Sharpe
  ratio 0.87 against 0.76 in the paper).
- Table 7: timing the factors raises the SDF's variance above timing the
  market alone (average conditional variance 2.96 against 1.71).
- Table 8: the SDF's variance relates to economic conditions with the
  paper's signs, wherever the paper finds the relation significant
  (``table8_checks``).
- Figure 2: the factor timing SDF's variance is higher in recessions
  than in expansions (4.9 against 2.7), and the market timing SDF's is
  less volatile than the factor timing SDF's (SD 0.29 against 2.17).

Each ``*_checks`` function returns a table with one row per check:
``check | value | target | passes``. Percentages are in percent (4.8 is
4.8%), as in the paper's tables. Checks that fail, and why, are listed in
``KNOWN_FAILURES``; ``replication_summary.py`` collects every check.
"""

import numpy as np
import pandas as pd

LEVELS = ("kozak", "ours")
PCS = [f"PC{i}" for i in range(1, 11)]
TABLE2_COLUMNS = ["MKT", "PC1", "PC2", "PC3", "PC4", "PC5"]

########################################################################################
## The paper's numbers
########################################################################################

# Table 1: percentage of variance explained by each anomaly PC (first-half PCA)
PAPER_TABLE1 = pd.Series(
    [25.8, 12.4, 10.3, 6.7, 4.8, 4.0, 3.6, 2.8, 2.2, 2.1], index=PCS, name="paper"
)
# The paper's own cumulative row (it rounds from unrounded shares: 38.3, not 38.2)
PAPER_TABLE1_CUMULATIVE = pd.Series(
    [25.8, 38.3, 48.5, 55.2, 60.0, 64.0, 67.6, 70.4, 72.6, 74.7], index=PCS
)

# Table 2: predicting the market and PC1-PC5 with their own bm. Rows: the
# coefficient, the Newey-West t (24-month Bartlett window, fn. 14), the
# bootstrap bias and p-value, the in-sample and the out-of-sample R2 (%)
PAPER_TABLE2 = pd.DataFrame(
    [
        [0.76, 4.32, 1.62, 1.80, 4.86, 1.56],
        [1.24, 4.31, 1.81, 2.01, 3.74, 0.78],
        [0.68, 0.36, 0.16, 0.18, 0.10, 0.08],
        [0.35, 0.00, 0.10, 0.07, 0.00, 0.48],
        [0.29, 3.96, 0.74, 0.56, 3.59, 0.50],
        [1.00, 4.82, 0.97, 0.47, 3.52, 0.55],
    ],
    index=["coef", "t_nw", "bias", "p_value", "r2", "oos_r2"],
    columns=TABLE2_COLUMNS,
)
# Table 2: placebo critical values of the OOS R2 (%), Kelly and Pruitt (2013)
PAPER_TABLE2_OOS_CRITICAL = pd.DataFrame(
    [
        [0.44, 0.49, 0.29, 0.21, 0.71, 0.59],
        [0.68, 0.97, 0.48, 0.37, 1.19, 0.96],
        [1.35, 1.73, 0.87, 0.84, 1.95, 1.71],
    ],
    index=["p90", "p95", "p99"],
    columns=TABLE2_COLUMNS,
)

# Table 3: total R2 (%) of the 50 anomalies from the PC forecasts (text, p. 1996)
PAPER_TABLE3_TOTAL_R2 = {"is": 1.03, "oos": 0.93}
# Table 3: each anomaly's IS and OOS R2 (%), in the paper's order (anomaly_map.csv)
# fmt: off
PAPER_TABLE3 = pd.DataFrame(
    {
        "is": [
            3.8, 1.8, -2.2, 3.7, 0.4, 0.8, 0.9, 2.4, -0.2, 1.8,
            0.6, 0.6, 0.7, 0.7, 0.6, 1.8, -0.1, 1.8, 1.2, 0.6,
            0.9, 1.2, 2.0, 0.5, 1.7, -0.0, 1.7, -0.5, 1.3, 0.1,
            2.8, 5.7, 3.6, 0.8, -0.9, 0.2, 0.7, 0.3, 0.3, 1.5,
            -0.6, -0.4, 1.2, 1.9, 0.6, -0.3, 4.3, -0.4, 2.1, 0.3,
        ],
        "oos": [
            4.5, 1.9, -4.7, 3.8, -0.2, 0.5, 0.7, 3.8, -0.1, 2.6,
            0.8, -1.0, -0.0, 0.4, -0.2, 1.3, -0.5, 1.9, 2.2, 0.7,
            1.2, -0.1, 1.2, 0.7, 1.7, 1.2, 2.5, -0.4, 1.4, -0.2,
            3.3, 5.5, 3.0, 1.3, -0.7, 0.0, 0.1, 0.5, 0.5, 0.6,
            -0.6, 0.1, 1.0, 1.6, -0.2, 0.1, 3.5, -0.6, 2.9, 0.5,
        ],
    }
)
# fmt: on
# Table 3: summary rows (%)
PAPER_TABLE3_SUMMARY = pd.DataFrame(
    {"is": [1.1, 0.8, 1.4], "oos": [1.0, 0.7, 1.7]}, index=["mean", "median", "sd"]
)

# Table 5: OOS total R2 and the mean, median and SD of the 50 anomalies' OOS
# R2 (%), by forecasting method. Rows: (paper's row, targets, predictors, method)
TABLE5_STATS = ["total", "mean", "median", "sd"]
PAPER_TABLE5 = pd.DataFrame(
    [
        [1, "50 Anom", "BM of Anom", "OLS", -133.73, -161.91, -123.12, 129.75],
        [2, "5 PCs", "Own BM", "OLS", 0.93, 1.00, 0.69, 1.69],
        [3, "5 PCs", "BM of PCs", "Ridge 1DoF", 0.01, 0.02, 0.02, 0.09],
        [4, "5 PCs", "BM of PCs", "Lasso 1DoF", 0.26, 0.27, 0.19, 0.56],
        [5, "5 PCs", "BM of PCs", "Lasso-OLS 1DoF", 0.76, 0.83, 0.61, 1.75],
        [6, "5 PCs", "PCs of BM", "Lasso-OLS 1DoF", 0.52, 0.59, 0.35, 1.17],
        [7, "5 PCs", "BM of PCs", "3PRF", 0.32, 0.36, 0.19, 0.96],
        [8, "50 Anom", "BM of Anom", "Lasso-OLS 1DoF", -2.79, -3.27, -1.04, 5.10],
        [9, "50 Anom", "BM of PCs", "Lasso-OLS 1DoF", 0.03, -0.06, -0.18, 2.33],
        [10, "50 Anom", "Own BM", "OLS", 0.50, 0.49, 0.11, 1.42],
        [11, "50 Anom", "Own BM", "Pooled", 0.48, 0.51, 0.42, 1.13],
        [12, "50 Anom", "BM of Anom", "3PRF", 0.16, 0.17, 0.12, 0.81],
        [13, "50 Anom", "Own Characteristic", "OLS", -2.94, -3.21, 0.03, 20.67],
        [14, "50 Anom", "Sentiment", "OLS", 0.17, 0.06, 0.01, 1.19],
        [15, "5 PCs", "Sentiment", "OLS", 0.19, 0.06, 0.01, 1.19],
        [16, "50 Anom", "Factor Momentum", "OLS", -0.49, -0.48, -0.32, 1.12],
        [17, "5 PCs", "Factor Momentum", "OLS", -0.08, -0.05, -0.23, 1.19],
    ],
    columns=["row", "targets", "predictors", "method", *TABLE5_STATS],
).set_index("row")

# Table 6: performance of the portfolio strategies (NaN where the paper has "--")
TABLE6_STRATEGIES = [
    "factor_investing",
    "market_timing",
    "factor_timing",
    "anomaly_timing",
    "pure_anomaly_timing",
]
PAPER_TABLE6 = pd.DataFrame(
    [
        [1.27, 1.23, 1.19, 1.19, 0.71],
        [0.76, 0.63, 0.87, 0.96, 0.77],
        [np.nan, -0.17, 0.36, 0.37, 0.35],
        [np.nan, -0.64, 0.42, 0.60, 0.59],
        [1.66, 1.69, 2.96, 2.92, 1.26],
    ],
    index=["is_sharpe", "oos_sharpe", "is_ir", "oos_ir", "expected_utility"],
    columns=TABLE6_STRATEGIES,
)

# Table 7: the SDF's conditional variance, its time-series mean and SD
TABLE7_ESTIMATES = ["factor_investing", "market_timing", "factor_timing"]
PAPER_TABLE7 = pd.DataFrame(
    [[1.67, 1.71, 2.96], [np.nan, 0.29, 2.17]],
    index=["mean_var", "std_var"],
    columns=TABLE7_ESTIMATES,
)

# Table 8: univariate regressions of the SDF variance on each (standardized)
# macro variable: the coefficient and the absolute t-statistic, for the factor
# timing SDF (``ft_*``) and the macro market timing SDF (``mt_*``), p. 2010
TABLE8_VARIABLES = [
    "dp",
    "gdp_growth",
    "mkt_vol",
    "sentiment",
    "civ",
    "cay",
    "term_spread",
    "inflation",
]
TABLE8_COLUMNS = ["ft_coef", "ft_t", "mt_coef", "mt_t"]
PAPER_TABLE8 = pd.DataFrame(
    [
        [-0.01, 0.03, 0.22, 2.86],
        [-0.37, 1.60, -0.34, 4.93],
        [0.44, 2.48, 0.30, 5.37],
        [-0.15, 0.60, -0.25, 3.35],
        [0.49, 2.19, -0.07, 0.97],
        [-0.42, 1.79, 0.23, 3.00],
        [-0.53, 2.36, 0.24, 3.35],
        [0.75, 3.26, 0.01, 0.08],
    ],
    index=TABLE8_VARIABLES,
    columns=TABLE8_COLUMNS,
)

########################################################################################
## Tolerances, fixed before any results (see the module docstring for the reasons)
########################################################################################

TABLE1_TOLERANCES = {
    # PCs held to the paper, and the allowed gap in percentage points
    "kozak": {"pcs": PCS[:5], "each_pp": 1.0, "cumulative_pp": 2.0},
    "ours": {"pcs": PCS[:1], "each_pp": 3.0, "cumulative_pp": 5.0},
}
TABLE1_CUMULATIVE_PCS = 5  # the cumulative share is checked at PC5

TABLE2_TOLERANCES = {
    "kozak": {
        "same_sign": TABLE2_COLUMNS,  # coefficient has the paper's sign
        "t_within": {"MKT": 1.0, "PC1": 1.0},  # |t - paper's t| at most this
        "min_abs_t": {},
        "min_oos_r2": {"PC1": 2.0},  # OOS R2 (%) above this
    },
    "ours": {
        "same_sign": ["MKT", "PC1"],  # the paper's are positive
        "t_within": {},
        "min_abs_t": {"PC1": 2.0},
        "min_oos_r2": {},
    },
}

TABLE3_MIN_TOTAL_OOS_R2 = 0.0  # total OOS R2 (%) above this
FIGURE1_TOP_PCS = 5  # the "large" PCs of Figure 1: the five the paper times

# Table 8: a coefficient is held to the paper's sign when the paper's |t| is
# above this (5%, two-sided). Kozak's deciles: both columns. Our build: the
# factor timing column only, the paper's own finding; the market timing
# column is "somewhat mechanical" (p. 2010) and its signs come from the
# macro data, which are the same for both sources.
TABLE8_SIGNIFICANT_T = 1.96
TABLE8_TOLERANCES = {"kozak": ("ft", "mt"), "ours": ("ft",)}

# Figure 2 (Section 4.2-4.3): the factor timing SDF's variance averages 4.9
# in NBER recessions and 2.7 in expansions (p. 2009); its SD is 2.17, the
# macro market timing SDF's 0.29 (p. 2008). Both claims are qualitative,
# so both levels hold the same bar: the ordering, not the digits.
PAPER_FIGURE2 = {
    "ft_recession_mean": 4.9,
    "ft_expansion_mean": 2.7,
    "ft_sd": 2.17,
    "mt_sd": 0.29,
}

# Checks that fail, found after the targets above were fixed (the targets are
# not changed): (level, check name) -> (one-line reason, where it is explained)
KNOWN_FAILURES = {
    ("kozak", "Table 8 market timing, mkt_vol coefficient sign"): (
        "volatility enters the multivariate market forecast negatively, so the "
        "market timing SDF variance falls with it (-0.08 against the paper's 0.30)",
        "replication_departures.md section 9 (Table 8 result)",
    ),
    ("ours", "Table 6 OOS Sharpe, factor timing"): (
        "factor timing's OOS Sharpe ratio is below factor investing's on our "
        "build, above it on Kozak's deciles: the gap is in our bm spreads",
        "replication_departures.md section 10 (Table 6)",
    ),
}


########################################################################################
## Checks
########################################################################################


def check(name, value, target, passes):
    """One row of a checks table."""
    return {"check": name, "value": value, "target": target, "passes": bool(passes)}


def known_failures(checks, level):
    """The checks of ``checks`` listed in ``KNOWN_FAILURES`` for ``level``."""
    return {name for (s, name) in KNOWN_FAILURES if s == level} & set(checks["check"])


def require_level(level):
    if level not in LEVELS:
        raise ValueError(f"level must be one of {LEVELS}, not {level!r}")


def table1_checks(shares, level):
    """Table 1 against the paper: ``shares`` is % variance explained by PC1, PC2, ...

    ``shares`` is a Series indexed ``PC1``, ``PC2``, ... (at least five).
    """
    require_level(level)
    tol = TABLE1_TOLERANCES[level]
    rows = []
    for pc in tol["pcs"]:
        gap = shares[pc] - PAPER_TABLE1[pc]
        rows.append(
            check(
                f"Table 1 {pc} share (%)",
                shares[pc],
                f"{PAPER_TABLE1[pc]} +/- {tol['each_pp']}",
                abs(gap) <= tol["each_pp"],
            )
        )
    k = TABLE1_CUMULATIVE_PCS
    cumulative = shares[PCS[:k]].sum()
    paper = PAPER_TABLE1_CUMULATIVE[PCS[k - 1]]
    rows.append(
        check(
            f"Table 1 cumulative share PC1-PC{k} (%)",
            cumulative,
            f"{paper} +/- {tol['cumulative_pp']}",
            abs(cumulative - paper) <= tol["cumulative_pp"],
        )
    )
    return pd.DataFrame(rows)


def table2_checks(table2, level):
    """Table 2 against the paper.

    ``table2`` has the layout of ``PAPER_TABLE2``: rows ``coef``, ``t_nw``
    and ``oos_r2`` (in %) at least, columns ``MKT``, ``PC1``, ... ``PC5``.
    """
    require_level(level)
    tol = TABLE2_TOLERANCES[level]
    rows = []
    for col in tol["same_sign"]:
        coef, paper = table2.loc["coef", col], PAPER_TABLE2.loc["coef", col]
        rows.append(
            check(
                f"Table 2 {col} coefficient sign",
                coef,
                f"same sign as {paper}",
                np.sign(coef) == np.sign(paper),
            )
        )
    for col, gap in tol["t_within"].items():
        t, paper = table2.loc["t_nw", col], PAPER_TABLE2.loc["t_nw", col]
        rows.append(
            check(
                f"Table 2 {col} Newey-West t",
                t,
                f"{paper} +/- {gap}",
                abs(t - paper) <= gap,
            )
        )
    for col, minimum in tol["min_abs_t"].items():
        t = table2.loc["t_nw", col]
        rows.append(
            check(f"Table 2 {col} |Newey-West t|", t, f"> {minimum}", abs(t) > minimum)
        )
    for col, minimum in tol["min_oos_r2"].items():
        r2 = table2.loc["oos_r2", col]
        rows.append(
            check(f"Table 2 {col} OOS R2 (%)", r2, f"> {minimum}", r2 > minimum)
        )
    return pd.DataFrame(rows)


def figure1_checks(r2, level):
    """Figure 1: predictability is concentrated in the largest PCs.

    The paper (Section 2.3.3) reads Figure 1 as "only large PCs are strongly
    predictable in- and out-of-sample by their own bm ratios", and builds its
    method on it: it times only the first five PCs. The figure gives no
    numbers, so the target is that ordering, not digits: the average R2 of
    PC1-PC5 is above the average of PC6-PC50, both in sample and out of
    sample. Averages, not every PC, because the paper's own figure has small
    PCs with sizable in-sample R2 (PC29 about 2.6%, above PC2, PC3 and PC5)
    and large PCs with little (PC2, PC3, PC5 below 1%). The claim is
    qualitative, so both levels hold the same bar: Kozak's deciles test that
    our code reproduces it, our build that the data does too.

    ``r2`` has one row per PC (``PC1`` ... ``PC50``, other rows such as
    ``MKT`` are ignored) and columns ``r2`` and ``oos_r2``, in %.
    """
    require_level(level)
    pcs = [i for i in r2.index if i.startswith("PC")]
    top, rest = pcs[:FIGURE1_TOP_PCS], pcs[FIGURE1_TOP_PCS:]
    k = FIGURE1_TOP_PCS
    rows = []
    for col, label in [("r2", "IS"), ("oos_r2", "OOS")]:
        top_mean, rest_mean = r2.loc[top, col].mean(), r2.loc[rest, col].mean()
        rows.append(
            check(
                f"Figure 1 mean {label} R2 of PC1-PC{k} (%)",
                top_mean,
                f"> mean of PC{k + 1}-PC{len(pcs)} ({rest_mean:.2f})",
                top_mean > rest_mean,
            )
        )
    return pd.DataFrame(rows)


def table3_checks(total_oos_r2):
    """Table 3: the total OOS R2 (%) of the 50 anomalies is positive."""
    return pd.DataFrame(
        [
            check(
                "Table 3 total OOS R2 (%)",
                total_oos_r2,
                f"> {TABLE3_MIN_TOTAL_OOS_R2}",
                total_oos_r2 > TABLE3_MIN_TOTAL_OOS_R2,
            )
        ]
    )


def table6_checks(oos_sharpe):
    """Table 6: factor timing's OOS Sharpe ratio beats factor investing's.

    ``oos_sharpe`` maps strategy names (``TABLE6_STRATEGIES``) to OOS Sharpe
    ratios.
    """
    timing, investing = oos_sharpe["factor_timing"], oos_sharpe["factor_investing"]
    return pd.DataFrame(
        [
            check(
                "Table 6 OOS Sharpe, factor timing",
                timing,
                f"> factor investing ({investing:.2f})",
                timing > investing,
            )
        ]
    )


def table7_checks(mean_var):
    """Table 7: the average SDF variance is higher with factor timing than
    with market timing.

    ``mean_var`` maps estimates (``TABLE7_ESTIMATES``) to the time-series
    average of the SDF's conditional variance.
    """
    timing, market = mean_var["factor_timing"], mean_var["market_timing"]
    return pd.DataFrame(
        [
            check(
                "Table 7 average SDF variance, factor timing",
                timing,
                f"> market timing ({market:.2f})",
                timing > market,
            )
        ]
    )


def table8_checks(table8, level):
    """Table 8: the paper's significant coefficients keep their sign.

    ``table8`` has the layout of ``PAPER_TABLE8``: one row per variable of
    ``TABLE8_VARIABLES``, columns ``ft_coef`` and ``mt_coef`` at least. For
    each column the level checks (``TABLE8_TOLERANCES``), every variable
    whose paper |t| is above ``TABLE8_SIGNIFICANT_T`` must have the paper's
    sign. Insignificant coefficients are not checked: their sign is noise.
    """
    require_level(level)
    labels = {"ft": "factor timing", "mt": "market timing"}
    rows = []
    for col in TABLE8_TOLERANCES[level]:
        significant = PAPER_TABLE8[f"{col}_t"] > TABLE8_SIGNIFICANT_T
        for var in PAPER_TABLE8.index[significant]:
            coef = table8.loc[var, f"{col}_coef"]
            paper = PAPER_TABLE8.loc[var, f"{col}_coef"]
            rows.append(
                check(
                    f"Table 8 {labels[col]}, {var} coefficient sign",
                    coef,
                    f"same sign as {paper}",
                    np.sign(coef) == np.sign(paper),
                )
            )
    return pd.DataFrame(rows)


def figure2_checks(variances, recession, level):
    """Figure 2: the SDF's variance is higher in recessions, and timing the
    factors makes it far more volatile than timing the market.

    ``variances`` has columns ``ft`` (factor timing) and ``mt`` (macro market
    timing), one row per month; ``recession`` is 1 in NBER recession months
    and 0 otherwise, on the same rows. Two checks, at both levels:

    - the factor timing variance averages more in recession months than in
      expansion months (paper 4.9 against 2.7);
    - the market timing variance has a smaller SD than the factor timing
      variance (paper 0.29 against 2.17).

    The second check is not blind: the Table 8 runs had already shown the
    two SDs (0.76 against 2.14 on Kozak's deciles, with ``SENT_ORTH``) when
    it was written. The first had not been computed.
    """
    require_level(level)
    in_recession = recession.astype(bool)
    ft = variances["ft"]
    rec, exp = ft[in_recession].mean(), ft[~in_recession].mean()
    ft_sd, mt_sd = ft.std(), variances["mt"].std()
    paper = PAPER_FIGURE2
    return pd.DataFrame(
        [
            check(
                "Figure 2 factor timing SDF variance, recessions",
                rec,
                f"> expansions ({exp:.2f}); paper "
                f"{paper['ft_recession_mean']} vs {paper['ft_expansion_mean']}",
                rec > exp,
            ),
            check(
                "Figure 2 SD of market timing SDF variance",
                mt_sd,
                f"< factor timing ({ft_sd:.2f}); paper "
                f"{paper['mt_sd']} vs {paper['ft_sd']}",
                mt_sd < ft_sd,
            ),
        ]
    )
