"""Tests for ``table6.py``.

The layout test runs offline. The data-backed test checks each source
against ``replication_targets.table6_checks``; it is skipped until the data
it needs exists (see ``conftest.py``). A source that misses the target is a
strict xfail with its reason, as in ``test_compare_kozak.py``.
"""

import pandas as pd
import pytest

import preprocessing
import replication_targets
import table6
import timing

KNOWN_FAILURES = {
    "ours": (
        "out of sample, factor timing's Sharpe ratio (0.56) is below factor "
        "investing's (0.72) on our build; on Kozak's deciles it is above (0.81 "
        "against 0.76). Same code, so the gap is in the data: our log bm "
        "spreads match Kozak's for only 14 of 50 anomalies "
        "(replication_departures.md)"
    ),
}


def test_combined_table_layout():
    one = pd.DataFrame(1.0, index=table6.ROWS, columns=list(timing.STRATEGIES))
    table = table6.combined_table({"kozak": one})
    assert list(table.index.get_level_values("source").unique()) == [
        "Paper",
        "Kozak's deciles",
    ]
    assert table.loc[("Paper", "oos_sharpe"), "factor_timing"] == 0.87


@pytest.mark.parametrize(
    "source",
    [
        pytest.param(s, marks=pytest.mark.xfail(reason=KNOWN_FAILURES[s], strict=True))
        if s in KNOWN_FAILURES
        else s
        for s in preprocessing.SOURCES
    ],
)
def test_table6_meets_targets_data(source):
    table = table6.strategy_table(preprocessing.build_inputs(source))
    checks = replication_targets.table6_checks(table.loc["oos_sharpe"])
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"
