# FINM 32800 Final Project: Factor Timing


```{raw} html
<p class="cb-freshness">Code updated <time class="cb-relative-time" datetime="2026-12-08T17:59:35+00:00" title="2026-12-08 17:59 UTC">2026-12-08</time></p>
```


Last updated: {sub-ref}`today`



```{toctree}
:maxdepth: 1
:caption: Project Notes

project_overview
```



## Table of Contents

```{toctree}
:maxdepth: 1
:caption: Notebooks 📖
Factor Timing: Results <cb/notebooks/colinyaos--finm32800_factor_timings/factor_timing_report_ipynb>
```



```{toctree}
:maxdepth: 1
:caption: Pipeline Charts 📈
cb/charts.md
```

```{postlist}
:format: "{title}"
```


```{toctree}
:maxdepth: 1
:caption: Pipeline Dataframes 📊
cb/dataframes/colinyaos--finm32800_factor_timings/anomaly_portfolios.md
cb/dataframes/colinyaos--finm32800_factor_timings/anomaly_summary.md
cb/dataframes/colinyaos--finm32800_factor_timings/bw_sentiment.md
cb/dataframes/colinyaos--finm32800_factor_timings/compustat_annual.md
cb/dataframes/colinyaos--finm32800_factor_timings/compustat_annual_clean.md
cb/dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly.md
cb/dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly_clean.md
cb/dataframes/colinyaos--finm32800_factor_timings/compustat_short_interest.md
cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing.md
cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_allocations.md
cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_leverage_caps.md
cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_monthly.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_link.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_monthly.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_daily_index.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_daily_stock.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_index.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_clean.md
cb/dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_stock.md
cb/dataframes/colinyaos--finm32800_factor_timings/daily_characteristics.md
cb/dataframes/colinyaos--finm32800_factor_timings/extension_ir.md
cb/dataframes/colinyaos--finm32800_factor_timings/extension_real_time.md
cb/dataframes/colinyaos--finm32800_factor_timings/fama_french_factors.md
cb/dataframes/colinyaos--finm32800_factor_timings/fama_french_factors_daily.md
cb/dataframes/colinyaos--finm32800_factor_timings/ff49_sic.md
cb/dataframes/colinyaos--finm32800_factor_timings/figure1.md
cb/dataframes/colinyaos--finm32800_factor_timings/figure2.md
cb/dataframes/colinyaos--finm32800_factor_timings/filter_counts.md
cb/dataframes/colinyaos--finm32800_factor_timings/filter_log_compustat.md
cb/dataframes/colinyaos--finm32800_factor_timings/filter_log_crsp.md
cb/dataframes/colinyaos--finm32800_factor_timings/fred_macro.md
cb/dataframes/colinyaos--finm32800_factor_timings/french_deciles.md
cb/dataframes/colinyaos--finm32800_factor_timings/french_value_bm.md
cb/dataframes/colinyaos--finm32800_factor_timings/kozak_bm_timing.md
cb/dataframes/colinyaos--finm32800_factor_timings/kozak_comparison.md
cb/dataframes/colinyaos--finm32800_factor_timings/kozak_managed_portfolios.md
cb/dataframes/colinyaos--finm32800_factor_timings/kozak_signal_comparison.md
cb/dataframes/colinyaos--finm32800_factor_timings/kozak_signals.md
cb/dataframes/colinyaos--finm32800_factor_timings/macro_monthly.md
cb/dataframes/colinyaos--finm32800_factor_timings/replication_summary.md
cb/dataframes/colinyaos--finm32800_factor_timings/table1.md
cb/dataframes/colinyaos--finm32800_factor_timings/table2.md
cb/dataframes/colinyaos--finm32800_factor_timings/table3.md
cb/dataframes/colinyaos--finm32800_factor_timings/table5.md
cb/dataframes/colinyaos--finm32800_factor_timings/table6.md
cb/dataframes/colinyaos--finm32800_factor_timings/table7.md
cb/dataframes/colinyaos--finm32800_factor_timings/table8.md
cb/dataframes/colinyaos--finm32800_factor_timings/timing_bootstrap.md
cb/dataframes/colinyaos--finm32800_factor_timings/validation_checks.md
```




```{toctree}
:maxdepth: 1
:caption: Pipeline Files 🗂️
cb/files/colinyaos--finm32800_factor_timings/kozak_archives.md
cb/files/colinyaos--finm32800_factor_timings/kozak_ft_deciles.md
cb/files/colinyaos--finm32800_factor_timings/macro_downloads.md
cb/files/colinyaos--finm32800_factor_timings/report.md
```






## Pipeline Specs
| Pipeline Name                   | FINM 32800 Final Project: Factor Timing                       |
|---------------------------------|--------------------------------------------------------|
| Pipeline ID                     | [colinyaos/finm32800_factor_timings](./index.md)              |
| Maintainer                      | Colin Yao               |
| Contributors                    | Colin Yao |
| Repository                     | https://github.com/colinyaos/finm32800-factor-timings                  |
| Pipeline Web Page               | <a href="https://colinyaos.github.io/finm32800-factor-timings/">Pipeline Web Page</a> |
| Date of Last Code Update        | 2026-12-08 17:59:35 UTC           |
| OS Compatibility                | Windows, Linux, macOS |
| Linked Dataframes               |  [colinyaos/finm32800_factor_timings:anomaly_portfolios](cb/dataframes/colinyaos--finm32800_factor_timings/anomaly_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:anomaly_summary](cb/dataframes/colinyaos--finm32800_factor_timings/anomaly_summary.md)<br>  [colinyaos/finm32800_factor_timings:bw_sentiment](cb/dataframes/colinyaos--finm32800_factor_timings/bw_sentiment.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual](cb/dataframes/colinyaos--finm32800_factor_timings/compustat_annual.md)<br>  [colinyaos/finm32800_factor_timings:compustat_annual_clean](cb/dataframes/colinyaos--finm32800_factor_timings/compustat_annual_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly](cb/dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly.md)<br>  [colinyaos/finm32800_factor_timings:compustat_quarterly_clean](cb/dataframes/colinyaos--finm32800_factor_timings/compustat_quarterly_clean.md)<br>  [colinyaos/finm32800_factor_timings:compustat_short_interest](cb/dataframes/colinyaos--finm32800_factor_timings/compustat_short_interest.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing](cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_allocations](cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_allocations.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_leverage_caps](cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_leverage_caps.md)<br>  [colinyaos/finm32800_factor_timings:constrained_timing_monthly](cb/dataframes/colinyaos--finm32800_factor_timings/constrained_timing_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_link](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_link.md)<br>  [colinyaos/finm32800_factor_timings:crsp_compustat_monthly](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_compustat_monthly.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_index](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_daily_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_daily_stock](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_daily_stock.md)<br>  [colinyaos/finm32800_factor_timings:crsp_index](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_index.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_clean](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_clean.md)<br>  [colinyaos/finm32800_factor_timings:crsp_monthly_stock](cb/dataframes/colinyaos--finm32800_factor_timings/crsp_monthly_stock.md)<br>  [colinyaos/finm32800_factor_timings:daily_characteristics](cb/dataframes/colinyaos--finm32800_factor_timings/daily_characteristics.md)<br>  [colinyaos/finm32800_factor_timings:extension_ir](cb/dataframes/colinyaos--finm32800_factor_timings/extension_ir.md)<br>  [colinyaos/finm32800_factor_timings:extension_real_time](cb/dataframes/colinyaos--finm32800_factor_timings/extension_real_time.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors](cb/dataframes/colinyaos--finm32800_factor_timings/fama_french_factors.md)<br>  [colinyaos/finm32800_factor_timings:fama_french_factors_daily](cb/dataframes/colinyaos--finm32800_factor_timings/fama_french_factors_daily.md)<br>  [colinyaos/finm32800_factor_timings:ff49_sic](cb/dataframes/colinyaos--finm32800_factor_timings/ff49_sic.md)<br>  [colinyaos/finm32800_factor_timings:figure1](cb/dataframes/colinyaos--finm32800_factor_timings/figure1.md)<br>  [colinyaos/finm32800_factor_timings:figure2](cb/dataframes/colinyaos--finm32800_factor_timings/figure2.md)<br>  [colinyaos/finm32800_factor_timings:filter_counts](cb/dataframes/colinyaos--finm32800_factor_timings/filter_counts.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_compustat](cb/dataframes/colinyaos--finm32800_factor_timings/filter_log_compustat.md)<br>  [colinyaos/finm32800_factor_timings:filter_log_crsp](cb/dataframes/colinyaos--finm32800_factor_timings/filter_log_crsp.md)<br>  [colinyaos/finm32800_factor_timings:fred_macro](cb/dataframes/colinyaos--finm32800_factor_timings/fred_macro.md)<br>  [colinyaos/finm32800_factor_timings:french_deciles](cb/dataframes/colinyaos--finm32800_factor_timings/french_deciles.md)<br>  [colinyaos/finm32800_factor_timings:french_value_bm](cb/dataframes/colinyaos--finm32800_factor_timings/french_value_bm.md)<br>  [colinyaos/finm32800_factor_timings:kozak_bm_timing](cb/dataframes/colinyaos--finm32800_factor_timings/kozak_bm_timing.md)<br>  [colinyaos/finm32800_factor_timings:kozak_comparison](cb/dataframes/colinyaos--finm32800_factor_timings/kozak_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_managed_portfolios](cb/dataframes/colinyaos--finm32800_factor_timings/kozak_managed_portfolios.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signal_comparison](cb/dataframes/colinyaos--finm32800_factor_timings/kozak_signal_comparison.md)<br>  [colinyaos/finm32800_factor_timings:kozak_signals](cb/dataframes/colinyaos--finm32800_factor_timings/kozak_signals.md)<br>  [colinyaos/finm32800_factor_timings:macro_monthly](cb/dataframes/colinyaos--finm32800_factor_timings/macro_monthly.md)<br>  [colinyaos/finm32800_factor_timings:replication_summary](cb/dataframes/colinyaos--finm32800_factor_timings/replication_summary.md)<br>  [colinyaos/finm32800_factor_timings:table1](cb/dataframes/colinyaos--finm32800_factor_timings/table1.md)<br>  [colinyaos/finm32800_factor_timings:table2](cb/dataframes/colinyaos--finm32800_factor_timings/table2.md)<br>  [colinyaos/finm32800_factor_timings:table3](cb/dataframes/colinyaos--finm32800_factor_timings/table3.md)<br>  [colinyaos/finm32800_factor_timings:table5](cb/dataframes/colinyaos--finm32800_factor_timings/table5.md)<br>  [colinyaos/finm32800_factor_timings:table6](cb/dataframes/colinyaos--finm32800_factor_timings/table6.md)<br>  [colinyaos/finm32800_factor_timings:table7](cb/dataframes/colinyaos--finm32800_factor_timings/table7.md)<br>  [colinyaos/finm32800_factor_timings:table8](cb/dataframes/colinyaos--finm32800_factor_timings/table8.md)<br>  [colinyaos/finm32800_factor_timings:timing_bootstrap](cb/dataframes/colinyaos--finm32800_factor_timings/timing_bootstrap.md)<br>  [colinyaos/finm32800_factor_timings:validation_checks](cb/dataframes/colinyaos--finm32800_factor_timings/validation_checks.md)<br>  |


**Build Commands:**
```
doit
```



## About this project

Factor timing paper replication

## Update

We rerun the paper's exhibits on our own anomaly portfolios through
`UPDATE_END` (December 2025, in `src/settings.py`), with the paper's method
and split unchanged: in sample is 1974 to 2025, and out of sample is
estimated on 1974-1995 and evaluated on 1996-2025. Kozak's portfolios end in
2017, so the update is on our build only. Each exhibit states whether its
result held, against our build through 2017, so the new data is not
confused with the gap between our build and Kozak's. Where a replication
check applies, it is run on the update at our build's level for
information; the update is not held to the paper's tolerances. Table 1 is
not updated: it is unchanged by construction, since its PCA uses only
1974-1995.

- **Table 6 (timing performance): held in sample, not out of sample.** In
  sample, factor timing still beats static factor investing: expected
  utility 2.09 against 1.39 (through 2017: 2.64 against 1.56; paper: 2.96
  against 1.66). Out of sample it does not: its information ratio over
  factor investing is -0.00 over 1996-2025 (through 2017: 0.03; paper:
  0.42), and its Sharpe ratio 0.48 against 0.66. The bm spreads still
  explain anomaly returns after the fact, but forecasts fitted on 1974-1995
  no longer earn more than holding the factors.
- **Table 7 (SDF variance): held, smaller.** Factor timing still implies a
  much more variable SDF than market timing or factor investing (2.09
  against 1.40 and 1.39), but less than through 2017 (2.64), and its
  variation over time falls by a third (standard deviation 0.99 against
  1.48).
- **Table 2 (own-bm predictability): held for the market's sign, not for
  PC1.** PC1's slope on its own bm falls to 1.45 (Newey-West t 1.56)
  from 3.41 (t 4.37) through 2017 (paper: 4.32, t 4.31), and its OOS R2
  turns negative, -3.62% against 3.80% (paper: 4.82%). PC2 and PC4 stay
  predictable (t 2.99 and 2.70; OOS R2 3.10% and 2.12%). The market's
  slope keeps its sign (0.36 against 0.67, t 0.94). Checks, for
  information: 2 of 3 hold; PC1's |t| > 2 fails.
- **Table 3 (anomaly forecasts): held, barely.** The total OOS R2 of the
  50 anomalies stays positive but falls to 0.12% from 1.14% through 2017
  (paper: 0.93%), and the in-sample total to 0.51% from 0.99% (paper:
  1.03%). The check (total OOS R2 above zero) holds.
- **Table 5 (other forecasting methods): the main method no longer
  stands out.** Its total OOS R2 (row 2) is 0.12% against 1.14% through
  2017 (paper: 0.93%); pooled own bm (row 11) is 0.30% (through 2017:
  0.87%), and the Lasso-OLS and 3PRF rows (5-7) turn negative. Sentiment
  (rows 14-15, 0.24% and 0.39%) now does as well or better, as through
  2017 (0.24% and 0.37%). Table 5 has no checks.
- **Table 8 (SDF variance and the macroeconomy, to 2019-12): held.** It
  runs only to 2019-12, the last month every macro variable covers (cay
  ends 2019-11; CIV ends 2020-06), so it excludes 2020-21. Every
  significant factor timing sign of the paper holds: inflation 0.55
  (through 2017: 0.57; paper: 0.75), term premium -0.31 (-0.39; -0.53),
  market volatility 0.15 (0.27; 0.44), CIV 0.17 (0.27; 0.49). Checks, for
  information: 4 of 4 hold. Market timing's coefficient on market
  volatility stays negative (-0.07; through 2017: -0.06), as in the
  replication's known failure.
- **Figure 2 (SDF variance over time): held, smaller.** Factor timing,
  to 2025-12 (it needs no macro data), averages 2.59 in recessions and
  2.02 in expansions (through 2017: 3.86 and 2.45; paper: 4.9 and 2.7).
  It is low in the two NBER months of 2020 (1.8 and 1.9) and peaks after
  them, at 6.72 in 2020-12, its highest since 1974. Market timing runs to
  2019-12 only, as Table 8; its SD is 0.64 against 0.99 for factor timing
  (over different spans). Checks, for information: 2 of 2 hold.
- **Figure 1 (predictability across all 50 PCs): held, weaker.** PC1-PC5
  still beat PC6-PC50: average IS R2 0.98% against 0.55% (through 2017:
  1.49% against 0.49%), OOS R2 0.38% against -0.25% (1.84% against
  -0.03%). Checks, for information: 2 of 2 hold.

## Extension

*Draft for the team to edit. It records what we agreed with the instructor:
the behavior of the "optimum" portfolio under constraints.*

**The paper's claim.** Haddad, Kozak and Santosh (2020) show that the bm
spreads of the market and of the first five principal components of 50
anomalies predict their returns. A mean-variance portfolio that times them
nearly doubles an investor's expected utility over a static one (Table 6).

**What the paper does not do.** Its timing portfolio is unconstrained. It
averages about nine times capital in gross exposure, shorts stocks, and lets
its risk swing from month to month. Its sample ends in 2017, when the paper
was published.

**What we build.** The same optimal portfolio, with the same forecasts and
covariance, solved each month under one constraint at a time:

| | Constraint | Investor it stands for |
|---|---|---|
| C1 | gross exposure at most 2 times capital (also 1, 3, 5) | a fund under margin rules |
| C2 | volatility fixed at 10% a year | a fund with a risk budget |
| C3 | no stock shorted (decile legs held long, market free) | a long-only fund with an index future |

Each is compared with factor investing under the same constraint, on three
samples:

1. **The paper's sample** (1974-2017), on Kozak's portfolios and on ours:
   in sample, and out of sample (estimated 1974-1995, evaluated 1996-2017).
2. **After publication** (2018-2025, our build): the published model held
   fixed (factors from 1974-1995, forecasts and covariance from 1974-2017).
   As checks: everything frozen at 1974-1995, and everything refit on
   1974-2017.
3. **In real time** (1996-2025): forecasts, covariance and leg loadings
   re-estimated each January on all earlier data, and the results split at
   2018 to separate the publication effect from the change of data source.
   Kozak's portfolios are run in the same way through 2017.

**Who would use it.** An allocator or quantitative portfolio manager
deciding whether factor timing survives the constraints they actually
face, and a researcher studying limits to arbitrage.

**How we will know it worked.**

- Mechanics (tested): every constraint holds in every month, and without
  constraints the code reproduces Table 6.
- The primary measure: the out-of-sample information ratio of factor timing
  over factor investing under the same constraint. A constraint "removes"
  timing's value if this is at or below zero, and "weakens" it if it is
  below the unconstrained portfolio's.
- Secondary measures: the Sharpe ratio and the realized certainty
  equivalent.
- Uncertainty: 95% intervals from a circular block bootstrap (12-month
  blocks, 5,000 draws, fixed seed).

These designs and criteria were fixed on 2026-12-06, after a prototype of
samples 1 and 2 had been run. Every design above is reported, whatever it
shows. Trading costs are out of scope.

## Quick Start

The quickest way to run code in this repo is to use the following steps.

To compile the LaTeX reports you need TexLive (or another LaTeX distribution) installed on your computer and available in your path.
You can do this by downloading and installing it from here ([windows](https://tug.org/texlive/windows.html#install)
and [mac](https://tug.org/mactex/mactex-download.html) installers). Without it, the rest of the project
still builds, and `doit` says that the reports were not compiled.


This project uses [uv](https://docs.astral.sh/uv/) for dependency management. First, install uv if you haven't already:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
Then sync the environment and activate it, so that the commands below find its tools:
```bash
uv sync
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

On a new clone, copy `.env.example` to `.env`, set `WRDS_USERNAME` to your
WRDS username, and approve Duo when WRDS requests it. From the repository
root, trust the checkout in ChartBook and run the project tasks.
```bash
chartbook trust
chartbook run
```
`chartbook run` runs `doit` (every task in `dodo.py` but the tests), whose final task renders
the documentation site into `docs/`. Open it with `chartbook docs open`.
And that's it!


### Other commands

#### Rerun the constrained timing extension

With the rebuilt anomaly portfolios, cleaned monthly CRSP data, monthly
Fama–French factors and Kozak deciles already in `DATA_DIR`, run the three
extension tasks in order. This reuses the prepared inputs.

```bash
uv run doit run -s constrained_timing
uv run doit run -s timing_bootstrap
uv run doit run -s constrained_timing_report
```

`_output/extension_ir.csv` compares timing with static investing under each
constraint. `_output/extension_real_time.csv` shows how that comparison
changes when the forecasts are re-estimated every January.

#### Unit Tests and Doc Tests

You can run the unit test, including doctests, with the following command:
```
pytest --doctest-modules
```
`doit run_pytest` runs the tests as a task, and saves the results in `_output`.
A plain `doit` does not run them.

You can render the documentation site, without running anything, with:
```
chartbook docs build -f
```
`chartbook run` runs `doit`, including its final documentation task, and `chartbook check`
says what `chartbook.toml` is missing.


#### Setting Environment Variables

You can [export your environment variables](https://stackoverflow.com/questions/43267413/how-to-set-environment-variables-from-env-file)
from your `.env` files like so, if you wish. This can be done easily in a Linux or Mac terminal with the following command:
```bash
set -a  # automatically export all variables
source .env
set +a
```
On Windows (PowerShell):
```powershell
Get-Content .env | ForEach-Object { if ($_ -match '^([^=]+)=(.*)$') { [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process') } }
```

### Formatting

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting Python code.

```bash
# Auto-fix linting issues (e.g., unused imports, undefined names)
ruff check . --fix

# Format code (consistent style, spacing, line length)
ruff format .

# Sort imports, then fix linting issues, then format
ruff format . && ruff check --select I --fix . && ruff check --fix .
```

- `ruff check --fix` applies safe auto-fixes for linting violations
- `ruff format` formats code similar to Black
- `--select I` targets only import sorting rules (isort-compatible)

### General Directory Structure

 - The `assets` folder is used for things like hand-drawn figures or other
   pictures that were not generated from code. These things cannot be easily
   recreated if they are deleted.

 - The `_output` folder, on the other hand, contains dataframes and figures that are
   generated from code. The entire folder should be able to be deleted, because
   the code can be run again, which would again generate all of the contents.

 - The `data_manual` is for data that cannot be easily recreated. This data
   should be version controlled. Anything in the `_data` folder or in
   the `_output` folder should be able to be recreated by running the code
   and can safely be deleted.

 - I'm using the `doit` Python module as a task runner. It works like `make` and
   the associated `Makefile`s. To rerun the code, install `doit`
   (https://pydoit.org/) and execute the command `doit` in the project's
   folder, where `dodo.py` is. Note that doit is very flexible and can be used to run code
   commands from the command prompt, thus making it suitable for projects that
   use scripts written in multiple different programming languages.

 - I'm using the `.env` file as a container for absolute paths that are private
   to each collaborator in the project. You can also use it for private
   credentials, if needed. It should not be tracked in Git. That is all it
   holds: secrets and machine facts (API keys, `WRDS_USERNAME`, `DATA_DIR`).
   Anything that changes what is computed lives in a committed file, so that
   two people with different `.env` files who build the same commit get the
   same bytes. The data window, `START_DATE` and `END_DATE`, is committed in
   `src/settings.py`; `END_DATE` is the pipeline's cutoff, and moving it is a
   commit.

### Data and Output Storage

I'll often use a separate folder for storing data. Any data in the data folder
can be deleted and recreated by rerunning the PyDoit command (the pulls are in
the dodo.py file). Any data that cannot be automatically recreated should be
stored in the "data_manual" folder. Because of the risk of manually-created data
getting changed or lost, I prefer to keep it under version control if I can.
Thus, data in the "_data" folder is excluded from Git (see the .gitignore file),
while the "data_manual" folder is tracked by Git.

Output is stored in the "_output" directory. This includes dataframes, charts, and
rendered notebooks. When the output is small enough, I'll keep this under
version control. I like this because I can keep track of how dataframes change as my
analysis progresses, for example.

Of course, the _data directory and _output directory can be kept elsewhere on the
machine. To make this easy, I always include the ability to customize these
locations by defining the path to these directories in environment variables,
which I intend to be defined in the `.env` file, though they can also simply be
defined on the command line or elsewhere. The `settings.py` is responsible for
loading these environment variables and doing some preprocessing on them.
The `settings.py` file is the entry point for all other scripts to these
definitions. That is, all code that references these variables and others are
loaded by importing `config`.

### Naming Conventions

 - **`pull_` vs `load_`**: Files or functions that pull data from an external
 data source are prepended with "pull_", as in "pull_fred.py". Functions that
 load data that has been cached in the "_data" folder are prepended with "load_".
 For example, inside of the `pull_compustat.py` file there is both a
 `pull_annual` function and a `load_annual` function. The first pulls from
 the web, whereas the other loads cached data from the "_data" directory.


### Dependencies and Virtual Environments

#### Working with `uv`

This project uses [uv](https://docs.astral.sh/uv/) for fast, reliable Python package management. Dependencies are defined in `pyproject.toml` and locked in `uv.lock`.

To sync your environment with the lockfile:
```bash
uv sync
```

To run a command in it without activating it first, put `uv run` before it:
```bash
uv run chartbook run
```

To add a new dependency:
```bash
uv add <package-name>
```

To update all dependencies:
```bash
uv lock --upgrade
uv sync
```

