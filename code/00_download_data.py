"""Step 0: obtain raw data.

* WFP prices: a snapshot is committed in data/raw/, so this step only downloads it if the
  file is missing (or with --refresh). Re-downloading gives a newer file than the one the
  paper was built on.
* CHIRPS rainfall: monthly GeoTIFFs for Africa are downloaded into a git-ignored cache
  (data/raw/chirps_cache/). Files already present are skipped, so reruns are quick.
"""
import argparse
import datetime as dt
import json
import time

import pandas as pd
import requests

import config

HDX_API = "https://data.humdata.org/api/3/action/package_show?id={id}"


def download_wfp(refresh: bool = False) -> None:
    if config.WFP_FILE.exists() and not refresh:
        print(f"WFP prices: using committed snapshot {config.WFP_FILE.relative_to(config.ROOT)}")
        return
    meta = requests.get(HDX_API.format(id=config.HDX_DATASET_ID), timeout=60).json()
    resources = meta["result"]["resources"]
    # The dataset also has a small 'QuickCharts' CSV (qc_*.csv); we want the full file.
    full = [r for r in resources
            if r["format"].upper() == "CSV" and not r["url"].split("/")[-1].startswith("qc_")]
    if not full:
        raise RuntimeError("No full CSV resource found in the HDX dataset listing.")
    res = full[0]
    config.RAW.mkdir(parents=True, exist_ok=True)
    config.WFP_FILE.write_bytes(requests.get(res["url"], timeout=300).content)
    info = {"dataset": f"https://data.humdata.org/dataset/{config.HDX_DATASET_ID}",
            "resource_url": res["url"], "resource_last_modified": res.get("last_modified"),
            "accessed_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    (config.RAW / "wfp_SOURCE.json").write_text(json.dumps(info, indent=2))
    print("WFP prices: downloaded", info["resource_url"])


def download_chirps() -> None:
    config.CHIRPS_CACHE.mkdir(parents=True, exist_ok=True)
    months = pd.date_range(config.RAIN_START, config.RAIN_END, freq="MS")
    missing, new = [], 0
    for i, m in enumerate(months):
        path = config.CHIRPS_CACHE / f"chirps-v2.0.{m.year}.{m.month:02d}.tif.gz"
        if path.exists():
            continue
        url = config.CHIRPS_URL.format(year=m.year, month=m.month)
        for attempt in range(3):
            try:
                r = requests.get(url, timeout=120)
                break
            except requests.RequestException:
                time.sleep(2 * (attempt + 1))
        else:
            missing.append(f"{m:%Y-%m} (network error)")
            continue
        if r.status_code == 200:
            tmp = path.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.rename(path)               # rename only when complete: no half-written files
            new += 1
        else:
            missing.append(f"{m:%Y-%m} (HTTP {r.status_code})")
        if (i + 1) % 24 == 0:
            print(f"  CHIRPS: {i + 1}/{len(months)} months checked")
    print(f"CHIRPS: {new} new files downloaded, {len(months) - len(missing)} of "
          f"{len(months)} months available; missing: {missing if missing else 'none'}")
    (config.CHIRPS_CACHE / "MISSING.txt").write_text("\n".join(missing))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-download the WFP file")
    args = ap.parse_args()
    download_wfp(args.refresh)
    download_chirps()
