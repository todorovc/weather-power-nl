"""Load, validate and merge the two data sources into one hourly table.

Source 1: Ember - European Wholesale Electricity Price Data (hourly, NL column/file)
Source 2: Open-Meteo - Historical Weather API (hourly, several NL locations)

The Ember file layout is detected by column name (a column containing "UTC" for the
timestamp and a column containing "Price" for the price). Check this against the file you
download and adjust PRICE_* patterns if needed.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


# --------------------------------------------------------------------------- prices
def load_prices(path: Path, country: str = "Netherlands") -> pd.DataFrame:
    """Load Ember hourly day-ahead prices for one country.

    Returns a DataFrame indexed by UTC timestamp with one column: ``price_eur_mwh``.
    """
    df = pd.read_csv(path)

    if "Country" in df.columns:
        df = df[df["Country"] == country]

    time_col = next((c for c in df.columns if "utc" in c.lower()), None)
    price_col = next((c for c in df.columns if "price" in c.lower()), None)
    if time_col is None or price_col is None:
        raise ValueError(
            f"Could not find UTC time / price columns in {path.name}: {list(df.columns)}"
        )

    out = pd.DataFrame(
        {
            "time": pd.to_datetime(df[time_col], utc=True),
            "price_eur_mwh": pd.to_numeric(df[price_col], errors="coerce"),
        }
    )
    return out.set_index("time").sort_index()


# --------------------------------------------------------------------------- weather
def load_weather(weather_dir: Path) -> pd.DataFrame:
    """Load all per-location weather CSVs and pivot to wide format.

    Columns become ``<variable>__<location>``, e.g. ``wind_speed_100m__den_helder``.
    """
    files = sorted(weather_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No weather CSVs in {weather_dir}. Run download_weather.py")

    long = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)
    long["time"] = pd.to_datetime(long["time"], utc=True)

    wide = long.pivot(index="time", columns="location")
    wide.columns = [f"{var}__{loc}" for var, loc in wide.columns]
    return wide.sort_index()


def add_national_averages(weather: pd.DataFrame) -> pd.DataFrame:
    """Add simple (unweighted) averages across locations for each weather variable."""
    weather = weather.copy()
    variables = {c.split("__")[0] for c in weather.columns}
    for var in sorted(variables):
        cols = [c for c in weather.columns if c.startswith(f"{var}__")]
        weather[f"{var}__mean"] = weather[cols].mean(axis=1)
    return weather


# --------------------------------------------------------------------------- validation
def validation_report(df: pd.DataFrame, name: str) -> pd.Series:
    """Basic checks: time range, duplicates, gaps in the hourly index, missing values."""
    expected = pd.date_range(df.index.min(), df.index.max(), freq="h", tz="UTC")
    return pd.Series(
        {
            "source": name,
            "start": df.index.min(),
            "end": df.index.max(),
            "rows": len(df),
            "duplicate_timestamps": int(df.index.duplicated().sum()),
            "missing_hours": len(expected.difference(df.index)),
            "missing_values": int(df.isna().sum().sum()),
        }
    )


# --------------------------------------------------------------------------- merge
def add_calendar_features(df: pd.DataFrame, tz: str = "Europe/Amsterdam") -> pd.DataFrame:
    """Calendar features in local time (demand follows local clock, not UTC)."""
    df = df.copy()
    local = df.index.tz_convert(tz)
    df["hour_local"] = local.hour
    df["dayofweek"] = local.day_of_week
    df["month"] = local.month
    df["is_weekend"] = (local.day_of_week >= 5).astype(int)
    return df


def build_dataset(prices: pd.DataFrame, weather: pd.DataFrame) -> pd.DataFrame:
    """Inner-join prices and weather on the UTC hour and add calendar features."""
    prices = prices[~prices.index.duplicated(keep="first")]
    weather = weather[~weather.index.duplicated(keep="first")]
    merged = prices.join(weather, how="inner")
    merged = merged.dropna(subset=["price_eur_mwh"])
    return add_calendar_features(merged)


def main() -> None:
    price_files = sorted((RAW_DIR / "prices").glob("*.csv"))
    if not price_files:
        raise FileNotFoundError("Put the Ember hourly CSV for NL in data/raw/prices/")

    prices = load_prices(price_files[0])
    weather = add_national_averages(load_weather(RAW_DIR / "weather"))

    print(pd.DataFrame([validation_report(prices, "prices"),
                        validation_report(weather, "weather")]).T)

    data = build_dataset(prices, weather)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    out = PROCESSED_DIR / "nl_hourly.parquet"
    data.to_parquet(out)
    print(f"saved merged dataset: {data.shape} -> {out}")


if __name__ == "__main__":
    main()
