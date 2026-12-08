# Departures from the paper and from Kozak's data

Where our anomaly portfolios differ from what Haddad, Kozak and Santosh (2020)
describe, from Kozak's anomaly definitions (`anom_doc.pdf`, "the doc"), or from
the decile data Kozak posts (used only to validate). Each entry gives what the
source says, what we do and why, and the evidence. Unless stated, correlations
are between our long-short series and Kozak's over 1974-2017, from
`src/compare_kozak.py`; the per-anomaly reasons for every missed tolerance are
in `compare_kozak.KNOWN_FAILURES`.

## Summary: our portfolios against the paper's

Kozak's posted deciles are the paper's portfolios, so they are what we compare
with. Over 1974-2017, against the fixed tolerances, of the 50 anomalies:

| | Tolerance | Anomalies within it |
|---|---|---|
| Every decile's return | correlation >= 0.95 | 39 |
| Long-short return (decile 10 minus 1) | correlation >= 0.90 | 39 |
| Log bm spread (decile 10 over 1) | correlation >= 0.90 | 14 |
| All three | | 14 |

The level of our deciles' bm is a median 0.93x Kozak's (from 0.87x to 0.98x
across anomalies). Returns match far more often than bm spreads, and the bm
gap is the main open difference (section 7). Per anomaly, the numbers are in
`_output/kozak_comparison.csv` and the summary table of `src/validate_data.py`.

## 1. We follow the doc's text; Kozak's data appears to differ

### Seasonality (`season`)

- **Doc:** average same-month return over the past 5 years; "the firm needs at
  least 1 year of data".
- **We:** at least one of the five returns, as the doc says.
- **Kozak's data** looks like it needs all five: that rule gives a long-short
  return correlation of 0.996 and 0.99x his firm count; the doc's rule gives
  0.912 and 1.38x.

### Earnings surprises (`sue`)

- **Doc:** the text scales the four-quarter change in IBQ by the standard
  deviation of that *change* over the prior eight quarters (as in Foster et al.
  1984); the formula, sigma(IBQ-24 : IBQ-3), scales by the volatility of IBQ
  *itself*. The two disagree.
- **We:** follow the text.
- **Kozak's data** matches the formula better (0.824 against 0.700). Neither
  version reproduces his universe: his `sue` deciles hold about a fifth of our
  firms, and no data requirement we tried closes that gap.

### Short interest (`shortint`): one month later in Kozak's data

- **Doc:** the general rule is that monthly sorts use data "lagged one month".
- **We:** sort in month t on shares shorted in the last report dated in month
  t-1, over shares outstanding at the end of t-1. Long-short correlation 0.79.
- **Kozak's data** matches a sort in month t on month t's *own* report: that
  version correlates 0.85 with his (with the same firm count).

How we can tell his version uses information from inside the holding month:

1. *His dates mean the same thing as ours.* For 48 of the 50 anomalies, monthly
   changes in his log bm spread line up best with ours at no shift
   (`compare_kozak.bm_timing`), and returns line up at the same date (for
   example 0.999 for short-term reversal). So his month t is, as ours, the
   portfolio formed at the end of t-1 and held through t; there is no general
   offset between the two datasets.
2. *For short interest alone, his month t matches our month t+1.* The bm
   changes correlate 0.44 at a one-month shift and -0.07 at none.
3. *Moving our data one month later reproduces his.* Sorting in month t on t's
   own report raises the return correlation from 0.79 to 0.85 and moves the
   best bm alignment back to no shift (0.48).
4. *That report is not public when the portfolio is formed.* Compustat short
   interest is dated by settlement date, around the 15th and the end of each
   month, and is published days after that. A report dated within month t
   does not exist at the end of t-1, when the month-t portfolio is formed.

This is inference from the data, not from his code, and the match stays below
the 0.90 tolerance either way, so something else differs too. But the
alignment points to his short-interest portfolios using information dated
inside their own holding month: look-ahead. We keep the version without it.

## 2. We depart from the paper's text

### Financial firms (SIC 6000-6999) are left out of 17 anomalies

- **Paper:** "Portfolios include all NYSE, AMEX, and NASDAQ firms."
- **We:** exclude financial firms from the sort, the breakpoints and the
  portfolios for value, valuem, prof, valprof, valmom, valmomprof, accruals,
  growth, aturnover, gmargins, cfp, noa, inv, invcap, igrowth, sgrowth and dur
  (`EXCLUDE_FINANCIALS` in `src/characteristics.py`).
- **Why:** Kozak's data leaves them out of these. For value, keeping them gives
  1.18-1.30x his firm count and a return correlation of 0.918; leaving them out
  gives 1.02-1.03x and 0.988. Each accounting anomaly was built both ways and
  keeps the closer match; the numbers are in the notes of
  `data_manual/anomaly_map.csv`.
- **Effect:** our value deciles no longer match Ken French's, who keeps
  financials (long-short correlation 0.84; 0.94 with his rules,
  `src/validate_data.py`).

## 3. We follow the paper's text; Kozak's data fits another reading better

### Portfolio book-to-market: denominator

- **Paper** (footnote 12): "the sum of book equity relative to the total market
  capitalization of all firms in that portfolio".
- **We:** as written: positive book equity summed over the decile, over the
  market equity of *all* its firms (`portfolios.decile_statistics`). A firm
  without positive book equity adds its market equity and no book equity.
- **The other reading,** which we used first, divides by the market equity of
  the firms with positive book equity only (French's convention). Firms
  without it hold 0-6% of a decile's market equity, so the two differ little,
  but Kozak's data fits that reading slightly better: with the paper's, the
  average correlation of our log bm spreads with his falls by 0.006, 14
  anomalies reach 0.90 instead of 16 (`age` falls to 0.87 and `betaarb` to 0.898), and our
  deciles' bm runs a median 0.93x his instead of 0.95x. Returns do not change.
  Neither reading explains the bm gap in section 7.

## 4. The paper and doc are silent; set from Kozak's data

- **Long and short legs** of all 50 anomalies: built both ways; the direction
  whose long-short return correlates positively with Kozak's is kept
  (`long_leg` in `data_manual/anomaly_map.csv`).
- **F-score** (`fscore`): a binary sort, scores of 6 or more against the rest.
  Kozak's share of firms in p10 drifts over time, so no fixed cut reproduces
  it (best: 0.82).
- **Cash flow duration** (`dur`): the doc names the method (AR(1) forecasts of
  ROE and book equity growth, constant discount rate) but gives no numbers; we
  use Dechow, Sloan and Soliman's (2004). Correlation 0.61.
- **Industry momentum-reversal** (`indmomrev`): the reversal rank enters with
  its sign flipped (0.83 against 0.49).
- **Composite issuance** (`ciss`): the doc's return window, t-60 to t-13, is
  one month longer than the market-equity window; we keep it as written, and
  Kozak's data agrees (0.996 against 0.868).

## 5. Data

- Today's CRSP (CIZ format) and Compustat, not the vintages of around 2018 the
  paper used; restated and backfilled data cause differences that cannot be
  removed.

### Kozak's characteristic signals: our characteristics match his

Kozak posts stock-level signals (`KT_characteristic signals-05FEB2020`, for
Kozak 2020, "Kernel Trick for the Cross-Section") and the managed returns
built from them (`SCS_managed_portfolios-monthly-05FEB2020`).
`compare_kozak_signals.py` checks our characteristics against them;
`_output/kozak_signal_comparison.csv` has one row per anomaly, over
1974-2017.

- **What a signal is.** It is the stock's cross-sectional rank of the
  characteristic, centered and divided by the sum of the absolute centered
  ranks, not the characteristic itself. Each month's signals sum to 0, their
  absolute values to 1, and the largest is exactly `2(N-1)/N^2`.
- **His universe.** About 1,100 of the larger stocks a month, financials
  included.
- **Timing.** The signal of month m is the one known before m began, as our
  `char` is: `sum(signal * re)` in month m reproduces his managed return of
  month m (correlation 1.000), and our `strev` matches his at 0.998 rank
  correlation.
- **Definitions match.** Across the 50 anomalies, the mean monthly rank
  correlation of our raw characteristic with his signal has a median of
  0.998 in absolute value. It is above 0.99 for 35 and above 0.9 for 44.
  The six below 0.9 are:
  - fscore, 0.61: a 0-9 score with many ties;
  - dur, 0.69;
  - gltnoa, 0.74;
  - shortint, 0.83: one month apart, see section 1;
  - indmom and indmomrev, 0.84 and 0.85.

  His signal always rises with the characteristic as we define it, except
  for `nissm` (-1.000). Our `nissm` is the negative of his. Its long leg was
  set from his deciles, so the portfolios are unaffected.
- **Coverage.** We have a characteristic for a median of 99.4% of his
  stock-months. For the annual accounting anomalies it is about 82%. The
  gap is the financial firms, 17% of his stock-months: 99% of the
  stock-months we lack for value, prof, growth and noa are financials. We
  exclude financials from 17 anomalies because his Factor Timing *deciles*
  match better without them (section 2). His signal panel, built for
  another paper, keeps them.
- **Managed returns.** Built our way, rank-weighting all the stocks we sort,
  the returns correlate with his at a median of only 0.67 (size 0.27).
  Ranking our characteristic among his stocks, with his returns, raises the
  median to 0.994. The gap is the universe: rank weights give microcaps as
  much weight as large stocks, and he keeps only the larger stocks.

The signals cannot give Table 5's row 13 (see section 8).

### Baker-Wurgler sentiment index: today's vintage, five proxies

Table 5's rows 14-15 use "the aggregate sentiment index of Baker and
Wurgler (2006)". `pull_sentiment.py` pulls the authors' posted
`SENTIMENT.xlsx` from their GitHub repository at a pinned commit
(2026-04-21, the March 2026 update, through 2025-12). The copy on
Wurgler's NYU page holds the same values.

- **Vintage.** The index is re-estimated on the full sample at each
  update, so past values change. The paper used a vintage of around 2018,
  which is not posted. The only older vintage in the repository (2025-08)
  correlates 0.996 with ours over 1965-2025 (`SENT`). On Kozak's deciles
  it moves the total R2 of rows 14-15 by 0.02 or less, and their mean and
  median by 0.03 or less.
- **Five proxies, not six.** NYSE turnover has been dropped from the
  maintained index ("Turnover does not mean what it once did"). The paper's
  vintage may still have had it.
- **Which index.** `SENT` (Baker and Wurgler's equation 2, raw proxies),
  the one the paper's text names. `SENT_ORTH` (equation 3, proxies
  orthogonalized to macro series) gives lower R2: 0.13% for row 14 on
  Kozak's deciles, against 0.17% for `SENT` and the paper's 0.17%.
- **Timing.** The index is as of the end of each month. The value at the
  end of m-1 predicts month m's return, with none of the extra month of
  lag the bm spreads get (section 6). That lag was inferred from Table 2
  for bm, and the paper's rule is "x_t predicts t+1". With the extra
  month, row 14 on Kozak's deciles gives 0.16% instead of 0.17%.

## 6. Analysis choices inferred from the data

### Predictor timing: one more month of lag

- **Paper:** predicts the month t+1 return with "bm_t" (Section 2.3) and
  does not say how a bm is dated relative to the portfolio's return.
- **Data:** in both Kozak's deciles and ours, the bm in month m's row is
  measured when the month-m portfolio is formed, at the end of m-1
  (`portfolios.py`; section 1 above). So the bm in the same row is already
  known before the row's return.
- **We:** predict the return of month m with the bm of month m-1, one
  month more than needed (`preprocessing.PREDICTOR_LAG`). The lag is
  applied to the raw bm series on their full history, so the 1974-01
  return uses the 1973-12 bm and all 528 months are kept.
- **Why:** only this reproduces the paper's Table 2. On Kozak's deciles,
  with `preprocessing.preprocess` and nothing changed but the lag (our
  market, 528 months):

  | | Paper | Same-row bm | Previous-row bm |
  |---|---|---|---|
  | MKT Newey-West t | 1.24 | 1.01 | 1.21 |
  | MKT OOS R2 (%) | 1.00 | 0.67 | 1.00 |
  | PC1 Newey-West t | 4.31 | 3.58 | 4.34 |
  | PC1 OOS R2 (%) | 4.82 | 2.54 | 4.94 |
  | PC3 Newey-West t | 2.01 | 1.54 | 2.02 |
  | PC4 Newey-West t | 3.74 | 3.01 | 4.21 |

  PC2 and PC5 move little either way (PC2 t 2.07 and 1.65, paper 1.81).
  The prototype (`scratch/table2_check.py`, CRSP index market, 1974-01
  dropped under the lag) gives the same picture.
- **Status:** inferred from the data, not stated in the paper or seen in
  Kozak's code. It costs the forecasts one month of information, so it
  cannot create look-ahead.

### Other analysis choices the paper leaves open (Tables 2, 3, 5)

Each was settled on Kozak's deciles, where the inputs are the paper's, by
the version that reproduces the paper's printed numbers.

- **R2.** As footnote 15 writes it, `1 - var(r - r_hat) / var(r)`, both in
  and out of sample (`predictive.r2`). An MSE-based OOS R2 gives -1.9% for
  the market instead of the paper's 1.00% (ours: 1.00%).
- **Newey-West.** 24 lags, Bartlett weights, no small-sample correction
  (MKT t 1.21 against 1.24; 12 lags gives 1.13).
- **Coefficient units.** The paper's PC coefficients are about 20 times
  ours. Its anomaly returns and bm spreads are scaled to the first-half
  volatility of the market's return and log bm (0.046 / 0.233 = 0.198,
  times 100 for percent), ours to one; `table2.paper_units` converts. The
  market's coefficient is in percent. R2 and t do not depend on units.
- **Bootstrap pairing.** Under the extra predictor lag, the month-t return
  moves with the bm measured at the end of month t, which is the predictor
  *two* rows later. The VAR(1) residuals are paired at that offset
  (`table2.INNOVATION_OFFSET`): correlation -0.85 for the market, against
  -0.07 one row later. Pairing at one row gives a market bias of 0.06; at
  two, 0.71 (paper 0.68).
- **Bootstrap p-value.** Two-sided, share of simulated |t| >= |t|: MKT
  0.36, PC3 0.07, PC5 0.51 (paper 0.35, 0.07, 0.48). One-sided gives 0.34,
  0.04, 0.27.
- **Table 3 returns.** R2 of the market-adjusted, rescaled anomalies (total
  OOS 0.94%, paper 0.93%); raw returns with the market forecast added back
  give 1.15%.
- **Lasso.** Standardized predictors; "1 DoF" is the end of the first LARS
  segment (one active predictor, least penalty). Lasso-OLS gives 0.87% (row
  5, paper 0.76%) standardized and 0.62% on raw predictors.
- **3PRF.** Raw predictors, intercepts in all three passes, the target as
  its own proxy (Kelly and Pruitt 2013). Row 7: 0.35% (paper 0.32%);
  standardized, 0.04%.
- **Ridge.** Standardized predictors, penalty set so the slopes have one
  effective degree of freedom, `sum d / (d + penalty) = 1`. Not matched
  (section 8).

## 7. Differences we cannot yet explain

- **Book-to-market spreads.** 20 anomalies match Kozak's returns but not his
  log bm spreads. For value, our decile-1 (growth) bm in July is 0.99x Ken
  French's at the median and Kozak's is 1.18x. Not explained by book-equity
  timing (annual, quarterly, updated monthly), the aggregation of stock bm
  (sums, equal weights, stale ME) or the denominator (section 3).
- **6-month momentum** (`mom`) correlates 0.955 with Kozak's, but its mean
  long-short return is 0.46% a month against his 0.11%, with 1.36x his firms;
  12-month momentum matches almost exactly (0.999).
- The remaining weak matches (`dur`, `shortint`, `gltnoa`, `indmom`, `cfp`,
  `sue`) are listed with what was tried in `compare_kozak.KNOWN_FAILURES`.

## 8. Tables 2, 3 and 5 against the paper

`doit table2 table3 table5` writes each table for the paper, Kozak's
deciles and our build (`_output/table{2,3,5}.csv`). Kozak's deciles test
the code; our build tests the data. Both pass the tolerances fixed in
`replication_targets.py` for Tables 2 and 3.

### Table 2

**Kozak's deciles: reproduced.** Every coefficient has the paper's sign
and is within 0.3 of it (in the paper's units); t-statistics are within
0.2 except PC4 (4.21 against 3.74); in-sample R2 within 0.35; OOS R2 1.00,
4.94, 0.84, 0.45 for MKT and PC1-PC3 (paper 1.00, 4.82, 0.97, 0.47).
Biases are within 0.07 and p-values within 0.04. The gaps left:

- *PC4 and PC5.* PC4's OOS R2 is 4.57 (paper 3.52) and PC5's 0.04 (0.55).
  The smaller PCs are the least well pinned down: their eigenvalues are
  close (6.6%, 4.8% and 4.0% of variance for PC4-PC6), so a small change in
  the covariance matrix rotates them into each other. Our inputs differ from
  the paper's in the market series: the return used for the market
  adjustment (our CRSP value-weighted return minus Fama-French's rf) and the
  market bm (from the size deciles); the paper's are not posted. They move
  the 50 betas a little and Table 1's shares by up to 0.2 points.
- *Simulation noise.* Across five seeds, the placebo critical values
  (1,000 draws) move by about 0.1 at the 90th percentile and 0.1-0.4 at the
  99th; the bootstrap (10,000 draws) moves p-values by about 0.01 and
  biases by 0.02. The paper's own draws cannot be reproduced.

**Our build: same conclusions, different digits.** The market and PC1
are as in the paper (t 1.29 and 4.37, OOS R2 1.15 and 3.80). Among the
smaller PCs, PC2 is more predictable in our data (t 2.76, OOS R2 3.19)
and PC4 less (t 2.32, OOS R2 0.78). Our PCs beyond the first are different
combinations of anomalies, because our long-short returns match Kozak's
for 39 of 50 anomalies and our bm spreads for only 14 (sections 1-5, 7).
PCs 2-5 depend on fine differences in the covariance matrix, and their bm
predictors on the bm spreads, where our data departs most.

### Table 3

**Kozak's deciles: reproduced.** Per anomaly, our R2 correlates 1.00 with
the paper's in and out of sample, with a mean absolute gap of 0.1 points;
the total is 1.02 IS and 0.94 OOS (paper 1.03, 0.93), mean, median and SD
as printed.

**Our build: total reproduced, anomalies less so.** Total R2 0.99 IS and
1.14 OOS; per anomaly the correlation with the paper is 0.84 IS and 0.87
OOS (mean absolute gap 0.6 and 0.8 points). The largest gaps are short
interest, industry relative reversals (L.V.), value, gross margins and
sales/price. A gap barely depends on how well that anomaly's own data
matches Kozak's (rank correlation with its long-short bm match about 0):
each anomaly's forecast is its loading on the five PC forecasts, and the
PCs and their bm pool all 50 anomalies, so a difference in any anomaly
moves every forecast. Anomalies whose bm spread does match have somewhat
smaller gaps (0.69 against 0.87 OOS).

### Table 5

On Kozak's deciles, rows 2, 6, 7, 10, 11 and 17 are within 0.1 of the
paper's total R2; rows 4, 5, 9 and 16 within about 0.2; the ranking the
paper draws its conclusions from holds: the main method (row 2, 0.94) is
the best, forecasting the 50 anomalies directly (rows 1, 8-12) is worse
than forecasting the PCs, and unrestricted OLS on 50 bm spreads fails
(row 1). The same ranking holds on our build (row 2 1.14, the best). The
gaps:

- **Row 1 (50 anomalies, 50 bm, OLS):** -159% against -134%. Fifty-one
  coefficients on 264 months; the result is noise from overfitting and
  moves by 5 points when one month is dropped from the fit. That our build
  gives -133.86% is a coincidence.
- **Row 3 (ridge):** 0.20% against 0.01%. The paper's SD across anomalies
  (0.09) says its ridge forecasts are nearly constant, that is, its penalty
  left the slopes almost no degree of freedom; for example, counting the
  unpenalized intercept as the one degree of freedom would. Ours gives the
  slopes one degree of freedom (0.34% on raw predictors; 0.09% without
  intercept). The paper does not define its count.
- **Rows 4-5 (Lasso, Lasso-OLS):** 0.36% and 0.87% against 0.26% and
  0.76%. Any penalty in the first LARS segment leaves one predictor; we
  take the least-penalized end, the paper may take a point on a grid inside
  it (more shrinkage, lower R2 for row 4). Row 5 does not depend on the
  penalty, only on which predictor is chosen; standardized predictors give
  0.87%, raw ones 0.62%, bracketing the paper.
- **Row 12 (50 anomalies, 50 bm, 3PRF):** -0.71% against 0.16%. Not
  matched by any variant tried (standardized or not, with or without the
  pass-1 and pass-2 intercepts; the best, -0.08%, drops the pass-1
  intercept). With 50 predictors and the noisy target as its own proxy,
  pass 1 is estimated with a lot of noise; the paper's exact
  implementation is not stated.
- **Row 8:** -3.43% against -2.79%, the SD (9.5 against 5.1) driven by a
  few anomalies; like row 1, an overfit regression and sensitive.
- **Row 13 (own characteristic spread), our build only:** -0.45% total,
  mean -0.71, median -0.12, SD 4.62 (paper -2.94, -3.21, 0.03, 20.67).
  Kozak's column is empty. His decile files hold no characteristics, and
  his stock-level signals (section 5) are cross-sectional ranks. A rank's
  decile 10 minus decile 1 spread is about `3.6/N` every month, whatever the
  characteristic. For 45 of the 48 non-binary anomalies, his signals'
  spread correlates 0.97 or more with 1/N (above 0.999 for 43). The
  exceptions are nissa, nissm (0.54, 0.53) and fscore (0.94), whose many
  tied values make the deciles uneven. Used as row 13's
  predictor on his deciles, it gives a total R2 of -0.03% and an SD of 1.7,
  nothing like the paper's -2.94% and 20.67. The paper's spread must use the
  characteristic's values, which only our build has. The
  paper's conclusion holds: the characteristic spread forecasts worse than
  the bm spread (row 10: 0.68% on our build), and only 20 of 50 anomalies
  have a positive OOS R2. How it is built:
  - The tidy panel's new `char` column is each decile's `lag_me`-weighted
    average of the *unsigned* characteristic, at the holding month (for
    annually rebalanced anomalies, each month's current value; the paper's
    example is "at time t").
  - The spread is decile 10 minus decile 1, in logs of the two averages for
    size (the paper's example, `log ME_1 - log ME_10`, up to sign) and raw
    for the rest, which is how we read "without judicious transformation".
    It is lagged as the bm spreads are.
  - The binary anomalies (debtiss, repurch, fscore) have a spread of 1 - 0
    every month; their forecast is their fitted mean and their R2 zero.
  - **Winsorized, a departure:** each month the characteristic is clipped
    at its 1st and 99th percentiles across the sorted stocks before it is
    averaged (`portfolios.winsorize_by_month`; sorting and portfolios are
    unaffected). Without it the total R2 is -4.5e18: cash-flow duration
    compounds a book-equity growth rate over 15 years and reaches 1e18 for
    a few stocks with tiny prior book equity, so `dur`'s decile average is
    meaningless. Leaving `dur` out instead gives -1.61% (SD 6.7).
  - The paper's SD (20.67) implies one or two anomalies with OOS R2 far
    below -20%, consistent with raw, unwinsorized averages. Ours, after
    winsorizing, are at worst gross margins (-25%), asset growth and cash
    flow/price (-9%, -8%).
- **Rows 14-15 (sentiment):** on Kozak's deciles, row 14 gives 0.17%
  total, mean 0.06, median 0.01 and SD 1.15 (paper 0.17, 0.06, 0.01, 1.19).
  Row 15 gives 0.18, 0.06, 0.00 and 1.02 (paper 0.19, 0.06, 0.01, 1.19).
  This is a match despite a vintage eight years later and one proxy fewer
  (section 5). Our build gives 0.24% and 0.37%, above the paper but in
  line with its conclusion: sentiment forecasts the anomalies far less
  well than their bm spreads (row 2: 1.14% on our build).

## 9. Table 8, Figure 2 and the macro variables (choices the paper leaves open)

Table 8 regresses the SDF's variance on macro variables, and Figure 2 plots
it with recessions shaded; the notes and Sections 4.2-4.3 define the
variables only by name. Set in `src/pull_macro.py`, `src/macro.py`,
`src/table8.py` and `src/figure2.py`. Numbers are on Kozak's deciles unless
stated.

### The macro variables

- **Sentiment:** the index Table 5 uses (`table5.SENTIMENT_INDEX`, `SENT`,
  from `pull_sentiment.py`), so both tables use one series; its vintage and
  the choice of `SENT` are in section 5. With `SENT` instead of `SENT_ORTH`,
  which we used first, Table 8's sentiment coefficients move closer to the
  paper's (factor timing -0.17 against -0.23, paper -0.15; market timing
  -0.15 against -0.12, paper -0.25) and no check changes.
- **Definitions:** D/P is the last 12 months' dividends of the CRSP
  value-weighted index over its level; market volatility the SD of the
  month's daily CRSP value-weighted returns, annualized; GDP growth
  four-quarter real GDP growth and inflation 12-month CPI inflation (the
  paper: "years of lower GDP growth", "last year's inflation"); term
  premium GS10 minus TB3MS; corporate spread BAA minus AAA. cay is
  Lettau's current vintage, CIV Herskovic's posted series (to 2020-06).
  Today's vintages of GDP, CPI and cay are revised from the paper's.
- **Timing:** each variable enters the row of month m with its value for
  month m-1, known when the month-m portfolio is formed, like the bm
  predictors (section 6) and Table 5's sentiment (section 5). Quarterly GDP
  and cay are dated at the quarter's last month and carried through the
  next two; no publication lag is added, as the paper states none.
- **Standardization:** "We standardized these variables": each macro
  variable is standardized over 1974-2017; the SDF variance is left in its
  units (annualized, as in Table 7), so a coefficient is the change in SDF
  variance per SD of the variable.
- **CIV orthogonalized to market volatility** (the note): residual of a
  regression of CIV on market volatility over the 1974-2017 regression
  sample.

### The two SDFs

- **Factor timing:** Table 7's in-sample series, 1974-2017 (mean 2.93, SD
  2.14; paper 2.96, 2.17).
- **Market timing:** the seven predictors of the market in Table 8's note
  (D/P, market volatility, term spread, corporate spread, cay, GDP growth,
  sentiment) in one in-sample OLS; the PCs' expected returns at their
  means. The covariance matrix is Table 7's (factor timing forecast
  residuals), so only expected returns differ. Figure 2's note adds CAPE
  E/P as an eighth predictor; we follow Table 8's note (CAPE E/P is built
  in `macro.py` but not used). With CAPE E/P, the market timing
  coefficients as a whole move no closer to the paper's (mean gap 0.113
  against 0.111: six move slightly closer, but CIV moves well away, 0.26
  against the paper's -0.07), the variance's SD rises from 0.77 to 0.84
  (paper 0.29), and market volatility stays negative (-0.07).

### t-statistics: Newey-West with 6 lags, inferred from the data

The paper does not say which t-statistic Table 8 reports. **Table 2 keeps
the 24 lags its footnote 14 states; Table 8's lag is stated nowhere, so we
chose it on Kozak's deciles**, comparing our absolute t-statistics with
the paper's:

| Standard error | FT mean \|gap\| | FT mean gap | FT median \|log ratio\| | MT mean \|gap\| | Significance agrees (FT / MT, of 8) |
|---|---|---|---|---|---|
| OLS | 2.72 | +2.72 | 0.91 | 3.17 | 6 / 7 |
| Newey-West 6 | **0.30** | -0.21 | **0.21** | 1.23 | 6 / 6 |
| Newey-West 12 | 0.57 | -0.51 | 0.40 | 1.24 | 5 / 7 |
| Newey-West 24 | 0.74 | -0.69 | 0.58 | 1.30 | 4 / 6 |

With 6 lags the factor timing t-statistics, the paper's own result, are
0.30 from the paper's on average (GDP growth 1.55 against 1.60, term
premium 2.40 against 2.36, sentiment 0.43 against 0.60, inflation 2.53
against 3.26). Plain OLS overstates every t two- to threefold, as expected
of a persistent SDF variance, so the paper corrects for autocorrelation
somehow. Caveats:

- the lag is **inferred by matching the paper**, like the predictor lag of
  section 6, not taken from it;
- 6 is **the best of the four tried** (OLS, 6, 12, 24), not a fitted
  optimum over every lag;
- no choice fixes the market timing column (about 1.2 off), whose gaps
  come from the coefficients, not the standard errors;
- the lag does not affect `table8_checks`, which use the paper's
  significance, not ours.

### Table 8 result

The factor timing coefficients are close to the paper's (market
volatility 0.50 against 0.44, CIV 0.49 against 0.49, term premium -0.57
against -0.53, inflation 0.68 against 0.75, GDP growth -0.36 against
-0.37, cay -0.41 against -0.42, sentiment -0.17 against -0.15), and every
significant factor timing sign of the paper holds on both sources. One
check of `table8_checks` fails, on both sources: the market timing SDF's
coefficient on market volatility is -0.08 (|t| 1.17) against the paper's
+0.30. In our multivariate market forecast, volatility enters negatively
(-0.50% a month per SD, holding the other six fixed), so volatile months
get lower forecasts, and the market timing variance rises with the
forecast. The paper's market timing variance (SD 0.29 in the text) must
move almost one for one with volatility; ours has SD 0.77 and does not.
Adding CAPE E/P (Figure 2's predictors) does not change this. Recorded in
`replication_targets.KNOWN_FAILURES`; the target was not changed.

### Figure 2

- **Recessions:** FRED `USREC`, the NBER indicator. Not lagged: the
  variance in row m is the conditional variance for month m, so it is
  shaded, and counted as a recession month in `figure2_checks`, when month
  m is a recession month.
- **Series:** the two of Table 8 (above), 1974-2017, in sample.
- **Checks** (`figure2_checks`, written before the first Figure 2 run):
  the factor timing variance is higher in recessions than in expansions
  (paper 4.9 against 2.7), and the market timing variance is less volatile
  than the factor timing variance (paper SD 0.29 against 2.17). The second
  is **not blind**: the Table 8 runs had already shown the two SDs when it
  was written. The first had not been computed.
- **Result:** both pass on both sources. Kozak's deciles: 4.71 in
  recessions against 2.65 in expansions; SD 2.14 against 0.77. Our build:
  3.86 against 2.45; SD 1.48 against 0.75. Our market timing variance is
  far less volatile than factor timing's, as in the paper, but about 2.6
  times as volatile as the paper's 0.29 (the same gap as in Table 8).

## 10. Tables 6 and 7 against the paper

`doit table6 table7` writes both tables for the paper, Kozak's deciles and
our build; `doit replication_summary` collects every check of every table
(`_output/replication_summary.csv`).

### Table 6

`table6_checks`: factor timing's out-of-sample Sharpe ratio beats factor
investing's (paper 0.87 against 0.76). It passes on Kozak's deciles (0.81
against 0.76) and **fails on our build (0.56 against 0.72)**. The code is
the same, so the gap is in the data: our log bm spreads match Kozak's for
only 14 of 50 anomalies (section 7), and the bm ratios are what factor
timing forecasts with. Recorded in `replication_targets.KNOWN_FAILURES`;
the target was not changed.

### Table 7

`table7_checks`: the average conditional SDF variance is higher with factor
timing than with market timing (paper 2.96 against 1.71). It passes on both
sources: 2.93 against 1.67 on Kozak's deciles, 2.64 against 1.60 on our
build.
