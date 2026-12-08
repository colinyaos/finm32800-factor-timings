# Goals

## Objectives

1. **Replicate the paper's exhibits.** These are Tables 1-3 and 5-8 and
   Figures 1-2 of Haddad, Kozak and Santosh (2020), over the paper's sample
   (January 1974 to December 2017):
   - the factor structure of the 50 anomalies (Table 1);
   - how well each principal component (PC) is predicted by its own
     book-to-market spread (Table 2, Figure 1);
   - the implied forecasts of the individual anomalies (Table 3);
   - alternative forecasting methods (Table 5);
   - the economic value of timing (Table 6);
   - the variance of the stochastic discount factor (SDF) and how it moves
     with the economy (Tables 7-8, Figure 2).

   The paper's Table 4 is outside our plan.
2. **Separate code from data.** Run every exhibit on two inputs:
   - the authors' own decile portfolios, posted by Serhiy Kozak, so any
     gap is in our code;
   - portfolios we build from raw CRSP and Compustat data, so any further
     gap is in our data.
3. **Build the 50 anomalies from raw data.** Every month from 1974, sort
   stocks into deciles on 50 characteristics with NYSE breakpoints. Record
   each decile's value-weighted return, book-to-market, market equity, firm
   count and average characteristic.
4. **Update to 2025.** Rerun every exhibit on our portfolios through
   December 2025. The paper's method and its 1974-1995 estimation window
   stay fixed, so 2018-2025 is genuinely new, post-publication data.
5. **Extend to constrained investors.** Solve the paper's optimal timing
   portfolio under a leverage cap, a fixed volatility budget, and no
   short-selling of stocks. Ask whether timing still beats static factor
   investing under the same constraint.
6. **Make it reproducible.** One command (`doit`) rebuilds everything, from
   the raw data pulls to the report and this site. It comes with unit
   tests, data validation checks and a pinned environment.

## Success criteria

We wrote down what would count as success **before** producing the results
it judges, and we report every result whether or not it passes.

- **Replication tolerances** (`src/replication_targets.py`, step 15 of
  `replication_TODO.md`). These were committed before any table after the
  data was computed. Each table has the paper's numbers and two levels of
  tolerance:
  - `"kozak"`, tight: on the authors' deciles our code should reproduce the
    printed numbers.
  - `"ours"`, looser: on our own portfolios the conclusions should hold
    (signs, significance, orderings) even where the digits differ.

  Examples:

  | Table | Target |
  |---|---|
  | Table 1 | PC variance shares |
  | Table 2 | Signs and significance of the own-bm predictors |
  | Table 3 | Total out-of-sample R² above zero |
  | Table 6 | Ranking of the strategies' Sharpe ratios |
  | Table 7 | Ordering of the SDF variances |
  | Table 8 | The paper's significant signs |
- **Data validation thresholds** (`src/validate_data.py`). Each was fixed
  before its check was first run:
  - our market return against Fama-French's;
  - our size, value and momentum deciles against Kenneth French's;
  - the identities every portfolio must satisfy;
  - each of the 50 anomalies against Kozak's deciles: every decile's return
    correlates at least 0.95, and the long-short return and log bm spread at
    least 0.90.
- **Extension criteria** (README, "Extension"), fixed on 2026-12-06:
  - Primary measure: the out-of-sample information ratio of factor timing
    over factor investing *under the same constraint*. A constraint removes
    timing's value if this is at or below zero, and weakens it if it falls
    below the unconstrained portfolio's.
  - Uncertainty: 95% intervals from a circular block bootstrap.
- **Known failures are recorded, not hidden.** A target we miss keeps its
  original tolerance, and the reason is written down:
  - `compare_kozak.KNOWN_FAILURES` for the anomalies;
  - `table8.KNOWN_FAILURES` for Table 8;
  - `replication_departures.md` for every choice that departs from the
    paper.

## Where we stand

| Goal | Status |
|---|---|
| Replication on Kozak's deciles | Reproduced. One recorded failure: in Table 8, market timing's coefficient on market volatility is −0.08 against the paper's +0.30. |
| Replication on our build | Conclusions hold in sample. Out of sample, timing's value is much smaller: Table 6's factor timing information ratio is 0.03, against the paper's 0.42. |
| 50 anomalies from raw data | Built and validated: 39 of 50 match Kozak's long-short returns, 14 of 50 his bm spreads. 18 of 21 data checks pass. |
| Update to 2025 | Done for every exhibit except Table 1, which is unchanged by construction. Table 8 runs to 2019 only, where its macro data end. |
| Constrained extension | Done, with bootstrap intervals, on the paper's sample, after publication, and in real time. |
| Reproducibility | One `doit` run. The WRDS pulls need a subscription; every other source is public. |
