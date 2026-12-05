"""Tests for ``validate_data.py``.

The helpers are tested on small hand-made panels. ``test_validation_checks_
pass_data`` reads the suite's output, so ``conftest.py`` skips it until
``doit validate_data`` has run.
"""

import numpy as np
import pandas as pd
import pytest

import validate_data
from settings import config

OUTPUT_DIR = config("OUTPUT_DIR")
JAN = pd.Timestamp("2000-01-01")


def test_market_return_weights_by_lagged_me():
    crsp = pd.DataFrame(
        {"month": JAN, "ret": [0.10, 0.00, np.nan], "lag_me": [1.0, 3.0, 5.0]}
    )
    assert validate_data.market_return(crsp).loc[JAN] == pytest.approx(0.025)


def test_french_size_deciles_are_renumbered_as_ours():
    french = pd.DataFrame(
        {"anomaly": "size", "decile": [1, 10], "ret": [0.05, 0.01], "date": JAN}
    )
    out = validate_data.oriented_french(french, "size").set_index("decile")
    assert out.loc[10, "ret"] == 0.05  # French's smallest firms are our decile 10


def test_nyse_share_by_decile():
    members = pd.DataFrame(
        {
            "month": JAN,
            "decile": [1, 1, 1, 2, 2, 2],
            "nyse": [True, True, False, True, True, True],
        }
    )
    shares = validate_data.nyse_share_by_decile(members)
    assert shares.tolist() == pytest.approx([0.4, 0.6])


def test_portfolio_bm_identity_holds():
    rng = np.random.default_rng(0)
    be = rng.uniform(-1, 5, 100)
    be[rng.uniform(size=100) < 0.1] = np.nan  # some stocks without book equity
    members = pd.DataFrame(
        {
            "month": JAN,
            "decile": np.repeat([1, 2], 50),
            "ret": rng.normal(0, 0.1, 100),
            "be": be,
            "lag_me": rng.uniform(1, 100, 100),
        }
    )
    assert validate_data.bm_identity_gap(members) < 1e-12


def weight_panel():
    members = pd.DataFrame(
        {
            "month": JAN,
            "permno": [1, 2, 3, 4],
            "decile": [1, 1, 1, 10],
            "ret": [0.10, 0.00, np.nan, 0.05],  # stock 3 has no return: no weight
            "lag_me": [1.0, 3.0, 50.0, 2.0],
        }
    )
    stored = pd.DataFrame(
        {
            "date": JAN,
            "decile": [1, 10],
            "ret": [0.025, 0.05],
            "me": [4.0, 2.0],
            "n_firms": [2, 1],
        }
    )
    return members, stored


def test_weight_gaps_are_zero_for_a_consistent_panel():
    gaps = validate_data.weight_gaps(*weight_panel())
    assert gaps["weight_sum"] < 1e-12 and gaps["ret"] < 1e-12 and gaps["me"] < 1e-12
    assert gaps["mismatches"] == 0


def test_weight_gaps_catch_a_wrong_stored_panel():
    members, stored = weight_panel()
    wrong = stored.assign(ret=[0.03, 0.05], n_firms=[3, 1])
    gaps = validate_data.weight_gaps(members, wrong)
    assert gaps["ret"] == pytest.approx(0.005)
    assert gaps["mismatches"] == 1
    missing = validate_data.weight_gaps(members, stored.iloc[:1])
    assert missing["mismatches"] == 1  # decile 10 is only on our side


def test_validation_checks_pass_data():
    # Every scored check passes, except the documented failures (strict: a
    # fixed one must leave the list too)
    checks = pd.read_csv(OUTPUT_DIR / f"{validate_data.CHECKS_NAME}.csv")
    scored = checks[~checks["threshold"].isin(validate_data.UNSCORED)]
    failed = set(scored.loc[~scored["passes"].astype(bool), "check"])
    assert failed == set(validate_data.KNOWN_CHECK_FAILURES)
