# Dataframe: `finm32800_factor_timings:crsp_monthly_clean` - CRSP Monthly Stocks (cleaned)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-05T21:54:32+00:00" title="2026-12-05 21:54 UTC">2026-12-05</time></p>
```


`crsp_monthly_stock` through the filters in `_output/filter_log_crsp.csv` (`doit clean_crsp`): common shares, the three main exchanges, one row per `permno` and `month`. Adds `me` and `lag_me` (market equity, in $ thousands) and an `nyse` flag for the breakpoints.



## DataFrame Glimpse

```text
Rows: 3833912
Columns: 15
$ permno               <i64> 10000, 10000, 10000, 10000, 10000
$ permco               <i64> 7952, 7952, 7952, 7952, 7952
$ month       <datetime[ns]> 1986-01-01 00:00:00, 1986-02-01 00:00:00, 1986-03-01 00:00:00, 1986-04-01 00:00:00, 1986-05-01 00:00:00
$ date        <datetime[ns]> 1986-01-31 00:00:00, 1986-02-28 00:00:00, 1986-03-31 00:00:00, 1986-04-30 00:00:00, 1986-05-30 00:00:00
$ ret                  <f64> 0.707317, -0.257143, 0.365385, -0.098592, -0.222656
$ retx                 <f64> 0.707317, -0.257143, 0.365385, -0.098592, -0.222656
$ prc                  <f64> 4.375, 3.25, 4.4375, 4.0, 3.109375
$ shrout               <f64> 3680.0, 3680.0, 3680.0, 3793.0, 3793.0
$ vol                  <f64> 177082.0, 82800.0, 107801.0, 95700.0, 107362.0
$ cfacshr              <f64> 1.0, 1.0, 1.0, 1.0, 1.0
$ me                   <f64> 16.1, 11.96, 16.33, 15.172, 11.793859375
$ lag_me               <f64> null, 16.1, 11.96, 16.33, 15.172
$ nyse                <bool> False, False, False, False, False
$ primaryexch          <str> 'Q', 'Q', 'Q', 'Q', 'Q'
$ siccd                <i64> 3990, 3990, 3990, 3990, 3990


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `finm32800_factor_timings:crsp_monthly_clean`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_data/CRSP_monthly_clean.parquet`                                                                 |
| Content                        | `sha256:d11a6b9d8cd219fd7c6eef5e8f202e04c83e7ccc1d3a1c1d7aefeaf1313b0c98` · 123,455,807 bytes · 3,833,912 rows · 15 columns                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |
| Series                         | 14 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP Monthly Stocks (cleaned)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_monthly_clean](../finm32800_factor_timings/crsp_monthly_clean.md)                                       |
| Sources                        | CRSP                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Returns, Cleaned                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | Computed by src/clean_crsp.py                                                   |
| Data available up to (min)     | N/A (large file)                                                             |
| Data available up to (max)     | N/A (large file)                                                             |
| Dataframe Path                 | `./_data/CRSP_monthly_clean.parquet`                                                        |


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

