"""Tests for ``table3.py``.

The layout test runs offline. The data-backed test checks Table 3's total
OOS R2 for both sources against ``replication_targets.py``; it is skipped
until the data it needs exists (see ``conftest.py``).
"""

import numpy as np
import pandas as pd
import pytest

import preprocessing
import replication_targets
import table3


def test_implied_forecasts_rotate_back_through_the_loadings():
    q = pd.DataFrame(
        [[0.6, 0.8], [0.8, -0.6]], index=["a", "b"], columns=["PC1", "PC2"]
    )

    class Inputs:
        eigenvectors = q

    pc_hat = pd.DataFrame({"PC1": [1.0, 2.0], "PC2": [0.5, 0.0]})
    out = table3.implied_anomaly_forecasts(Inputs, pc_hat)
    assert list(out.columns) == ["a", "b"]
    assert out.to_numpy() == pytest.approx(pc_hat.to_numpy() @ q.to_numpy().T)


def test_summary_rows():
    per = pd.DataFrame({"is": [1.0, 2.0, 6.0], "oos": [0.0, 1.0, 2.0]})
    table = table3.with_summary(per, {"is": 2.5, "oos": 0.9})
    assert list(table.index[-4:]) == table3.SUMMARY_ROWS
    assert table.loc["Mean", "is"] == 3.0
    assert table.loc["Median", "oos"] == 1.0
    assert table.loc["Total", "oos"] == 0.9


def test_paper_summary_matches_its_anomalies():
    paper = replication_targets.PAPER_TABLE3
    summary = replication_targets.PAPER_TABLE3_SUMMARY
    assert len(paper) == 50
    assert np.round(paper.mean().to_numpy(), 1) == pytest.approx(
        summary.loc["mean"].to_numpy()
    )


@pytest.mark.parametrize("source", preprocessing.SOURCES)
def test_table3_meets_targets_data(source):
    per, total = table3.anomaly_r2(preprocessing.build_inputs(source))
    assert per.shape == (50, 2)
    checks = replication_targets.table3_checks(total["oos"])
    failed = checks[~checks["passes"]]
    assert failed.empty, f"\n{failed.to_string(index=False)}"
