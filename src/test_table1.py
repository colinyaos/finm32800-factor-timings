"""Tests for ``table1.py``.

The layout test runs offline. The data-backed tests check Table 1 for both
sources against ``replication_targets.py`` ("kozak" tests the code on the
paper's own portfolios, "ours" tests our data); they are skipped until the
data they need exists (see ``conftest.py``).
"""

import pandas as pd
import pytest

import preprocessing
import replication_targets
import table1


def test_variance_table_layout():
    shares = pd.Series([50.0, 30.0, 20.0] + [0.0] * 7, index=replication_targets.PCS)
    table = table1.variance_table({"ours": shares})
    assert list(table.index) == ["Paper", "Our build"]
    assert table.loc["Our build", "PC1"] == 50.0
    assert table.loc["Our build", "Cum. 5"] == pytest.approx(100.0)
    # the paper's cumulative shares are its printed ones, not sums of rounded shares
    assert table.loc["Paper", "Cum. 5"] == 60.0
    assert table.loc["Paper", "Cum. 10"] == 74.7


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table1_meets_targets_data(source):
    inputs = preprocessing.build_inputs(source)
    assert len(inputs.dates) == 528
    checks = replication_targets.table1_checks(inputs.variance_explained, source)
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"
