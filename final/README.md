# Smoke Days in the Puget Sound (GEOG 458 Final Project)

Author: Bamlaku Asmare (UW). Live map: https://bamlaku7.github.io/geog458new/final/

## What it shows

The map displays annual counts of unhealthy air days between 2015 and 2025 in King, Kitsap, Pierce, and Snohomish Counties. Unhealthy days include any day with measured PM2.5 levels of 35.5 µg/m³ or greater in any monitor. The Environmental Protection Agency (EPA) classifies the level as being unhealthy for sensitive groups. The map begins with the year 2020, during which an unhealthy smoke episode took place in September.

Audience: The map can be used by Seattle-area residents and UW students interested in knowing how many days their county has unhealthy air. Those who have asthma and/or exercise outdoors can find it particularly useful.

## How to use it

Press play or move the year slider to view data. Hover over a county or monitor to view its popup. Click on a county or use county buttons to select it and zoom in. Click on an empty space on the map or press Esc to reset to all four counties. Click on a bar on the yearly chart to view that year. Slide across the daily chart to view readings for individual days.

## Parts of the page

Each county is shaded based on the count of unhealthy days within that county. The six color classes span from lighter to darker shades. The circle marker symbolizes the monitors; the bigger the circle, the larger the yearly average. The map displays the locations of the monitors on the year's most polluted day in a small map. Monitor colors reflect EPA air quality levels.

There is a chart displaying the number of unhealthy days per year. Another chart displays daily PM2.5 readings for the selected year, where a horizontal line marks 35.5 µg/m³. The map uses an Albers equal-area conic projection centered on Puget Sound, and a scale bar is provided for measuring distances.

## Mapbox GL JS features beyond the labs

Colors of counties, size of monitors, and hover outlines are updated dynamically without loading new data. There is a second map following the first one; clicking on a county in it will automatically zoom in on that county.

Features used: feature state with `promoteId`, the `albers` map projection, `ScaleControl`, a second linked map, and `fitBounds` with `d3.geoBounds`.

## Data

Daily PM2.5 readings are collected using EPA AirData dataset, one file per year between 2015 and 2025. County boundaries are taken from the Lab 6 dataset and limited to the four counties. Health levels are based on the EPA PM2.5 Air Quality Index breakpoints from 2024.

EPA AirData: https://aqs.epa.gov/aqsweb/airdata/download_files.html (parameter 88101, `daily_88101_YYYY.zip`). Counties: `data/counties.geojson`.

## How the data was prepared

The script downloads the annual files and creates three data files. It includes sites in Washington in the four counties and days on which monitors took at least 75% of their hourly readings. Daily averages must be zero or greater. The script uses 24-hour data and keeps one data point per site per day, which is the lowest POC number – the EPA's code for the instrument. The script includes all event types, including smoke days flagged by EPA as an exceptional event. A county day is considered unhealthy if at least one monitor in the county reports 35.5 µg/m³ or more.

## Limits

There are around a dozen monitors in the area, and many of them take readings every third day. County data are limited to the monitors in that particular county and do not consider the days without measurement. There is one monitor in Kitsap County. Sites can open or close, therefore the change between the years may be due to the changes in monitoring rather than in air quality. Four out of five unhealthy days occur between July and October, which is the time of the year with wildfires smoke. The rest of the days are mostly in the winter and may be related to wood smoke or lack of air movement.

## Files

- `index.html`: the page. It uses Mapbox GL JS 3.7.0 and D3 7.
- `data/`: the county lines, the data files and `build_data.py`.
