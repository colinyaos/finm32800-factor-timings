# Data Sources

## Overview

The data fall into four groups:

- **WRDS**: the stock and accounting data from which we build the 50 anomaly
  portfolios.
- **Kenneth French's Data Library**: industry definitions, plus decile
  portfolios used only to validate ours.
- **Published research data**: the authors' own portfolios, the investor
  sentiment index, and the macro series the paper relates the SDF to.
- **FRED**: macroeconomic series and NBER recessions.

Each source is pulled by a script in `src/`, run as a `doit` task. Raw files
go to `_data/`. No pull keeps data past the pipeline's cutoff, `END_DATE`
(October 2026, in `src/settings.py`). Sources hosted on GitHub are pinned
to a fixed commit, so every pull returns the same file.

## Datasets

| Dataset | Provider | Access | Frequency, coverage | Used for | Pulled by |
|---|---|---|---|---|---|
| CRSP monthly stock file (`crsp.msf_v2`, CIZ format) | WRDS | Subscription | Monthly, 1925- | Returns, prices, shares, volume, exchange, share type, SIC, the stock universe and value weights | `pull_crsp.py` |
| CRSP daily stock file (`crsp.dsf_v2`) | WRDS | Subscription | Daily, 1963- (about 86 million rows) | Idiosyncratic volatility and market beta | `pull_crsp.py` |
| CRSP indexes (daily series, monthly `msix`) | WRDS | Subscription | Daily and monthly | Beta arbitrage, realized market volatility (Table 8), dividend-price ratio | `pull_crsp.py` |
| Compustat annual and quarterly fundamentals (`comp.funda`, `comp.fundq`) | WRDS | Subscription | Annual and quarterly, 1959- | Book equity (Fama-French definition) and the accounting characteristics | `pull_compustat.py` |
| Compustat short interest (`comp.sec_shortint`, `comp.sec_shortint_legacy`) | WRDS | Subscription | Twice a month, 1973- | Short-interest anomaly | `pull_compustat.py` |
| CRSP-Compustat Merged link table | WRDS | Subscription | Link date ranges | Matching Compustat firms to CRSP stocks, date-valid links only | `pull_compustat.py` |
| Fama-French factors (`ff.factors_monthly`, `ff.factors_daily`) | WRDS | Subscription | Monthly and daily | Risk-free rate; three-factor residuals for idiosyncratic volatility | `pull_fama_french.py` |
| Fama-French 49 industry definitions (`Siccodes49`) | Kenneth French's Data Library | Public | Static | Industry momentum and industry-relative reversals | `pull_fama_french.py` |
| French's decile portfolios on size, BE/ME and prior 12-2 month return | Kenneth French's Data Library | Public | Monthly | Validation of our deciles only | `pull_fama_french.py` |
| Factor Timing monthly data (`FT-17APR19-monthly`) | [Serhiy Kozak](https://serhiykozak.com/data-code) | Public | Monthly, 1963-07 to mid-2018, 55 anomalies | The paper's own decile returns, bm, ME and counts: our second input to every table | `pull_kozak.py` |
| Characteristic signals and managed portfolios (Kozak 2020) | Serhiy Kozak | Public | Monthly, 1963-07 to 2019-12 | Validation of our stock-level characteristics | `pull_kozak.py` |
| Baker-Wurgler investor sentiment index (`SENTIMENT.xlsx`) | Baker and Wurgler, GitHub, pinned commit (March 2026 update) | Public | Monthly, 1965-07 to 2025-12 | Table 5 (rows 14-15), Table 8 | `pull_sentiment.py` |
| FRED: real GDP, CPI, 10-year and 3-month Treasury, BAA and AAA yields, NBER recessions | Federal Reserve Bank of St. Louis | Public | Monthly and quarterly | GDP growth, inflation, term and default spreads, recession shading (Table 8, Figure 2) | `pull_macro.py` |
| cay (consumption-wealth ratio) | Martin Lettau | Public | Quarterly, through 2019 | Table 8 | `pull_macro.py` |
| Common idiosyncratic volatility | Bernard Herskovic | Public | Monthly, through 2020-06 | Table 8 | `pull_macro.py` |
| CAPE and earnings-price ratio (`ie_data.xls`) | Robert Shiller | Public | Monthly | Built for Figure 2's predictor list (not used in Table 8) | `pull_macro.py` |
| Anomaly map (`data_manual/anomaly_map.csv`) | Hand-built in this repository from Kozak's anomaly documentation | In the repository | Static, 50 rows | Definition, raw inputs and long leg of each anomaly | (manual) |

## Data pipeline

1. **Pull** (`doit pull`, `doit pull_kozak`, `doit pull_sentiment`). Raw
   tables are saved to `_data/` unchanged. The pull scripts only download;
   every cleaning step lives elsewhere.
2. **Clean** (`clean_crsp.py`, `clean_compustat.py`):
   - Keep ordinary common shares on the NYSE, AMEX and NASDAQ.
   - Aggregate market equity to the firm, and use the previous month's
     market equity as each stock's value weight.
   - Compute book equity as in Fama and French. Use fiscal year t-1 from
     July of year t to June of year t+1, and quarterly data from their
     report date.
   - Link Compustat to CRSP with date-valid links.
   - Each filter logs how many rows it removes (`filter_log_crsp.csv`,
     `filter_log_compustat.csv`).
3. **Build** the 50 anomaly decile portfolios into one tidy panel
   (`_data/anomaly_portfolios.parquet`: date, anomaly, decile, return, bm,
   ME, firm count, average characteristic).
4. **Analyze**: the tables, figures and extension. They read the tidy panel
   or Kozak's deciles, and write to `_output/`.

## Access and limitations

- **WRDS terms.** The CRSP, Compustat and WRDS Fama-French data need a WRDS
  subscription and may not be redistributed. The repository keeps no raw
  data, and the dataframe pages on this site describe the data without
  publishing it. Every other source is public and needs no key.
- **Today's vintages.** We use today's CRSP (CIZ format) and Compustat, not
  the data of around 2018 the paper used. Restated and backfilled records
  cause differences that cannot be removed. The same holds for revised GDP,
  CPI and cay.
- **Sentiment.** The index is re-estimated on the full sample at each
  update, so its past values differ from the paper's vintage. It now has five
  proxies instead of six: NYSE turnover was dropped.
- **Coverage ends.** Kozak's portfolios end in 2018, so the update to 2025
  uses our own build only. cay ends in 2019 and common idiosyncratic
  volatility in mid-2020, so Table 8 runs to 2019 at most.
- **Our portfolios versus the authors'.** Over 1974-2017, 39 of 50 anomalies
  match Kozak's long-short returns (correlation at least 0.9), but only 14
  of 50 match his book-to-market spreads.
  - Our decile bm runs at a median 0.93 times his.
  - For value's growth decile, ours agrees with Kenneth French's (0.99 times)
    and Kozak's does not (1.18 times).
  - We have ruled out several causes but not found this one. See
    [`replication_departures.md`](https://github.com/colinyaos/finm32800-factor-timings/blob/main/replication_departures.md),
    sections 1-7.
