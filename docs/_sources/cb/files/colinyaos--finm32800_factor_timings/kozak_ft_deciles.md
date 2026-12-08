# Files: `colinyaos/finm32800_factor_timings:file/kozak_ft_deciles` - Kozak's Factor Timing Decile Files


```{raw} html
<p class="cb-freshness">Files updated <time class="cb-relative-time" datetime="2019-04-18T02:00:31+00:00" title="2019-04-18 02:00 UTC">2019-04-18</time></p>
```


Unpacked from `FT-17APR19-monthly.7z`: 220 CSVs, two per anomaly. `preprocessing.py` reads them as the "Kozak's deciles" source in every table, and `compare_kozak` checks `anomaly_portfolios` against them.


## Files


**220 files**, 47.2 MB in all: 220 `.csv`.

| File | Size |
|------|------|
| `bmc10_accruals.csv` | 88.9 KB |
| `bmc10_age.csv` | 76.5 KB |
| `bmc10_aturnover.csv` | 88.9 KB |
| `bmc10_betaarb.csv` | 88.9 KB |
| `bmc10_cfp.csv` | 89.0 KB |
| `bmc10_ciss.csv` | 88.9 KB |
| `bmc10_debtiss.csv` | 26.4 KB |
| `bmc10_divg.csv` | 88.9 KB |
| `bmc10_divp.csv` | 88.9 KB |
| `bmc10_dur.csv` | 88.9 KB |
| `bmc10_ep.csv` | 88.9 KB |
| `bmc10_exchsw.csv` | 27.6 KB |
| `bmc10_fscore.csv` | 27.6 KB |
| `bmc10_gltnoa.csv` | 87.6 KB |
| `bmc10_gmargins.csv` | 88.9 KB |
| `bmc10_growth.csv` | 88.9 KB |
| `bmc10_igrowth.csv` | 89.0 KB |
| `bmc10_indmom.csv` | 88.9 KB |
| `bmc10_indmomrev.csv` | 88.1 KB |
| `bmc10_indrrev.csv` | 88.9 KB |
| `bmc10_indrrevlv.csv` | 88.1 KB |
| `bmc10_inv.csv` | 89.0 KB |
| `bmc10_invaci.csv` | 79.1 KB |
| `bmc10_invcap.csv` | 88.8 KB |
| `bmc10_ipo.csv` | 25.8 KB |
| `bmc10_ivol.csv` | 88.1 KB |
| `bmc10_lev.csv` | 88.9 KB |
| `bmc10_lrrev.csv` | 88.9 KB |
| `bmc10_mom.csv` | 88.9 KB |
| `bmc10_mom12.csv` | 88.9 KB |
| `bmc10_momrev.csv` | 88.9 KB |
| `bmc10_nissa.csv` | 85.3 KB |
| `bmc10_nissm.csv` | 85.1 KB |
| `bmc10_noa.csv` | 88.9 KB |
| `bmc10_price.csv` | 89.0 KB |
| `bmc10_prof.csv` | 88.9 KB |
| `bmc10_repurch.csv` | 26.4 KB |
| `bmc10_roa.csv` | 74.7 KB |
| `bmc10_roaa.csv` | 88.9 KB |
| `bmc10_roe.csv` | 75.2 KB |
| `bmc10_roea.csv` | 88.9 KB |
| `bmc10_rome.csv` | 75.2 KB |
| `bmc10_season.csv` | 88.9 KB |
| `bmc10_sgrowth.csv` | 88.9 KB |
| `bmc10_shortint.csv` | 73.2 KB |
| `bmc10_shvol.csv` | 88.9 KB |
| `bmc10_size.csv` | 88.9 KB |
| `bmc10_sp.csv` | 88.9 KB |
| `bmc10_strev.csv` | 88.9 KB |
| `bmc10_sue.csv` | 71.9 KB |

And 170 more: `assets.index("file/kozak_ft_deciles")` lists every one.



## Preview

The first lines of `bmc10_accruals.csv`:

```text
date,p1,p2,p3,p4,p5,p6,p7,p8,p9,p10
07/1963,0.3913607144,0.5588595116,0.4784590358,0.4118551807,0.5805325608,0.4991697831,0.6092892447,0.8955684402,0.3437783035,0.419286804
08/1963,0.3967483325,0.5806564064,0.4799080106,0.4130286186,0.5743266408,0.4980759488,0.6076618153,0.9011097447,0.3462715997,0.4156157465
09/1963,0.3733816352,0.5419252132,0.4524701946,0.392106541,0.5504117242,0.479540635,0.5813036502,0.8244707299,0.3319978638,0.3913184327
10/1963,0.3634722567,0.562959795,0.4654583346,0.4011583352,0.5688211113,0.4899343211,0.5770818018,0.8238307937,0.3322671311,0.3919661436
11/1963,0.3634387127,0.5533109123,0.4425751389,0.3897602994,0.5565014619,0.4918573239,0.5586482061,0.8122336307,0.3104017337,0.3441209174
12/1963,0.3684727712,0.5519977621,0.447319943,0.3955372831,0.560398894,0.5012615029,0.5505414173,0.8185466361,0.3148296982,0.3763631209
01/1964,0.3646297278,0.5520647,0.4431335798,0.3772554397,0.5467288365,0.4837950559,0.5415924388,0.7986921495,0.4535423324,0.3765089214
02/1964,0.3474380091,0.5627194992,0.4292560579,0.3712466558,0.5064262148,0.4698166349,0.5228719821,0.7789017001,0.438842639,0.3708779597
03/1964,0.3416935379,0.5425098264,0.4225735365,0.3702700356,0.5001816856,0.4654115631,0.5141775167,0.7510864217,0.4289129158,0.3688970441
04/1964,0.3378877462,0.5249790527,0.4203378488,0.3605698302,0.494328593,0.45909606,0.508973585,0.7260763787,0.4096499349,0.3653595469
05/1964,0.3336500831,0.538526204,0.43279436,0.3651385006,0.5011949992,0.4480888515,0.5003836418,0.735973758,0.4182908043,0.3519015718
06/1964,0.3187812471,0.5487021707,0.4411022875,0.3633226442,0.4928616565,0.4515619989,0.4998272933,0.7293489322,0.4102421587,0.3450136113
07/1964,0.2661022436,0.473355634,0.4044980397,0.3669608328,0.4601385936,0.5016466602,0.5569790995,0.529705305,0.6725622233,0.5603133521
08/1964,0.2597642588,0.4716738696,0.3958844455,0.3492670119,0.4529891112,0.4875730598,0.5455430549,0.5360538302,0.6590504952,0.5424685006
09/1964,0.2623052935,0.4796324759,0.4090106999,0.2847167836,0.4622686443,0.5006141746,0.5522368121,0.54786743,0.6704745747,0.5334052809
10/1964,0.2526461393,0.4595414201,0.3962831807,0.2772651053,0.4476125616,0.4860050926,0.5358321052,0.5428204183,0.6478142371,0.509772564
11/1964,0.2491387477,0.4552637919,0.3889718996,0.2788398576,0.4338366655,0.4791150216,0.5357737347,0.5419632703,0.6409120123,0.5122765727
12/1964,0.26383177,0.4570598067,0.3873436163,0.2864437228,0.432072238,0.4724595926,0.5250039242,0.5536134044,0.6436739282,0.509735954
01/1965,0.2568469606,0.4402029442,0.3825638974,0.2818729936,0.4277708886,0.4690971781,0.5262789632,0.5372060273,0.6495114311,0.5069328934
02/1965,0.2463660128,0.4195092818,0.357330339,0.2677544149,0.4355840531,0.463652638,0.5010171095,0.5259714082,0.6206880279,0.4974078735
03/1965,0.2465319061,0.4038384612,0.3530600933,0.3267241456,0.4515421303,0.4741414013,0.4952280346,0.5243821728,0.604452498,0.489954122
04/1965,0.2518042393,0.4088342976,0.3591144191,0.3263361803,0.4600683132,0.4860277681,0.5019633236,0.5320118502,0.6132713119,0.4942677962
05/1965,0.2383774189,0.3886179495,0.3465937684,0.3075491368,0.4471219294,0.4777580027,0.4919630275,0.5134907007,0.5965675005,0.4650435966
06/1965,0.2363084168,0.3934234032,0.3510908191,0.3211189426,0.4510291681,0.4806584044,0.4932460707,0.5075189611,0.5917968863,0.474196046
07/1965,0.3349519644,0.4374148956,0.4312908047,0.4321824015,0.5025875707,0.5398901967,0.4800362195,0.536823857,0.3336302037,0.6026784699
08/1965,0.3369478162,0.4275843102,0.4281243635,0.4243189726,0.4973233845,0.5278769144,0.4796230272,0.5302865934,0.3292134892,0.5761738942
09/1965,0.3274079618,0.412484676,0.4085949648,0.4156023544,0.4903295286,0.5199470872,0.4723020931,0.5162935014,0.3162983114,0.5564032932
10/1965,0.3271682302,0.3965607615,0.3958787847,0.3960168526,0.4790787437,0.4954057942,0.4516880693,0.5064585321,0.3061196066,0.5401442142
11/1965,0.3247313642,0.3781744903,0.41133471,0.373050542,0.4705447523,0.4857212387,0.4397692957,0.5012177452,0.2953457903,0.5062846059
…
```


## Reading Them

ChartBook keeps these files as they are and does not read them. In this pipeline:

```python
from chartbook import assets

paths = assets.files("file/kozak_ft_deciles")      # every file, sorted
table = assets.index("file/kozak_ft_deciles")      # path, size_bytes, sha256: a LazyFrame
```

In a pipeline that depends on this one, name it `<dependency>:file/kozak_ft_deciles`.


## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | File `colinyaos/finm32800_factor_timings:file/kozak_ft_deciles`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/kozak_ft_monthly/FT-17APR19-monthly/*.csv`                                                                 |
| Content                        | `sha256:59a5bf62c557237689c042e7aa83978e20476a1eb8b034d856a8929491db8d20` · 49,515,164 bytes · 220 files                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |





## Files Manifest

| Name                           | Kozak's Factor Timing Decile Files                                                                       |
|--------------------------------|--------------------------------------------------------------------------------------|
| Files ID                       | [colinyaos/finm32800_factor_timings:file/kozak_ft_deciles](../../files/colinyaos--finm32800_factor_timings/kozak_ft_deciles.md)                          |
| Description                    | Kozak's monthly decile returns (ret10_*) and book-to-market (bmc10_*) for each of the 50 anomalies: the paper's own data.                                                       |
| Sources                        | Kozak's Factor Timing data                                              |
| Providers                      | Serhiy Kozak                                            |
| Provider Links                 | https://serhiykozak.com/data-code                                       |
| How are they pulled?           | Download via src/pull_kozak.py                                                       |
| Tags                           | Equities, Anomalies, Raw                                                 |
| Path                           | `./_data/kozak_ft_monthly/FT-17APR19-monthly/*.csv`                                                    |
| Get the files                  | `chartbook path file/kozak_ft_deciles`; in Python, `assets.files("file/kozak_ft_deciles")`   |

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

