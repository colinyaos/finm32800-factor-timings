# Dataframe: `finm32800_factor_timings:table2` - Table 2: Predicting the PCs with Their Own bm


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T19:43:32+00:00" title="2026-12-08 19:43 UTC">2026-12-08</time></p>
```


Table 2 of the paper, `doit table2`. One row per `Source` and `Statistic` (`coef`, `t_nw`, R2 in and out of sample ...); columns `MKT`, `PC1` ... `PC5`.



## DataFrame Glimpse

```text
Rows: 36
Columns: 8
$ Source    <str> 'Paper', 'Paper', 'Paper', 'Paper', 'Paper'
$ Statistic <str> 'coef', 't_nw', 'bias', 'p_value', 'r2'
$ MKT       <f64> 0.76, 1.24, 0.68, 0.35, 0.29
$ PC1       <f64> 4.32, 4.31, 0.36, 0.0, 3.96
$ PC2       <f64> 1.62, 1.81, 0.16, 0.1, 0.74
$ PC3       <f64> 1.8, 2.01, 0.18, 0.07, 0.56
$ PC4       <f64> 4.86, 3.74, 0.1, 0.0, 3.59
$ PC5       <f64> 1.56, 0.78, 0.08, 0.48, 0.5


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `finm32800_factor_timings:table2`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/table2.csv`                                                                 |
| Content                        | `sha256:a930e41fdc8d3d60cd0639403d8dd5d3d2e17c4291afcb045e83d32ecbbf916b` · 2,249 bytes · 36 rows · 8 columns                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |
| Series                         | 8 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Table 2: Predicting the PCs with Their Own bm                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table2](../finm32800_factor_timings/table2.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Anomalies, Predictability, Replication                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/table2.py                                                   |
| Dataframe Path                 | `./_output/table2.csv`                                                        |


**Linked Charts:**

- None


## Pipeline Manifest

| Pipeline Name                   | FINM 32800 Final Project: Factor Timing                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [finm32800_factor_timings](../../../index.md)              |
| Maintainer                      | Colin Yao, Aaron Jay, Sverrir Hákonarson, Charlie Wu               |
| Contributors                    | Colin Yao, Aaron Jay, Sverrir Hákonarson, Charlie Wu |
| Repository                     | https://github.com/colinyaos/finm32800-factor-timings                  |
| Pipeline Web Page               | <a href="https://colinyaos.github.io/finm32800-factor-timings/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [finm32800_factor_timings:anomaly_portfolios](../../dataframes/finm32800_factor_timings/anomaly_portfolios.md)<br>  [finm32800_factor_timings:anomaly_summary](../../dataframes/finm32800_factor_timings/anomaly_summary.md)<br>  [finm32800_factor_timings:bw_sentiment](../../dataframes/finm32800_factor_timings/bw_sentiment.md)<br>  [finm32800_factor_timings:compustat_annual](../../dataframes/finm32800_factor_timings/compustat_annual.md)<br>  [finm32800_factor_timings:compustat_annual_clean](../../dataframes/finm32800_factor_timings/compustat_annual_clean.md)<br>  [finm32800_factor_timings:compustat_quarterly](../../dataframes/finm32800_factor_timings/compustat_quarterly.md)<br>  [finm32800_factor_timings:compustat_quarterly_clean](../../dataframes/finm32800_factor_timings/compustat_quarterly_clean.md)<br>  [finm32800_factor_timings:compustat_short_interest](../../dataframes/finm32800_factor_timings/compustat_short_interest.md)<br>  [finm32800_factor_timings:constrained_timing](../../dataframes/finm32800_factor_timings/constrained_timing.md)<br>  [finm32800_factor_timings:constrained_timing_allocations](../../dataframes/finm32800_factor_timings/constrained_timing_allocations.md)<br>  [finm32800_factor_timings:constrained_timing_leverage_caps](../../dataframes/finm32800_factor_timings/constrained_timing_leverage_caps.md)<br>  [finm32800_factor_timings:constrained_timing_monthly](../../dataframes/finm32800_factor_timings/constrained_timing_monthly.md)<br>  [finm32800_factor_timings:crsp_compustat_link](../../dataframes/finm32800_factor_timings/crsp_compustat_link.md)<br>  [finm32800_factor_timings:crsp_compustat_monthly](../../dataframes/finm32800_factor_timings/crsp_compustat_monthly.md)<br>  [finm32800_factor_timings:crsp_daily_index](../../dataframes/finm32800_factor_timings/crsp_daily_index.md)<br>  [finm32800_factor_timings:crsp_daily_stock](../../dataframes/finm32800_factor_timings/crsp_daily_stock.md)<br>  [finm32800_factor_timings:crsp_index](../../dataframes/finm32800_factor_timings/crsp_index.md)<br>  [finm32800_factor_timings:crsp_monthly_clean](../../dataframes/finm32800_factor_timings/crsp_monthly_clean.md)<br>  [finm32800_factor_timings:crsp_monthly_stock](../../dataframes/finm32800_factor_timings/crsp_monthly_stock.md)<br>  [finm32800_factor_timings:daily_characteristics](../../dataframes/finm32800_factor_timings/daily_characteristics.md)<br>  [finm32800_factor_timings:extension_ir](../../dataframes/finm32800_factor_timings/extension_ir.md)<br>  [finm32800_factor_timings:extension_real_time](../../dataframes/finm32800_factor_timings/extension_real_time.md)<br>  [finm32800_factor_timings:fama_french_factors](../../dataframes/finm32800_factor_timings/fama_french_factors.md)<br>  [finm32800_factor_timings:fama_french_factors_daily](../../dataframes/finm32800_factor_timings/fama_french_factors_daily.md)<br>  [finm32800_factor_timings:ff49_sic](../../dataframes/finm32800_factor_timings/ff49_sic.md)<br>  [finm32800_factor_timings:figure1](../../dataframes/finm32800_factor_timings/figure1.md)<br>  [finm32800_factor_timings:figure2](../../dataframes/finm32800_factor_timings/figure2.md)<br>  [finm32800_factor_timings:filter_counts](../../dataframes/finm32800_factor_timings/filter_counts.md)<br>  [finm32800_factor_timings:filter_log_compustat](../../dataframes/finm32800_factor_timings/filter_log_compustat.md)<br>  [finm32800_factor_timings:filter_log_crsp](../../dataframes/finm32800_factor_timings/filter_log_crsp.md)<br>  [finm32800_factor_timings:fred_macro](../../dataframes/finm32800_factor_timings/fred_macro.md)<br>  [finm32800_factor_timings:french_deciles](../../dataframes/finm32800_factor_timings/french_deciles.md)<br>  [finm32800_factor_timings:french_value_bm](../../dataframes/finm32800_factor_timings/french_value_bm.md)<br>  [finm32800_factor_timings:kozak_bm_timing](../../dataframes/finm32800_factor_timings/kozak_bm_timing.md)<br>  [finm32800_factor_timings:kozak_comparison](../../dataframes/finm32800_factor_timings/kozak_comparison.md)<br>  [finm32800_factor_timings:kozak_managed_portfolios](../../dataframes/finm32800_factor_timings/kozak_managed_portfolios.md)<br>  [finm32800_factor_timings:kozak_signal_comparison](../../dataframes/finm32800_factor_timings/kozak_signal_comparison.md)<br>  [finm32800_factor_timings:kozak_signals](../../dataframes/finm32800_factor_timings/kozak_signals.md)<br>  [finm32800_factor_timings:macro_monthly](../../dataframes/finm32800_factor_timings/macro_monthly.md)<br>  [finm32800_factor_timings:replication_summary](../../dataframes/finm32800_factor_timings/replication_summary.md)<br>  [finm32800_factor_timings:table1](../../dataframes/finm32800_factor_timings/table1.md)<br>  [finm32800_factor_timings:table2](../../dataframes/finm32800_factor_timings/table2.md)<br>  [finm32800_factor_timings:table3](../../dataframes/finm32800_factor_timings/table3.md)<br>  [finm32800_factor_timings:table5](../../dataframes/finm32800_factor_timings/table5.md)<br>  [finm32800_factor_timings:table6](../../dataframes/finm32800_factor_timings/table6.md)<br>  [finm32800_factor_timings:table7](../../dataframes/finm32800_factor_timings/table7.md)<br>  [finm32800_factor_timings:table8](../../dataframes/finm32800_factor_timings/table8.md)<br>  [finm32800_factor_timings:timing_bootstrap](../../dataframes/finm32800_factor_timings/timing_bootstrap.md)<br>  [finm32800_factor_timings:validation_checks](../../dataframes/finm32800_factor_timings/validation_checks.md)<br>  |


**Build Commands:**
```
doit
```

