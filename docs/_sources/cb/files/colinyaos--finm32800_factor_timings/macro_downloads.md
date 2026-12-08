# Files: `colinyaos/finm32800_factor_timings:file/macro_downloads` - Macro Predictor Downloads


```{raw} html
<p class="cb-freshness">Files updated <time class="cb-relative-time" datetime="2026-12-08T06:05:55+00:00" title="2026-12-08 06:05 UTC">2026-12-08</time></p>
```


`cay_current.csv` (quarterly cay), `civ_time_series.xlsx` (CIV) and `ie_data.xls` (Shiller's CAPE). `macro` reads them into `macro_monthly`.


## Files


**3 files**, 1.7 MB in all: 1 `.csv`, 1 `.xls`, 1 `.xlsx`.

| File | Size |
|------|------|
| `cay_current.csv` | 17.3 KB |
| `civ_time_series.xlsx` | 72.7 KB |
| `ie_data.xls` | 1.6 MB |



## Preview

The first lines of `cay_current.csv`:

```text
date,c,w,y,cay=c-0.218 a-0.801y+0.441
1952-03-31,9.1556540884,10.9643718239,8.9796593725,0.0151049319
1952-06-30,9.1711401350,10.9818567342,8.9820861154,0.0248372672
1952-09-30,9.1715980319,10.9784775908,8.9960572608,0.0148400790
1952-12-31,9.2016945323,10.9726876684,9.0260586723,0.0221659845
1953-03-31,9.2096309236,10.9734574885,9.0365619088,0.0215211835
1953-06-30,9.2119469014,10.9738925842,9.0463206797,0.0159252450
1953-09-30,9.2050127674,10.9725099681,9.0394441277,0.0148007265
1953-12-31,9.1936232823,10.9762906307,9.0274548335,0.0121913077
1954-03-31,9.1930344261,10.9837854565,9.0170638996,0.0182928929
1954-06-30,9.2018884145,11.0001860022,9.0160657078,0.0243729346
1954-09-30,9.2107094813,11.0215391010,9.0195419272,0.0257567794
1954-12-31,9.2265831250,11.0273445804,9.0381945630,0.0254240549
1955-03-31,9.2446462125,11.0348100683,9.0461933695,0.0354531586
1955-06-30,9.2595633089,11.0564073458,9.0676902438,0.0284446613
1955-09-30,9.2673407085,11.0708889003,9.0835836488,0.0203354925
1955-12-31,9.2749679574,11.0744546905,9.0934386381,0.0192916004
1956-03-31,9.2724975199,11.0927250558,9.1003856920,0.0072753827
1956-06-30,9.2717277128,11.0916649062,9.1078281721,0.0007748890
1956-09-30,9.2693038308,11.0861976806,9.1064284729,0.0006634742
1956-12-31,9.2779929520,11.0966775426,9.1184046015,-0.0025241662
1957-03-31,9.2804820378,11.0907212144,9.1174325101,0.0020414294
1957-06-30,9.2781192776,11.1049157176,9.1188232991,-0.0045282568
1957-09-30,9.2815191226,11.0893443713,9.1173644318,0.0034330491
1957-12-31,9.2774138817,11.0879797669,9.1085245001,0.0067062341
1958-03-31,9.2597671624,11.0904142363,9.0865049333,0.0061674996
1958-06-30,9.2641458224,11.1028707404,9.0888073430,0.0059876886
1958-09-30,9.2762825998,11.1247090139,9.1112788191,-0.0046343284
1958-12-31,9.2851865040,11.1355024043,9.1229235075,-0.0074100057
1959-03-31,9.2990184818,11.1347349954,9.1294197648,0.0013854570
1959-06-30,9.3104597427,11.1438757472,9.1421344560,0.0006501225
1959-09-30,9.3165642227,11.1384415389,9.1333307294,0.0149907574
1959-12-31,9.3132973366,11.1444905068,9.1352072881,0.0089026666
1960-03-31,9.3169670834,11.1414102530,9.1446741925,0.0056602557
1960-06-30,9.3234499943,11.1418096444,9.1446672654,0.0120616917
1960-09-30,9.3144568103,11.1290486846,9.1405301832,0.0091629529
1960-12-31,9.3117994854,11.1454750020,9.1349667918,0.0073829485
1961-03-31,9.3080538372,11.1642433711,9.1388392415,-0.0035541263
1961-06-30,9.3189937024,11.1734975790,9.1511544456,-0.0044955746
1961-09-30,9.3196598277,11.1809520088,9.1597204829,-0.0123153951
…
```


## Reading Them

ChartBook keeps these files as they are and does not read them. In this pipeline:

```python
from chartbook import assets

paths = assets.files("file/macro_downloads")      # every file, sorted
table = assets.index("file/macro_downloads")      # path, size_bytes, sha256: a LazyFrame
```

In a pipeline that depends on this one, name it `<dependency>:file/macro_downloads`.


## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | File `colinyaos/finm32800_factor_timings:file/macro_downloads`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/macro/[ci]*`                                                                 |
| Content                        | `sha256:27394a04c4aa5a488fc8e7ed083394a4ce8572766a6f1fd14e1fec1051c99928` · 1,758,688 bytes · 3 files                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |





## Files Manifest

| Name                           | Macro Predictor Downloads                                                                       |
|--------------------------------|--------------------------------------------------------------------------------------|
| Files ID                       | [colinyaos/finm32800_factor_timings:file/macro_downloads](../../files/colinyaos--finm32800_factor_timings/macro_downloads.md)                          |
| Description                    | Lettau's cay, Herskovic et al.'s common idiosyncratic volatility, and Shiller's CAPE data, as downloaded.                                                       |
| Sources                        | Lettau, Herskovic et al., Robert Shiller                                              |
| Providers                      | Martin Lettau, Bernard Herskovic, Robert Shiller                                            |
| Provider Links                 | https://sites.google.com/view/martinlettau/data, https://bernardherskovic.com/data, http://www.econ.yale.edu/~shiller/data.htm                                       |
| How are they pulled?           | Download via src/pull_macro.py                                                       |
| Tags                           | Macroeconomics, Raw                                                 |
| Path                           | `./_data/macro/[ci]*`                                                    |
| Get the files                  | `chartbook path file/macro_downloads`; in Python, `assets.files("file/macro_downloads")`   |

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

