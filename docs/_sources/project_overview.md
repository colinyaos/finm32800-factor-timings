# Project Overview

## FINM 32800 Final Project: Factor Timing

We replicate Haddad, Kozak and Santosh (2020), ["Factor Timing"](https://doi.org/10.1093/rfs/hhaa017),
*The Review of Financial Studies* 33(5), 1980-2018. Then we update it to December 2025 and
extend it to portfolios that face realistic constraints.

**The paper's claim.** Fifty well-known stock-market anomalies share a few
dominant components. The book-to-market (bm) spread of each component
predicts its return. A mean-variance investor who times the market and the
first five components on these forecasts nearly doubles expected utility
over a static factor portfolio. The paper calls this the economic value of
factor timing.

**What we do.**

1. **Replicate** the paper's Tables 1-3 and 5-8 and Figures 1-2. We compute
   each exhibit twice:
   - on the authors' own decile portfolios, posted by Serhiy Kozak. This
     tests our code.
   - on decile portfolios we build ourselves from CRSP and Compustat. This
     tests our data.
2. **Update** every exhibit on our own portfolios to December 2025, keeping
   the paper's method and its 1974-1995 estimation window. Kozak's
   portfolios end in 2018, so the update uses our build only.
3. **Extend** the paper's optimal timing portfolio to investors who face a
   leverage cap, a fixed volatility budget, or a ban on short-selling
   stocks. We ask whether timing still adds value under each constraint, in
   the paper's sample and after publication.

## Results at a glance

| Question | Answer |
|---|---|
| Does our code reproduce the paper on the authors' data? | Yes. On Kozak's deciles, the five PCs explain 60.0% of variance (paper 60.0%). PC1's predictability t-statistic is 4.34 (paper 4.31). The total out-of-sample R² of the 50 anomaly forecasts is 0.94% (paper 0.93%). Table 6's expected utilities are within 0.03 of the paper's and its Sharpe ratios within 0.06. Factor timing's out-of-sample information ratio is lower: 0.32 against 0.42. |
| Do our own portfolios match the authors'? | Returns mostly do: 39 of 50 anomalies correlate at least 0.9 with Kozak's. Book-to-market spreads mostly don't: 14 of 50 meet that bar. The bm gap is our main open difference ([Data Sources](project_overview/data_sources.md), [Methodology](project_overview/methodology.md)). |
| Do the paper's conclusions hold on our portfolios? | In sample, yes. PC1 is predictable (t 4.37), and the 50 anomaly forecasts have a positive total out-of-sample R² (1.14%). Out of sample, timing's edge over factor investing nearly disappears: an information ratio of 0.03, against the paper's 0.42. |
| Do they hold through 2025? | In sample, factor timing still has higher expected utility than factor investing (2.09 against 1.39). Out of sample, it no longer beats factor investing (information ratio −0.00 over 1996-2025). |
| Does timing survive constraints? | In the paper's sample, capping leverage or fixing volatility *raises* timing's information ratio. After publication (2018-2025), timing's information ratio is negative under every constraint, though none of the confidence intervals lies entirely below zero. |

## How to read this site

- **[Goals](project_overview/goals.md)**: what we set out to do, and the
  success criteria we fixed before producing results.
- **[Data Sources](project_overview/data_sources.md)**: every dataset, where
  it comes from, how it is pulled, and its limits.
- **[Methodology](project_overview/methodology.md)**: how the pipeline
  builds the portfolios and each exhibit, and where we depart from the
  paper.
- **Factor Timing: Results** (Notebooks): every table and figure in the
  order of the written report, read from the pipeline's outputs.
- **Chart List** and **Dataframes**: each chart and dataset, with its
  sources and the script that produces it.
- **Final Report (PDF)** (Files): the written report.

## Team

% REVIEW: contributions are taken from the git history and replication_TODO.md;
% please correct the roles.

| Member | Main contributions |
|---|---|
| Sverrir Hákonarson | Raw data pulls (CRSP, Compustat, Kozak's data), stock-level cleaning, the anomaly map, shared preprocessing and Table 1, Figure 1, the macro data, Table 8 and Figure 2, the replication summary, the 2025 update of Tables 2, 3, 5, 8 and Figures 1-2 |
| Aaron Jay | Decile portfolio builder, the 50 anomaly characteristics, comparison with Kozak's portfolios, data validation suite, timing strategies and Tables 6-7 (with the update), the constrained-timing extension |
| Colin Yao | Repository setup, Tables 2, 3 and 5, characteristic spreads and the sentiment index, the comparison with Kozak's stock-level signals, the written report, this ChartBook site |
| Charlie Wu | Faster, verified constrained timing portfolios |

```{toctree}
:maxdepth: 1
:caption: Project Details

project_overview/goals
project_overview/data_sources
project_overview/methodology
```
