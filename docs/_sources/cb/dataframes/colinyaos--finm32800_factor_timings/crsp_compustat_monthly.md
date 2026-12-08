# Dataframe: `colinyaos/finm32800_factor_timings:crsp_compustat_monthly` - CRSP-Compustat Merged Monthly


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T03:47:54+00:00" title="2026-12-07 03:47 UTC">2026-12-07</time></p>
```


`crsp_monthly_clean` joined through `crsp_compustat_link` to `compustat_annual_clean` (lagged six months past the fiscal year-end) and `compustat_quarterly_clean` (from the report date). The input to every accounting signal in `build_anomaly_portfolios`.



## DataFrame Glimpse

```text
Rows: 3833912
Columns: 73
$ permno                <i64> 10000, 10000, 10000, 10000, 10000
$ permco                <i64> 7952, 7952, 7952, 7952, 7952
$ month        <datetime[ns]> 1986-01-01 00:00:00, 1986-02-01 00:00:00, 1986-03-01 00:00:00, 1986-04-01 00:00:00, 1986-05-01 00:00:00
$ date         <datetime[ns]> 1986-01-31 00:00:00, 1986-02-28 00:00:00, 1986-03-31 00:00:00, 1986-04-30 00:00:00, 1986-05-30 00:00:00
$ ret                   <f64> 0.707317, -0.257143, 0.365385, -0.098592, -0.222656
$ retx                  <f64> 0.707317, -0.257143, 0.365385, -0.098592, -0.222656
$ prc                   <f64> 4.375, 3.25, 4.4375, 4.0, 3.109375
$ shrout                <f64> 3680.0, 3680.0, 3680.0, 3793.0, 3793.0
$ vol                   <f64> 177082.0, 82800.0, 107801.0, 95700.0, 107362.0
$ cfacshr               <f64> 1.0, 1.0, 1.0, 1.0, 1.0
$ me                    <f64> 16.1, 11.96, 16.33, 15.172, 11.793859375
$ lag_me                <f64> null, 16.1, 11.96, 16.33, 15.172
$ nyse                 <bool> False, False, False, False, False
$ primaryexch           <str> 'Q', 'Q', 'Q', 'Q', 'Q'
$ siccd                 <i64> 3990, 3990, 3990, 3990, 3990
$ gvkey                 <str> '013007', '013007', '013007', '013007', '013007'
$ datadate_ann <datetime[ns]> 1984-12-31 00:00:00, 1984-12-31 00:00:00, 1984-12-31 00:00:00, 1984-12-31 00:00:00, 1984-12-31 00:00:00
$ fyear                 <i64> 1984, 1984, 1984, 1984, 1984
$ seq                   <f64> null, null, null, null, null
$ ceq                   <f64> null, null, null, null, null
$ pstk                  <f64> null, null, null, null, null
$ pstkrv                <f64> null, null, null, null, null
$ pstkl                 <f64> null, null, null, null, null
$ at                    <f64> null, null, null, null, null
$ lt                    <f64> null, null, null, null, null
$ txditc                <f64> null, null, null, null, null
$ revt                  <f64> null, null, null, null, null
$ cogs                  <f64> null, null, null, null, null
$ ib                    <f64> null, null, null, null, null
$ oancf                 <f64> null, null, null, null, null
$ dltt                  <f64> null, null, null, null, null
$ act                   <f64> null, null, null, null, null
$ lct                   <f64> null, null, null, null, null
$ sstk                  <f64> null, null, null, null, null
$ prstkc                <f64> null, null, null, null, null
$ dltis                 <f64> null, null, null, null, null
$ che                   <f64> null, null, null, null, null
$ dlc                   <f64> null, null, null, null, null
$ txp                   <f64> null, null, null, null, null
$ dp                    <f64> null, null, null, null, null
$ sale                  <f64> null, null, null, null, null
$ mib                   <f64> null, null, null, null, null
$ ppegt                 <f64> null, null, null, null, null
$ invt                  <f64> null, null, null, null, null
$ capx                  <f64> null, null, null, null, null
$ ppent                 <f64> null, null, null, null, null
$ rect                  <f64> null, null, null, null, null
$ aco                   <f64> null, null, null, null, null
$ intan                 <f64> null, null, null, null, null
$ ao                    <f64> null, null, null, null, null
$ ap                    <f64> null, null, null, null, null
$ lco                   <f64> null, null, null, null, null
$ lo                    <f64> null, null, null, null, null
$ se                    <f64> null, null, null, null, null
$ ps                    <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ be                    <f64> null, null, null, null, null
$ avail_ann    <datetime[ns]> 1985-07-01 00:00:00, 1985-07-01 00:00:00, 1985-07-01 00:00:00, 1985-07-01 00:00:00, 1985-07-01 00:00:00
$ datadate_qtr <datetime[ns]> 1985-07-31 00:00:00, 1985-10-31 00:00:00, 1985-10-31 00:00:00, 1985-10-31 00:00:00, 1986-01-31 00:00:00
$ fyearq                <i64> 1985, 1985, 1985, 1985, 1986
$ fqtr                  <i64> 3, 4, 4, 4, 1
$ rdq          <datetime[ns]> null, null, null, null, null
$ seqq                  <f64> null, -0.343, -0.343, -0.343, 0.689
$ ceqq                  <f64> null, -0.343, -0.343, -0.343, 0.689
$ pstkq                 <f64> null, 0.0, 0.0, 0.0, 0.0
$ txditcq               <f64> null, 0.0, 0.0, 0.0, 0.0
$ atq                   <f64> null, 0.72, 0.72, 0.72, 1.265
$ ltq                   <f64> null, 1.063, 1.063, 1.063, 0.576
$ ibq                   <f64> -0.064, -0.275, -0.275, -0.275, -0.132
$ se_q                  <f64> null, -0.343, -0.343, -0.343, 0.689
$ ps_q                  <f64> 0.0, 0.0, 0.0, 0.0, 0.0
$ beq                   <f64> null, null, null, null, 0.689
$ rdq_fallback         <bool> True, True, True, True, True
$ avail_qtr    <datetime[ns]> 1985-11-01 00:00:00, 1986-02-01 00:00:00, 1986-02-01 00:00:00, 1986-02-01 00:00:00, 1986-05-01 00:00:00


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:crsp_compustat_monthly`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/CRSP_Compustat_monthly.parquet`                                                                 |
| Content                        | `sha256:3e42d17a94aa3d927cf62f707e72e63f0792402ec0e78fc1b3ceaebcc9785523` · 262,182,403 bytes · 3,833,912 rows · 73 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 72 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP-Compustat Merged Monthly                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_compustat_monthly](../colinyaos--finm32800_factor_timings/crsp_compustat_monthly.md)                                       |
| Sources                        | CRSP, Compustat                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Fundamentals, Cleaned                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | Computed by src/clean_compustat.py                                                   |
| Data available up to (min)     | N/A (large file)                                                             |
| Data available up to (max)     | N/A (large file)                                                             |
| Dataframe Path                 | `./_data/CRSP_Compustat_monthly.parquet`                                                        |


**Linked Charts:**

- None


## Pipeline Manifest

| Pipeline Name                   | FINM 32800 Final Project: Factor Timing                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [colinyaos/finm32800_factor_timings](../../../index.md)              |
| Maintainer                      | Colin Yao               |
| Contributors                    | Colin Yao |
| Repository                     | https://github.com/colinyaos/finm32800-factor-timings                  |
| Pipeline Web Page               | <a href="https://colinyaos.github.io/finm32800-factor-timings/">Pipeline Web Page</a> |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [colinyaos/finm32800_factor_timings:anomaly_portfolios](../../dataframes/colinyaos--finm32800_factor_timings/anomaly_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:anomaly_summary](../../dataframes/colinyaos--finm32800_factor_timings/anomaly_summary.md)<br>  [colinyaos/finm32800_factor_timings:bw_sentiment](../../dataframes/colinyaos--finm32800_factor_timings/bw_sentiment.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual](../../dataframes/colinyaos--finm32800_factor_timings/compustat_annual.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual_clean](../../dataframes/colinyaos--finm32800_factor_timings/compustat_annual_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly](../../dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly_clean](../../dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_short_interest](../../dataframes/colinyaos--finm32800_factor_timings/compustat_short_interest.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing](../../dataframes/colinyaos--finm32800_factor_timings/constrained_timing.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_allocations](../../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_allocations.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_leverage_caps](../../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_leverage_caps.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_monthly](../../dataframes/colinyaos--finm32800_factor_timings/constrained_timing_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_link](../../dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_link.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_monthly](../../dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_index](../../dataframes/colinyaos--finm32800_factor_timings/crsp_daily_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_stock](../../dataframes/colinyaos--finm32800_factor_timings/crsp_daily_stock.md)<br>  [colinyaos/finm32800_factor_timings:crsp_index](../../dataframes/colinyaos--finm32800_factor_timings/crsp_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_clean](../../dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_clean.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_stock](../../dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_stock.md)<br>  [colinyaos/finm32800_factor_timings:daily_characteristics](../../dataframes/colinyaos--finm32800_factor_timings/daily_characteristics.md)<br>  [colinyaos/finm32800_factor_timings:extension_ir](../../dataframes/colinyaos--finm32800_factor_timings/extension_ir.md)<br>  [colinyaos/finm32800_factor_timings:extension_real_time](../../dataframes/colinyaos--finm32800_factor_timings/extension_real_time.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors](../../dataframes/colinyaos--finm32800_factor_timings/fama_french_factors.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors_daily](../../dataframes/colinyaos--finm32800_factor_timings/fama_french_factors_daily.md)<br>  [colinyaos/finm32800_factor_timings:ff49_sic](../../dataframes/colinyaos--finm32800_factor_timings/ff49_sic.md)<br>  [colinyaos/finm32800_factor_timings:figure1](../../dataframes/colinyaos--finm32800_factor_timings/figure1.md)<br>  [colinyaos/finm32800_factor_timings:figure2](../../dataframes/colinyaos--finm32800_factor_timings/figure2.md)<br>  [colinyaos/finm32800_factor_timings:filter_counts](../../dataframes/colinyaos--finm32800_factor_timings/filter_counts.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_compustat](../../dataframes/colinyaos--finm32800_factor_timings/filter_log_compustat.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_crsp](../../dataframes/colinyaos--finm32800_factor_timings/filter_log_crsp.md)<br>  [colinyaos/finm32800_factor_timings:fred_macro](../../dataframes/colinyaos--finm32800_factor_timings/fred_macro.md)<br>  [colinyaos/finm32800_factor_timings:french_deciles](../../dataframes/colinyaos--finm32800_factor_timings/french_deciles.md)<br>  [colinyaos/finm32800_factor_timings:french_value_bm](../../dataframes/colinyaos--finm32800_factor_timings/french_value_bm.md)<br>  [colinyaos/finm32800_factor_timings:kozak_bm_timing](../../dataframes/colinyaos--finm32800_factor_timings/kozak_bm_timing.md)<br>  [colinyaos/finm32800_factor_timings:kozak_comparison](../../dataframes/colinyaos--finm32800_factor_timings/kozak_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_managed_portfolios](../../dataframes/colinyaos--finm32800_factor_timings/kozak_managed_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signal_comparison](../../dataframes/colinyaos--finm32800_factor_timings/kozak_signal_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signals](../../dataframes/colinyaos--finm32800_factor_timings/kozak_signals.md)<br>  [colinyaos/finm32800_factor_timings:macro_monthly](../../dataframes/colinyaos--finm32800_factor_timings/macro_monthly.md)<br>  [colinyaos/finm32800_factor_timings:replication_summary](../../dataframes/colinyaos--finm32800_factor_timings/replication_summary.md)<br>  [colinyaos/finm32800_factor_timings:table1](../../dataframes/colinyaos--finm32800_factor_timings/table1.md)<br>  [colinyaos/finm32800_factor_timings:table2](../../dataframes/colinyaos--finm32800_factor_timings/table2.md)<br>  [colinyaos/finm32800_factor_timings:table3](../../dataframes/colinyaos--finm32800_factor_timings/table3.md)<br>  [colinyaos/finm32800_factor_timings:table5](../../dataframes/colinyaos--finm32800_factor_timings/table5.md)<br>  [colinyaos/finm32800_factor_timings:table6](../../dataframes/colinyaos--finm32800_factor_timings/table6.md)<br>  [colinyaos/finm32800_factor_timings:table7](../../dataframes/colinyaos--finm32800_factor_timings/table7.md)<br>  [colinyaos/finm32800_factor_timings:table8](../../dataframes/colinyaos--finm32800_factor_timings/table8.md)<br>  [colinyaos/finm32800_factor_timings:timing_bootstrap](../../dataframes/colinyaos--finm32800_factor_timings/timing_bootstrap.md)<br>  [colinyaos/finm32800_factor_timings:validation_checks](../../dataframes/colinyaos--finm32800_factor_timings/validation_checks.md)<br>  |


**Build Commands:**
```
doit
```

