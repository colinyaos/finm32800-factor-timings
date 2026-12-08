# Dataframe: `finm32800_factor_timings:constrained_timing` - Constrained Timing Performance


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T19:45:27+00:00" title="2026-12-08 19:45 UTC">2026-12-08</time></p>
```


`doit constrained_timing`. One row per `design` (`is`, `oos`, `post_published`, `post_frozen`, `post_refit`, `real_time`), `source`, `constraint` (none; gross exposure at most 2; 10% volatility; no stock shorted; C3's assets unconstrained), `period` and `strategy`: `gamma`, `months`, `sharpe`, `information_ratio`, `volatility`, `certainty_equivalent`, `model_utility`, `mean_gross_exposure`, `binding_share`.



## DataFrame Glimpse

```text
Rows: 275
Columns: 15
$ design               <str> 'is', 'is', 'is', 'is', 'is'
$ source               <str> 'kozak', 'kozak', 'kozak', 'kozak', 'kozak'
$ constraint           <str> 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained', 'legs_unconstrained'
$ cap                  <f64> null, null, null, null, null
$ period               <str> '1974-2017', '1974-2017', '1974-2017', '1974-2017', '1974-2017'
$ strategy             <str> 'factor_investing', 'market_timing', 'factor_timing', 'anomaly_timing', 'pure_anomaly_timing'
$ gamma                <f64> 12.783293370406762, 12.783293370406762, 12.783293370406762, 12.783293370406762, 12.783293370406762
$ months               <i64> 528, 528, 528, 528, 528
$ sharpe               <f64> 1.229211418828314, 1.181472392689482, 1.19701677527474, 1.1980952350240412, 0.7373259043548346
$ information_ratio    <f64> null, -0.19798844993874454, 0.418987930697776, 0.43897640805647, 0.43897640805647165
$ volatility           <f64> 0.097422314878119, 0.10289134936873437, 0.17834311842227832, 0.17667129581161567, 0.12466185609059233
$ certainty_equivalent <f64> 0.05908881651330188, 0.05389729161739186, 0.010185277787525718, 0.0121681882887698, -0.00741347040554606
$ model_utility        <f64> 1.525196281033878, 1.562261773528862, 2.7278791518778, 2.7079183948014958, 1.182722113767618
$ mean_gross_exposure  <f64> 3.6729487011816713, 3.7401751811288486, 5.34213000484186, 5.289687067652845, 3.62190655008956
$ binding_share        <f64> 1.0, 1.0, 1.0, 1.0, 1.0


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `finm32800_factor_timings:constrained_timing`, of pipeline `finm32800_factor_timings`     |
| Where                          | `./_output/constrained_timing.csv`                                                                 |
| Content                        | `sha256:1ce762046eb8eb4ada9b09fec3045dae3bf2e1ecfe62ab9511e5fb1342ffabc0` · 53,282 bytes · 275 rows · 15 columns                                                               |
| Built by                       | `doit` in `finm32800_factor_timings`                                 |
| Series                         | 15 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Constrained Timing Performance                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [constrained_timing](../finm32800_factor_timings/constrained_timing.md)                                       |
| Sources                        | CRSP, Compustat, Kozak's Factor Timing data                                          |
| Providers                      | Wharton Research Data Services, Serhiy Kozak                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/, https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Factor Timing, Extension                                             |
| Access Types                   | WRDS subscription,Public                                      |
| How is data pulled?            | Computed by src/constrained_timing.py                                                   |
| Dataframe Path                 | `./_output/constrained_timing.csv`                                                        |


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

