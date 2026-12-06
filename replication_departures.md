# Departures from the paper and from Kozak's data

Where our anomaly portfolios differ from what Haddad, Kozak and Santosh (2020)
describe, from Kozak's anomaly definitions (`anom_doc.pdf`, "the doc"), or from
the decile data Kozak posts (used only to validate). Each entry gives what the
source says, what we do and why, and the evidence. Unless stated, correlations
are between our long-short series and Kozak's over 1974-2017, from
`src/compare_kozak.py`; the per-anomaly reasons for every missed tolerance are
in `compare_kozak.KNOWN_FAILURES`.

## Summary: our portfolios against the paper's

Kozak's posted deciles are the paper's portfolios, so they are what we compare
with. Over 1974-2017, against the fixed tolerances, of the 50 anomalies:

| | Tolerance | Anomalies within it |
|---|---|---|
| Every decile's return | correlation >= 0.95 | 39 |
| Long-short return (decile 10 minus 1) | correlation >= 0.90 | 39 |
| Log bm spread (decile 10 over 1) | correlation >= 0.90 | 14 |
| All three | | 14 |

The level of our deciles' bm is a median 0.93x Kozak's (from 0.87x to 0.98x
across anomalies). Returns match far more often than bm spreads, and the bm
gap is the main open difference (section 7). Per anomaly, the numbers are in
`_output/kozak_comparison.csv` and the summary table of `src/validate_data.py`.

## 1. We follow the doc's text; Kozak's data appears to differ

### Seasonality (`season`)

- **Doc:** average same-month return over the past 5 years; "the firm needs at
  least 1 year of data".
- **We:** at least one of the five returns, as the doc says.
- **Kozak's data** looks like it needs all five: that rule gives a long-short
  return correlation of 0.996 and 0.99x his firm count; the doc's rule gives
  0.912 and 1.38x.

### Earnings surprises (`sue`)

- **Doc:** the text scales the four-quarter change in IBQ by the standard
  deviation of that *change* over the prior eight quarters (as in Foster et al.
  1984); the formula, sigma(IBQ-24 : IBQ-3), scales by the volatility of IBQ
  *itself*. The two disagree.
- **We:** follow the text.
- **Kozak's data** matches the formula better (0.824 against 0.700). Neither
  version reproduces his universe: his `sue` deciles hold about a fifth of our
  firms, and no data requirement we tried closes that gap.

### Short interest (`shortint`): one month later in Kozak's data

- **Doc:** the general rule is that monthly sorts use data "lagged one month".
- **We:** sort in month t on shares shorted in the last report dated in month
  t-1, over shares outstanding at the end of t-1. Long-short correlation 0.79.
- **Kozak's data** matches a sort in month t on month t's *own* report: that
  version correlates 0.85 with his (with the same firm count).

How we can tell his version uses information from inside the holding month:

1. *His dates mean the same thing as ours.* For 48 of the 50 anomalies, monthly
   changes in his log bm spread line up best with ours at no shift
   (`compare_kozak.bm_timing`), and returns line up at the same date (for
   example 0.999 for short-term reversal). So his month t is, as ours, the
   portfolio formed at the end of t-1 and held through t; there is no general
   offset between the two datasets.
2. *For short interest alone, his month t matches our month t+1.* The bm
   changes correlate 0.44 at a one-month shift and -0.07 at none.
3. *Moving our data one month later reproduces his.* Sorting in month t on t's
   own report raises the return correlation from 0.79 to 0.85 and moves the
   best bm alignment back to no shift (0.48).
4. *That report is not public when the portfolio is formed.* Compustat short
   interest is dated by settlement date, around the 15th and the end of each
   month, and is published days after that. A report dated within month t
   does not exist at the end of t-1, when the month-t portfolio is formed.

This is inference from the data, not from his code, and the match stays below
the 0.90 tolerance either way, so something else differs too. But the
alignment points to his short-interest portfolios using information dated
inside their own holding month: look-ahead. We keep the version without it.

## 2. We depart from the paper's text

### Financial firms (SIC 6000-6999) are left out of 17 anomalies

- **Paper:** "Portfolios include all NYSE, AMEX, and NASDAQ firms."
- **We:** exclude financial firms from the sort, the breakpoints and the
  portfolios for value, valuem, prof, valprof, valmom, valmomprof, accruals,
  growth, aturnover, gmargins, cfp, noa, inv, invcap, igrowth, sgrowth and dur
  (`EXCLUDE_FINANCIALS` in `src/characteristics.py`).
- **Why:** Kozak's data leaves them out of these. For value, keeping them gives
  1.18-1.30x his firm count and a return correlation of 0.918; leaving them out
  gives 1.02-1.03x and 0.988. Each accounting anomaly was built both ways and
  keeps the closer match; the numbers are in the notes of
  `data_manual/anomaly_map.csv`.
- **Effect:** our value deciles no longer match Ken French's, who keeps
  financials (long-short correlation 0.84; 0.94 with his rules,
  `src/validate_data.py`).

## 3. We follow the paper's text; Kozak's data fits another reading better

### Portfolio book-to-market: denominator

- **Paper** (footnote 12): "the sum of book equity relative to the total market
  capitalization of all firms in that portfolio".
- **We:** as written: positive book equity summed over the decile, over the
  market equity of *all* its firms (`portfolios.decile_statistics`). A firm
  without positive book equity adds its market equity and no book equity.
- **The other reading,** which we used first, divides by the market equity of
  the firms with positive book equity only (French's convention). Firms
  without it hold 0-6% of a decile's market equity, so the two differ little,
  but Kozak's data fits that reading slightly better: with the paper's, the
  average correlation of our log bm spreads with his falls by 0.006, 14
  anomalies reach 0.90 instead of 16 (`age` falls to 0.87 and `betaarb` to 0.898), and our
  deciles' bm runs a median 0.93x his instead of 0.95x. Returns do not change.
  Neither reading explains the bm gap in section 7.

## 4. The paper and doc are silent; set from Kozak's data

- **Long and short legs** of all 50 anomalies: built both ways; the direction
  whose long-short return correlates positively with Kozak's is kept
  (`long_leg` in `data_manual/anomaly_map.csv`).
- **F-score** (`fscore`): a binary sort, scores of 6 or more against the rest.
  Kozak's share of firms in p10 drifts over time, so no fixed cut reproduces
  it (best: 0.82).
- **Cash flow duration** (`dur`): the doc names the method (AR(1) forecasts of
  ROE and book equity growth, constant discount rate) but gives no numbers; we
  use Dechow, Sloan and Soliman's (2004). Correlation 0.61.
- **Industry momentum-reversal** (`indmomrev`): the reversal rank enters with
  its sign flipped (0.83 against 0.49).
- **Composite issuance** (`ciss`): the doc's return window, t-60 to t-13, is
  one month longer than the market-equity window; we keep it as written, and
  Kozak's data agrees (0.996 against 0.868).

## 5. Data

- Today's CRSP (CIZ format) and Compustat, not the vintages of around 2018 the
  paper used; restated and backfilled data cause differences that cannot be
  removed.

## 6. Analysis choices inferred from the data

### Predictor timing: one more month of lag

- **Paper:** predicts the month t+1 return with "bm_t" (Section 2.3) and
  does not say how a bm is dated relative to the portfolio's return.
- **Data:** in both Kozak's deciles and ours, the bm in month m's row is
  measured when the month-m portfolio is formed, at the end of m-1
  (`portfolios.py`; section 1 above). So the bm in the same row is already
  known before the row's return.
- **We:** predict the return of month m with the bm of month m-1, one
  month more than needed (`preprocessing.PREDICTOR_LAG`). The lag is
  applied to the raw bm series on their full history, so the 1974-01
  return uses the 1973-12 bm and all 528 months are kept.
- **Why:** only this reproduces the paper's Table 2. On Kozak's deciles,
  with `preprocessing.preprocess` and nothing changed but the lag (our
  market, 528 months):

  | | Paper | Same-row bm | Previous-row bm |
  |---|---|---|---|
  | MKT Newey-West t | 1.24 | 1.01 | 1.21 |
  | MKT OOS R2 (%) | 1.00 | 0.67 | 1.00 |
  | PC1 Newey-West t | 4.31 | 3.58 | 4.34 |
  | PC1 OOS R2 (%) | 4.82 | 2.54 | 4.94 |
  | PC3 Newey-West t | 2.01 | 1.54 | 2.02 |
  | PC4 Newey-West t | 3.74 | 3.01 | 4.21 |

  PC2 and PC5 move little either way (PC2 t 2.07 and 1.65, paper 1.81).
  The prototype (`scratch/table2_check.py`, CRSP index market, 1974-01
  dropped under the lag) gives the same picture.
- **Status:** inferred from the data, not stated in the paper or seen in
  Kozak's code. It costs the forecasts one month of information, so it
  cannot create look-ahead.

## 7. Differences we cannot yet explain

- **Book-to-market spreads.** 20 anomalies match Kozak's returns but not his
  log bm spreads. For value, our decile-1 (growth) bm in July is 0.99x Ken
  French's at the median and Kozak's is 1.18x. Not explained by book-equity
  timing (annual, quarterly, updated monthly), the aggregation of stock bm
  (sums, equal weights, stale ME) or the denominator (section 3).
- **6-month momentum** (`mom`) correlates 0.955 with Kozak's, but its mean
  long-short return is 0.46% a month against his 0.11%, with 1.36x his firms;
  12-month momentum matches almost exactly (0.999).
- The remaining weak matches (`dur`, `shortint`, `gltnoa`, `indmom`, `cfp`,
  `sue`) are listed with what was tried in `compare_kozak.KNOWN_FAILURES`.
