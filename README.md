# Rainfall and retail maize prices in Kenyan markets

## Overview

This project asks whether rainfall shocks change retail maize prices in Kenyan markets, and
with what delay. I match monthly WFP retail maize prices (2006–2026) for markets with long
price histories to CHIRPS satellite rainfall at each market's coordinates. Rainfall is turned
into a standardised anomaly (wetter or drier than usual for that month of the year), and I
estimate a distributed-lag panel regression of log price on current and lagged anomalies,
with market and month fixed effects. A wider market sample is used as a robustness check;
further robustness checks are listed under "Project status". One command rebuilds every
table and figure in the paper from the raw data.

## Requirements

- **Python Python 3.14.10** . Developed and run on Windows.
- **Packages:** listed in `requirements.txt` (pandas, numpy, matplotlib, statsmodels,
  rasterio, boto3, tifffile, requests, jinja2). 
- `rasterio` reads the rainfall files. If it cannot be loaded (some locked-down Windows
  machines block its bundled libraries), the code falls back to `tifffile`, which gives
  identical values (tested on synthetic files with the same cell-lookup rule).
- No proprietary software. An internet connection is needed on the first run to download
  the rainfall files: about 250 files, roughly 1.5 GB, cached in `data/raw/chirps_cache/`
  (git-ignored). Set the environment variable `CHIRPS_CACHE_DIR` to store them elsewhere.

Setup (from the repository root):

```
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash; on macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Data

| Source | What | Where stored | Accessed |
|---|---|---|---|
| **WFP Food Prices for Kenya**, via the Humanitarian Data Exchange: https://data.humdata.org/dataset/wfp-food-prices-for-kenya | Market-level food prices, 15 Jan 2006 – 15 Oct 2026 (29,298 rows, 227 markets). Provided by the World Food Programme; underlying sources include the Ministry of Agriculture and the National Drought Management Authority. | `data/raw/wfp_food_prices_ken.csv` (committed snapshot, never modified) | 2 December 2026 . The live file is updated regularly; the snapshot is what the paper uses. |
| **CHIRPS v2.0 monthly rainfall, Africa** (Climate Hazards Center, UC Santa Barbara), obtained from Digital Earth Africa's public AWS copy: `s3://deafrica-input-datasets/rainfall_chirps_monthly/` (region af-south-1, anonymous access); registry page https://registry.opendata.aws/deafrica-chirps/. Citation: Funk et al. (2015), https://doi.org/10.1038/sdata.2015.66. Public domain (CC0). | Monthly rainfall in mm on a 0.05° grid, files named `chirps-v2.0_YYYY.MM.tif`. Used: July 2005 – October 2026. | Downloaded by `code/00_download_data.py` into `data/raw/chirps_cache/` (git-ignored). Extracted values: `data/derived/rainfall_monthly.csv`. | July 2005 |

Notes on the data:

- The original CHC server (data.chc.ucsb.edu) timed out from the cloud environment used
  during development, so the Digital Earth Africa copy is used. It is the same CHIRPS
  product; I did not compare it file by file against the CHC original.
- Of the 256 months from July 2005 to October 2026, **252 are available**. Four months are
  missing from this source: July 2022, December 2023, July 2024 and August 2024. Because
  the model uses rainfall lags of up to six months, each missing month removes the
  following seven months of observations. The loss is reported in
  `output/tables/panel_construction.tex`.
- The `data_included` field in `submission.txt` is `download`, because the rainfall files
  are not committed.

## How to run

From the repository root, with the environment activated:

```
python run_all.py
```

Expected run time: about 7 minutes with the rainfall files already downloaded (measured
on the development machine; the regression step takes about 5 of them). The first run also
downloads about 1.5 GB of rainfall files, so allow extra time. `python run_all.py
--skip-download` skips the download step. No file paths need to be edited: everything is
relative to the repository root. The WFP data is read from the committed snapshot, so the
results do not change when the live HDX file is updated.

Steps run by `run_all.py`: `00_download_data.py` (download), `01_clean_prices.py` (sample
construction), `02_extract_rainfall.py` (rainfall at market coordinates), `03_build_panel.py`
(merge, anomalies, lags), `04_descriptives.py` (summary statistics and figures),
`05_estimate.py` (regressions). All settings are in `code/config.py`.

## Output map

| Paper item | Produced by | Saved to |
|---|---|---|
| Table 1: Sample construction (price data) | `code/01_clean_prices.py` | `output/tables/sample_construction.tex` |
| Table 2: Merge with rainfall and lag availability | `code/03_build_panel.py` | `output/tables/panel_construction.tex` |
| Table 3: Summary statistics | `code/04_descriptives.py` | `output/tables/summary_stats.tex` |
| Table 4: Markets in the sample | `code/04_descriptives.py` | `output/tables/market_list.tex` |
| Table 5: Main results | `code/05_estimate.py` | `output/tables/results_main.tex` |
| Figure 1: Markets reporting per year | `code/04_descriptives.py` | `output/figures/fig1_markets_per_year.png` |
| Figure 2: Prices and rainfall anomalies, three longest series | `code/04_descriptives.py` | `output/figures/fig2_price_rain_examples.png` |
| Figure 3: Lag coefficients (main sample) | `code/05_estimate.py` | `output/figures/fig3_lag_coefficients.png` |

Each table is also saved as `.csv` in the same folder. **Table and figure numbers must match
the final paper: update this table whenever the paper changes.**

## Use of AI tools

I used Claude (Anthropic) during this project for: planning the project and timetable;
drafting the initial repository structure and analysis scripts; and debugging (the download
source, the Windows library problem, the cell-lookup rule for markets on grid-cell edges).
I ran every script myself on my own machine, and I checked the rainfall values against
known drought and flood periods (2016–17 and 2018) before using them.

## Limitations to keep in mind

- Few markets: 15 in the main sample (at least 48 monthly prices) and 19 in the wider
  sample (at least 36), and the set of reporting markets changes over time.
- Missing rainfall months (see Data) reduce the usable sample by about 8% (main) and 10%
  (wider sample).
- Standard errors are clustered by market; with so few clusters they are likely too small
  (see "Project status").
- Many market coordinates (rounded to two decimals) sit exactly on a cell edge of the
  0.05° rainfall grid. A fixed rule assigns them to the cell to the east and south
  (`code/chirps_reader.py`).
- WFP price flags include `aggregate` as well as `actual` observations; both are kept, and
  only `forecast` would be excluded (none appear in this sample).

## Repository structure

```
run_all.py            single entry point
code/                 00 download, 01 clean prices, 02 extract rainfall, 03 build panel,
                      04 descriptives, 05 estimation; config.py (settings), utils.py
                      (table export), chirps_reader.py (raster reading)
data/raw/             original data (WFP snapshot; rainfall cache is git-ignored)
data/derived/         created by the code
output/tables/        all tables (.csv and .tex)
output/figures/       all figures
paper/                paper source and compiled paper.pdf
```

## Project status (delete this section before submission)

Done: the full pipeline runs end to end on the real data (about 7 minutes); rainfall values
checked against the 2016–17 drought and 2018 wet season.

To do:
1. Wild cluster bootstrap for the standard errors (15–19 clusters).
2. Smoother lag structure (for example rainfall averaged over months 1–3 and 4–6).
3. Robustness: alternative rule for overlapping maize labels, dropping pre-2015 years, a
   second price source (FEWS NET).
4. Write the paper; finalise this README (output map, exact package versions, AI-tools
   section, access dates).
5. Fresh-clone test: clone into a new folder and run it following only this README.