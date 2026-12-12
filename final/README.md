# Smoke Days in the Puget Sound (GEOG 458 Final Project)

Author: Bamlaku Asmare (UW). Live map: https://bamlaku7.github.io/geog458new/final/

## What it shows

How many days each year did fine particle pollution (PM2.5) reach 35.5 µg/m³ or more at any monitor in King, Kitsap, Pierce and Snohomish counties, from 2015 to 2025. 35.5 µg/m³ is where EPA's "unhealthy for sensitive groups" category begins. The page opens on 2020, the year of the September smoke event.

Audience: Seattle area residents and UW students who want to see how often their county has unhealthy air, and people with asthma or who exercise outdoors.

## How to use it

- Press play or drag the year slider.
- Hover a county or a monitor for a popup. Click a county, or use the county buttons, to pin it and zoom to it. Click empty map space or press Esc to go back to all four counties.
- Click a bar in the yearly chart to jump to that year. Move across the daily chart to read single days.

## Parts of the page

- Main map: counties shaded by unhealthy days (sequential color, five classes) with monitors as circles sized by the yearly average PM2.5.
- Small map: the monitors on the highest day of the selected year, colored with the EPA air quality categories.
- Charts: unhealthy days per year, and daily PM2.5 for the selected year with the 35.5 µg/m³ line.
- Title, author, description, legend and notes on the data and limits are on the page.
- Projection: Albers equal-area conic centered on the Puget Sound, with a scale bar.

## Mapbox GL JS features beyond the labs

Feature state with `promoteId` (county colors, monitor sizes and hover outlines change without reloading data), the `albers` map projection, `ScaleControl`, a second linked map instance, and `fitBounds` from `d3.geoBounds` when a county is chosen.

## Data

- PM2.5: U.S. EPA AirData, daily PM2.5 (parameter 88101), `daily_88101_YYYY.zip` for 2015 to 2025. https://aqs.epa.gov/aqsweb/airdata/download_files.html
- Counties: `WAcounties.geojson` from the Lab 6 data, reduced to the four counties (`data/counties.geojson`).
- Health category: EPA PM2.5 Air Quality Index breakpoints (2024).

## How the data was prepared

`data/build_data.py` downloads the yearly files and writes `monitors.geojson`, `daily.json` and `county_stats.json`.

1. Keep Washington sites in the four counties.
2. Keep rows with at least 75% of hourly observations and a non-negative daily mean, using 24-hour values.
3. Keep one value per site per day (the lowest POC).
4. Keep every event type, so smoke days that EPA flags as exceptional events stay in the data.
5. A county day is unhealthy when any monitor in that county reads 35.5 µg/m³ or more.

## Limits

- The region has only a small number of monitors, and many measure every third day. A county value reflects the monitors inside it and misses days nobody measured.
- Kitsap County has one monitor, and monitors open and close over the years, so a change from year to year can come from the network.
- About four in five unhealthy county days fall between July and October, the wildfire smoke season. The rest, mostly in winter, can come from other sources such as wood smoke, and the data cannot tell them apart.
- This is a historical record. It is not a forecast and not a health or regulatory assessment.

## Files

- `index.html`: the page (Mapbox GL JS 3.7.0 and D3 7).
- `data/`: the four-county boundaries, the processed data files and `build_data.py`.
