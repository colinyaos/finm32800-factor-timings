# Dataframe: `colinyaos/finm32800_factor_timings:crsp_daily_stock` - CRSP Daily Stock Returns


```{raw} html
<p class="cb-freshness">Data updated <time class="cb-relative-time" datetime="2026-12-07T03:44:41+00:00" title="2026-12-07 03:44 UTC">2026-12-07</time></p>
```


`crsp.dsf_v2` (`permno`, `date`, `ret`), pulled a year at a time into `_data/crsp_daily/` so an interrupted pull resumes. `daily_characteristics` turns it into monthly idiosyncratic volatility and beta.



## DataFrame Glimpse

```text
Rows: 86464909
Columns: 4
$ permno                     <i64> 10006, 10014, 10030, 10057, 10102
$ date              <datetime[ns]> 1963-01-02 00:00:00, 1963-01-02 00:00:00, 1963-01-02 00:00:00, 1963-01-02 00:00:00, 1963-01-02 00:00:00
$ ret                        <f64> -0.001621, 0.0, -0.002551, 0.006897, 0.006912
$ __index_level_0__          <i64> 0, 1, 2, 3, 4


```

## Parts

**63 files**, 717.7 MB in all, 86,464,909 rows.

| File | Size | Rows |
|------|------|------|
| `crsp_daily_1963.parquet` | 3.5 MB | 516,274 |
| `crsp_daily_1964.parquet` | 3.7 MB | 531,962 |
| `crsp_daily_1965.parquet` | 3.7 MB | 541,829 |
| `crsp_daily_1966.parquet` | 3.9 MB | 548,773 |
| `crsp_daily_1967.parquet` | 3.8 MB | 550,138 |
| `crsp_daily_1968.parquet` | 1.4 MB | 496,211 |
| `crsp_daily_1969.parquet` | 4.0 MB | 567,943 |
| `crsp_daily_1970.parquet` | 4.2 MB | 606,823 |
| `crsp_daily_1971.parquet` | 4.4 MB | 630,758 |
| `crsp_daily_1972.parquet` | 4.9 MB | 693,736 |
| `crsp_daily_1973.parquet` | 10.6 MB | 1,419,982 |
| `crsp_daily_1974.parquet` | 9.8 MB | 1,352,983 |
| `crsp_daily_1975.parquet` | 9.6 MB | 1,316,349 |
| `crsp_daily_1976.parquet` | 9.5 MB | 1,313,732 |
| `crsp_daily_1977.parquet` | 9.5 MB | 1,301,238 |
| `crsp_daily_1978.parquet` | 9.3 MB | 1,271,444 |
| `crsp_daily_1979.parquet` | 9.2 MB | 1,255,423 |
| `crsp_daily_1980.parquet` | 9.5 MB | 1,264,462 |
| `crsp_daily_1981.parquet` | 10.1 MB | 1,348,151 |
| `crsp_daily_1982.parquet` | 10.3 MB | 1,392,501 |
| `crsp_daily_1983.parquet` | 11.1 MB | 1,479,472 |
| `crsp_daily_1984.parquet` | 11.8 MB | 1,609,932 |
| `crsp_daily_1985.parquet` | 11.8 MB | 1,602,641 |
| `crsp_daily_1986.parquet` | 12.2 MB | 1,647,991 |
| `crsp_daily_1987.parquet` | 13.0 MB | 1,760,205 |
| `crsp_daily_1988.parquet` | 12.8 MB | 1,757,825 |
| `crsp_daily_1989.parquet` | 12.4 MB | 1,688,196 |
| `crsp_daily_1990.parquet` | 12.2 MB | 1,657,708 |
| `crsp_daily_1991.parquet` | 12.1 MB | 1,633,651 |
| `crsp_daily_1992.parquet` | 12.5 MB | 1,680,237 |
| `crsp_daily_1993.parquet` | 13.2 MB | 1,759,317 |
| `crsp_daily_1994.parquet` | 14.3 MB | 1,919,305 |
| `crsp_daily_1995.parquet` | 14.9 MB | 1,980,135 |
| `crsp_daily_1996.parquet` | 16.2 MB | 2,110,959 |
| `crsp_daily_1997.parquet` | 17.3 MB | 2,190,167 |
| `crsp_daily_1998.parquet` | 17.4 MB | 2,158,506 |
| `crsp_daily_1999.parquet` | 16.4 MB | 2,040,188 |
| `crsp_daily_2000.parquet` | 16.3 MB | 1,993,125 |
| `crsp_daily_2001.parquet` | 15.7 MB | 1,820,870 |
| `crsp_daily_2002.parquet` | 15.3 MB | 1,703,357 |
| `crsp_daily_2003.parquet` | 13.9 MB | 1,590,898 |
| `crsp_daily_2004.parquet` | 13.5 MB | 1,544,340 |
| `crsp_daily_2005.parquet` | 13.3 MB | 1,529,285 |
| `crsp_daily_2006.parquet` | 13.2 MB | 1,502,789 |
| `crsp_daily_2007.parquet` | 13.1 MB | 1,473,136 |
| `crsp_daily_2008.parquet` | 15.2 MB | 1,430,925 |
| `crsp_daily_2009.parquet` | 14.8 MB | 1,336,283 |
| `crsp_daily_2010.parquet` | 12.2 MB | 1,293,432 |
| `crsp_daily_2011.parquet` | 12.1 MB | 1,265,416 |
| `crsp_daily_2012.parquet` | 11.0 MB | 1,229,066 |

And 13 more: `assets.files("crsp_daily_stock")` gives every file.




## Provenance



What this is, where it is, what made it and from what, as `index.json` records it.

| | |
|--------------------------------|--------------------------------------------------------------------------------------|
| What                           | Dataframe `colinyaos/finm32800_factor_timings:crsp_daily_stock`, of pipeline `colinyaos/finm32800_factor_timings`     |
| Where                          | `./_data/crsp_daily/crsp_daily_*.parquet`                                                                 |
| Content                        | `sha256:f6cce0bf649fb155f51bb53742dbc3144e4f38b6f344d89c41ce5abaf4c419eb` · 752,567,304 bytes · 86,464,909 rows · 4 columns                                                               |
| Built by                       | `doit` in `colinyaos/finm32800_factor_timings`                                 |
| Series                         | 3 columns documented                                             |





## Dataframe Manifest

| Dataframe Name                 | CRSP Daily Stock Returns                                                          |
|--------------------------------|--------------------------------------------------------------------------------------|
| Dataframe ID                   | [crsp_daily_stock](../colinyaos--finm32800_factor_timings/crsp_daily_stock.md)                                       |
| Sources                        | CRSP                                          |
| Providers                      | Wharton Research Data Services                                        |
| Provider Links                 | https://wrds-www.wharton.upenn.edu/                                   |
| Tags                           | Equities, Returns, Raw                                             |
| Access Types                   | WRDS subscription                                      |
| How is data pulled?            | WRDS SQL via src/pull_crsp.py                                                   |
| Dataframe Path                 | `./_data/crsp_daily/crsp_daily_*.parquet`                                                        |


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

