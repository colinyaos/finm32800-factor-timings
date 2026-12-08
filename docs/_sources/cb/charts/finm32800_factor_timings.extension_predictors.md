---
date: "2026-12-08 15:46:30"
tags: "CRSP, Compustat"
category: "Equities, Factor Timing, Extension"
---

# Chart: Extension: The PCs' Predictors
The timing predictors (the bm of the market and PC1-PC5) in standard deviations from their 1974-2017 means, with the band the model was fitted on shaded.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T21:46:30+00:00" title="2026-12-08 21:46 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T06:11:54+00:00" title="2026-12-08 06:11 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/finm32800_factor_timings/extension_predictors.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: CRSP, Compustat</p>
```
[Full Screen Chart](../download_chart/finm32800_factor_timings/extension_predictors.html)




From `src/constrained_timing_report.py`, built from `anomaly_portfolios`. Its caption is in `_output/extension_captions.json`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `finm32800_factor_timings:chart/extension_predictors`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/extension_predictors.html`                                                                 |
| Content                        | `sha256:81f9cee0ac0fd7e195ee788c09b5e4c24c38f797e469d39619a8ebdebd6253ce` · 292,124 bytes                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |


**Made from:**

- `finm32800_factor_timings:anomaly_portfolios`: now at `sha256:c5844d9150ff…`





## Chart Specs

| Chart Name             | Extension: The PCs' Predictors                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | extension_predictors                                               |
| Tags                   | Equities, Factor Timing, Extension                                      |
| Data Frequency         | Monthly                                              |
| Observation Period     | 1974-01 to 2025-12                                     |
| Lag in Data Release    | None                                            |
| Data Release Timing    | Rebuilt with the pipeline                                         |
| Units                  | Standard deviations                                                  |
| HTML Chart             | [HTML](../download_chart/finm32800_factor_timings/extension_predictors.html)    |


## Dataframe Manifest

| Dataframe Name                 | Anomaly Decile Portfolios (our build)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [anomaly_portfolios](../dataframes/finm32800_factor_timings/anomaly_portfolios.md)                                       |
| Sources                        | CRSP, Compustat                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Anomalies, Cleaned                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | Computed by src/build_anomaly_portfolios.py                                                   |
| Dataframe Path                 | `./_data/anomaly_portfolios.parquet`                                                        |


**Linked Charts:**


- [finm32800_factor_timings:chart/extension_predictors](../charts/finm32800_factor_timings.extension_predictors.md)



## Pipeline Manifest

| Pipeline Name                   | FINM 32800 Final Project: Factor Timing                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [finm32800_factor_timings](../../index.md)              |
| Maintainer                      | Colin Yao, Aaron Jay, Sverrir Hákonarson, Charlie Wu               |
| Contributors                    | Colin Yao, Aaron Jay, Sverrir Hákonarson, Charlie Wu |
| Repository                     | https://github.com/colinyaos/finm32800-factor-timings                  |
| Pipeline Web Page               | <a href="https://colinyaos.github.io/finm32800-factor-timings/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [finm32800_factor_timings:anomaly_portfolios](../dataframes/finm32800_factor_timings/anomaly_portfolios.md)<br>  [finm32800_factor_timings:anomaly_summary](../dataframes/finm32800_factor_timings/anomaly_summary.md)<br>  [finm32800_factor_timings:bw_sentiment](../dataframes/finm32800_factor_timings/bw_sentiment.md)<br>  [finm32800_factor_timings:compustat_annual](../dataframes/finm32800_factor_timings/compustat_annual.md)<br>  [finm32800_factor_timings:compustat_annual_clean](../dataframes/finm32800_factor_timings/compustat_annual_clean.md)<br>  [finm32800_factor_timings:compustat_quarterly](../dataframes/finm32800_factor_timings/compustat_quarterly.md)<br>  [finm32800_factor_timings:compustat_quarterly_clean](../dataframes/finm32800_factor_timings/compustat_quarterly_clean.md)<br>  [finm32800_factor_timings:compustat_short_interest](../dataframes/finm32800_factor_timings/compustat_short_interest.md)<br>  [finm32800_factor_timings:constrained_timing](../dataframes/finm32800_factor_timings/constrained_timing.md)<br>  [finm32800_factor_timings:constrained_timing_allocations](../dataframes/finm32800_factor_timings/constrained_timing_allocations.md)<br>  [finm32800_factor_timings:constrained_timing_leverage_caps](../dataframes/finm32800_factor_timings/constrained_timing_leverage_caps.md)<br>  [finm32800_factor_timings:constrained_timing_monthly](../dataframes/finm32800_factor_timings/constrained_timing_monthly.md)<br>  [finm32800_factor_timings:crsp_compustat_link](../dataframes/finm32800_factor_timings/crsp_compustat_link.md)<br>  [finm32800_factor_timings:crsp_compustat_monthly](../dataframes/finm32800_factor_timings/crsp_compustat_monthly.md)<br>  [finm32800_factor_timings:crsp_daily_index](../dataframes/finm32800_factor_timings/crsp_daily_index.md)<br>  [finm32800_factor_timings:crsp_daily_stock](../dataframes/finm32800_factor_timings/crsp_daily_stock.md)<br>  [finm32800_factor_timings:crsp_index](../dataframes/finm32800_factor_timings/crsp_index.md)<br>  [finm32800_factor_timings:crsp_monthly_clean](../dataframes/finm32800_factor_timings/crsp_monthly_clean.md)<br>  [finm32800_factor_timings:crsp_monthly_stock](../dataframes/finm32800_factor_timings/crsp_monthly_stock.md)<br>  [finm32800_factor_timings:daily_characteristics](../dataframes/finm32800_factor_timings/daily_characteristics.md)<br>  [finm32800_factor_timings:extension_ir](../dataframes/finm32800_factor_timings/extension_ir.md)<br>  [finm32800_factor_timings:extension_real_time](../dataframes/finm32800_factor_timings/extension_real_time.md)<br>  [finm32800_factor_timings:fama_french_factors](../dataframes/finm32800_factor_timings/fama_french_factors.md)<br>  [finm32800_factor_timings:fama_french_factors_daily](../dataframes/finm32800_factor_timings/fama_french_factors_daily.md)<br>  [finm32800_factor_timings:ff49_sic](../dataframes/finm32800_factor_timings/ff49_sic.md)<br>  [finm32800_factor_timings:figure1](../dataframes/finm32800_factor_timings/figure1.md)<br>  [finm32800_factor_timings:figure2](../dataframes/finm32800_factor_timings/figure2.md)<br>  [finm32800_factor_timings:filter_counts](../dataframes/finm32800_factor_timings/filter_counts.md)<br>  [finm32800_factor_timings:filter_log_compustat](../dataframes/finm32800_factor_timings/filter_log_compustat.md)<br>  [finm32800_factor_timings:filter_log_crsp](../dataframes/finm32800_factor_timings/filter_log_crsp.md)<br>  [finm32800_factor_timings:fred_macro](../dataframes/finm32800_factor_timings/fred_macro.md)<br>  [finm32800_factor_timings:french_deciles](../dataframes/finm32800_factor_timings/french_deciles.md)<br>  [finm32800_factor_timings:french_value_bm](../dataframes/finm32800_factor_timings/french_value_bm.md)<br>  [finm32800_factor_timings:kozak_bm_timing](../dataframes/finm32800_factor_timings/kozak_bm_timing.md)<br>  [finm32800_factor_timings:kozak_comparison](../dataframes/finm32800_factor_timings/kozak_comparison.md)<br>  [finm32800_factor_timings:kozak_managed_portfolios](../dataframes/finm32800_factor_timings/kozak_managed_portfolios.md)<br>  [finm32800_factor_timings:kozak_signal_comparison](../dataframes/finm32800_factor_timings/kozak_signal_comparison.md)<br>  [finm32800_factor_timings:kozak_signals](../dataframes/finm32800_factor_timings/kozak_signals.md)<br>  [finm32800_factor_timings:macro_monthly](../dataframes/finm32800_factor_timings/macro_monthly.md)<br>  [finm32800_factor_timings:replication_summary](../dataframes/finm32800_factor_timings/replication_summary.md)<br>  [finm32800_factor_timings:table1](../dataframes/finm32800_factor_timings/table1.md)<br>  [finm32800_factor_timings:table2](../dataframes/finm32800_factor_timings/table2.md)<br>  [finm32800_factor_timings:table3](../dataframes/finm32800_factor_timings/table3.md)<br>  [finm32800_factor_timings:table5](../dataframes/finm32800_factor_timings/table5.md)<br>  [finm32800_factor_timings:table6](../dataframes/finm32800_factor_timings/table6.md)<br>  [finm32800_factor_timings:table7](../dataframes/finm32800_factor_timings/table7.md)<br>  [finm32800_factor_timings:table8](../dataframes/finm32800_factor_timings/table8.md)<br>  [finm32800_factor_timings:timing_bootstrap](../dataframes/finm32800_factor_timings/timing_bootstrap.md)<br>  [finm32800_factor_timings:validation_checks](../dataframes/finm32800_factor_timings/validation_checks.md)<br>  |


**Build Commands:**
```
doit
```
