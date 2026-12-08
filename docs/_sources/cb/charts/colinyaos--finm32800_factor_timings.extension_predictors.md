---
date: "2026-12-08 07:01:19"
tags: "CRSP, Compustat"
category: "Equities, Factor Timing, Extension"
---

# Chart: Extension: The PCs' Predictors
The timing predictors (the bm of the market and PC1-PC5) in standard deviations from their 1974-2017 means, with the band the model was fitted on shaded.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T13:01:19+00:00" title="2026-12-08 13:01 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T06:11:54+00:00" title="2026-12-08 06:11 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/colinyaos--finm32800_factor_timings/extension_predictors.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: CRSP, Compustat</p>
```
[Full Screen Chart](../download_chart/colinyaos--finm32800_factor_timings/extension_predictors.html)




From `src/constrained_timing_report.py`, built from `anomaly_portfolios`. Its caption is in `_output/extension_captions.json`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `colinyaos/finm32800_factor_timings:chart/extension_predictors`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_output/extension_predictors.png`                                                                 |
| Content                        | `sha256:0ce43be81656fdf29e343b8eb4a2f7c5874baed3a11ab4b31273a1374a3fd983` · 218,798 bytes                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |


**Made from:**

- `colinyaos/finm32800_factor_timings:anomaly_portfolios`: now at `sha256:c5844d9150ff…`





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
| HTML Chart             | [HTML](../download_chart/colinyaos--finm32800_factor_timings/extension_predictors.html)    |


## Dataframe Manifest

| Dataframe Name                 | Anomaly Decile Portfolios (our build)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [anomaly_portfolios](../dataframes/colinyaos--finm32800_factor_timings/anomaly_portfolios.md)                                       |
| Sources                        | CRSP, Compustat                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Anomalies, Cleaned                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | Computed by src/build_anomaly_portfolios.py                                                   |
| Dataframe Path                 | `./_data/anomaly_portfolios.parquet`                                                        |


**Linked Charts:**


- [colinyaos/finm32800_factor_timings:chart/extension_predictors](../charts/colinyaos--finm32800_factor_timings.extension_predictors.md)



## Pipeline Manifest

| Pipeline Name                   | FINM 32800 Final Project: Factor Timing                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [colinyaos/finm32800_factor_timings](../../index.md)              |
| Maintainer                      | Colin Yao               |
| Contributors                    | Colin Yao |
| Repository                     | https://github.com/colinyaos/finm32800-factor-timings                  |
| Pipeline Web Page               | <a href="https://colinyaos.github.io/finm32800-factor-timings/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [colinyaos/finm32800_factor_timings:anomaly_portfolios](../dataframes/colinyaos--finm32800_factor_timings/anomaly_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:anomaly_summary](../dataframes/colinyaos--finm32800_factor_timings/anomaly_summary.md)<br>  [colinyaos/finm32800_factor_timings:bw_sentiment](../dataframes/colinyaos--finm32800_factor_timings/bw_sentiment.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual](../dataframes/colinyaos--finm32800_factor_timings/compustat_annual.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual_clean](../dataframes/colinyaos--finm32800_factor_timings/compustat_annual_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly](../dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly_clean](../dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_short_interest](../dataframes/colinyaos--finm32800_factor_timings/compustat_short_interest.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing](../dataframes/colinyaos--finm32800_factor_timings/constrained_timing.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_allocations](../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_allocations.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_leverage_caps](../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_leverage_caps.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_monthly](../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_link](../dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_link.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_monthly](../dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_index](../dataframes/colinyaos--finm32800_factor_timings/crsp_daily_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_stock](../dataframes/colinyaos--finm32800_factor_timings/crsp_daily_stock.md)<br>  [colinyaos/finm32800_factor_timings:crsp_index](../dataframes/colinyaos--finm32800_factor_timings/crsp_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_clean](../dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_clean.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_stock](../dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_stock.md)<br>  [colinyaos/finm32800_factor_timings:daily_characteristics](../dataframes/colinyaos--finm32800_factor_timings/daily_characteristics.md)<br>  [colinyaos/finm32800_factor_timings:extension_ir](../dataframes/colinyaos--finm32800_factor_timings/extension_ir.md)<br>  [colinyaos/finm32800_factor_timings:extension_real_time](../dataframes/colinyaos--finm32800_factor_timings/extension_real_time.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors](../dataframes/colinyaos--finm32800_factor_timings/fama_french_factors.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors_daily](../dataframes/colinyaos--finm32800_factor_timings/fama_french_factors_daily.md)<br>  [colinyaos/finm32800_factor_timings:ff49_sic](../dataframes/colinyaos--finm32800_factor_timings/ff49_sic.md)<br>  [colinyaos/finm32800_factor_timings:figure1](../dataframes/colinyaos--finm32800_factor_timings/figure1.md)<br>  [colinyaos/finm32800_factor_timings:figure2](../dataframes/colinyaos--finm32800_factor_timings/figure2.md)<br>  [colinyaos/finm32800_factor_timings:filter_counts](../dataframes/colinyaos--finm32800_factor_timings/filter_counts.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_compustat](../dataframes/colinyaos--finm32800_factor_timings/filter_log_compustat.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_crsp](../dataframes/colinyaos--finm32800_factor_timings/filter_log_crsp.md)<br>  [colinyaos/finm32800_factor_timings:fred_macro](../dataframes/colinyaos--finm32800_factor_timings/fred_macro.md)<br>  [colinyaos/finm32800_factor_timings:french_deciles](../dataframes/colinyaos--finm32800_factor_timings/french_deciles.md)<br>  [colinyaos/finm32800_factor_timings:french_value_bm](../dataframes/colinyaos--finm32800_factor_timings/french_value_bm.md)<br>  [colinyaos/finm32800_factor_timings:kozak_bm_timing](../dataframes/colinyaos--finm32800_factor_timings/kozak_bm_timing.md)<br>  [colinyaos/finm32800_factor_timings:kozak_comparison](../dataframes/colinyaos--finm32800_factor_timings/kozak_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_managed_portfolios](../dataframes/colinyaos--finm32800_factor_timings/kozak_managed_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signal_comparison](../dataframes/colinyaos--finm32800_factor_timings/kozak_signal_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signals](../dataframes/colinyaos--finm32800_factor_timings/kozak_signals.md)<br>  [colinyaos/finm32800_factor_timings:macro_monthly](../dataframes/colinyaos--finm32800_factor_timings/macro_monthly.md)<br>  [colinyaos/finm32800_factor_timings:replication_summary](../dataframes/colinyaos--finm32800_factor_timings/replication_summary.md)<br>  [colinyaos/finm32800_factor_timings:table1](../dataframes/colinyaos--finm32800_factor_timings/table1.md)<br>  [colinyaos/finm32800_factor_timings:table2](../dataframes/colinyaos--finm32800_factor_timings/table2.md)<br>  [colinyaos/finm32800_factor_timings:table3](../dataframes/colinyaos--finm32800_factor_timings/table3.md)<br>  [colinyaos/finm32800_factor_timings:table5](../dataframes/colinyaos--finm32800_factor_timings/table5.md)<br>  [colinyaos/finm32800_factor_timings:table6](../dataframes/colinyaos--finm32800_factor_timings/table6.md)<br>  [colinyaos/finm32800_factor_timings:table7](../dataframes/colinyaos--finm32800_factor_timings/table7.md)<br>  [colinyaos/finm32800_factor_timings:table8](../dataframes/colinyaos--finm32800_factor_timings/table8.md)<br>  [colinyaos/finm32800_factor_timings:timing_bootstrap](../dataframes/colinyaos--finm32800_factor_timings/timing_bootstrap.md)<br>  [colinyaos/finm32800_factor_timings:validation_checks](../dataframes/colinyaos--finm32800_factor_timings/validation_checks.md)<br>  |


**Build Commands:**
```
doit
```
