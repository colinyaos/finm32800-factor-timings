# Dataframe: `colinyaos/finm32800_factor_timings:kozak_managed_portfolios` - Kozak's Managed Anomaly Portfolios


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2020-02-05T17:37:00+00:00" title="2020-02-05 17:37 UTC">2020-02-05</time></p>
```


From `SCS_managed_portfolios-monthly-05FEB2020.7z`: `date` (MM/YYYY), the market excess return `rme`, the equal-weighted return `re_ew`, and `r_<anomaly>` for each managed portfolio. `compare_kozak_signals` compares our managed returns with these.



## DataFrame Glimpse

```text
Rows: 678
Columns: 58
$ date         <str> '07/1963', '08/1963', '09/1963', '10/1963', '11/1963'
$ rme          <f64> -0.0039, 0.0507, -0.0157, 0.0253, -0.0085
$ re_ew        <f64> -0.012308378, 0.0536817159, -0.022165459, 0.0120398538, -0.011392613
$ r_size       <f64> 0.0138101176, 0.0076570667, -0.0005303, 0.0026389923, 0.0200801775
$ r_value      <f64> -0.00630606, -3.2406e-05, 0.0139265284, 0.0152233782, 0.0071074667
$ r_prof       <f64> -0.004122392, 0.0331295305, -0.007267345, 0.0428446443, -0.014033785
$ r_dur        <f64> 0.0051326014, 0.0010891652, -0.00149739, 0.003812534, -0.013003895
$ r_valprof    <f64> -0.006439724, 0.0263394338, 0.0072728637, 0.0483610097, -0.012142323
$ r_fscore     <f64> 0.0289674505, 0.0129262322, -0.00033866, 0.036498923, 0.0096553252
$ r_debtiss    <f64> null, null, null, null, null
$ r_repurch    <f64> null, null, null, null, null
$ r_nissa      <f64> -0.004325516, 0.0151252765, -0.008383263, 0.0129672552, -0.011763923
$ r_accruals   <f64> -0.01558978, -0.025612386, -0.036699163, -0.053629393, 0.0176792852
$ r_growth     <f64> -0.008393005, 0.0041749839, -0.029372971, 0.0136946624, 0.0012605983
$ r_aturnover  <f64> -0.020068206, 0.0296970923, -0.010320638, 0.0472057456, 0.0113916684
$ r_gmargins   <f64> 0.0475185348, -0.010269874, 0.0035663128, -0.026018659, -0.038222214
$ r_divp       <f64> -0.020927484, -0.017774889, 0.0259306321, -0.010516514, -0.002230715
$ r_ep         <f64> -0.000740501, -0.005038999, 0.0059966195, 0.003436355, -0.001242354
$ r_cfp        <f64> -0.003551228, -0.004717253, 0.0040451052, 0.008953388, 0.0116923499
$ r_noa        <f64> 0.010179226, -0.036618344, -0.009062248, -0.029387443, 0.0278880761
$ r_inv        <f64> 0.0013368236, -0.014449867, -0.019518334, -0.010322927, 0.0306727298
$ r_invcap     <f64> -0.000927035, 0.0009325123, -0.013361902, 0.0100035434, 0.0062301745
$ r_igrowth    <f64> -0.003587724, 0.0156377871, -0.033960139, 0.0262231808, 0.0076563072
$ r_sgrowth    <f64> 0.0131473363, 0.0193033258, -0.018592529, 0.0372345933, -0.001405123
$ r_lev        <f64> -0.004736191, -0.011883038, -0.001462698, 0.0009359532, 0.0068875472
$ r_roaa       <f64> 0.0150241313, 0.0188206147, 0.0001406458, -0.00045723, -0.006787543
$ r_roea       <f64> 0.0181633842, -0.000590891, -0.027985875, -0.019007903, -0.01220452
$ r_sp         <f64> -0.019799817, 0.0156676976, -0.003325493, 0.0345324498, 0.0117674209
$ r_gltnoa     <f64> null, null, null, null, null
$ r_divg       <f64> 0.0097928764, -0.024288315, -0.014761201, -0.029193656, -0.001098212
$ r_invaci     <f64> null, null, null, null, null
$ r_mom        <f64> 0.0095629236, 0.0193214116, -0.004966806, 0.0156052761, -0.002132123
$ r_indmom     <f64> -0.003714259, 0.0045789854, 0.0031444982, 0.0074766331, -0.001480134
$ r_valmom     <f64> 0.0089787625, 0.0135280122, 0.0078407814, 0.0284092553, -0.004426853
$ r_valmomprof <f64> 0.0065680028, 0.0290888443, 0.0024170284, 0.0458618349, -0.012059468
$ r_shortint   <f64> null, null, null, null, null
$ r_mom12      <f64> 0.0119004703, 0.01300937, -0.00218532, 0.0156892965, 0.0029515037
$ r_momrev     <f64> 0.0126689747, -0.04142315, 0.010948354, -0.010001593, 0.0153374091
$ r_lrrev      <f64> 0.017143888, -0.007796286, -0.015595271, -0.005286609, -0.001563322
$ r_valuem     <f64> -0.008598513, -0.00588159, 0.0133058482, 0.0092598902, 0.0079852015
$ r_nissm      <f64> -0.008946353, 0.0224116133, -0.004209069, -0.005047832, 0.0055242511
$ r_sue        <f64> null, null, null, null, null
$ r_roe        <f64> null, null, null, null, null
$ r_rome       <f64> null, null, null, null, null
$ r_roa        <f64> null, null, null, null, null
$ r_strev      <f64> 0.0008381128, 0.00778704, -0.026838975, -0.018903186, -0.01842065
$ r_ivol       <f64> null, 0.0172260298, -0.015388947, 0.0139970473, -0.006063856
$ r_betaarb    <f64> -0.016901569, 0.0390131209, -0.026251999, 0.0277224634, 0.0066561574
$ r_season     <f64> 0.0027653822, 0.0200517603, 0.0344145819, 0.0103635869, 0.0149707249
$ r_indrrev    <f64> -0.0075121, 0.0158460638, -0.045282727, -0.020909384, -0.02566392
$ r_indrrevlv  <f64> null, -0.041753492, -0.088483825, -0.043551074, -0.030408647
$ r_indmomrev  <f64> null, 0.0298077145, 0.063242352, 0.0493702832, 0.0197782569
$ r_ciss       <f64> 0.0035214581, 0.0073307758, -0.018505698, -0.005684784, 0.0062994949
$ r_price      <f64> 0.0231189173, 0.0161589865, -0.003089064, 0.0125892751, 0.0072368587
$ r_age        <f64> 0.0066517778, 0.0006219753, -0.003208738, 0.0267043957, 0.0150379878
$ r_shvol      <f64> -0.013694598, 0.0282160283, -0.026942116, 0.0267183996, 0.0009690382
$ r_exchsw     <f64> -0.008416426, -0.009443726, 0.0621318561, -0.032264972, 0.0139844618
$ r_ipo        <f64> null, null, null, null, null


```



## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:kozak_managed_portfolios`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/kozak_managed/managed_portfolios_anom_55.csv`                                                                 |
| Content                        | `sha256:5eec5d02cde8a066d1064ae7fbf737f7803ede55f0cfb7880a7e6fa39b020d1a` · 487,529 bytes · 678 rows · 58 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 57 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | Kozak's Managed Anomaly Portfolios                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [kozak_managed_portfolios](../colinyaos--finm32800_factor_timings/kozak_managed_portfolios.md)                                       |
| Sources                        | Kozak's Factor Timing data                                          |
| Providers                      | Serhiy Kozak                                        |
| Provider Links                 | https://serhiykozak.com/data-code                                   |
| Tags                           | Equities, Anomalies, Raw, Validation                                             |
| Access Types                   | Public                                      |
| How is data pulled?            | Download via src/pull_kozak.py                                                   |
| Dataframe Path                 | `./_data/kozak_managed/managed_portfolios_anom_55.csv`                                                        |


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

