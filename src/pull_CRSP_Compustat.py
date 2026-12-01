"""
This module pulls and saves the CRSP monthly stock file (CIZ format) and the
monthly Fama-French factors. The Compustat fundamentals and the CRSP-Compustat
link table are pulled by pull_compustat.py.

Note: This code uses the new CRSP CIZ format. Information
about the differences between the SIZ and CIZ format can be found here:

 - Transition FAQ: https://wrds-www.wharton.upenn.edu/pages/support/manuals-and-overviews/crsp/stocks-and-indices/crsp-stock-and-indexes-version-2/crsp-ciz-faq/
 - CRSP Metadata Guide: https://wrds-www.wharton.upenn.edu/documents/1941/CRSP_METADATA_GUIDE_STOCK_INDEXES_FLAT_FILE_FORMAT_2_0_CIZ_09232022v.pdf

For more information about variables in CRSP, see:
https://wrds-www.wharton.upenn.edu/documents/396/CRSP_US_Stock_Indices_Data_Descriptions.pdf
I don't think this is updated for the new CIZ format, though.

Here is some information about the old SIZ CRSP format:
https://wrds-www.wharton.upenn.edu/documents/1095/CRSP_Flat_File_formats_and_notes.pdf


The following is an outdated programmer's guide to CRSP:
https://wrds-www.wharton.upenn.edu/documents/400/CRSP_Programmers_Guide.pdf


"""

from pathlib import Path

import pandas as pd
import wrds
from pandas.tseries.offsets import MonthEnd

from settings import config

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
DATA_DIR = Path(config("DATA_DIR"))
WRDS_USERNAME = config("WRDS_USERNAME")
# The data window, if a pull needs it, is committed in settings.py:
# from settings import END_DATE, START_DATE


description_crsp = {
    "permno": "Permanent Number - A unique identifier assigned by CRSP to each security.",
    "permco": "Permanent Company - A unique company identifier assigned by CRSP that remains constant over time for a given company.",
    "mthcaldt": "Calendar Date - The date for the monthly data observation.",
    "issuertype": "Issuer Type - Classification of the issuer, such as corporate or government.",
    "securitytype": "Security Type - General classification of the security, e.g., stock or bond.",
    "securitysubtype": "Security Subtype - More specific classification of the security within its type.",
    "sharetype": "Share Type - Classification of the equity share type, e.g., common stock, preferred stock.",
    "usincflg": "U.S. Incorporation Flag - Indicator of whether the company is incorporated in the U.S.",
    "primaryexch": "Primary Exchange - The primary stock exchange where the security is listed.",
    "conditionaltype": "Conditional Type - Indicator of any conditional issues related to the security.",
    "tradingstatusflg": "Trading Status Flag - Indicator of the trading status of the security, e.g., active, suspended.",
    "mthret": "Monthly Return - The total return of the security for the month, including dividends.",
    "mthretx": "Monthly Return Excluding Dividends - The return of the security for the month, excluding dividends.",
    "shrout": "Shares Outstanding - The number of outstanding shares of the security.",
    "mthprc": "Monthly Price - The price of the security at the end of the month.",
}


def get_crsp_columns(wrds_username=WRDS_USERNAME):
    """Get all column names from CRSP monthly stock file (CIZ format)."""
    sql_query = """
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'crsp'
        AND table_name = 'msf_v2'
        ORDER BY ordinal_position;
    """

    db = wrds.Connection(wrds_username=wrds_username)
    columns = db.raw_sql(sql_query)
    db.close()

    return columns


def pull_CRSP_stock_ciz(wrds_username=WRDS_USERNAME):
    """Pull necessary CRSP monthly stock data to
    compute Fama-French factors. Use the new CIZ format.

    Notes
    -----

    ## Cumulative Adjustment Factors (CFACPR and CFACSHR)
    https://wrds-www.wharton.upenn.edu/pages/support/manuals-and-overviews/crsp/stocks-and-indices/crsp-stock-and-indexes-version-2/crsp-ciz-faq/

    In the legacy format, CRSP provided two data series, CFACPR and CFACSHR for
    cumulative adjustment factors for price and share respectively. In the new CIZ
    data format, these two data series are no longer provided, at least in the
    initial launch, per CRSP.

    WRDS understands the importance of these two variables to many researchers and
    we prepared a sample code that researchers can use to recreate the series using
    the raw adjustment factors. However, we need to caution users that the results
    of our sample code do not line up with the legacy CFACPR and CFACSHR completely.
    While it generates complete replication in 95% of the daily observations, we do
    observe major differences in the tail end. We do not have an explanation from
    CRSP about the remaining 5%, hence we urge researchers to use caution. Please
    contact CRSP support (Support@crsp.org) if you would like to discuss the issue
    of missing cumulative adjustment factors in the new CIZ data.

    For now, it's close enough to just let
    market_cap = mthprc * shrout

    """
    sql_query = """
        SELECT 
            permno, permco, mthcaldt, 
            issuertype, securitytype, securitysubtype, sharetype, 
            usincflg, 
            primaryexch, conditionaltype, tradingstatusflg,
            mthret, mthretx, shrout, mthprc
        FROM 
            crsp.msf_v2
        WHERE 
            mthcaldt >= '01/01/1959'
        """

    db = wrds.Connection(wrds_username=wrds_username)
    crsp_m = db.raw_sql(sql_query, date_cols=["mthcaldt"])
    db.close()

    # change variable format to int
    crsp_m[["permco", "permno"]] = crsp_m[["permco", "permno"]].astype(int)

    # Line up date to be end of month
    crsp_m["jdate"] = crsp_m["mthcaldt"] + MonthEnd(0)

    return crsp_m


def pull_Fama_French_factors(wrds_username=WRDS_USERNAME):
    conn = wrds.Connection(wrds_username=wrds_username)
    ff = conn.get_table(library="ff", table="factors_monthly")
    conn.close()
    ff[["smb", "hml"]] = ff[["smb", "hml"]].astype(float)

    ff["date"] = pd.to_datetime(ff["date"])
    ff["date"] = ff["date"] + MonthEnd(0)

    return ff


def load_CRSP_stock_ciz(data_dir=DATA_DIR):
    path = Path(data_dir) / "CRSP_stock_ciz.parquet"
    crsp = pd.read_parquet(path)
    return crsp


def load_Fama_French_factors(data_dir=DATA_DIR):
    path = Path(data_dir) / "FF_FACTORS.parquet"
    ff = pd.read_parquet(path)
    return ff


def _demo():
    crsp = load_CRSP_stock_ciz(data_dir=DATA_DIR)
    ff = load_Fama_French_factors(data_dir=DATA_DIR)


if __name__ == "__main__":
    crsp = pull_CRSP_stock_ciz(wrds_username=WRDS_USERNAME)
    crsp.to_parquet(DATA_DIR / "CRSP_stock_ciz.parquet")

    ff = pull_Fama_French_factors(wrds_username=WRDS_USERNAME)
    ff.to_parquet(DATA_DIR / "FF_FACTORS.parquet")
