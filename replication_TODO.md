# TODO: Factor Timing replication (Haddad, Kozak, Santosh 2020)

Scope: everything up to and including the replication. Update, extension, report and site come later.

How to use this list:
- Work top to bottom. Each step is one branch and one PR, reviewed by a teammate before merging.
- Each step builds only on steps above it. When a step is merged, start the next from a fresh `main`.
- Steps 15-24 (analysis) only need the tidy panel format from step 10, so a teammate can develop them on Kozak's data in parallel, then switch the input to our own build.

Fixed conventions:
- Replication sample 1974-01 to 2017-12. Estimation half 1974-01 to 1995-12, out-of-sample half 1996-01 to 2017-12 (`REPLICATION_START`, `SPLIT_DATE`, `REPLICATION_END` in `settings.py`).
- Pull code follows the hw skeleton: `build_*_query` (SQLite-tested), `pull_*(..., db=None)`, `load_*`, `__main__`, data tests skipped through `conftest.py`.
- Cleaning code and analysis code live in separate files.
- Tidy portfolio panel, the input to all analysis: `date | anomaly | decile | ret | bm | me | n_firms`.

---

## Phase A: Setup 

- [x] 1. Clean git history (no raw data or third-party code). (Colin)
- [x] 2. `pull_kozak.py`: Kozak SCS repo + Factor Timing monthly data into `_data/`, for validation. (Sverrir, PR #1)
- [x] 3. Repo cleanup: template examples removed, replication constants, `requirements.txt`, CI on `uv sync --locked`, pyarrow fix. (Sverrir, PR #2)
- [x] 4. `data_manual/anomaly_map.csv`: paper's 50 anomalies to Kozak's files, definitions, raw inputs, long leg. (Sverrir, PR #4)

## Phase B: Raw data pulls

- [x] 5. Compustat-side pulls: annual (`comp.funda`, every item in the map + book-equity items), quarterly (`comp.fundq`), short interest (`comp.sec_shortint`), CCM link table with date-valid link fields. Move all data-test skips into `conftest.py`.
- [x] 6. CRSP-side pulls: monthly (check fields: ret, prc, shrout, vol, exchange, share type, SIC, share adjustment factor, delisting handling), daily stock returns (from 1963, by year, only needed columns), daily index (`ewretd`), daily Fama-French factors. Add the SIC to Fama-French 49 industry map to `data_manual/`.

## Phase C: Cleaning (stock level)

- [x] 7. `clean_crsp.py`: common shares on NYSE/AMEX/NASDAQ, market equity (aggregated per company), lagged ME for weights, NYSE flag for breakpoints, delisting returns. Log how many rows each filter removes.
- [x] 8. `clean_compustat.py` + merge: Fama-French book equity, CCM link (date-valid), annual data lagged so it is public (fiscal year t-1 used July t to June t+1), quarterly data from `rdq`. Log filter counts.

## Phase D: Anomaly portfolios (the data-cleaning deliverable)

- [x] 9. Decile builder: each month, NYSE-breakpoint deciles per characteristic, value-weighted returns with lagged ME, decile BE/ME (total BE / total ME), firm counts. Handles discrete characteristics (only some deciles filled). Unit tests on a tiny hand-made panel.
  `src/portfolios.py`, tests in `src/test_portfolios.py`.
- [x] 10. First three anomalies end to end: size, value (A), momentum (6m). Output the tidy panel. Validate against Kozak's `ret10` / `bmc10` (per-decile and long-short correlations). Milestone: proves the whole pipeline.
  `src/build_anomaly_portfolios.py` writes the tidy panel; `src/compare_kozak.py` compares it with Kozak's deciles.
- [x] 11. Characteristics group A (annual accounting, about 25), validated against Kozak, `long_leg` settled.
  Long legs and the financials choice settled from Kozak's data (evidence in `anomaly_map.csv` notes).
- [x] 12. Characteristics group B (price/return based, about 15), validated against Kozak.
  12 anomalies; where Kozak's data departs from the doc's text (season) we follow the text; every departure is in `replication_departures.md`.
- [x] 13. Characteristics group C (quarterly, daily, short interest, the rest), validated against Kozak.
  Quarterly, daily (`src/daily_characteristics.py`), short interest and duration. Overall 14 of 50 anomalies meet all three tolerances, 39 of 50 on long-short returns, 14 of 50 on log bm spreads (bm as the paper's footnote 12 defines it; season and sue follow the doc's text, not Kozak's data; see `replication_departures.md`); every failure has its reason in `compare_kozak.KNOWN_FAILURES`. Main open issue: the log bm spread (Kozak's growth-side bm runs above ours and French's).
- [x] 14. Data validation suite (rubric): our market vs Fama-French, our size/value/momentum vs French's decile portfolios, identities (weights sum to one, about 10% of NYSE firms per decile, portfolio bm = ME-weighted stock bm), filter counts, coverage over time. One table and one figure with takeaway captions. Summary table of the 50 anomalies + coverage figure.
  `src/validate_data.py` (`doit validate_data`): 18 of 21 scored checks pass, including the identities (value weights sum to one, the stored panel equals its stocks, about 10% of NYSE stocks per decile, portfolio bm = ME-weighted stock bm); value vs French fails: our value follows Kozak in excluding financials. Rebuilt with French's rules (diagnostic rows), its returns pass and its yearly bm spread correlates 0.898.

## Phase E: Replication

- [x] 15. Replication tolerances: agree as a group and commit BEFORE any step below produces results (e.g. Table 1 PC shares, Table 2 signs and significance, Table 3 total R2, Table 6 Sharpe ranking, Table 7 SDF variance ordering).
  `src/replication_targets.py`: the paper's numbers (Tables 1, 2, 3, 6, 7) and two levels of tolerance, `"kozak"` (Kozak's deciles, tests the code) and `"ours"` (our build, tests the data), with a `*_checks` function per table.
- [x] 16. Preprocessing + Table 1: long-short returns and log bm spreads, market-adjust (betas on the first half), rescale to equal variance, PCA on the first half. Table 1: variance explained by PC1-PC10 (target 25.8, 12.4, 10.3, 6.7, 4.8; cumulative 60.0 at PC5). Test against tolerances.
  `src/preprocessing.py`: `build_inputs("ours" | "kozak")` returns every later table's inputs, the predictor already lagged one more month (inferred from the data, `replication_departures.md` section 6). `src/table1.py` (`doit table1`): Kozak's deciles 25.6, 12.6, 10.4, 6.6, 4.8 (cumulative 60.0); our build 25.7, 14.2, 10.2, 6.5, 5.3 (62.0); both within tolerance.
- [x] 17. Table 2: predict MKT and PC1-PC5 with own bm. Coefficient, Newey-West t (24 lags), in-sample R2, out-of-sample R2 (fit on first half, apply to second). Test against tolerances.
  `src/predictive.py` (shared statistics and forecasters), `src/table2.py` (`doit table2`). Kozak's deciles: MKT t 1.21, OOS R2 1.00; PC1 t 4.34, OOS R2 4.94 (paper 1.24, 1.00, 4.31, 4.82). Our build: PC1 t 4.37. All tolerances pass.
- [x] 18. Table 2 inference: bootstrap (restricted VAR(1), 10,000 simulations, bias and p-values) and placebo predictors (1,000 runs, 90/95/99 percentiles).
  In `src/table2.py`. Residuals paired at the predictor lag's offset; two-sided p-values (`replication_departures.md` section 6). Kozak's deciles: MKT bias 0.71, p 0.36 (paper 0.68, 0.35).
- [x] 19. Figure 1: in- and out-of-sample R2 for all 50 PCs, each with own bm, plus variance share.
  `src/figure1.py` (`doit figure1`): Table 2's regressions for MKT and all 50 PCs. Mean OOS R2 of PC1-PC5 against PC6-PC50: 2.17% vs -0.26% on Kozak's deciles, 1.84% vs -0.03% on our build; `figure1_checks` passes for both.
- [x] 20. Table 3: implied forecasts of the 50 anomalies from the 5 PC forecasts; IS and OOS R2 per anomaly, plus mean, median, SD, total (target 1.03% IS, 0.93% OOS).
  `src/table3.py` (`doit table3`). Kozak's deciles: 1.02% IS, 0.94% OOS, per-anomaly correlation with the paper 1.00. Our build: 0.99%, 1.14%, correlation 0.84 / 0.87.
- [x] 21. Table 5: OOS R2 of alternative forecasting methods. Must: rows 1, 2, 10, 11. Should: ridge / Lasso / Lasso-OLS rows. Could: 3PRF, characteristic spread, sentiment, factor momentum.
  `src/table5.py` (`doit table5`): all 17 rows; row 13 on our build only (the tidy panel now has each decile's average characteristic, `char`). Rows 14-15 use the Baker-Wurgler index (`doit pull_sentiment`, March 2026 vintage), and match the paper on Kozak's deciles. Unmatched rows (1, 3, 12) explained in `replication_departures.md` section 8.
  Kozak's stock-level signals (`doit pull_kozak`, `doit compare_kozak_signals`) are ranks, not values, so they cannot fill row 13 for him; they validate our characteristics instead (median rank correlation 0.998, `replication_departures.md` section 5).
- [x] 22. Table 6: portfolio strategies (factor investing, market timing, factor timing, anomaly timing, pure anomaly timing): IS/OOS Sharpe, information ratio, expected utility.
  `src/timing.py`, `src/table6.py` (`doit table6`). (Aaron, merged.)
- [x] 23. Macro data pulls for Figure 2 and Table 8: D/P, CAPE E/P, term spread, BAA-AAA spread, GDP growth, inflation, cay, sentiment, common idiosyncratic volatility, NBER recessions. Pull scripts where possible, otherwise `data_manual/` with source notes.
  `src/pull_macro.py` (`doit pull:macro`, no key): FRED CSV (GDPC1, CPIAUCSL, GS10, TB3MS, BAA, AAA, USREC), Lettau's `cay_current.csv`, Herskovic's CIV, Shiller's `ie_data.xls`. Sentiment is `pull_sentiment.py`'s `SENT`, the series Table 5 uses. `src/macro.py` (`doit macro`) builds the monthly variables, D/P and market volatility from our CRSP index files. Choices in `replication_departures.md` section 9.
- [x] 24. Table 7 + Figure 2: conditional SDF variance (factor investing, market timing, factor timing), averages and SD; time series plot with recessions shaded.
  Table 7: `src/table7.py` (`doit table7`). (Aaron, merged.) Figure 2: `src/figure2.py` (`doit figure2`), the factor timing and macro market timing SDF variance of `table8.py`, NBER recessions shaded (unlagged). Kozak's deciles: factor timing averages 4.71 in recessions and 2.65 in expansions (paper 4.9 and 2.7); SD 2.14 against 0.77 for market timing (paper 2.17 and 0.29). `figure2_checks` pass on both sources.
- [x] 25. Table 8: univariate regressions of SDF variance on the macro variables.
  `src/table8.py` (`doit table8`): factor timing and macro market timing SDF variance from `timing.py`, Newey-West t (6 lags, inferred from Kozak's deciles; Table 2 keeps 24). Kozak's deciles: inflation 0.68 (paper 0.75), CIV 0.49 (0.49), term premium -0.57 (-0.53), market volatility 0.50 (0.44). `table8_checks`: every significant factor timing sign holds on both sources; one market timing sign fails (market volatility, -0.08 against 0.30), in `replication_targets.KNOWN_FAILURES` and `replication_departures.md` section 9.
- [x] 26. Final replication check: run steps 16-25 on both our build and Kozak's data, compare side by side, confirm all tolerance tests pass.
  `src/replication_summary.py` (`doit replication_summary`): every `*_checks` of Tables 1, 2, 3, 6, 7, 8 and Figures 1, 2 for both sources in `_output/replication_summary.{csv,tex}` (Table 5 has no checks; section 8). Kozak's deciles pass 31 of 32, our build 15 of 16; the two failures (Table 8 market timing mkt_vol sign on Kozak's deciles, Table 6 OOS Sharpe on our build) are the only entries of `replication_targets.KNOWN_FAILURES`, each with its section in `replication_departures.md` (9, 10). `test_replication_summary.py` requires the failures to equal that list.