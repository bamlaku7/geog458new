#!/usr/bin/env python3
"""Build the data files for the Smoke Days dashboard from EPA AirData.

Run from this folder:  python3 build_data.py

Source: U.S. EPA AirData, daily PM2.5 FRM/FEM mass (parameter 88101),
        https://aqs.epa.gov/aqsweb/airdata/daily_88101_YYYY.zip (2015 to 2025).
Study area: King, Kitsap, Pierce and Snohomish counties, Washington.

Rules (same ideas as Lab 3):
  * keep rows with at least 75% of hourly observations and a non-negative mean
  * keep the 24-hour values (24-HR BLK AVG first, then 24 HOUR)
  * one value per site per day: lowest POC after that preference
  * every event type is kept, so smoke days that EPA flags as exceptional
    events stay in the data
A county day is "unhealthy" when any monitor in that county reads 35.5 ug/m3 or
more, the start of EPA's "unhealthy for sensitive groups" category.

Writes: monitors.geojson, daily.json, county_stats.json (next to this script).
"""
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
YEARS = list(range(2015, 2026))
COUNTIES = {
    "033": ("53033", "King"),
    "035": ("53035", "Kitsap"),
    "053": ("53053", "Pierce"),
    "061": ("53061", "Snohomish"),
}
THRESH = 35.5
MIN_OBS = 75
MIN_DAYS_FOR_MEAN = 10
URL = "https://aqs.epa.gov/aqsweb/airdata/daily_88101_{y}.zip"
COLS = ["State Code", "County Code", "Site Num", "POC", "Latitude", "Longitude",
        "Sample Duration", "Date Local", "Observation Percent",
        "Arithmetic Mean", "Local Site Name"]


def fetch(year):
    RAW.mkdir(exist_ok=True)
    path = RAW / f"daily_88101_{year}.zip"
    if not path.exists():
        print(f"downloading {year} ...", flush=True)
        subprocess.run(["curl", "-L", "--fail", "-sS", "-o", str(path),
                        URL.format(y=year)], check=True)
    return path


def load_year(year):
    df = pd.read_csv(fetch(year), usecols=COLS,
                     dtype={"State Code": str, "County Code": str, "Site Num": str})
    df = df[(df["State Code"] == "53") & df["County Code"].isin(COUNTIES)]
    df = df[(df["Observation Percent"] >= MIN_OBS) & (df["Arithmetic Mean"] >= 0)]
    df = df[df["Sample Duration"].isin(["24-HR BLK AVG", "24 HOUR"])].copy()
    df["pref"] = (df["Sample Duration"] != "24-HR BLK AVG").astype(int)
    df = df.sort_values(["County Code", "Site Num", "Date Local", "pref", "POC"])
    df = df.drop_duplicates(["County Code", "Site Num", "Date Local"])
    df["year"] = year
    return df


def r1(x):
    return None if x is None or pd.isna(x) else round(float(x), 1)


def main():
    frames = [load_year(y) for y in YEARS]
    df = pd.concat(frames, ignore_index=True)
    df["date"] = pd.to_datetime(df["Date Local"])
    df["idx"] = df["date"].dt.dayofyear - 1
    df["site"] = "53-" + df["County Code"] + "-" + df["Site Num"]
    print(f"{len(df)} site-days kept from {df['site'].nunique()} sites")

    # site table
    last = df.sort_values("date").groupby("site").tail(1).set_index("site")
    sites = {}
    for sid, row in last.iterrows():
        fips, cname = COUNTIES[row["County Code"]]
        name = row["Local Site Name"] if isinstance(row["Local Site Name"], str) else sid
        sites[sid] = {"name": name.strip(), "fips": fips, "county": cname,
                      "lat": float(row["Latitude"]), "lon": float(row["Longitude"])}

    # daily values per site and year
    daily = {sid: {y: [None] * 366 for y in YEARS} for sid in sites}
    for site, year, idx, val in zip(df["site"], df["year"], df["idx"], df["Arithmetic Mean"]):
        daily[site][int(year)][int(idx)] = r1(val)

    # monitor features
    features = []
    for sid, s in sites.items():
        mean, days, unh = [], [], []
        for y in YEARS:
            vals = [v for v in daily[sid][y] if v is not None]
            days.append(len(vals))
            mean.append(r1(sum(vals) / len(vals)) if len(vals) >= MIN_DAYS_FOR_MEAN else None)
            unh.append(sum(1 for v in vals if v >= THRESH) if vals else None)
        features.append({
            "type": "Feature",
            "properties": {"id": sid, "name": s["name"], "fips": s["fips"],
                           "county": s["county"], "mean": mean, "days": days,
                           "unhealthy": unh},
            "geometry": {"type": "Point", "coordinates": [round(s["lon"], 5), round(s["lat"], 5)]},
        })
    features.sort(key=lambda f: f["properties"]["id"])

    # county and region statistics
    groups = {f: [sid for sid, s in sites.items() if s["fips"] == f]
              for f, _ in COUNTIES.values()}
    groups["ALL"] = list(sites)
    names = {f: n for f, n in COUNTIES.values()}
    names["ALL"] = "Four-county region"
    stats = {"meta": {"threshold": THRESH, "years": YEARS,
                      "source": "U.S. EPA AirData daily PM2.5 (88101)"}}
    for key, sids in groups.items():
        entry = {"name": names[key], "years": {}, "daily": {}}
        for y in YEARS:
            series = []
            for i in range(366):
                vals = [(daily[s][y][i], s) for s in sids if daily[s][y][i] is not None]
                series.append(max(vals)[0] if vals else None)
            have = [(v, i) for i, v in enumerate(series) if v is not None]
            reporting = [s for s in sids
                         if sum(1 for v in daily[s][y] if v is not None) >= MIN_DAYS_FOR_MEAN]
            if have:
                top, top_i = max(have)
                top_site = max(((daily[s][y][top_i], s) for s in sids
                                if daily[s][y][top_i] is not None))[1]
                entry["years"][str(y)] = {
                    "unhealthy": sum(1 for v, _ in have if v >= THRESH),
                    "monitors": len(reporting), "days": len(have),
                    "max": top, "peakIdx": top_i, "peakSite": sites[top_site]["name"]}
            else:
                entry["years"][str(y)] = None
            entry["daily"][str(y)] = series
        stats[key] = entry

    (HERE / "monitors.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":")))
    (HERE / "daily.json").write_text(json.dumps(
        {sid: {str(y): v for y, v in d.items()} for sid, d in daily.items()},
        separators=(",", ":")))
    (HERE / "county_stats.json").write_text(json.dumps(stats, separators=(",", ":")))

    print("\nUnhealthy days (any monitor >= 35.5) and monitors reporting")
    print("year  " + "  ".join(f"{names[k][:9]:>11}" for k in groups))
    for y in YEARS:
        cells = []
        for k in groups:
            e = stats[k]["years"][str(y)]
            cells.append(f"{(str(e['unhealthy']) + ' / ' + str(e['monitors'])) if e else '-':>11}")
        print(f"{y}  " + "  ".join(cells))
    print("\nWrote monitors.geojson, daily.json, county_stats.json")


if __name__ == "__main__":
    sys.exit(main())
