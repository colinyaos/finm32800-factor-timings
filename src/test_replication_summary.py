"""Tests for ``replication_summary.py``.

The marking test runs offline. The data-backed test builds the summary for
both sources and checks that the failing checks are exactly the known
failures of ``replication_targets.KNOWN_FAILURES``; it is skipped until the
data it needs exists (see ``conftest.py``).
"""

import pandas as pd

import replication_summary
import replication_targets as rt


def test_only_listed_failures_are_known():
    source, name = next(iter(rt.KNOWN_FAILURES))
    checks = pd.DataFrame(
        {
            "source": [source, source, "kozak" if source == "ours" else "ours"],
            "check": [name, "unlisted", name],
            "passes": [False, False, False],
        }
    )
    out = replication_summary.with_known_failures(checks)
    assert out["known_failure"].tolist() == [True, False, False]
    assert out.loc[0, "reason"] == rt.KNOWN_FAILURES[(source, name)][0]
    assert out.loc[1, "reason"] == ""
    # a listed check that passes is not a known failure
    passing = replication_summary.with_known_failures(checks.assign(passes=True))
    assert not passing["known_failure"].any()


def test_every_failure_is_a_known_failure_data():
    df = replication_summary.summary()
    assert set(df["source"]) == set(replication_summary.SOURCES)
    failed = df[~df["passes"]]
    assert failed["known_failure"].all(), f"\n{failed.to_string(index=False)}"
    # and every known failure still fails (a fixed one should leave the list)
    assert set(zip(failed["source"], failed["check"])) == set(rt.KNOWN_FAILURES)
