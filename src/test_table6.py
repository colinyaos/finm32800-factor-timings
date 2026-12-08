"""Tests for ``table6.py``.

The layout test runs offline. The data-backed test checks each source
against ``replication_targets.table6_checks``; it is skipped until the data
it needs exists (see ``conftest.py``). The checks that fail must be exactly
the known failures of ``replication_targets.KNOWN_FAILURES``.
"""

import pandas as pd
import pytest

import preprocessing
import replication_targets
import table6
import timing


def test_combined_table_layout():
    one = pd.DataFrame(1.0, index=table6.ROWS, columns=list(timing.STRATEGIES))
    table = table6.combined_table({"kozak": one})
    assert list(table.index.get_level_values("source").unique()) == [
        "Paper",
        "Kozak's deciles",
    ]
    assert table.loc[("Paper", "oos_sharpe"), "factor_timing"] == 0.87


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table6_meets_targets_data(source):
    table = table6.strategy_table(preprocessing.build_inputs(source))
    checks = replication_targets.table6_checks(table.loc["oos_sharpe"])
    failed = set(checks.loc[~checks["passes"], "check"])
    known = replication_targets.known_failures(checks, source)
    assert failed == known, f"\n{checks.to_string(index=False)}"
