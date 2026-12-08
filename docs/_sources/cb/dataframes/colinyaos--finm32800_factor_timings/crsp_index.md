# Dataframe: `colinyaos/finm32800_factor_timings:crsp_index` - CRSP Monthly Index Returns


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T03:33:37+00:00" title="2026-12-07 03:33 UTC">2026-12-07</time></p>
```


`crsp_a_indexes.msix`, pulled by `src/pull_crsp.py` with the CRSP stock files beside it.
`vwretd` is the value-weighted return with dividends. WRDS's terms apply to sharing it.



## DataFrame Glimpse

```text
Rows: 1189
Columns: 35
$ caldt    <datetime[ns]> 1925-12-31 00:00:00, 1926-01-30 00:00:00, 1926-02-27 00:00:00, 1926-03-31 00:00:00, 1926-04-30 00:00:00
$ vwretd            <f64> null, 0.000561, -0.033046, -0.064002, 0.037029
$ vwindd            <f64> 1.474607, 1.475434, 1.426677, 1.335367, 1.384814
$ vwretx            <f64> null, -0.001395, -0.036587, -0.070021, 0.034043
$ vwindx            <f64> 12.20626, 12.18923, 11.74326, 10.92098, 11.29277
$ ewretd            <f64> null, 0.023174, -0.05351, -0.096824, 0.032975
$ ewindd            <f64> 0.404439, 0.413812, 0.391668, 0.353745, 0.36541
$ ewretx            <f64> null, 0.021395, -0.055547, -0.101404, 0.030156
$ ewindx            <f64> 2.596484, 2.652037, 2.504724, 2.250734, 2.318607
$ sprtrn            <f64> null, 0.022472, -0.043956, -0.059113, 0.022688
$ spindx            <f64> 12.46, 12.74, 12.18, 11.46, 11.72
$ decret1           <f64> null, 0.14366, -0.045718, -0.139863, 0.046633
$ decind1           <f64> 0.101595, 0.11619, 0.110878, 0.095371, 0.099818
$ decret2           <f64> null, 0.043982, -0.067602, -0.095192, 0.011215
$ decind2           <f64> 0.421553, 0.440093, 0.410342, 0.371281, 0.375445
$ decret3           <f64> null, 0.003839, -0.045779, -0.125909, 0.010318
$ decind3           <f64> 0.856283, 0.859571, 0.820221, 0.716948, 0.724345
$ decret4           <f64> null, 0.021334, -0.079699, -0.116952, 0.055662
$ decind4           <f64> 0.971508, 0.992234, 0.913154, 0.806359, 0.851242
$ decret5           <f64> null, 0.026445, -0.07086, -0.093662, 0.062817
$ decind5           <f64> 0.784855, 0.805611, 0.748526, 0.678417, 0.721033
$ decret6           <f64> null, -0.001635, -0.053558, -0.088367, 0.021249
$ decind6           <f64> 0.767571, 0.766316, 0.725274, 0.661184, 0.675233
$ decret7           <f64> null, 0.004253, -0.05208, -0.099882, 0.04172
$ decind7           <f64> 0.828015, 0.831537, 0.78823, 0.7095, 0.7391
$ decret8           <f64> null, 0.002818, -0.056464, -0.075299, 0.044396
$ decind8           <f64> 1.631464, 1.636062, 1.543682, 1.427445, 1.490817
$ decret9           <f64> null, 0.004726, -0.035508, -0.06946, 0.034477
$ decind9           <f64> 0.935128, 0.939547, 0.906186, 0.843242, 0.872314
$ decret10          <f64> null, -0.003837, -0.022392, -0.051874, 0.036293
$ decind10          <f64> 1.754715, 1.747983, 1.708843, 1.620198, 1.679
$ totval            <f64> 27487487.2, 27624240.8, 26752064.1, 25083173.4, 25886743.8
$ totcnt            <i64> 503, 506, 514, 519, 521
$ usdval            <f64> null, 27412916.2, 27600952.1, 26683758.1, 24920555.6
$ usdcnt            <f64> null, 496.0, 500.0, 507.0, 513.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:crsp_index`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/CRSP_MSIX.parquet`                                                                 |
| Content                        | `sha256:1cc8bd4349d5735ea2307b2e36f1c51e655a68607ca982d363d1875b52bee4e4` · 391,558 bytes · 1,189 rows · 35 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 34 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP Monthly Index Returns                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_index](../colinyaos--finm32800_factor_timings/crsp_index.md)                                       |
| Sources                        | CRSP                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Returns                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | WRDS SQL via Python                                                   |
| Data available up to (min)     | 2024-12-31 00:00:00                                                             |
| Data available up to (max)     | 2024-12-31 00:00:00                                                             |
| Dataframe Path                 | `./_data/CRSP_MSIX.parquet`                                                        |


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

