# Dataframe: `colinyaos/finm32800_factor_timings:table5` - Table 5: Out-of-Sample R2 of Alternative Forecasts


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T06:15:46+00:00" title="2026-12-08 06:15 UTC">2026-12-08</time></p>
```


Table 5 of the paper, `doit table5`. Two header rows: the group (`Method`, `Paper`, `Kozak`, `Ours`, `Ours, to 2025`) and the field (`targets`, `predictors`, `method`, `note`, `OOS total R2`, `Mean`, `Median`, `SD`); the index is the table's `row`. Read it with `pandas.read_csv(path, header=[0, 1], index_col=0)`.



## DataFrame Glimpse

```text
Rows: 19
Columns: 21
$ column_1                   <str> null, 'row', '1', '2', '3'
$ Method                     <str> 'targets', null, '50 Anom', '5 PCs', '5 PCs'
$ Method_duplicated_0        <str> 'predictors', null, 'BM of Anom', 'Own BM', 'BM of PCs'
$ Method_duplicated_1        <str> 'method', null, 'OLS', 'OLS', 'Ridge 1DoF'
$ Method_duplicated_2        <str> 'note', null, null, null, null
$ Paper                      <str> 'OOS total R2', null, '-133.730', '0.930', '0.010'
$ Paper_duplicated_0         <str> 'Mean', null, '-161.910', '1.000', '0.020'
$ Paper_duplicated_1         <str> 'Median', null, '-123.120', '0.690', '0.020'
$ Paper_duplicated_2         <str> 'SD', null, '129.750', '1.690', '0.090'
$ Kozak                      <str> 'OOS total R2', null, '-159.275', '0.936', '0.198'
$ Kozak_duplicated_0         <str> 'Mean', null, '-202.575', '0.996', '0.236'
$ Kozak_duplicated_1         <str> 'Median', null, '-118.817', '0.652', '0.136'
$ Kozak_duplicated_2         <str> 'SD', null, '203.773', '1.703', '0.451'
$ Ours                       <str> 'OOS total R2', null, '-133.860', '1.135', '0.190'
$ Ours_duplicated_0          <str> 'Mean', null, '-162.748', '1.100', '0.247'
$ Ours_duplicated_1          <str> 'Median', null, '-123.063', '1.162', '0.214'
$ Ours_duplicated_2          <str> 'SD', null, '129.802', '2.120', '0.578'
$ Ours, to 2025              <str> 'OOS total R2', null, '-197.261', '0.124', '0.095'
$ Ours, to 2025_duplicated_0 <str> 'Mean', null, '-234.183', '-0.134', '0.105'
$ Ours, to 2025_duplicated_1 <str> 'Median', null, '-192.277', '0.062', '0.104'
$ Ours, to 2025_duplicated_2 <str> 'SD', null, '173.477', '1.573', '0.391'


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:table5`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_output/table5.csv`                                                                 |
| Content                        | `sha256:a79057fde1a394edb05d5b2edd1f9f4ca842131286ceea4fa23a73839be921a2` · 2,602 bytes · 19 rows · 21 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 17 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Table 5: Out-of-Sample R2 of Alternative Forecasts                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [table5](../colinyaos--finm32800_factor_timings/table5.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data, Baker and Wurgler                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak, Jeffrey Wurgler                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code, https://github.com/BWInvestorSentimentIndex/BakerandWurglerInvestorSentimentIndex                                   |
| Tags                           | Equities, Anomalies, Predictability, Replication                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/table5.py                                                   |
| Dataframe Path                 | `./_output/table5.csv`                                                        |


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

