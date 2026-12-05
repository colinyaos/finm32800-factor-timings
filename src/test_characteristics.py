"""Unit tests for ``characteristics.py`` on small hand-made panels (no data needed)."""

import numpy as np
import pandas as pd
import pytest

import characteristics


def monthly_panel(permno, start, values, column="me"):
    months = pd.date_range(start, periods=len(values), freq="MS")
    return pd.DataFrame({"permno": permno, "month": months, column: values})


def test_lagged_is_nan_across_a_gap():
    panel = monthly_panel(1, "2000-01-01", [1.0, 2.0, 3.0, 4.0], column="ret")
    panel = panel.drop(index=2).reset_index(drop=True)  # March is missing
    lag1 = characteristics.lagged(panel, "ret", 1)
    # January has no history; February sees January; April's previous row is
    # February, two months back, so it gets NaN rather than a stale value
    assert np.isnan(lag1.iloc[0])
    assert lag1.iloc[1] == 1.0
    assert np.isnan(lag1.iloc[2])


def test_lagged_keeps_permnos_apart():
    panel = pd.concat(
        [
            monthly_panel(1, "2000-01-01", [1.0, 2.0], column="ret"),
            monthly_panel(2, "2000-01-01", [10.0, 20.0], column="ret"),
        ],
        ignore_index=True,
    )
    lag1 = characteristics.lagged(panel, "ret", 1)
    assert np.isnan(lag1.iloc[0]) and np.isnan(lag1.iloc[2])
    assert lag1.iloc[1] == 1.0 and lag1.iloc[3] == 10.0


def test_june_and_december_market_equity():
    # ME equals the month number of 2000 and 2001, plus 100 in 2001
    me = [m for m in range(1, 13)] + [100 + m for m in range(1, 13)]
    panel = monthly_panel(1, "2000-01-01", np.array(me, dtype=float))
    june = characteristics.me_june(panel)
    december = characteristics.me_december(panel)
    by_month = dict(zip(panel["month"].dt.strftime("%Y-%m"), zip(june, december)))
    # July 2000 to June 2001: June 2000 ME (6) and December 1999 ME (missing)
    assert by_month["2000-07"][0] == 6.0 and np.isnan(by_month["2000-07"][1])
    assert by_month["2001-06"][0] == 6.0
    # July 2001 to June 2002: June 2001 ME (106) and December 2000 ME (12)
    assert by_month["2001-07"] == (106.0, 12.0)
    assert by_month["2001-12"] == (106.0, 12.0)


def test_value_divides_book_equity_by_december_me():
    me = np.r_[np.full(12, 4.0), np.full(12, 9.0)]
    panel = monthly_panel(1, "2000-01-01", me).assign(be=2.0)
    value = characteristics.value(panel)
    july_2001 = panel.index[panel["month"] == "2001-07-01"][0]
    assert value.iloc[july_2001] == pytest.approx(2.0 / 4.0)


def test_momentum_compounds_months_t7_to_t2():
    returns = [0.10, -0.05, 0.02, 0.03, 0.01, 0.04, 0.50, 0.99]
    panel = monthly_panel(1, "2000-01-01", returns, column="ret")
    mom = characteristics.momentum(panel)
    # In month 8 (index 7): months 1-6 (t-7..t-2); month 7 (t-1) is skipped
    expected = np.prod([1 + r for r in returns[:6]]) - 1
    assert mom.iloc[7] == pytest.approx(expected)
    assert mom.iloc[:7].isna().all()  # fewer than 7 months of history


def test_momentum_needs_every_month_of_the_window():
    returns = [0.10, np.nan, 0.02, 0.03, 0.01, 0.04, 0.50, 0.99]
    panel = monthly_panel(1, "2000-01-01", returns, column="ret")
    assert np.isnan(characteristics.momentum(panel).iloc[7])


def test_long_leg_signs_the_characteristic():
    anomaly_map = pd.DataFrame(
        {"kozak_name": ["size", "value", "mom"], "long_leg": ["low", "high", "check"]}
    )
    panel = monthly_panel(1, "2000-01-01", np.arange(1.0, 25.0)).assign(be=1.0)
    size = characteristics.sorting_characteristic(panel, "size", anomaly_map)
    assert (size.dropna() < 0).all()  # small firms get the largest values
    with pytest.raises(ValueError):
        characteristics.long_leg("mom", anomaly_map)


def test_every_registered_anomaly_has_a_settled_long_leg():
    for anomaly in characteristics.ANOMALIES:
        assert characteristics.long_leg(anomaly) in ("high", "low")


def test_is_financial():
    panel = pd.DataFrame({"siccd": [5999, 6000, 6500, 6999, 7000, np.nan]})
    assert characteristics.is_financial(panel).tolist() == [
        False,
        True,
        True,
        True,
        False,
        False,
    ]


########################################################################################
## Annual accounting characteristics
########################################################################################

ANNUAL_ITEMS = [
    "seq", "ceq", "pstk", "pstkrv", "pstkl", "at", "lt", "txditc", "revt", "cogs",
    "ib", "oancf", "dltt", "act", "lct", "sstk", "prstkc", "dltis", "che", "dlc",
    "txp", "dp", "sale", "mib", "ppegt", "invt", "capx", "ppent", "rect", "aco",
    "intan", "ao", "ap", "lco", "lo", "be",
]  # fmt: skip


def annual_records(fyears, **items):
    """One gvkey's records for ``fyears``; every item is 1.0 unless given."""
    n = len(fyears)
    df = pd.DataFrame(
        {
            "gvkey": "001",
            "fyear": fyears,
            "datadate": pd.to_datetime([f"{y}-12-31" for y in fyears]),
        }
    )
    for item in ANNUAL_ITEMS:
        df[item] = np.broadcast_to(items.get(item, 1.0), n).astype(float)
    return df


def test_ratio_needs_a_positive_denominator():
    out = characteristics.ratio(pd.Series([1.0, 1.0, 1.0]), pd.Series([2.0, 0.0, -1.0]))
    assert out.iloc[0] == 0.5 and out.iloc[1:].isna().all()


def test_prior_year_skips_a_missing_fiscal_year():
    records = annual_records([2000, 2001, 2003], at=[10.0, 20.0, 40.0])
    previous = characteristics.prior_year(records, 1)
    assert np.isnan(previous["at"].iloc[0])
    assert previous["at"].iloc[1] == 10.0
    assert np.isnan(previous["at"].iloc[2])  # 2002 is missing: no stale value
    assert characteristics.prior_year(records, 2)["at"].iloc[2] != 20.0


def test_growth_and_investment():
    records = annual_records(
        [2000, 2001], at=[100.0, 120.0], ppegt=[50.0, 60.0], invt=[10.0, 15.0]
    )
    chars = characteristics.annual_characteristics(records).iloc[1]
    assert chars["acc_growth"] == pytest.approx(1.2)
    assert chars["acc_inv"] == pytest.approx((10.0 + 5.0) / 100.0)


def test_accruals_follow_the_doc():
    records = annual_records(
        [2000, 2001],
        act=[50.0, 60.0],  # +10
        che=[5.0, 7.0],  # +2
        lct=[30.0, 34.0],  # +4
        dlc=[3.0, 4.0],  # +1
        txp=[1.0, np.nan],  # missing counts as 0: -1
        dp=[2.0, 3.0],  # +1
        at=[100.0, 140.0],
    )
    chars = characteristics.annual_characteristics(records).iloc[1]
    assert chars["acc_accruals"] == pytest.approx((10 - 2 - 4 + 1 - 1 - 1) / 120.0)


def test_fscore_counts_the_signals():
    # A firm that improves on every signal scores 9; a missing input scores 0
    records = annual_records(
        [2000, 2001, 2002],
        ib=[1.0, 2.0, 4.0],
        at=[100.0, 100.0, 100.0],
        oancf=[5.0, 5.0, 6.0],
        dltt=[20.0, 20.0, 10.0],
        act=[10.0, 10.0, 12.0],
        lct=[10.0, 10.0, 10.0],
        sstk=0.0,
        prstkc=0.0,
        cogs=[50.0, 50.0, 40.0],
        revt=[100.0, 100.0, 110.0],
    )
    chars = characteristics.annual_characteristics(records)
    assert chars["acc_fscore"].iloc[2] == 9
    partial = records.assign(oancf=np.nan)
    assert characteristics.annual_characteristics(partial)["acc_fscore"].iloc[2] == 7


def test_rank_sum_needs_every_component():
    panel = pd.DataFrame({"month": JAN_2000, "permno": [1, 2, 3]})
    a = pd.Series([1.0, 2.0, 3.0])
    b = pd.Series([3.0, np.nan, 1.0])
    out = characteristics.rank_sum(panel, [a, b])
    # Stocks 1 and 3 rank 1/2 and 2/2 on each component, in opposite order
    assert out.iloc[0] == pytest.approx(0.5 + 1.0)
    assert np.isnan(out.iloc[1])
    assert out.iloc[2] == pytest.approx(1.0 + 0.5)


def test_nissa_is_split_adjusted_and_drops_no_change():
    months = pd.date_range("2000-06-01", "2001-07-01", freq="MS")
    panel = pd.DataFrame({"permno": 1, "month": months})
    # A 2-for-1 split in 2001 (shares double, factor halves): no real change
    panel["shrout"] = np.where(panel["month"] >= "2001-01-01", 200.0, 100.0)
    panel["cfacshr"] = np.where(panel["month"] >= "2001-01-01", 0.5, 1.0)
    july_2001 = panel.index[panel["month"] == "2001-07-01"][0]
    assert np.isnan(characteristics.nissa(panel).iloc[july_2001])
    panel.loc[panel["month"] == "2001-06-01", "shrout"] = 220.0  # a real 10% issue
    assert characteristics.nissa(panel).iloc[july_2001] == pytest.approx(1.1)


JAN_2000 = pd.Timestamp("2000-01-01")


########################################################################################
## Price and return characteristics
########################################################################################


def return_panel(returns, permno=1, start="2000-01-01"):
    return monthly_panel(permno, start, np.asarray(returns, dtype=float), "ret")


def test_return_windows_follow_the_doc():
    returns = np.linspace(-0.05, 0.08, 61)
    panel = return_panel(returns)
    last = len(returns) - 1  # month t; returns[last - k] is the return at t-k

    def compounded(first, last_lag):
        window = returns[last - last_lag : last - first + 1]
        return np.prod(1 + window) - 1

    assert characteristics.strev(panel).iloc[last] == pytest.approx(returns[last - 1])
    assert characteristics.mom12(panel).iloc[last] == pytest.approx(compounded(2, 12))
    assert characteristics.momrev(panel).iloc[last] == pytest.approx(compounded(14, 19))
    assert characteristics.lrrev(panel).iloc[last] == pytest.approx(compounded(13, 60))
    assert np.isnan(characteristics.lrrev(panel).iloc[last - 1])  # 59 months back


def test_season_averages_the_same_calendar_month():
    returns = np.zeros(61)
    returns[[0, 12, 24, 36, 48]] = [0.01, 0.02, 0.03, 0.04, 0.05]  # Januaries
    panel = return_panel(returns)
    season = characteristics.season(panel)
    assert season.iloc[60] == pytest.approx(0.03)  # January 2005: five Januaries
    assert season.iloc[12] == pytest.approx(0.01)  # one year is enough (the doc)
    assert np.isnan(season.iloc[11])


def test_ciss_removes_the_part_of_me_growth_due_to_returns():
    returns = np.full(61, 0.01)
    panel = return_panel(returns)
    # ME grows only with returns: no issuance, up to the doc's extra month
    panel["me"] = 100 * np.cumprod(1 + returns)
    no_issue = -np.log(1.01)  # the return of t-60, which the doc's sum includes
    assert characteristics.ciss(panel).iloc[60] == pytest.approx(no_issue)
    # Double the shares from month t-13 on: ciss rises by log 2
    panel.loc[panel.index >= 60 - 13, "me"] *= 2
    ciss = characteristics.ciss(panel).iloc[60]
    assert ciss == pytest.approx(no_issue + np.log(2))


def test_price_volume_and_age():
    panel = return_panel(np.zeros(4)).assign(
        prc=[-10.0, 20.0, 40.0, 80.0],  # a negative CRSP price is a bid-ask midpoint
        vol=[30.0, 60.0, 90.0, 0.0],
        shrout=[100.0, 100.0, 300.0, 300.0],
    )
    assert characteristics.price(panel).iloc[1] == pytest.approx(np.log(10.0))
    assert characteristics.shvol(panel).iloc[3] == pytest.approx(60.0 / 300.0)
    age = characteristics.age(panel)
    assert np.isnan(age.iloc[0]) and age.iloc[3] == pytest.approx(np.log(3.0))


def test_nissm_compares_split_adjusted_shares_a_year_apart():
    panel = return_panel(np.zeros(14)).assign(shrout=100.0, cfacshr=1.0)
    assert np.isnan(characteristics.nissm(panel).iloc[13])  # no change: left out
    # A 2-for-1 split at t-6: no real change; then a 10% buyback at t-1
    panel.loc[7:, ["shrout", "cfacshr"]] = [200.0, 0.5]
    assert np.isnan(characteristics.nissm(panel).iloc[13])
    panel.loc[12, "shrout"] = 180.0
    assert characteristics.nissm(panel).iloc[13] == pytest.approx(1 / 0.9)


FF49_SIC = pd.DataFrame(
    {"sic_low": [100, 2000], "sic_high": [199, 2099], "ff49": [1, 2]}
)


def test_add_ff49_maps_sic_ranges():
    panel = pd.DataFrame({"siccd": [150, 2050, 5000, np.nan]})
    out = characteristics.add_ff49(panel, FF49_SIC)["ff49"]
    assert out.iloc[0] == 1 and out.iloc[1] == 2
    assert out.iloc[2:].isna().all()


def industry_panel():
    """Two industries, two stocks each, 8 months; industry 1 stocks weigh 1:3."""
    frames = []
    for permno, sic, weight, ret in [
        (1, 150, 1.0, 0.04), (2, 150, 3.0, 0.00),
        (3, 2050, 1.0, -0.02), (4, 2050, 1.0, -0.02),
    ]:  # fmt: skip
        frames.append(return_panel(np.full(8, ret), permno).assign(siccd=sic))
        frames[-1]["lag_me"] = weight
    return characteristics.add_ff49(pd.concat(frames, ignore_index=True), FF49_SIC)


def test_industry_momentum_and_relative_reversal():
    panel = industry_panel()
    last = panel["month"] == panel["month"].max()
    # Industry 1 earns 0.04 * 1/4 = 1% a month, industry 2 -2%
    mom = characteristics.indmom(panel)[last]
    assert mom.iloc[0] == pytest.approx(1.01**6 - 1)
    assert mom.iloc[2] == pytest.approx(0.98**6 - 1)
    assert characteristics.indmom(panel)[panel["month"] == "2000-06-01"].isna().all()
    rrev = characteristics.indrrev(panel)[last]
    assert rrev.tolist() == pytest.approx([0.03, -0.01, 0.0, 0.0])


########################################################################################
## Quarterly, short interest and duration
########################################################################################


def quarterly_records(ibq, start="2000-03-31", **items):
    dates = pd.date_range(start, periods=len(ibq), freq="QE")
    df = pd.DataFrame({"gvkey": "001", "datadate": dates, "ibq": ibq})
    for item, values in items.items():
        df[item] = values
    return df


def test_prior_quarter_needs_the_quarter_three_months_back():
    q = quarterly_records([1.0, 2.0, 3.0, 4.0]).drop(index=2).reset_index(drop=True)
    previous = characteristics.prior_quarter(q, ["ibq"])["ibq"]
    assert np.isnan(previous.iloc[0]) and previous.iloc[1] == 1.0
    assert np.isnan(previous.iloc[2])  # the quarter before is missing


def test_sue_scales_the_four_quarter_change_by_its_past_volatility():
    ibq = np.array([1.0, 3.0, 2.0, 4.0, 1.0, 5.0, 2.0, 6.0, 4.0, 7.0, 3.0, 9.0, 12.0])
    sue = characteristics.sue(quarterly_records(ibq))
    # Quarter 12: change 12 - 4 = 8; past changes for quarters 4 to 11
    past = [ibq[k] - ibq[k - 4] for k in range(4, 12)]
    assert sue.iloc[12] == pytest.approx(8.0 / np.std(past, ddof=1))
    assert sue.iloc[:9].isna().all()  # fewer than 6 past changes


def test_quarterly_roe_uses_last_quarters_book_equity():
    q = quarterly_records([1.0, 2.0], beq=[10.0, 50.0], atq=[100.0, 200.0])
    chars = characteristics.quarterly_characteristics(q).iloc[1]
    assert chars["qtr_roe"] == pytest.approx(2.0 / 10.0)
    assert chars["qtr_roa"] == pytest.approx(2.0 / 100.0)


def test_short_interest_keeps_the_current_tables_last_report_of_the_month():
    import build_anomaly_portfolios

    si = pd.DataFrame(
        {
            "gvkey": "001",
            "iid": ["01", "01", "01", "02"],
            "datadate": pd.to_datetime(
                ["2005-03-15", "2005-03-31", "2005-03-31", "2005-03-31"]
            ),
            "shortint": [100.0, 200.0, 250.0, 999.0],
            "source": [
                "comp.sec_shortint",
                "comp.sec_shortint_legacy",
                "comp.sec_shortint",
                "comp.sec_shortint",
            ],
        }
    )
    link = pd.DataFrame(
        {
            "gvkey": "001",
            "permno": [7, 8],
            "liid": ["01", "02"],
            "linktype": ["LC", "LX"],  # the second issue's link is not usable
            "linkprim": ["P", "P"],
            "linkdt": pd.to_datetime(["2000-01-01", "2000-01-01"]),
            "linkenddt": pd.NaT,
        }
    )
    out = build_anomaly_portfolios.short_interest_by_permno(si, link)
    assert out.to_dict("records") == [
        {"permno": 7, "month": pd.Timestamp("2005-03-01"), "shortint_shares": 250.0}
    ]


def test_duration_discounts_forecast_cash_flows_and_a_perpetuity():
    # ROE and growth at their long-run means stay there: CF_t = BE_{t-1} (ROE - g)
    roe, g = characteristics.DUR_ROE_MEAN, characteristics.DUR_GROWTH_MEAN
    r, years = characteristics.DUR_DISCOUNT, characteristics.DUR_YEARS
    pv, pv_t = characteristics.duration_sums(pd.Series([roe]), pd.Series([g]))
    t = np.arange(1, years + 1)
    flows = (roe - g) * (1 + g) ** (t - 1) / (1 + r) ** t
    assert pv.iloc[0] == pytest.approx(flows.sum())
    assert pv_t.iloc[0] == pytest.approx((t * flows).sum())
    panel = pd.DataFrame(
        {"lag_me": [2.0], "acc_dur_pv": pv * 1.0, "acc_dur_pv_t": pv_t * 1.0}
    )
    expected = pv_t.iloc[0] / 2 + (years + (1 + r) / r) * (2 - pv.iloc[0]) / 2
    assert characteristics.dur(panel).iloc[0] == pytest.approx(expected)
