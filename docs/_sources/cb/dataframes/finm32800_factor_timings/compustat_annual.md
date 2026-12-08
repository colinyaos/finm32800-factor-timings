# Dataframe: `finm32800_factor_timings:compustat_annual` - Compustat Annual Fundamentals (raw)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-05T18:15:28+00:00" title="2026-12-05 18:15 UTC">2026-12-05</time></p>
```


`comp.funda` (industrial format, consolidated, standard): the items the anomaly signals need (`seq`, `ceq`, `pstk*`, `at`, `lt`, `txditc`, `revt`, `cogs`, `ib` ...) by `gvkey` and `datadate`. `clean_compustat` cleans it into `compustat_annual_clean`.



## DataFrame Glimpse

```text
Rows: 593219
Columns: 39
$ gvkey                      <str> '001000', '001000', '001000', '001000', '001000'
$ datadate          <datetime[ns]> 1961-12-31 00:00:00, 1962-12-31 00:00:00, 1963-12-31 00:00:00, 1964-12-31 00:00:00, 1965-12-31 00:00:00
$ fyear                      <i64> 1961, 1962, 1963, 1964, 1965
$ seq                        <f64> null, null, 0.553, 0.607, 0.491
$ ceq                        <f64> null, 0.552, 0.553, 0.607, 0.491
$ pstk                       <f64> null, 0.0, 0.0, 0.0, 0.0
$ pstkrv                     <f64> null, null, 0.0, 0.0, 0.0
$ pstkl                      <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ at                         <f64> null, null, null, 1.416, 2.31
$ lt                         <f64> null, null, 0.345, 0.809, 1.818
$ txditc                     <f64> 0.0, null, 0.008, 0.02, 0.0
$ revt                       <f64> 0.9, 1.6, 1.457, 2.032, 1.688
$ cogs                       <f64> null, null, 1.065, 1.474, 1.342
$ ib                         <f64> 0.05, 0.12, 0.003, 0.039, -0.197
$ oancf                      <f64> null, null, null, null, null
$ dltt                       <f64> 0.1, 0.0, 0.015, 0.522, 1.154
$ act                        <f64> null, null, 0.408, 0.718, 0.725
$ lct                        <f64> null, null, 0.322, 0.267, 0.623
$ sstk                       <f64> null, null, null, null, null
$ prstkc                     <f64> null, null, null, null, null
$ dltis                      <f64> null, null, null, null, null
$ che                        <f64> null, null, null, 0.269, 0.031
$ dlc                        <f64> null, null, null, 0.088, 0.3
$ txp                        <f64> null, null, 0.0, 0.007, 0.0
$ dp                         <f64> null, 0.04, 0.046, 0.053, 0.082
$ sale                       <f64> 0.9, 1.6, 1.457, 2.032, 1.688
$ mib                        <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ ppegt                      <f64> null, null, 0.557, 0.727, 1.643
$ invt                       <f64> null, null, 0.133, 0.204, 0.378
$ capx                       <f64> null, null, null, null, null
$ ppent                      <f64> null, null, 0.431, 0.563, 1.397
$ rect                       <f64> null, null, 0.25, 0.23, 0.291
$ aco                        <f64> null, null, null, 0.015, 0.025
$ intan                      <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ ao                         <f64> null, null, null, 0.072, 0.136
$ ap                         <f64> null, null, 0.096, 0.146, 0.272
$ lco                        <f64> null, null, 0.037, 0.026, 0.051
$ lo                         <f64> null, null, 0.0, 0.0, 0.041
$ __index_level_0__          <i64> 0, 1, 2, 3, 4


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `finm32800_factor_timings:compustat_annual`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_data/Compustat.parquet`                                                                 |
| Content                        | `sha256:73821bdc93144578e9e174aca1322fceea4b7c6aace2dca181297d04b66b2d19` · 62,318,646 bytes · 593,219 rows · 39 columns                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |
| Series                         | 38 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Compustat Annual Fundamentals (raw)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [compustat_annual](../finm32800_factor_timings/compustat_annual.md)                                       |
| Sources                        | Compustat                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Fundamentals, Raw                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | WRDS SQL via src/pull_compustat.py                                                   |
| Data available up to (min)     | N/A (large file)                                                             |
| Data available up to (max)     | N/A (large file)                                                             |
| Dataframe Path                 | `./_data/Compustat.parquet`                                                        |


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

