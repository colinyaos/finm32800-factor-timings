---
date: "2026-12-08 15:46:30"
tags: "CRSP, Compustat, Kozak's Factor Timing data"
category: "Equities, Anomalies, Predictability"
---

# Chart: Figure 1: Predictability of Each PC with Its Own bm
In- and out-of-sample R2 of the market and the 50 anomaly PCs on their own bm, and each PC's share of variance, for Kozak's deciles and our build.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T21:46:30+00:00" title="2026-12-08 21:46 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T06:15:40+00:00" title="2026-12-08 06:15 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/finm32800_factor_timings/figure1.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: CRSP, Compustat, Kozak's Factor Timing data</p>
```
[Full Screen Chart](../download_chart/finm32800_factor_timings/figure1.html)




Figure 1 of Haddad, Kozak and Santosh (2020), from `src/figure1.py` (`doit figure1`). Bars: IS and OOS monthly R2 (%), OOS on 1996-2017 from 1974-1995 coefficients; dotted line: each PC's share of the first-half variance (%). The takeaway is in `_output/figure1_caption.txt`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `finm32800_factor_timings:chart/figure1`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/figure1.html`                                                                 |
| Content                        | `sha256:67e98a6e92827ff8430163d552bbfac001636c50667e38e6bf8f4c414e4f282b` · 269,770 bytes                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |


**Made from:**

- `finm32800_factor_timings:figure1`: now at `sha256:42c5ba3a84ad…`





## Chart Specs

| Chart Name             | Figure 1: Predictability of Each PC with Its Own bm                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure1                                               |
| Tags                   | Equities, Anomalies, Predictability                                      |
| Data Frequency         | Monthly                                              |
| Observation Period     | 1974-01 to 2017-12                                     |
| Lag in Data Release    | None                                            |
| Data Release Timing    | Rebuilt with the pipeline                                         |
| Units                  | Percent                                                  |
| HTML Chart             | [HTML](../download_chart/finm32800_factor_timings/figure1.html)    |


## Dataframe Manifest

| Dataframe Name                 | Figure 1 Data                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [figure1](../dataframes/finm32800_factor_timings/figure1.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Anomalies, Predictability                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/figure1.py                                                   |
| Dataframe Path                 | `./_output/figure1.csv`                                                        |


**Linked Charts:**


- [finm32800_factor_timings:chart/figure1](../charts/finm32800_factor_timings.figure1.md)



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
