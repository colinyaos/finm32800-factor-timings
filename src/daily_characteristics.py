"""Characteristics estimated from daily CRSP returns: idiosyncratic volatility and beta.

``anom_doc.pdf`` defines two anomalies on daily data:

- ``ivol`` (Ang et al. 2006): the standard deviation of the residuals of a
  regression of daily excess returns on the daily Fama-French three factors,
  over a three-month window, lagged one month;
- ``betaarb`` (Cooper et al. 2008): the beta on the CRSP equal-weighted index,
  estimated on daily returns over the past 60 months (at least 36), lagged one
  month.

Running 4 million regressions on 86 million daily rows one by one is slow, so
both are computed from sums. One pass over the daily year files gives, for each
permno and month, the sums of the regression variables and of their products;
the sums over a window of months are differences of cumulative sums; and the
OLS estimates follow from those sums alone (the normal equations).

Output: ``DATA_DIR / DAILY_CHARS_PARQUET``, one row per permno and month with
``ivol`` and ``beta`` estimated from daily data up to the end of that month.
A characteristic sorted on in month t reads the row of month t-1
(``characteristics.ivol`` and ``characteristics.betaarb``).
"""

from pathlib import Path

import numpy as np
import pandas as pd

import pull_crsp
import pull_fama_french
from settings import config

DATA_DIR = config("DATA_DIR")

DAILY_CHARS_PARQUET = "daily_characteristics.parquet"

IVOL_MONTHS = 3
IVOL_MIN_DAYS = 20  # about one month of trading days in the three
BETA_MONTHS = 60
BETA_MIN_MONTHS = 36  # months with at least one daily return

FACTORS = ["mktrf", "smb", "hml"]
X = ["one", *FACTORS]  # the ivol regressors, with the constant
COLUMNS = ["permno", "date", "ret"]


def moment_columns():
    """The per-month sums both estimates need."""
    ivol = ["yy"] + [f"x{a}y" for a in X]
    ivol += [f"x{a}x{b}" for i, a in enumerate(X) for b in X[i:]]  # xonexone: days
    return ivol + ["n_beta", "r", "m", "mm", "rm"]


def daily_regressors(data_dir=DATA_DIR):
    """Daily FF factors, the risk-free rate and the CRSP EW index, by date."""
    ff = pull_fama_french.load_ff_factors("daily", data_dir)
    index = pull_crsp.load_daily_index(data_dir)[["date", "ewretd"]]
    return ff.merge(index, on="date", how="outer")


def monthly_moments(daily, regressors):
    """Per permno and month, the sums of the regression variables and products."""
    df = daily[["permno", "date", "ret"]].dropna().merge(regressors, on="date")
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    df["one"] = 1.0
    out = pd.DataFrame({"permno": df["permno"], "month": df["month"]})
    ff = df[FACTORS + ["rf"]].notna().all(axis=1)
    y = (df["ret"] - df["rf"]).where(ff)
    out["yy"] = y * y
    for i, a in enumerate(X):
        xa = df[a].where(ff)
        out[f"x{a}y"] = xa * y
        for b in X[i:]:
            out[f"x{a}x{b}"] = xa * df[b].where(ff)
    has_m = df["ewretd"].notna()
    r, m = df["ret"].where(has_m), df["ewretd"].where(has_m)
    out["n_beta"] = has_m.astype(float)
    out["r"], out["m"], out["mm"], out["rm"] = r, m, m * m, r * m
    return out.groupby(["permno", "month"], as_index=False).sum(min_count=1)


def window_sums(moments, months):
    """Sums over the ``months`` months ending in each row's month (inclusive).

    Each permno gets every month from its first to its last, months without
    daily data counting zero, so a row ``months`` back is ``months`` months
    back.
    """
    cols = moment_columns()
    full = []
    for permno, g in moments.groupby("permno", sort=False):
        grid = pd.date_range(g["month"].iloc[0], g["month"].iloc[-1], freq="MS")
        full.append(g.set_index("month")[cols].reindex(grid).assign(permno=permno))
    grid = pd.concat(full).rename_axis("month").reset_index()
    values = grid[cols].fillna(0.0)
    has_data = (values["n_beta"] > 0).astype(float).rename("months_with_data")
    values = pd.concat([values, has_data], axis=1)
    total = values.groupby(grid["permno"]).cumsum()
    before = total.groupby(grid["permno"]).shift(months).fillna(0.0)
    return pd.concat([grid[["permno", "month"]], total - before], axis=1)


def ivol_from_sums(s, min_days=IVOL_MIN_DAYS):
    """Residual standard deviation of the FF3 regression, from window sums."""
    n = s["xonexone"].to_numpy()
    xx = np.empty((len(s), 4, 4))
    for i, a in enumerate(X):
        for j, b in enumerate(X):
            key = f"x{a}x{b}" if i <= j else f"x{b}x{a}"
            xx[:, i, j] = s[key].to_numpy()
    xy = np.stack([s[f"x{a}y"].to_numpy() for a in X], axis=1)
    ok = (n >= min_days) & (np.abs(np.linalg.det(xx)) > 1e-18)
    coef = np.full_like(xy, np.nan)
    coef[ok] = np.linalg.solve(xx[ok], xy[ok][..., None])[..., 0]
    ssr = s["yy"].to_numpy() - np.einsum("ij,ij->i", coef, xy)
    with np.errstate(invalid="ignore"):
        return pd.Series(np.sqrt(np.clip(ssr, 0, None) / (n - 4)), index=s.index)


def beta_from_sums(s, min_months=BETA_MIN_MONTHS):
    """Beta on the EW index, from window sums; NaN with too few months of data."""
    n = s["n_beta"]
    cov = s["rm"] - s["r"] * s["m"] / n.where(n > 0)
    var = s["mm"] - s["m"] ** 2 / n.where(n > 0)
    beta = cov / var.where(var > 0)
    return beta.where(s["months_with_data"] >= min_months)


def build(data_dir=DATA_DIR):
    """``ivol`` and ``beta`` per permno and month, from the daily year files."""
    regressors = daily_regressors(data_dir)
    files = sorted((Path(data_dir) / pull_crsp.DAILY_DIRNAME).glob("*.parquet"))
    moments = pd.concat(
        [
            monthly_moments(pd.read_parquet(f, columns=COLUMNS), regressors)
            for f in files
        ],
        ignore_index=True,
    ).sort_values(["permno", "month"], ignore_index=True)
    short = window_sums(moments, IVOL_MONTHS)
    long = window_sums(moments, BETA_MONTHS)
    return pd.DataFrame(
        {
            "permno": short["permno"],
            "month": short["month"],
            "ivol": ivol_from_sums(short),
            "beta": beta_from_sums(long),
        }
    )


def load_daily_characteristics(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / DAILY_CHARS_PARQUET)


if __name__ == "__main__":
    out = build()
    out.to_parquet(DATA_DIR / DAILY_CHARS_PARQUET)
    print(out[["ivol", "beta"]].describe().to_string())
    print(f"Saved {len(out):,} rows to {DAILY_CHARS_PARQUET}")
