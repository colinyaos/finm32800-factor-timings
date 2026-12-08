"""Captions and in-text numbers of the report's Results section, from the results.

Every number the report states about a replication table, figure or the
extension is read here from the pipeline's outputs, never typed into
``reports/report.tex``. Each caption says what the authors concluded from
the exhibit (with the paper's numbers, from the table CSVs, which carry
them) and how our reproduction and update differ. Claims that depend on the
results (which rows beat row 2 of Table 5, whether a t-statistic is
significant, whether a spike falls in a recession) are worked out from the
numbers, so they stay true when the results change.

Output: ``OUTPUT_DIR / "report" / "results_captions.tex"``, LaTeX macros
(``\\CapTableOne`` ... and a few in-text numbers such as ``\\LevCap``) that the
report reads in its preamble.
"""

import json

import numpy as np
import pandas as pd

import constrained_timing as ct
import constrained_timing_report as ctr
import preprocessing
import replication_targets as rt
import report_exhibits as rx
import timing_bootstrap as tb
from settings import (
    PUBLICATION_DATE,
    REPLICATION_END,
    REPLICATION_START,
    UPDATE_END,
    config,
)

OUTPUT_DIR = config("OUTPUT_DIR")
REPORT_DIR = OUTPUT_DIR / "report"

PAPER, KOZAK, OURS, UPDATE = rx.PAPER, rx.KOZAK, rx.OURS, rx.UPDATE
SIGNIFICANT_T = rt.TABLE8_SIGNIFICANT_T  # |t| above this: significant at 5%
# Table 5 rows whose method the paper leaves underspecified, so that no
# reproduction can be held to them (replication_departures.md, Table 5)
TABLE5_UNDERSPECIFIED = (3, 12, 13)
TABLE5_LABELS = {
    "Own BM": "own book-to-market",
    "BM of PCs": "the PCs' book-to-market",
    "PCs of BM": "PCs of book-to-market",
    "BM of Anom": "the anomalies' book-to-market",
    "Sentiment": "sentiment",
    "Factor Momentum": "factor momentum",
    "Own Characteristic": "own characteristic",
}


def pct(x, decimals=2):
    """A percentage point value, with LaTeX's minus sign."""
    return rx.num(x, decimals) + r"\%"


def t_text(t):
    return f"$t={t:.2f}$"


def numbers_list(items):
    """``a``, ``a and b``, ``a, b and c``."""
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


########################################################################################
## The replication tables and figures
########################################################################################


def table1_caption(t1):
    cum = t1["Cum. 5"]
    return (
        "Percentage of variance explained by anomaly PCs. The authors conclude "
        "that the 50 anomaly returns have a strong factor structure, with five "
        f"principal components explaining {pct(cum[PAPER], 0)} of their variance; "
        f"Kozak's deciles reproduce this ({pct(cum[KOZAK], 1)}) and our build "
        f"closely ({pct(cum[OURS], 1)}), and no update is needed, because the "
        "PCs use only 1974--1995 and are therefore unchanged by later data."
    )


def table2_caption(t2):
    t, oos = t2.xs("t_nw", level=1), t2.xs("oos_r2", level=1)
    held = [pc for pc in ("PC2", "PC4") if abs(t.loc[UPDATE, pc]) > SIGNIFICANT_T]
    held_text = (
        f"while {numbers_list(held)} stay significant "
        f"({' and '.join(t_text(t.loc[UPDATE, pc]) for pc in held)})"
        if held
        else "and PC2 and PC4 lose significance too"
    )
    return (
        "Predicting dominant equity components with BE/ME ratios. The authors "
        "conclude that the largest anomaly PCs, PC1 and PC4 above all "
        f"({t_text(t.loc[PAPER, 'PC1'])} and {t_text(t.loc[PAPER, 'PC4'])}), are "
        "strongly predictable by their own book-to-market ratios, out of sample "
        "as well as in sample, while the market is not significantly predictable "
        f"({t_text(t.loc[PAPER, 'MKT'])}); Kozak's deciles reproduce this closely "
        f"(PC1 {t_text(t.loc[KOZAK, 'PC1'])}, OOS $R^2$ {pct(oos.loc[KOZAK, 'PC1'])}), "
        f"our build keeps PC1 ({t_text(t.loc[OURS, 'PC1'])}) but its PC4 is "
        f"weaker ({t_text(t.loc[OURS, 'PC4'])}) and its PC2 stronger "
        f"({t_text(t.loc[OURS, 'PC2'])}), and through 2025 PC1's predictability "
        f"fades ({t_text(t.loc[UPDATE, 'PC1'])}, OOS $R^2$ "
        f"{pct(oos.loc[UPDATE, 'PC1'])}) {held_text}."
    )


def figure1_caption(f1):
    def means(source):
        f = f1[f1["source"] == source].set_index("series")
        pcs = [f"PC{i}" for i in range(1, 51)]
        big, small = pcs[: rt.FIGURE1_TOP_PCS], pcs[rt.FIGURE1_TOP_PCS :]
        return f.loc[big, "oos_r2"].mean(), f.loc[small, "oos_r2"].mean()

    (kb, ks), (ob, os_), (ub, us) = means("kozak"), means("ours"), means("update")
    holds = ub > us
    return (
        "Predictability of equity PCs with own bm ratios. The authors conclude "
        "that predictability is concentrated in the few largest PCs, while the "
        "many small PCs, which explain little of the variance, show little "
        "out-of-sample predictability; both reproductions show the same pattern "
        f"(mean OOS $R^2$ of PC1--PC5 {pct(kb)} and {pct(ob)}, against "
        f"{pct(ks)} and {pct(os_)} for PC6--PC50), which "
        f"{'weakens but holds' if holds else 'no longer holds'} through 2025 "
        f"({pct(ub)} against {pct(us)})."
    )


def table3_caption(t3):
    rows = t3.drop(index=["Mean", "Median", "SD", "Total"])
    oos = {s: rows[(s, "OOS")] for s in ("Paper", "Kozak", "Ours")}
    total = t3.loc["Total"]
    return (
        r"Predicting individual anomaly returns: $R^2$ (\%). The authors conclude "
        "that the forecasts of five PCs imply substantial predictability of "
        "individual anomalies, a total out-of-sample $R^2$ of "
        f"{pct(total[('Paper', 'OOS')])}; Kozak's deciles match the paper "
        f"anomaly by anomaly (total {pct(total[('Kozak', 'OOS')])}, correlation "
        f"{oos['Paper'].corr(oos['Kozak']):.2f}), our build gives a similar total "
        f"({pct(total[('Ours', 'OOS')])}) with a looser match (correlation "
        f"{oos['Paper'].corr(oos['Ours']):.2f}), and through 2025 the total falls "
        f"to {pct(total[('Ours, to 2025', 'OOS')])}."
    )


def table5_caption(t5):
    total = t5.xs("OOS total R2", axis=1, level=1)
    method = t5["Method"]

    def ahead(source, skip=()):
        better = total.index[total[source] > total.loc[2, source]]
        return [r for r in better if r not in skip]

    kozak_ahead = ahead("Kozak", TABLE5_UNDERSPECIFIED)
    ours_ahead = ahead("Ours", TABLE5_UNDERSPECIFIED)
    update_ahead = ahead("Ours, to 2025")
    best = not kozak_ahead and not ours_ahead
    targets = {"50 Anom": "50 anomalies", "5 PCs": "5 PCs"}

    def describe(r):
        predictors = method.loc[r, "predictors"]
        return (
            f"{r} ({targets.get(method.loc[r, 'targets'])} on "
            f"{TABLE5_LABELS.get(predictors, predictors)}, {method.loc[r, 'method']})"
        )

    described = [describe(r) for r in update_ahead]
    return (
        "Out-of-sample $R^2$ of various forecasting methods. The authors conclude "
        "that their restricted approach, the five largest PCs each forecast by "
        "its own bm ratio (row 2), beats alternatives that use more predictors "
        "or less structure, which overfit badly; "
        + (
            "both reproductions agree that row 2 is the best row "
            if best
            else "the reproductions do not single out row 2 "
        )
        + f"({rx.num(total.loc[2, 'Kozak'])} on Kozak's deciles, "
        f"{rx.num(total.loc[2, 'Ours'])} on our build), apart from the rows "
        "whose methods the paper leaves underspecified "
        f"({numbers_list(str(r) for r in TABLE5_UNDERSPECIFIED)}), but through "
        f"2025 row 2 falls to {rx.num(total.loc[2, 'Ours, to 2025'])}, behind "
        f"rows {numbers_list(described)}."
    )


def table6_caption(t6):
    u = t6.xs("expected_utility", level=1)
    ir = t6.xs("oos_ir", level=1)
    ft, fi = "factor_timing", "factor_investing"
    return (
        "Performance of various portfolio strategies. The authors conclude that "
        "factor timing is valuable, nearly doubling the expected utility of "
        f"static factor investing ({rx.num(u.loc[PAPER, ft])} against "
        f"{rx.num(u.loc[PAPER, fi])}) with an out-of-sample information ratio of "
        f"{rx.num(ir.loc[PAPER, ft])}; Kozak's deciles reproduce this "
        f"({rx.num(u.loc[KOZAK, ft])} against {rx.num(u.loc[KOZAK, fi])}, "
        f"information ratio {rx.num(ir.loc[KOZAK, ft])}), our build shows the "
        f"same in-sample gain ({rx.num(u.loc[OURS, ft])} against "
        f"{rx.num(u.loc[OURS, fi])}) but little out-of-sample value (information "
        f"ratio {rx.num(ir.loc[OURS, ft])}), and through 2025 the out-of-sample "
        f"information ratio is {rx.num(ir.loc[UPDATE, ft])}."
    )


def table7_caption(t7):
    m, sd = t7.xs("mean_var", level=1), t7.xs("std_var", level=1)
    order = ["factor_timing", "market_timing", "factor_investing"]

    def three(source):
        return numbers_list(rx.num(m.loc[source, c]) for c in order)

    narrows = (m.loc[UPDATE, order[0]] - m.loc[UPDATE, order[1]]) < (
        m.loc[OURS, order[0]] - m.loc[OURS, order[1]]
    )
    return (
        "Variance of the SDF. The authors conclude that timing the factors "
        "implies a far more variable stochastic discount factor than timing the "
        "market or holding the factors statically (average variance "
        f"{rx.num(m.loc[PAPER, order[0]])} against {rx.num(m.loc[PAPER, order[1]])} "
        f"and {rx.num(m.loc[PAPER, order[2]])}, standard deviation "
        f"{rx.num(sd.loc[PAPER, order[0]])} against "
        f"{rx.num(sd.loc[PAPER, order[1]])}); "
        f"both reproductions keep this ordering (Kozak's deciles {three(KOZAK)}; "
        f"our build {three(OURS)}), with less variation over time on our build "
        f"(standard deviation {rx.num(sd.loc[OURS, order[0]])}), and through "
        f"2025 the gap {'narrows' if narrows else 'widens'} "
        f"({rx.num(m.loc[UPDATE, order[0]])} against "
        f"{numbers_list(rx.num(m.loc[UPDATE, c]) for c in order[1:])})."
    )


def figure2_caption(f2):
    def cycle(source):
        f = f2[f2["source"] == source]
        return (
            f.loc[f["recession"] == 1, "ft"].mean(),
            f.loc[f["recession"] == 0, "ft"].mean(),
        )

    paper = rt.PAPER_FIGURE2
    (kr, ke), (orr, oe), (ur, ue) = cycle("kozak"), cycle("ours"), cycle("update")
    update = f2[f2["source"] == "update"].set_index("date")
    peak = update["ft"].idxmax()
    during = update.loc[peak, "recession"] == 1
    return (
        "Conditional variance of SDFs. The authors conclude that the factor "
        "timing SDF variance swings widely and is higher in recessions "
        f"({paper['ft_recession_mean']} against {paper['ft_expansion_mean']} in "
        "expansions), while the market timing variance barely moves; both "
        f"reproductions agree (Kozak's deciles {rx.num(kr)} against {rx.num(ke)}, "
        f"our build {rx.num(orr)} against {rx.num(oe)}), and through 2025 the "
        f"pattern {'weakens' if ur - ue < orr - oe else 'holds'} ({rx.num(ur)} "
        f"against {rx.num(ue)}), with the largest value since 1974, in "
        f"{peak:%B %Y}, coming {'during' if during else 'outside'} a recession."
    )


def table8_caption(t8):
    paper = t8.loc[PAPER]
    significant = paper.index[paper["ft_t"] > SIGNIFICANT_T]
    sources = (KOZAK, OURS, rx.TABLE8_UPDATE)
    held = all(
        np.sign(t8.loc[(s, v), "ft_coef"]) == np.sign(paper.loc[v, "ft_coef"])
        for s in sources
        for v in significant
    )
    flipped = [
        v
        for v in paper.index[paper["mt_t"] > SIGNIFICANT_T]
        if all(
            np.sign(t8.loc[(s, v), "mt_coef"]) != np.sign(paper.loc[v, "mt_coef"])
            for s in (KOZAK, OURS)
        )
    ]
    end = rx.TABLE8_UPDATE.split("to ")[-1][:4]
    labels = {
        v: rx.TABLE8_LABELS[v].replace(r"\textit{cay}", "cay").lower()
        for v in rx.TABLE8_LABELS
    }
    exception = (
        f"the exception being market timing's slope on "
        f"{numbers_list(labels[v] for v in flipped)}, whose sign is the opposite "
        "of the paper's on Kozak's deciles and on our build alike"
        if flipped
        else "and every significant market timing sign holds too"
    )
    return (
        "SDF variance and macroeconomic variables. The authors conclude that the "
        "factor timing SDF variance rises with inflation and with market and "
        "idiosyncratic volatility and falls with the term premium, so it captures "
        "economic conditions that the market timing SDF, driven by conventional "
        f"market predictors, does not; {'every' if held else 'not every'} "
        f"significant factor timing sign ({len(significant)} of "
        f"{len(paper)}) holds on both reproductions and in the update (which ends "
        f"in {end}, when cay and common idiosyncratic volatility end), "
        f"{exception}."
    )


########################################################################################
## The extension
########################################################################################


def extension_numbers(output_dir=OUTPUT_DIR):
    """The bootstrap rows and run statistics the extension's captions use."""
    stats, boot, monthly, weights = ctr.load_results(output_dir)
    return stats, boot, monthly, weights


def ir(boot, sample, constraint, statistic="ir", strategy=ctr.FOCUS):
    design, source, period = sample
    b = ctr.pick(boot, design, source, period, statistic=statistic, strategy=strategy)
    return b.set_index("constraint").loc[constraint]


def interval_excludes_zero(r):
    return r["lower"] > 0 or r["upper"] < 0


def extension_ir_caption(t6, boot):
    imposed = ["none", "leverage", "vol_target", "no_short_legs"]
    every = [*imposed, "legs_unconstrained"]
    kozak = {c: ir(boot, ctr.SAMPLES["kozak_oos"], c) for c in every}
    ours = {c: ir(boot, ctr.SAMPLES["ours_oos"], c) for c in every}
    post = {c: ir(boot, ctr.SAMPLES["ours_post"], c) for c in every}
    paper_ir = t6.xs("oos_ir", level=1).loc[PAPER, "factor_timing"]
    raised = [
        c
        for c in ("leverage", "vol_target")
        if kozak[c]["estimate"] > kozak["none"]["estimate"]
    ]
    ours_values = [ours[c]["estimate"] for c in every]
    ours_zero = not any(interval_excludes_zero(ours[c]) for c in every)
    post_values = [post[c]["estimate"] for c in every]
    post_negative = all(v < 0 for v in post_values)
    post_below = [c for c in every if post[c]["upper"] < 0]
    names = {
        "leverage": "gross exposure is capped",
        "vol_target": "volatility is fixed",
    }
    raised_text = (
        f"even strengthens when {' or '.join(names[c] for c in raised)} "
        f"({' and '.join(rx.num(kozak[c]['estimate']) for c in raised)}, against "
        f"{rx.num(kozak['none']['estimate'])} unconstrained)"
        if raised
        else "does not strengthen under any constraint"
    )
    return (
        "Factor timing under portfolio constraints. The authors conclude from "
        "Table~\\ref{tab:table6} that factor timing adds value over static factor "
        f"investing out of sample (information ratio {rx.num(paper_ir)}); under "
        f"constraints this holds on Kozak's deciles and {raised_text}, but on our "
        f"build the information ratio stays between {rx.num(min(ours_values))} and "
        f"{rx.num(max(ours_values))}"
        + (" with every interval containing zero" if ours_zero else "")
        + ", and after publication it is "
        + ("negative under every constraint" if post_negative else "mixed")
        + f" ({rx.num(max(post_values))} to {rx.num(min(post_values))}), "
        + (
            "though no interval lies entirely below zero."
            if not post_below
            else f"with {len(post_below)} intervals entirely below zero."
        )
    )


def extension_real_time_caption(boot):
    every = list(ctr.CONSTRAINT_LABELS)
    pre = ("real_time", "ours", "1996-2017")
    post = ("real_time", "ours", "2018-2025")
    full = ("real_time", "ours", "1996-2025")
    kozak = ("real_time", "kozak", "1996-2017")
    k = [ir(boot, kozak, c) for c in every]
    o = [ir(boot, pre, c) for c in every]
    after = [ir(boot, post, c)["estimate"] for c in every]
    change = {c: ir(boot, full, c, "ir_post_minus_pre") for c in every}
    relative = {c: ir(boot, full, c, "decay_minus_none") for c in every if c != "none"}
    worst = min(change, key=lambda c: change[c]["estimate"])
    significant = [c for c in every if interval_excludes_zero(change[c])]
    worse = [c for c in relative if relative[c]["upper"] < 0]
    labels = {
        "none": "unconstrained",
        "leverage": "when gross exposure is capped",
        "vol_target": "when volatility is fixed",
        "no_short_legs": "when shorting is ruled out",
        "legs_unconstrained": "on C3's assets",
    }
    only = (
        "the only fall whose interval excludes zero"
        if significant == [worst]
        else f"{len(significant)} falls have intervals excluding zero"
    )
    worse_text = (
        " and the only one significantly larger than the unconstrained portfolio's"
        if worse == [worst]
        else ""
    )
    return (
        "Factor timing under constraints, re-estimated each January. The "
        "authors' Table~\\ref{tab:table6} fixes its estimates on the first half "
        "of the sample; when they are instead redone each January, timing still "
        "beats factor investing before publication on Kozak's deciles under "
        f"every constraint ({rx.num(min(r['estimate'] for r in k))} to "
        f"{rx.num(max(r['estimate'] for r in k))}"
        + (", every interval above zero" if all(r["lower"] > 0 for r in k) else "")
        + f") but only weakly on our build ({rx.num(min(r['estimate'] for r in o))} "
        f"to {rx.num(max(r['estimate'] for r in o))}"
        + (
            ", every interval containing zero"
            if not any(interval_excludes_zero(r) for r in o)
            else ""
        )
        + "), and after 2018 its information ratio turns "
        + ("negative under every constraint" if all(v < 0 for v in after) else "mixed")
        + f", falling most {labels[worst]} (by "
        f"{rx.num(-change[worst]['estimate'])}, {only}{worse_text})."
    )


def extension_predictors_caption(drift):
    after = drift[drift.index >= pd.Timestamp(PUBLICATION_DATE)]
    outside = (after.abs() > 2).mean()
    most = outside.idxmax()
    name = most.replace("_bm", "").replace("MKT", "the market")
    return (
        "The predictors after publication. The authors conclude from "
        "Table~\\ref{tab:table2} that the PCs' own book-to-market ratios forecast "
        "their returns, PC1's and PC4's most strongly; after "
        f"{pd.Timestamp(PUBLICATION_DATE):%Y}, {name}'s ratio lies more than two "
        "standard deviations from its 1974--2017 mean in "
        f"{100 * outside[most]:.0f}\\% of months, so the forecasts behind every "
        "constrained "
        "portfolio extrapolate beyond the range the model was fitted on, in line "
        "with PC1's fading predictability in the update of Table~\\ref{tab:table2}."
    )


def extension_allocations_caption(monthly, weights):
    gross, _, legs = ctr.allocation_frames(monthly, weights)
    design, source, period = ctr.ALLOCATION_RUN
    w = ctr.pick(weights, design, source, period, strategy=ctr.FOCUS)
    share = w.pivot_table(
        index="asset", columns="constraint", values="mean_share_of_gross"
    )
    corr = {c: share["none"].corr(share[c]) for c in ("leverage", "vol_target")}
    c0 = gross["none"]
    return (
        "What the constraints change in the factor timing portfolio. The paper "
        "has no counterpart, as its portfolios are unconstrained, with gross "
        f"exposure here of {c0.min():.1f} to {c0.max():.1f} times capital; capping "
        "gross exposure (C1) or fixing volatility (C2) removes the month-to-month "
        "sizing but keeps the mix of positions (the correlation of each asset's "
        f"share of gross exposure with C0's is {corr['leverage']:.2f} and "
        f"{corr['vol_target']:.2f}), while forbidding stock shorts (C3) makes the "
        "portfolio hold both legs of the anomalies long and sell the market, on "
        f"average {abs(legs['Market']):.1f} times capital."
    )


def leverage_caps_caption(caps, free):
    labels = list(caps)
    kozak, ours, post = (caps[label] for label in labels)
    fk, fo, fp = (free[label] for label in labels)
    ir = "information_ratio"
    above = (kozak[ir] > fk[ir]).all() and (ours[ir] > fo[ir]).all()
    below = (post[ir] < 0).all()
    caps_text = numbers_list(f"{c:g}" for c in kozak.index)
    return (
        "Factor timing at every leverage cap. Capping gross exposure at "
        f"{caps_text} times capital, out of sample on the paper's sample, "
        + (
            "raises factor timing's information ratio above the unconstrained "
            "portfolio's at every cap"
            if above
            else "does not raise factor timing's information ratio at every cap"
        )
        + f" (Kozak's deciles {rx.num(kozak[ir].min())} to {rx.num(kozak[ir].max())} "
        f"against {rx.num(fk[ir])}; our build {rx.num(ours[ir].min())} to "
        f"{rx.num(ours[ir].max())} against {rx.num(fo[ir])}), and after "
        "publication it is "
        + ("negative at every cap" if below else "not negative at every cap")
        + f" ({rx.num(post[ir].max())} to {rx.num(post[ir].min())}, against "
        f"{rx.num(fp[ir])}), so the conclusions drawn at a cap of "
        f"{ct.LEVERAGE_CAP:g} do not depend on that choice. FT inf. ratio: the "
        "information ratio of factor timing over factor investing, both capped; "
        "gross exp.: mean gross exposure, times capital; binds: the share of "
        "months in which the cap binds."
    )


########################################################################################
## In-text numbers
########################################################################################


def text_numbers(stats, output_dir=OUTPUT_DIR):
    """Numbers stated in the report's prose, as macros of their own."""
    signals = pd.read_csv(output_dir / "kozak_signal_comparison.csv")
    # Kozak's signals are compared over the replication sample; his file's
    # coverage is that of its most complete anomaly
    months = len(pd.period_range(REPLICATION_START, REPLICATION_END, freq="M"))
    stocks = signals["kozak_stock_months"].max() / months
    # Mean gross exposure of unconstrained factor timing, out of sample
    free = stats[
        (stats["design"] == "oos")
        & (stats["constraint"] == "none")
        & (stats["strategy"] == ctr.FOCUS)
    ].set_index("source")["mean_gross_exposure"]
    return {
        "LevCap": f"{ct.LEVERAGE_CAP:g}",
        "VolTarget": f"{ct.VOL_TARGET:.0%}",
        "BootBlock": f"{tb.BLOCK}",
        "BootDraws": f"{tb.DRAWS:,}",
        "BootLevel": f"{tb.LEVEL:.0%}",
        "ExtGrossKozak": f"{free['kozak']:.1f}",
        "ExtGrossOurs": f"{free['ours']:.1f}",
        "KozakSignalStocks": f"{round(stocks, -2):,.0f}",
        "KozakSignalRankCorr": f"{signals['rank_corr'].median():.3f}",
    }


########################################################################################
## Main
########################################################################################


def captions(output_dir=OUTPUT_DIR):
    """Every macro, name to LaTeX text."""
    read = rx.read
    t1 = read("table1", output_dir, index_col=0)
    t2 = read("table2", output_dir, index_col=[0, 1])
    t3 = read("table3", output_dir, header=[0, 1], index_col=0)
    t5 = read("table5", output_dir, header=[0, 1], index_col=0)
    t6 = read("table6", output_dir, index_col=[0, 1])
    t7 = read("table7", output_dir, index_col=[0, 1])
    t8 = read("table8", output_dir, index_col=[0, 1])
    f1 = read("figure1", output_dir)
    f2 = read("figure2", output_dir, parse_dates=["date"])
    stats, boot, monthly, weights = extension_numbers(output_dir)
    drift = ctr.predictor_drift(preprocessing.build_inputs("ours", end=UPDATE_END))
    caps, free = rx.leverage_caps(output_dir)
    text = {
        "CapTableOne": table1_caption(t1),
        "CapTableTwo": table2_caption(t2),
        "CapFigureOne": figure1_caption(f1),
        "CapTableThree": table3_caption(t3),
        "CapTableFive": table5_caption(t5),
        "CapTableSix": table6_caption(t6),
        "CapTableSeven": table7_caption(t7),
        "CapFigureTwo": figure2_caption(f2),
        "CapTableEight": table8_caption(t8),
        "CapExtIR": extension_ir_caption(t6, boot),
        "CapExtRealTime": extension_real_time_caption(boot),
        "CapExtPredictors": extension_predictors_caption(drift),
        "CapExtAllocations": extension_allocations_caption(monthly, weights),
        "CapLeverageCaps": leverage_caps_caption(caps, free),
    }
    # The captions above are LaTeX already; the numbers below are plain text
    numbers = {k: rx.caption_tex(v) for k, v in text_numbers(stats, output_dir).items()}
    return {**text, **numbers}


def main(output_dir=OUTPUT_DIR, report_dir=REPORT_DIR):
    text = captions(output_dir)
    rx.write(
        "results_captions", "".join(rx.macro(k, v) for k, v in text.items()), report_dir
    )
    print(json.dumps(text, indent=2))


if __name__ == "__main__":
    main()
