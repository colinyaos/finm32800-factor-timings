"""Tests for ``pull_sentiment.py``.

The parsing test runs offline on a small spreadsheet built here. The
data-backed test checks the cached file; conftest.py skips it until
``doit pull_sentiment`` has run.
"""

from io import BytesIO

import numpy as np
import pandas as pd
import pytest

import pull_sentiment
from settings import REPLICATION_END, REPLICATION_START


def test_parse_sentiment_dates_each_row_by_its_month():
    sheet = pd.DataFrame(
        {"yearmo": [196507, 196508], "SENT": [-1.9, -1.8], "SENT_ORTH": [0.1, 0.2]}
    )
    buffer = BytesIO()
    with pd.ExcelWriter(buffer) as writer:
        pd.DataFrame({"notes": ["x"]}).to_excel(writer, sheet_name="README")
        sheet.to_excel(writer, sheet_name=pull_sentiment.BW_SHEET, index=False)
    df = pull_sentiment.parse_sentiment(buffer.getvalue())
    assert list(df.columns) == ["date", "SENT", "SENT_ORTH"]
    assert df["date"].tolist() == [
        pd.Timestamp("1965-07-01"),
        pd.Timestamp("1965-08-01"),
    ]


def test_sentiment_data():
    df = pull_sentiment.load_sentiment()
    assert df.index.is_unique and df.index.is_monotonic_increasing
    assert (df.index.day == 1).all()
    for name in pull_sentiment.INDEXES:
        index = df[name].dropna()
        # Each index is standardized over its full sample
        assert index.mean() == pytest.approx(0, abs=1e-3), name
        assert index.std() == pytest.approx(1, abs=1e-2), name
    # The replication sample, and the month before it, are all there
    sample = df.loc[REPLICATION_START - pd.DateOffset(months=1) : REPLICATION_END]
    assert len(sample) == 529
    assert np.isfinite(sample["SENT"]).all()
