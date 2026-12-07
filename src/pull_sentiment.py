"""Pull the Baker and Wurgler (2006) investor sentiment index into DATA_DIR.

Table 5, rows 14-15, of Haddad, Kozak and Santosh (2020) forecast the
anomalies with "the aggregate sentiment index of Baker and Wurgler (2006)".
The index is maintained by the authors and posted, with its five proxies
and the macro series it is orthogonalized to, as ``SENTIMENT.xlsx``, both
on Jeffrey Wurgler's NYU page and in their GitHub repository
(https://github.com/BWInvestorSentimentIndex/BakerandWurglerInvestorSentimentIndex).
We pull it from the repository at a fixed commit, so every pull is the same
file. The NYU copy of the same date holds the same values.

The file (sheet ``DATA``), monthly from 1965-07, as of the end of each month:

- ``SENT``: the index of Baker and Wurgler (2006), equation (2): the first
  principal component of the standardized proxies, each at the lead or lag
  that best fits;
- ``SENT_ORTH``: equation (3), the same with each proxy first
  orthogonalized to macroeconomic series;
- the proxies (``pdnd``, ``ripo``, ``nipo``, ``cefd``, ``s``) and the macro
  series (``indpro``, ``consdur``, ``consnon``, ``consserv``, ``recess``,
  ``employ``, ``cpi``).

Vintage. The index is re-estimated over the full sample at each update, so
past values change. The commit pinned here, 2026-04-21, is the March 2026
update, through 2025-12, of the published file. It has **five** proxies:
NYSE turnover, one of the paper's six, was dropped ("Turnover does not mean
what it once did"). The paper used a vintage of around 2018, not posted.
The only older vintage in the repository (2025-08) correlates 0.996 with
this one over 1965-2025 (``SENT``; 0.993 for ``SENT_ORTH``).

Output: ``DATA_DIR / "bw_sentiment.parquet"``, one row per month: ``date``
(the first of the month the values are the end of) and the sheet's columns.

Follows the project convention: ``pull_*`` hits the network and, as a
script, caches to ``DATA_DIR``; ``load_*`` reads the cache.
"""

from io import BytesIO
from pathlib import Path

import pandas as pd
import requests

from settings import config

DATA_DIR = config("DATA_DIR")

BW_REPO = "BWInvestorSentimentIndex/BakerandWurglerInvestorSentimentIndex"
BW_COMMIT = "7a0165f324f06a0f88aafc253de18c63431d2a9d"  # 2026-04-21, March 2026 data
BW_URL = f"https://raw.githubusercontent.com/{BW_REPO}/{BW_COMMIT}/SENTIMENT.xlsx"
BW_SHEET = "DATA"
SENTIMENT_PARQUET = "bw_sentiment.parquet"
INDEXES = ("SENT", "SENT_ORTH")


def parse_sentiment(content):
    """The ``DATA`` sheet of ``SENTIMENT.xlsx`` (bytes): ``date`` and its columns."""
    df = pd.read_excel(BytesIO(content), sheet_name=BW_SHEET)
    yearmo = df.pop("yearmo").astype(int).astype(str)
    df.insert(0, "date", pd.to_datetime(yearmo, format="%Y%m"))
    return df


def pull_sentiment(url=BW_URL):
    response = requests.get(url, timeout=120)
    response.raise_for_status()
    return parse_sentiment(response.content)


def load_sentiment(data_dir=DATA_DIR):
    """The cached file, indexed by ``date`` (the month whose end it is)."""
    return pd.read_parquet(Path(data_dir) / SENTIMENT_PARQUET).set_index("date")


if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = pull_sentiment()
    df.to_parquet(DATA_DIR / SENTIMENT_PARQUET, index=False)
    sent = df.dropna(subset=["SENT"])
    print(
        f"Sentiment index, {sent['date'].min():%Y-%m} to {sent['date'].max():%Y-%m},"
        f" at {DATA_DIR / SENTIMENT_PARQUET}"
    )
