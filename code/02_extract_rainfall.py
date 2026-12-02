"""Step 2: read monthly CHIRPS rainfall (mm) at each market's coordinates.

Uses the single 0.05-degree grid cell containing the market (about 5.5 km). Rasters are
read from the cache filled by 00_download_data.py; nothing is downloaded here.
"""
import gzip

import numpy as np
import pandas as pd
import rasterio
from rasterio.io import MemoryFile

import config

markets = pd.read_csv(config.DERIVED / "markets.csv")
coords = list(zip(markets["longitude"], markets["latitude"]))   # rasterio wants (x=lon, y=lat)
months = pd.date_range(config.RAIN_START, config.RAIN_END, freq="MS")

frames, missing = [], []
for m in months:
    f = config.CHIRPS_CACHE / f"chirps-v2.0.{m.year}.{m.month:02d}.tif.gz"
    if not f.exists():
        missing.append(m.strftime("%Y-%m"))
        continue
    with MemoryFile(gzip.decompress(f.read_bytes())) as mem, mem.open() as src:
        b = src.bounds
        inside = np.array([(b.left <= x <= b.right) and (b.bottom <= y <= b.top)
                           for x, y in coords])
        vals = np.array([v[0] for v in src.sample(coords)], dtype=float)
        nodata = src.nodata
    vals[(vals == nodata) | (vals < 0) | ~inside] = np.nan   # CHIRPS uses -9999 for no data
    frames.append(pd.DataFrame({"market_id": markets["market_id"], "month": m,
                                "rain_mm": vals}))

if not frames:
    raise SystemExit("No CHIRPS files found: run code/00_download_data.py first.")
rain = pd.concat(frames, ignore_index=True)
rain.to_csv(config.DERIVED / "rainfall_monthly.csv", index=False)
pd.Series(missing, name="missing_month").to_csv(
    config.DERIVED / "rainfall_missing_months.csv", index=False)
print(f"Rainfall: {len(rain)} market-months from {len(frames)} files; "
      f"{rain['rain_mm'].isna().sum()} NaN values; months without a file: "
      f"{missing if missing else 'none'}")
