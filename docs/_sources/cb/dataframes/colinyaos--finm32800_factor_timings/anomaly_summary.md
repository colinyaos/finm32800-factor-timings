# Dataframe: `colinyaos/finm32800_factor_timings:anomaly_summary` - Anomaly Summary (Table A2)


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T06:15:28+00:00" title="2026-12-08 06:15 UTC">2026-12-08</time></p>
```


`anomaly`, `order`, `paper_name`, `long_leg`, `sort`, `rebalance`, `financials`, `first_full_month`, `mean_firms`, the `kozak_comparison` correlations, `firm_ratio`, `passes`, and `known_failure` (why an anomaly that fails is expected to).



## DataFrame Glimpse

```text
Rows: 50
Columns: 15
$ anomaly              <str> 'size', 'value', 'prof', 'valprof', 'fscore'
$ order                <i64> 1, 2, 3, 4, 5
$ paper_name           <str> 'Size', 'Value (A)', 'Gross profitability', 'Value-profitability', 'F-score'
$ long_leg             <str> 'low', 'high', 'high', 'high', 'high'
$ sort                 <str> 'deciles', 'deciles', 'deciles', 'deciles', 'binary'
$ rebalance            <str> 'annual', 'annual', 'annual', 'monthly', 'annual'
$ financials           <str> 'kept', 'excluded', 'excluded', 'excluded', 'kept'
$ first_full_month     <str> '1963-07-01', '1963-07-01', '1963-07-01', '1963-07-01', '1963-07-01'
$ mean_firms           <f64> 4956.72537878788, 3603.5416666666665, 3853.625, 3599.4507575757575, 4576.636363636364
$ min_decile_ret_corr  <f64> 0.9998895122754354, 0.982217883924025, 0.979747185419881, 0.909149225292874, 0.9873050876328536
$ ls_ret_corr          <f64> 0.9998067860362926, 0.9881019449068484, 0.9548686785987406, 0.9438258253185744, 0.822489226972957
$ ls_bm_corr           <f64> 0.9555674326111854, 0.8647523006014964, 0.5408577235035017, 0.740616254468481, 0.802652315903655
$ firm_ratio           <f64> 1.006567215147347, 1.0273955578948248, 1.127725365930988, 1.0912894102045776, 0.9032498260363736
$ passes              <bool> True, False, False, False, False
$ known_failure        <str> null, "log bm spread correlates 0.87 with Kozak's: our decile-1 bm is 20-50% below his in 1990-2000 and 2012-2017 although the decile holds the same firms (return correlation 0.98). In July our decile-1 bm is 0.99x Ken French's (median, 1974-2017) and Kozak's 1.18x (validate_data.py). Not explained by book equity timing (annual, quarterly, updated monthly) or by how stock bm is aggregated (sum, all ME, equal weights)", "returns match Kozak's but the log bm spread correlates 0.54; the same gap as value (see there), cause open", 'worst decile 0.91, log bm spread 0.74 (see value)', "long-short return 0.82: Kozak's share of firms in p10 drifts over time, so no fixed F-score cut matches his binary sort"


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:anomaly_summary`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_output/anomaly_summary.csv`                                                                 |
| Content                        | `sha256:b4e20f5ad18cf2095947dcdeba47fc970f40f47f80ca2ba8143f842ecb62a87d` · 12,693 bytes · 50 rows · 15 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 15 columns documented                                             |



**Used by:** `colinyaos/finm32800_factor_timings:chart/validation_figure`



## Dataframe Manifest

| Dataframe Name                 | Anomaly Summary (Table A2)                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [anomaly_summary](../colinyaos--finm32800_factor_timings/anomaly_summary.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code                                   |
| Tags                           | Anomalies, Validation                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/validate_data.py                                                   |
| Dataframe Path                 | `./_output/anomaly_summary.csv`                                                        |


**Linked Charts:**


- [colinyaos/finm32800_factor_timings:chart/validation_figure](../../charts/colinyaos--finm32800_factor_timings.validation_figure.md)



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

