# Dataframe: `colinyaos/finm32800_factor_timings:kozak_signals` - Kozak's Stock-Level Anomaly Signals


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-08T06:06:24+00:00" title="2026-12-08 06:06 UTC">2026-12-08</time></p>
```


From `KT_characteristic_signals-05FEB2020.7z` (`doit pull_kozak`): one row per `permno` and month, `re` (excess return) and one column per anomaly signal, ranked and standardized each month. `compare_kozak_signals` checks our signals against it stock by stock.



## DataFrame Glimpse

```text
Rows: 732737
Columns: 57
$ permno              <i64> 10006, 10030, 10102, 10137, 10145
$ date       <datetime[ns]> 1963-07-01 00:00:00, 1963-07-01 00:00:00, 1963-07-01 00:00:00, 1963-07-01 00:00:00, 1963-07-01 00:00:00
$ re                  <f64> -0.047861292, -0.066336363, -0.01897907, -0.0027, 0.0204958758
$ size                <f64> 0.0001133114, -0.000631306, 0.0009172827, 0.0014568607, 0.002115146
$ value               <f64> 0.002646988, null, 0.0010293842, -0.001056121, -0.000441165
$ prof                <f64> -0.001489109, null, -0.000113576, -0.002322001, -0.000391207
$ dur                 <f64> -0.003718484, null, 0.0002267368, null, null
$ valprof             <f64> 0.0006189396, null, -5.8947e-05, -0.002939963, -0.001694715
$ fscore              <f64> 0.0008512409, -0.001545745, 0.0008512409, 0.0003323893, -0.000335092
$ debtiss             <f64> null, null, null, null, null
$ repurch             <f64> null, null, null, null, null
$ nissa               <f64> 0.0014334375, -0.001808652, 0.0019962596, 0.0010171837, 0.0020724751
$ accruals            <f64> 1.83655e-05, null, 0.0043158861, null, null
$ growth              <f64> 0.0048273484, null, 0.003595882, 0.0006403625, null
$ aturnover           <f64> -0.000898577, null, -0.000690743, -0.002842437, -0.000910802
$ gmargins            <f64> -0.001980534, null, -8.1736e-05, 0.0025086766, -6.9162e-05
$ divp                <f64> -0.000994244, null, 0.0010465725, 0.0002093145, null
$ ep                  <f64> -0.001350922, null, -0.000446232, -0.000629615, -0.002023326
$ cfp                 <f64> 0.001716463, null, 0.0005344299, -0.00014461, 0.0003961068
$ noa                 <f64> null, null, 0.0082835016, null, null
$ inv                 <f64> 0.005988024, null, 0.005410865, null, null
$ invcap              <f64> -0.003150617, null, 0.0003061728, null, 9.8765432e-06
$ igrowth             <f64> 0.0027886555, null, 0.0038566512, null, null
$ sgrowth             <f64> -0.004113098, null, 0.0043593912, -0.00182257, null
$ lev                 <f64> 0.0025434326, null, -0.000127475, 0.0007952021, -0.001353665
$ roaa                <f64> -0.003074722, null, -0.000311751, -0.001583207, 0.0001405937
$ roea                <f64> -0.00320847, null, -0.001898345, 0.0008288548, -0.001376969
$ sp                  <f64> 0.0016812456, null, 8.52806e-05, -0.00248532, -0.000743159
$ gltnoa              <f64> null, null, null, null, null
$ divg                <f64> -0.003476767, null, 0.0003272251, -0.000299956, null
$ invaci              <f64> null, null, null, null, null
$ mom                 <f64> 0.0019831277, -0.000340537, -0.001599666, -0.001542433, 0.0006038094
$ indmom              <f64> 0.0018399039, 0.0013507123, -0.001910565, -0.001266463, -0.000301668
$ valmom              <f64> 0.0033805031, null, -0.000921955, -0.002622927, 0.0004359634
$ valmomprof          <f64> 0.0025199682, null, -0.001252616, -0.003581007, -0.000206313
$ shortint            <f64> null, null, null, null, null
$ mom12               <f64> 0.0020846632, -0.000457188, -0.001135782, -0.000876996, 0.0004111818
$ momrev              <f64> 0.0022283436, 0.0025120189, 0.0012280152, -4.8523e-05, -0.000847293
$ lrrev               <f64> 0.0016540643, -0.000168782, -0.002165233, 0.0005642143, -0.001470815
$ valuem              <f64> 0.0023929841, null, 0.001430443, -0.000909067, -0.000548114
$ nissm               <f64> 0.0017648165, -0.002085059, 0.0024122639, 0.0012705286, 0.0024888437
$ sue                 <f64> null, null, null, null, null
$ roe                 <f64> null, null, null, null, null
$ rome                <f64> null, null, null, null, null
$ roa                 <f64> null, null, null, null, null
$ strev               <f64> 0.000566557, 0.0019694599, -0.001057573, 0.001721254, -0.000404684
$ ivol                <f64> null, null, null, null, null
$ betaarb             <f64> 7.18294e-05, -0.001466164, 6.33789e-05, -2.1126e-05, 0.0010267374
$ season              <f64> 0.0026406848, 0.0014808922, -0.001231681, -0.000771598, 0.0016630084
$ indrrev             <f64> 0.000660179, 0.0020348727, -0.000263528, 0.0016599562, 0.0001385561
$ indrrevlv           <f64> null, null, null, null, null
$ indmomrev           <f64> null, null, null, null, null
$ ciss                <f64> -0.002300258, -0.00148046, 0.001104317, -4.3401e-05, -0.001547973
$ price               <f64> 0.0022339254, 0.0014892836, 0.001443418, 0.0012545596, 0.0011547344
$ age                 <f64> 0.0007751938, 0.0007751938, 0.0007751938, 0.0007751938, 0.0007751938
$ shvol               <f64> 0.0012526414, 0.0010130057, 0.0009530967, -0.001672004, -0.00040847
$ ipo                 <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:kozak_signals`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/kozak_signals.parquet`                                                                 |
| Content                        | `sha256:e4db539d86efacad11b38d221377b83a5521db1fefd2cbd02b7b74aebca10a3f` · 230,065,987 bytes · 732,737 rows · 57 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 56 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Kozak's Stock-Level Anomaly Signals                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [kozak_signals](../colinyaos--finm32800_factor_timings/kozak_signals.md)                                       |
| Sources                        | Kozak's Factor Timing data                                          |
| Providers                      | Serhiy Kozak                                        |
| Provider Links                 | https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Anomalies, Raw, Validation                                             |
| Access Types                   | Public                                      |
| How is data pulled?            | Download via src/pull_kozak.py                                                   |
| Data available up to (min)     | N/A (large file)                                                             |
| Data available up to (max)     | N/A (large file)                                                             |
| Dataframe Path                 | `./_data/kozak_signals.parquet`                                                        |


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

