"""Tests for ``pull_macro.py``.

The parsers run offline on sample strings in each source's format. The
data-backed test reads the downloaded files; it is skipped until they exist
(see ``conftest.py``).
"""

import io

import pandas as pd

import pull_macro

FRED_SAMPLE = """observation_date,GS10
1974-01-01,6.99
1974-02-01,.
1974-03-01,7.21
"""

CAY_SAMPLE = """date,c,w,y,cay=c-0.218 a-0.801y+0.441
1952-03-31,9.15,10.96,8.97,0.0151049319
1952-06-30,9.17,10.98,8.98,0.0248372672
"""

CIV_SAMPLE = """date,civ,civinnov
1926-07-31,0.2205,
1926-08-31,0.2202,-0.0003
"""

# The top of Shiller's "Data" sheet, read without a header: title rows, the
# header row ("Date" first), data, then a footnote row
SHILLER_SAMPLE = """,,,,
Stock Market Data,,,,
,Comp.,Dividend,P/E10 or,TR P/E10 or
Date,P,D,CAPE,TR CAPE
1881.01,6.19,0.27,18.47,19.0
1881.1,6.3,0.27,18.9,19.5
1881.11,,,,
,Dec price is Dec 3rd close,,,
"""


def test_parse_fred_csv_drops_missing_values():
    df = pull_macro.parse_fred_csv(FRED_SAMPLE, "gs10")
    assert df.columns.tolist() == ["date", "gs10"]
    assert df["date"].tolist() == [
        pd.Timestamp("1974-01-01"),
        pd.Timestamp("1974-03-01"),
    ]
    assert df["gs10"].tolist() == [6.99, 7.21]


def test_parse_cay_takes_the_last_column_and_dates_the_quarter_end_month():
    df = pull_macro.parse_cay(CAY_SAMPLE)
    assert df["date"].tolist() == [
        pd.Timestamp("1952-03-01"),
        pd.Timestamp("1952-06-01"),
    ]
    assert df["cay"].tolist() == [0.0151049319, 0.0248372672]


def test_parse_civ():
    df = pull_macro.parse_civ(pd.read_csv(io.StringIO(CIV_SAMPLE)))
    assert df["date"].tolist() == [
        pd.Timestamp("1926-07-01"),
        pd.Timestamp("1926-08-01"),
    ]
    assert df["civ"].tolist() == [0.2205, 0.2202]


def test_shiller_date_reads_october_as_month_10():
    assert pull_macro.shiller_date(1881.01) == pd.Timestamp("1881-01-01")
    assert pull_macro.shiller_date(1881.1) == pd.Timestamp("1881-10-01")
    assert pull_macro.shiller_date(2026.12) == pd.Timestamp("2026-12-01")


def test_parse_shiller_finds_the_cape_column_and_drops_footnotes():
    sheet = pd.read_csv(io.StringIO(SHILLER_SAMPLE), header=None)
    df = pull_macro.parse_shiller(sheet)
    assert df["date"].tolist() == [
        pd.Timestamp("1881-01-01"),
        pd.Timestamp("1881-10-01"),
    ]
    assert df["cape"].tolist() == [18.47, 18.9]  # "CAPE", not "TR CAPE"


def test_find_shiller_link_completes_a_protocol_relative_address():
    html = (
        '<a href="//img1.wsimg.com/blobby/go/abc/downloads/x/ie_data.xls?ver=1">'
        "Download</a>"
    )
    assert pull_macro.find_shiller_link(html) == (
        "https://img1.wsimg.com/blobby/go/abc/downloads/x/ie_data.xls?ver=1"
    )


def test_raw_macro_data():
    fred = pull_macro.load_fred()
    assert set(pull_macro.FRED_SERIES.values()) <= set(fred.columns)
    # NBER recessions in the sample: 1980, 1981-82, 1990-91, 2001, 2007-09
    usrec = fred.set_index("date")["recession"].loc["1974":"2017"]
    assert set(usrec.unique()) == {0.0, 1.0}
    assert usrec.loc["2008-12-01"] == 1 and usrec.loc["2012-06-01"] == 0
    for read in (
        pull_macro.read_cay,
        pull_macro.read_civ,
        pull_macro.read_shiller,
    ):
        df = read()
        assert df["date"].min() <= pd.Timestamp("1973-12-01")
        assert df["date"].max() >= pd.Timestamp("2017-12-01")
