"""Tests for ``table7.py``.

The layout test runs offline. The data-backed test checks each source
against ``replication_targets.table7_checks``; it is skipped until the data
it needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing
import replication_targets
import table7


def test_combined_table_layout():
    one = pd.DataFrame(1.0, index=["mean_var", "std_var"], columns=table7.ESTIMATES)
    table = table7.combined_table({"ours": one})
    assert table.loc[("Paper", "mean_var"), "factor_timing"] == 2.96
    assert np.isnan(table.loc[("Paper", "std_var"), "factor_investing"])


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table7_meets_targets_data(source):
    table = table7.sdf_table(preprocessing.build_inputs(source))
    checks = replication_targets.table7_checks(table.loc["mean_var"])
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"
