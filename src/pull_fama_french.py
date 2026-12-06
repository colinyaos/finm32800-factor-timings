"""Pull the Fama-French factors from WRDS and the FF49 industry definitions.

Inputs for the anomalies of Haddad, Kozak and Santosh (2020) listed under
``ff_daily`` and ``ff49`` in ``data_manual/anomaly_map.csv``, plus the monthly
factors. This module only pulls raw data and puts the industry definitions
into a table; nothing is merged here.

- ``ff.factors_monthly`` and ``ff.factors_daily`` on WRDS: the market excess
  return, size and value factors and the risk-free rate (``mktrf, smb, hml,
  rf``), in decimals. The daily factors are for idiosyncratic volatility
  (residuals on the Fama-French 3 factors). Dates are as WRDS gives them:
  the first of the month for monthly data, like Kozak's files.
- Ken French's decile portfolios formed on size, BE/ME and prior 12-2 month
  returns (value-weighted monthly returns, firm counts, and the BE/ME
  deciles' yearly sum of BE over sum of ME), to validate our deciles in
  ``validate_data.py``; they are not inputs to the anomalies.
- Ken French's ``Siccodes49.txt`` (Data Library, "Detail for 49 Industry
  Portfolios"): which SIC codes make up each of the 49 industries, for
  industry momentum and industry-relative reversals. Kept raw in DATA_DIR and
  parsed into one row per SIC range: ``sic_low, sic_high, ff49``.

The query builder returns SQL strings so that it can be tested against a small
in-memory database without a WRDS connection, and ``parse_siccodes49`` is
tested on a sample string.
"""

import io
import re
import zipfile
from pathlib import Path

import pandas as pd
import requests

from settings import END_DATE as _END_DATE
from settings import START_DATE as _START_DATE
from settings import config

DATA_DIR = config("DATA_DIR")
WRDS_USERNAME = config("WRDS_USERNAME", default="")

FF_TABLES = {"monthly": "ff.factors_monthly", "daily": "ff.factors_daily"}
FF_PARQUETS = {"monthly": "FF_FACTORS.parquet", "daily": "FF_FACTORS_daily.parquet"}
FF_COLUMNS = ["date", "mktrf", "smb", "hml", "rf"]

SICCODES49_URL = (
    "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes49.zip"
)
SICCODES49_TXT = "Siccodes49.txt"
FF49_PARQUET = "FF49_SIC.parquet"
FF49_COLUMNS = ["sic_low", "sic_high", "ff49"]

# Ken French's decile portfolios, to validate our size, value and 12-month
# momentum deciles (``validate_data.py``): name in our registry -> file stem
FRENCH_FTP = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_DECILE_FILES = {
    "size": "Portfolios_Formed_on_ME",
    "value": "Portfolios_Formed_on_BE-ME",
    "mom12": "10_Portfolios_Prior_12_2",
}
FRENCH_DECILES_PARQUET = "French_deciles.parquet"
FRENCH_VALUE_BM_PARQUET = "French_value_bm.parquet"
FRENCH_MISSING = (-99.99, -999.0)
FRENCH_FIRMS_TITLE = "Number of Firms in Portfolios"

START_DATE = _START_DATE.strftime("%Y-%m-%d")
END_DATE = _END_DATE.strftime("%Y-%m-%d")


def build_ff_query(table, start_date=START_DATE, end_date=END_DATE):
    """SQL for one factor table between two ``YYYY-MM-DD`` dates."""
    return f"""
        SELECT {", ".join(FF_COLUMNS)}
        FROM {table}
        WHERE date BETWEEN '{start_date}' AND '{end_date}'
    """


def parse_siccodes49(text):
    """One row per SIC range: ``sic_low, sic_high, ff49``.

    The file lists each industry as a header line (`` 1 Agric  Agriculture``)
    followed by indented ranges (``0100-0199 Agricultural production``).
    """
    rows, industry = [], None
    for line in text.splitlines():
        if match := re.match(r"^\s+(\d{4})-(\d{4})", line):
            rows.append((int(match[1]), int(match[2]), industry))
        elif match := re.match(r"^\s*(\d{1,2})\s+\S", line):
            industry = int(match[1])
    return pd.DataFrame(rows, columns=FF49_COLUMNS).astype("int64")


def parse_french_section(text, title_test):
    """The first table in one of Ken French's CSV files whose title passes
    ``title_test``: its decile columns (the last ten), indexed by the date
    column as an integer (``YYYYMM`` or ``YYYY``), missing values as NaN."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() and not line.startswith(",") and title_test(line.strip()):
            break
    else:
        raise ValueError("no section matches")
    header = [c.strip() for c in lines[i + 1].split(",")]
    rows = []
    for line in lines[i + 2 :]:
        if not re.match(r"^\s*\d{4,6}\s*,", line):
            break
        rows.append([c.strip() for c in line.split(",")])
    df = pd.DataFrame(rows, columns=header[: len(rows[0])]).set_index(header[0])
    df.index = df.index.astype("int64")
    df = df.iloc[:, -10:].astype("float64")
    df.columns = range(1, 11)
    return df.mask(df.isin(FRENCH_MISSING))


def is_monthly_value_weighted(title):
    return "Value Weight" in title and title.endswith("Monthly")


def french_deciles(texts):
    """Tidy deciles from French's files: ``date, anomaly, decile, ret, n_firms``.

    ``texts`` maps our anomaly name to the file's text. Returns are value
    weighted, in decimals; dates are the first of the month.
    """
    frames = []
    for anomaly, text in texts.items():
        ret = parse_french_section(text, is_monthly_value_weighted) / 100
        firms = parse_french_section(text, lambda t: t == FRENCH_FIRMS_TITLE)
        wide = {"ret": ret, "n_firms": firms}
        tidy = pd.concat({k: v.stack() for k, v in wide.items()}, axis=1)
        tidy.index.names = ["yyyymm", "decile"]
        tidy = tidy.reset_index()
        tidy["date"] = pd.to_datetime(tidy["yyyymm"].astype(str), format="%Y%m")
        frames.append(tidy.drop(columns="yyyymm").assign(anomaly=anomaly))
    out = pd.concat(frames, ignore_index=True)
    return out[["date", "anomaly", "decile", "ret", "n_firms"]]


def french_value_bm(text):
    """The BE/ME deciles' aggregate book-to-market each year: ``year, decile, bm``.

    French's "Sum of BE / Sum of ME" for the portfolios formed in June of
    ``year`` (book equity of the prior fiscal year, ME of the prior December).
    """
    bm = parse_french_section(text, lambda t: t == "Sum of BE / Sum of ME")
    tidy = bm.stack().rename("bm").rename_axis(["year", "decile"]).reset_index()
    return tidy


def pull_french_text(stem, base_url=FRENCH_FTP):
    """Download one of Ken French's ``<stem>_CSV.zip`` files and return its text."""
    response = requests.get(f"{base_url}{stem}_CSV.zip", timeout=60)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        return z.read(z.namelist()[0]).decode("latin-1")


def _connect(wrds_username=WRDS_USERNAME):
    import wrds

    return wrds.Connection(wrds_username=wrds_username)


def pull_ff_factors(freq, start_date=START_DATE, end_date=END_DATE, db=None):
    """Pull the ``"monthly"`` or ``"daily"`` factors."""
    own = db is None
    db = db or _connect()
    try:
        query = build_ff_query(FF_TABLES[freq], start_date, end_date)
        df = db.raw_sql(query, date_cols=["date"])
    finally:
        if own:
            db.close()
    return df.astype({c: "float64" for c in FF_COLUMNS[1:]})


def pull_siccodes49_text(url=SICCODES49_URL):
    """Download Ken French's zip and return the text of Siccodes49.txt."""
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        return z.read(SICCODES49_TXT).decode("latin-1")


def load_ff_factors(freq, data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / FF_PARQUETS[freq])


def load_ff49(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / FF49_PARQUET)


def load_french_deciles(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / FRENCH_DECILES_PARQUET)


def load_french_value_bm(data_dir=DATA_DIR):
    return pd.read_parquet(Path(data_dir) / FRENCH_VALUE_BM_PARQUET)


if __name__ == "__main__":
    if not WRDS_USERNAME:
        raise SystemExit("WRDS_USERNAME is not set. Copy .env.example to .env.")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db = _connect()
    try:
        for freq, filename in FF_PARQUETS.items():
            df = pull_ff_factors(freq, db=db)
            df.to_parquet(DATA_DIR / filename)
            print(
                f"Saved {len(df):,} rows to {filename} "
                f"({df['date'].min().date()} to {df['date'].max().date()})"
            )
    finally:
        db.close()

    text = pull_siccodes49_text()
    (DATA_DIR / SICCODES49_TXT).write_text(text, encoding="utf-8")
    ff49 = parse_siccodes49(text)
    ff49.to_parquet(DATA_DIR / FF49_PARQUET)
    print(
        f"Saved {len(ff49):,} SIC ranges for {ff49['ff49'].nunique()} industries "
        f"to {FF49_PARQUET}"
    )

    texts = {a: pull_french_text(stem) for a, stem in FRENCH_DECILE_FILES.items()}
    deciles = french_deciles(texts)
    deciles.to_parquet(DATA_DIR / FRENCH_DECILES_PARQUET)
    french_value_bm(texts["value"]).to_parquet(DATA_DIR / FRENCH_VALUE_BM_PARQUET)
    print(f"Saved {len(deciles):,} French decile rows to {FRENCH_DECILES_PARQUET}")
