---
date: "2026-12-08 00:15:56"
tags: "CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al."
category: "Equities, Anomalies, Factor Timing, Macroeconomics"
---

# Chart: Figure 2: Conditional Variance of the SDF
Monthly conditional variance of the SDF under factor timing and under the paper's macro market timing, NBER recessions shaded, for Kozak's deciles and our build.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T06:15:56+00:00" title="2026-12-08 06:15 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T06:15:55+00:00" title="2026-12-08 06:15 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/colinyaos--finm32800_factor_timings/figure2.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al.</p>
```
[Full Screen Chart](../download_chart/colinyaos--finm32800_factor_timings/figure2.html)




Figure 2 of Haddad, Kozak and Santosh (2020), from `src/figure2.py` (`doit figure2`). Solid: factor timing (the market and PC1-PC5 forecast by their own bm); dashed: market timing (the PCs' means constant, the market forecast by D/P, market volatility, term spread, corporate spread, cay, GDP growth and sentiment). Both are 12 w_t' Sigma w_t, in sample, the series Table 8 regresses. Shaded: NBER recession months (FRED USREC). The takeaway is in `_output/figure2_caption.txt`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `colinyaos/finm32800_factor_timings:chart/figure2`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_output/figure2.png`                                                                 |
| Content                        | `sha256:a810f2f3f7b37176b1a6dad9c4e5628024c248be09942e6d370757cf576632e6` · 654,132 bytes                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |


**Made from:**

- `colinyaos/finm32800_factor_timings:figure2`: now at `sha256:af2bfd8fd447…`





## Chart Specs

| Chart Name             | Figure 2: Conditional Variance of the SDF                                                   |
|------------------------|------------------------------------------------------------|
| Chart ID               | figure2                                               |
| Tags                   | Equities, Anomalies, Factor Timing, Macroeconomics                                      |
| Data Frequency         | Monthly                                              |
| Observation Period     | 1974-01 to 2017-12                                     |
| Lag in Data Release    | None                                            |
| Data Release Timing    | Rebuilt with the pipeline                                         |
| Units                  | Annualized variance                                                  |
| HTML Chart             | [HTML](../download_chart/colinyaos--finm32800_factor_timings/figure2.html)    |


## Dataframe Manifest

| Dataframe Name                 | Figure 2 Data                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [figure2](../dataframes/colinyaos--finm32800_factor_timings/figure2.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al.                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak, Federal Reserve Bank of St. Louis, Jeffrey Wurgler, Martin Lettau, Bernard Herskovic                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code, https://fred.stlouisfed.org/, https://github.com/BWInvestorSentimentIndex/BakerandWurglerInvestorSentimentIndex, https://sites.google.com/view/martinlettau/data, https://bernardherskovic.com/data                                   |
| Tags                           | Equities, Anomalies, Factor Timing, Macroeconomics                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/figure2.py                                                   |
| Dataframe Path                 | `./_output/figure2.csv`                                                        |


**Linked Charts:**


- [colinyaos/finm32800_factor_timings:chart/figure2](../charts/colinyaos--finm32800_factor_timings.figure2.md)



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
