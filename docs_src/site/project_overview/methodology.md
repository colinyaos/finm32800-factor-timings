# Methodology

## Approach

**Two inputs.** Every exhibit runs on the same code twice:

- on **Kozak's deciles**, the paper's own portfolios. Here any gap from the
  paper is in our code.
- on **our build** from CRSP and Compustat. Here any further gap is in our
  data.

On Kozak's deciles our code reproduces the paper's tables closely, so the
remaining differences on our build come from the portfolios, not the
analysis.

**Samples.** Every estimate (betas, scaling, principal components,
regression coefficients) comes from the first half of the sample, so the
second half is truly out of sample.

| Use | Period |
|---|---|
| Replication sample | 1974-01 to 2017-12 (528 months) |
| Estimation half | 1974-1995 |
| Out-of-sample half | 1996-2017 |
| Update | Same split, out of sample extended to December 2025 |

## Steps

### 1. Anomaly portfolios (`portfolios.py`, `characteristics.py`, `build_anomaly_portfolios.py`)

Each month, the stocks are sorted into deciles on each of the 50
characteristics defined in `data_manual/anomaly_map.csv`:

- **Breakpoints and weights.** Breakpoints come from NYSE stocks. Decile
  returns are value-weighted with the previous month's market equity.
- **Decile book-to-market.** Total book equity over the total market equity
  of all the decile's firms (the paper's footnote 12).
- **Average characteristic.** Each decile's ME-weighted average
  characteristic is also kept. It is winsorized monthly at 1% and 99% and
  feeds Table 5's row 13.
- **Rebalancing.** Annual accounting anomalies are formed from data that is
  public by then. Monthly anomalies use information known at the end of the
  previous month.
- **Long leg.** The documentation never says which end is long. We built
  each anomaly both ways and kept the direction whose long-short return
  matches Kozak's.

### 2. Validation (`validate_data.py`, `compare_kozak.py`, `compare_kozak_signals.py`)

- **Against Fama-French.** Our market return against the Fama-French
  market factor.
- **Against French's deciles.** Our size, value and momentum deciles
  against Kenneth French's.
- **Identities**, each to machine precision:
  - value weights sum to one;
  - about 10% of NYSE stocks fall in each decile at formation;
  - stored returns can be recomputed from the member stocks;
  - portfolio bm equals the ME-weighted average of its stocks' bm.
- **Against Kozak.** Each anomaly's deciles against Kozak's, and our
  stock-level characteristics against his signals (median rank correlation
  0.998).

All thresholds were fixed before the checks were first run.

### 3. Preprocessing and principal components (`preprocessing.py`, Table 1)

For each anomaly, we compute:

1. the long-short return (decile 10 minus decile 1) and the log bm spread;
2. market-adjusted versions of both, using betas from the first half;
3. rescaled versions with equal first-half variance.

The principal components (PCs) of the 50 adjusted returns are estimated on
the first half. Each PC's predictor is the same combination of the adjusted
bm spreads.

The market's excess return is our CRSP value-weighted return minus the
risk-free rate. Its predictor is the log bm of the market.

### 4. Forecasting (`predictive.py`; Tables 2, 3, 5; Figure 1)

- **Table 2.** The market and each PC are regressed on their own bm.
  - Standard errors: Newey-West t-statistics with 24 lags.
  - Inference: a 10,000-draw restricted VAR(1) bootstrap gives the bias and
    p-values; 1,000 placebo predictors give critical values for the
    out-of-sample R².
- **Figure 1.** The same regression for all 50 PCs.
- **Table 3.** Each anomaly's forecast is implied by the five PC forecasts.
- **Table 5.** Alternative forecasters:
  - OLS, ridge, Lasso, OLS after Lasso, and the three-pass regression
    filter;
  - predictors: own bm, bm of the PCs, characteristic spreads, sentiment,
    and factor momentum.
- **R².** Following the paper, R² = 1 − var(r − r̂) / var(r).
- **Predictor timing.** The predictor of month m's return is the bm of
  month m−1. The paper does not say how bm is dated; only this timing
  reproduces its Table 2.

### 5. Timing portfolios and the SDF (`timing.py`; Tables 6-8; Figure 2)

**Portfolios.** These are mean-variance portfolios of the market and PC1-PC5,
w = Σ⁻¹ E[Z]. They use one covariance matrix, the covariance of the
forecast residuals. Five strategies differ only in their expected returns:

| Strategy | Expected returns |
|---|---|
| Factor investing | Unconditional means |
| Market timing | The market's mean replaced by its forecast |
| Factor timing | Every forecast |
| Anomaly timing | Every forecast except the market's |
| Pure anomaly timing | The market's entry set to zero; the PCs' forecasts minus their means |

**Table 6** reports each strategy's Sharpe ratio, its information ratio
against factor investing, and its expected utility.

**Table 7** reports the SDF variance, 12 w′Σw, averaged over time.
**Table 8** regresses it on standardized macro variables, with Newey-West
t-statistics (6 lags). **Figure 2** plots it with NBER recessions shaded.

### 6. Update and extension

**Update.** Tables 2, 3 and 5-8 and Figures 1-2 are rerun on our build
through December 2025, with the estimation window unchanged.

**Extension** (`constrained_timing.py`, `timing_bootstrap.py`). The
optimal portfolio is solved again each month under one constraint at a
time. Each constrained timing strategy is compared with factor investing
under the same constraint.

| | Constraint |
|---|---|
| C1 | Gross exposure at most 2 times capital (also 1, 3 and 5) |
| C2 | Volatility fixed at 10% a year |
| C3 | No stock shorted: the 100 decile legs held long, the market free |

**Designs.**

- **Paper's sample:** in and out of sample, on both inputs.
- **After publication:** 2018-2025, with the published model held fixed.
- **Real time:** re-estimated each January.

Intervals come from a circular block bootstrap (12-month blocks, 5,000
draws).

## Implementation notes

**Departures from the paper.** Each departure, with its evidence, is in
[`replication_departures.md`](https://github.com/colinyaos/finm32800-factor-timings/blob/main/replication_departures.md).
The main ones:

- **Financial firms.** They are excluded from 17 accounting anomalies, as
  in Kozak's data. The paper says all firms are included.
- **Short interest.** We sort on the previous month's report. Kozak's data
  appears to use a report dated inside the holding month, which would be
  look-ahead.
- **Seasonality and earnings surprises.** They follow Kozak's written
  definitions where his posted data appears to use a different rule.
- **Choices the paper leaves open**, set by matching the paper on Kozak's
  deciles:
  - the one-month predictor lag;
  - Table 8's 6 Newey-West lags;
  - the R² formula, ridge and Lasso tuning, and the bootstrap pairing.

**Pipeline.** `doit` runs every step from the pulls to the report and this
site. Each task names its inputs and outputs, so only what changed is
rebuilt.

- The analysis runs on Kozak's data in parallel with our build: everything
  after preprocessing needs only the tidy portfolio panel.
- Pull code is separate from cleaning code, and cleaning code from
  analysis.
- Unit tests use small hand-built panels. WRDS queries are tested against
  an in-memory database.

**Limitations.**

- **Book-to-market spreads.** Our bm spreads match Kozak's for only 14 of
  50 anomalies, which weakens our build's out-of-sample timing results.
- **Data vintages.** Today's vintages differ from the paper's.
- **Inferred choices.** Several choices are inferred from the data rather
  than stated in the paper.
- **Trading costs.** The extension ignores them.
