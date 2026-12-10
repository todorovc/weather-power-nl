"""Download hourly historical weather for several Dutch locations from Open-Meteo.

Source: Open-Meteo Historical Weather API (https://open-meteo.com/en/docs/historical-weather-api)
Licence: CC BY 4.0 - attribution required (see README / References).

Usage:
    python src/download_weather.py --start 2023-01-01 --end 2025-12-31
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
import requests

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

# Points chosen to represent onshore wind, offshore wind and solar across the country.
# TODO: justify the choice of locations in the notebook (or change them).
LOCATIONS: dict[str, tuple[float, float]] = {
    "de_bilt": (52.10, 5.18),        # centre of NL (KNMI main station)
    "den_helder": (52.96, 4.76),     # coastal, north-west
    "north_sea_offshore": (52.85, 3.85),  # approx. offshore wind area west of IJmuiden
    "groningen": (53.22, 6.57),      # north-east, onshore wind
    "eindhoven": (51.44, 5.48),      # south, solar
}

HOURLY_VARIABLES = [
    "temperature_2m",
    "wind_speed_100m",
    "shortwave_radiation",
    "cloud_cover",
]

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "weather"


def fetch_location(name: str, lat: float, lon: float, start: str, end: str) -> pd.DataFrame:
    """Fetch hourly weather for one location and return a tidy DataFrame (UTC timestamps)."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(HOURLY_VARIABLES),
        "timezone": "GMT",          # keep everything in UTC; convert later if needed
        "wind_speed_unit": "ms",    # m/s instead of the default km/h
    }
    response = requests.get(ARCHIVE_URL, params=params, timeout=120)
    response.raise_for_status()
    hourly = response.json()["hourly"]

    df = pd.DataFrame(hourly)
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df.insert(1, "location", name)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2023-01-01", help="start date YYYY-MM-DD")
    parser.add_argument("--end", default="2025-12-31", help="end date YYYY-MM-DD")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name, (lat, lon) in LOCATIONS.items():
        out = RAW_DIR / f"{name}.csv"
        if out.exists():
            print(f"skip {name}: {out.name} already exists")
            continue
        df = fetch_location(name, lat, lon, args.start, args.end)
        df.to_csv(out, index=False)
        print(f"saved {name}: {len(df):,} rows -> {out}")
        time.sleep(1)  # be polite to the free API


if __name__ == "__main__":
    main()
