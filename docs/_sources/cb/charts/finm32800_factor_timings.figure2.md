---
date: "2026-12-08 13:46:51"
tags: "CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al."
category: "Equities, Anomalies, Factor Timing, Macroeconomics"
---

# Chart: Figure 2: Conditional Variance of the SDF
Monthly conditional variance of the SDF under factor timing and under the paper's macro market timing, NBER recessions shaded, for Kozak's deciles and our build.


```{raw} html
<p class="cb-freshness">Chart updated <time class="cb-relative-time" datetime="2026-12-08T19:46:51+00:00" title="2026-12-08 19:46 UTC">2026-12-08</time> · Data updated <time class="cb-relative-time" datetime="2026-12-08T19:44:16+00:00" title="2026-12-08 19:44 UTC">2026-12-08</time></p>
```


## Chart
```{raw} html
<iframe src="../../_static/finm32800_factor_timings/figure2.html" height="500px" width="100%"></iframe>

<p style="text-align: center;">Sources: CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al.</p>
```
[Full Screen Chart](../download_chart/finm32800_factor_timings/figure2.html)




Figure 2 of Haddad, Kozak and Santosh (2020), from `src/figure2.py` (`doit figure2`). Solid: factor timing (the market and PC1-PC5 forecast by their own bm); dashed: market timing (the PCs' means constant, the market forecast by D/P, market volatility, term spread, corporate spread, cay, GDP growth and sentiment). Both are 12 w_t' Sigma w_t, in sample, the series Table 8 regresses. Shaded: NBER recession months (FRED USREC). The takeaway is in `_output/figure2_caption.txt`.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Chart `finm32800_factor_timings:chart/figure2`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/figure2.html`                                                                 |
| Content                        | `sha256:28579e63af96a9ed936e14ec16d2a5e567ad3af192f1b8eaab0c42078a0375cc` · 872,557 bytes                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |


**Made from:**

- `finm32800_factor_timings:figure2`: now at `sha256:1249d92601d3…`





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
| HTML Chart             | [HTML](../download_chart/finm32800_factor_timings/figure2.html)    |


## Dataframe Manifest

| Dataframe Name                 | Figure 2 Data                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [figure2](../dataframes/finm32800_factor_timings/figure2.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data, FRED, Baker and Wurgler, Lettau, Herskovic et al.                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak, Federal Reserve Bank of St. Louis, Jeffrey Wurgler, Martin Lettau, Bernard Herskovic                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code, https://fred.stlouisfed.org/, https://github.com/BWInvestorSentimentIndex/BakerandWurglerInvestorSentimentIndex, https://sites.google.com/view/martinlettau/data, https://bernardherskovic.com/data                                   |
| Tags                           | Equities, Anomalies, Factor Timing, Macroeconomics                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/figure2.py                                                   |
| Dataframe Path                 | `./_output/figure2.csv`                                                        |


**Linked Charts:**


- [finm32800_factor_timings:chart/figure2](../charts/finm32800_factor_timings.figure2.md)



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
