"""Pull the macroeconomic series for Table 8 and Figure 2.

Haddad, Kozak and Santosh (2020) relate the SDF's variance to economic
conditions (Table 8) and plot it with recessions shaded (Figure 2). This
module only downloads the raw series, as their sources post them, into
``DATA_DIR/macro/``; ``macro.py`` turns them into monthly variables. None of
the sources needs a key or a login. The Baker and Wurgler sentiment index is
not pulled here: ``pull_sentiment.py`` pulls it, for Table 5 and Table 8.

- **FRED** (``fredgraph.csv``, the key-free CSV endpoint): real GDP
  (``GDPC1``, quarterly), the CPI (``CPIAUCSL``), the 10-year and 3-month
  Treasury yields (``GS10``, ``TB3MS``) and Moody's BAA and AAA corporate
  bond yields (``BAA``, ``AAA``), monthly, in percent; and the NBER
  recession indicator (``USREC``, 1 in a recession month). Merged on date
  into one parquet file.
- **cay** (Lettau and Ludvigson 2001): the current vintage,
  ``cay_current.csv``, linked from Martin Lettau's data page (a Google
  Drive file), quarterly.
- **Common idiosyncratic volatility** (Herskovic, Kelly, Lustig and Van
  Nieuwerburgh 2016): ``civ_time_series.xlsx`` from Bernard Herskovic's
  site, monthly ``civ``.
- **CAPE** (Shiller): ``ie_data.xls`` from shillerdata.com, sheet
  ``Data``. The file's address changes with each update, so it is read
  off the home page.

Each raw file is kept as downloaded; ``read_*`` parses it. The parsers
take text or a sheet as a DataFrame, so they are tested on sample strings.
"""

import io
import re
import time
from pathlib import Path

import pandas as pd
import requests

from settings import config

DATA_DIR = config("DATA_DIR")
MACRO_DIRNAME = "macro"

# Some sites refuse requests' default User-Agent; FRED's CSV endpoint, the
# other way round, hangs on a browser-like one, so it is sent without this
BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0 (academic replication)"}
TIMEOUT = 60
ATTEMPTS = 4  # FRED's CSV endpoint often times out once or twice
RETRY_WAIT = 5  # seconds, doubled after each failure

FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
FRED_SERIES = {
    "GDPC1": "gdp",
    "CPIAUCSL": "cpi",
    "GS10": "gs10",
    "TB3MS": "tb3ms",
    "BAA": "baa",
    "AAA": "aaa",
    "USREC": "recession",
}
FRED_PARQUET = "fred_macro.parquet"

CAY_DRIVE_ID = "1iju5xUGE0l7ZnFHMZtFDzunI0V85Zi5y"  # "Current cay data" on the page
CAY_URL = f"https://drive.google.com/uc?export=download&id={CAY_DRIVE_ID}"
CAY_FILE = "cay_current.csv"

CIV_URL = "https://bernardherskovic.com/wp-content/uploads/2020/08/civ_time_series.xlsx"
CIV_FILE = "civ_time_series.xlsx"

SHILLER_HOME = "https://shillerdata.com/"
SHILLER_FILE = "ie_data.xls"
SHILLER_SHEET = "Data"

RAW_FILES = [FRED_PARQUET, CAY_FILE, CIV_FILE, SHILLER_FILE]


########################################################################################
## Parsers (pure functions, tested on sample strings)
########################################################################################


def parse_fred_csv(text, name):
    """A ``fredgraph.csv`` payload as ``[date, name]``, missing values dropped."""
    df = pd.read_csv(io.StringIO(text))
    df.columns = ["date", name]
    df["date"] = pd.to_datetime(df["date"])
    df[name] = pd.to_numeric(df[name], errors="coerce")  # FRED writes "." for NA
    return df.dropna(subset=[name]).reset_index(drop=True)


def parse_cay(text):
    """``cay_current.csv`` as ``[date, cay]``, dated the quarter's last month.

    The header's last column is the formula (``cay=c-0.218 a-...``), so
    columns are taken by position: the date first, cay last.
    """
    df = pd.read_csv(io.StringIO(text))
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(df.iloc[:, 0]).dt.to_period("M").dt.to_timestamp(),
            "cay": pd.to_numeric(df.iloc[:, -1], errors="coerce"),
        }
    )
    return out.dropna().reset_index(drop=True)


def parse_civ(sheet):
    """Herskovic's sheet as ``[date, civ]``, first of the month."""
    out = pd.DataFrame(
        {
            "date": pd.to_datetime(sheet["date"]).dt.to_period("M").dt.to_timestamp(),
            "civ": pd.to_numeric(sheet["civ"], errors="coerce"),
        }
    )
    return out.dropna().reset_index(drop=True)


def shiller_date(x):
    """Shiller's ``YYYY.MM`` float as the first of the month (1871.1 is October)."""
    year = int(x)
    return pd.Timestamp(year=year, month=round((x - year) * 100), day=1)


def parse_shiller(sheet):
    """Shiller's ``Data`` sheet (read without a header) as ``[date, cape]``.

    The header row is the one whose first cell is ``Date``; the CAPE column
    is the first one titled ``CAPE`` in that row. Data rows are those with a
    numeric date; footnote rows below the data are dropped.
    """
    first = sheet.iloc[:, 0].astype(str).str.strip()
    header = first.index[first == "Date"][0]
    titles = sheet.loc[header].astype(str).str.strip()
    cape_col = titles.index[titles == "CAPE"][0]
    body = sheet.loc[header + 1 :, [sheet.columns[0], cape_col]]
    body.columns = ["date", "cape"]
    body = body.apply(pd.to_numeric, errors="coerce").dropna(subset=["date"])
    body["date"] = body["date"].map(shiller_date)
    return body.dropna(subset=["cape"]).reset_index(drop=True)


def find_shiller_link(html):
    """The address of ``ie_data.xls`` on Shiller's home page."""
    match = re.search(r'(?:https?:)?//[^"\'<>\s]+/ie_data\.xls[^"\'<>\s]*', html)
    if not match:
        raise ValueError("no ie_data.xls link on the page")
    link = match[0]
    return link if link.startswith("http") else f"https:{link}"


########################################################################################
## Downloads
########################################################################################


class ServerError(Exception):
    """A 5xx answer: a server problem, worth retrying."""


def _get_once(url, params=None, headers=None):
    response = requests.get(url, params=params, headers=headers, timeout=TIMEOUT)
    if response.status_code >= 500:
        raise ServerError(f"HTTP {response.status_code} from {url}")
    response.raise_for_status()  # a 4xx is a bad request, not an outage
    return response


def _get(url, params=None, headers=BROWSER_HEADERS, attempts=ATTEMPTS, wait=RETRY_WAIT):
    """GET ``url``, retrying timeouts, dropped connections and 5xx answers."""
    transient = (
        ServerError,
        requests.exceptions.ConnectionError,
        requests.exceptions.Timeout,
    )
    for attempt in range(1, attempts + 1):
        try:
            return _get_once(url, params, headers)
        except transient:
            if attempt == attempts:
                raise
            time.sleep(wait * 2 ** (attempt - 1))


def pull_fred_series(series_id, name):
    """One FRED series, all of its history."""
    df = parse_fred_csv(_get(FRED_CSV_URL, {"id": series_id}, headers=None).text, name)
    if df.empty:
        raise ValueError(f"FRED returned no observations for {series_id}")
    return df


def pull_fred():
    """Every series in ``FRED_SERIES``, merged on date (outer join)."""
    frames = [pull_fred_series(sid, name) for sid, name in FRED_SERIES.items()]
    df = frames[0]
    for other in frames[1:]:
        df = df.merge(other, on="date", how="outer")
    return df.sort_values("date").reset_index(drop=True)


def pull_cay_text():
    text = _get(CAY_URL).text
    if not text.lstrip().lower().startswith("date"):
        raise ValueError("Lettau's cay link did not return the CSV")
    return text


def pull_file(url):
    """The raw bytes at ``url``."""
    return _get(url).content


def pull_shiller():
    return pull_file(find_shiller_link(_get(SHILLER_HOME).text))


########################################################################################
## Readers of the saved raw files
########################################################################################


def macro_dir(data_dir=DATA_DIR):
    return Path(data_dir) / MACRO_DIRNAME


def load_fred(data_dir=DATA_DIR):
    return pd.read_parquet(macro_dir(data_dir) / FRED_PARQUET)


def read_cay(data_dir=DATA_DIR):
    return parse_cay((macro_dir(data_dir) / CAY_FILE).read_text(encoding="utf-8"))


def read_civ(data_dir=DATA_DIR):
    return parse_civ(pd.read_excel(macro_dir(data_dir) / CIV_FILE))


def read_shiller(data_dir=DATA_DIR):
    path = macro_dir(data_dir) / SHILLER_FILE
    return parse_shiller(pd.read_excel(path, sheet_name=SHILLER_SHEET, header=None))


if __name__ == "__main__":
    out = macro_dir()
    out.mkdir(parents=True, exist_ok=True)

    fred = pull_fred()
    fred.to_parquet(out / FRED_PARQUET)
    print(f"Saved {len(fred):,} rows of {', '.join(FRED_SERIES)} to {FRED_PARQUET}")

    (out / CAY_FILE).write_text(pull_cay_text(), encoding="utf-8")
    (out / CIV_FILE).write_bytes(pull_file(CIV_URL))
    (out / SHILLER_FILE).write_bytes(pull_shiller())

    for name, read in [
        ("cay", read_cay),
        ("civ", read_civ),
        ("cape", read_shiller),
    ]:
        df = read()
        print(
            f"Saved {name}: {len(df):,} rows "
            f"({df['date'].min().date()} to {df['date'].max().date()})"
        )
