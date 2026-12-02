"""Central settings: paths, sample rules, and parameters. Every script imports this,
so a change here (e.g. the minimum-months threshold) flows through the whole project."""
from pathlib import Path

# All paths are relative to the repository root, so the project runs from any clone.
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
TABLES = ROOT / "output" / "tables"
FIGURES = ROOT / "output" / "figures"
CHIRPS_CACHE = RAW / "chirps_cache"        # git-ignored; re-created by 00_download_data.py

SEED = 20261202                            # used by anything stochastic (e.g. bootstrap)

# ---- Prices (WFP, via HDX) -------------------------------------------------
HDX_DATASET_ID = "wfp-food-prices-for-kenya"
WFP_FILE = RAW / "wfp_food_prices_ken.csv"  # committed snapshot, so results do not drift
                                            # when HDX updates the live file monthly

# Maize grain labels in the WFP file. When several labels exist for the same market and
# month, keep the first in this list (priority order; revisit as a robustness check).
MAIZE_LABELS = ["Maize (white)", "Maize", "Maize (white, dry)"]
PRICE_TYPE = "Retail"
UNIT = "KG"
CURRENCY = "KES"
EXCLUDE_PRICEFLAGS = ["forecast"]          # keep 'actual' and 'aggregate' observations

MIN_MONTHS_MAIN = 48                       # main sample: markets with >= 48 monthly prices
MIN_MONTHS_ROBUST = 36                     # wider sample used as a robustness check

# ---- Rainfall (CHIRPS v2.0, monthly, Africa) --------------------------------
# Start 6 months before the first price month so lags exist for the earliest prices.
RAIN_START = "2005-07"
RAIN_END = "2026-10"                       # months not yet published are skipped and logged
CHIRPS_URL = ("https://data.chc.ucsb.edu/products/CHIRPS-2.0/africa_monthly/tifs/"
              "chirps-v2.0.{year}.{month:02d}.tif.gz")

MAX_LAG = 6                                # rainfall anomaly lags 0..MAX_LAG months
