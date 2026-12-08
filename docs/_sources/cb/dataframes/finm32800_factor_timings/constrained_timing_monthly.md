# Dataframe: `finm32800_factor_timings:constrained_timing_monthly` - Constrained Timing Monthly Returns


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T13:01:11+00:00" title="2026-12-08 13:01 UTC">2026-12-08</time></p>
```


One row per `design`, `source`, `constraint`, `cap`, `strategy` and `month`: `ret`, `gross`, `binds`, `mean_variance`, `gamma`. `timing_bootstrap` resamples it.



## DataFrame Glimpse

```text
Rows: 99840
Columns: 11
$ design                 <str> 'is', 'is', 'is', 'is', 'is'
$ source                 <str> 'kozak', 'kozak', 'kozak', 'kozak', 'kozak'
$ constraint             <str> 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained'
$ cap                    <f64> null, null, null, null, null
$ strategy               <str> 'anomaly_timing', 'anomaly_timing', 'anomaly_timing', 'anomaly_timing', 'anomaly_timing'
$ month         <datetime[ns]> 1974-01-01 00:00:00, 1974-02-01 00:00:00, 1974-03-01 00:00:00, 1974-04-01 00:00:00, 1974-05-01 00:00:00
$ ret                    <f64> 0.22819743175611878, 0.0805126655209331, 0.000928243636728692, 0.010826605536087663, -0.11378079626604026
$ gross                  <f64> 7.376928164020075, 7.812858279450657, 6.781672003204136, 6.8608773396233, 6.8721237322746
$ binds                 <bool> True, True, True, True, True
$ mean_variance          <f64> 0.03030375110344715, 0.03161178542545426, 0.023314005885028858, 0.0235273744946118, 0.02418597158106647
$ gamma                  <f64> 12.783293370406762, 12.783293370406762, 12.783293370406762, 12.783293370406762, 12.783293370406762


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `finm32800_factor_timings:constrained_timing_monthly`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/constrained_timing_monthly.parquet`                                                                 |
| Content                        | `sha256:ed6524dac07b9c624b3a4174cba736d7c9c8adfcfd71791a28d39a6f6d5f01dc` · 2,363,606 bytes · 99,840 rows · 11 columns                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |
| Series                         | 10 columns documented                                             |



**Used by:** `finm32800_factor_timings:chart/extension_real_time`



## Dataframe Manifest

| Dataframe Name                 | Constrained Timing Monthly Returns                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [constrained_timing_monthly](../finm32800_factor_timings/constrained_timing_monthly.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Factor Timing, Extension                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/constrained_timing.py                                                   |
| Data available up to (min)     | 2025-12-01 00:00:00                                                             |
| Data available up to (max)     | 2025-12-01 00:00:00                                                             |
| Dataframe Path                 | `./_output/constrained_timing_monthly.parquet`                                                        |


**Linked Charts:**


- [finm32800_factor_timings:chart/extension_real_time](../../charts/finm32800_factor_timings.extension_real_time.md)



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

