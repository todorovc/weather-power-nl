"""Small tests for the data pipeline, using synthetic data (run: python -m pytest)."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import data_prep  # noqa: E402


def _fake_prices(tmp_path: Path) -> Path:
    times = pd.date_range("2024-03-30", periods=72, freq="h", tz="UTC")  # spans DST change
    df = pd.DataFrame(
        {
            "Country": "Netherlands",
            "Datetime (UTC)": times.strftime("%Y-%m-%d %H:%M:%S"),
            "Price (EUR/MWhe)": range(72),
        }
    )
    path = tmp_path / "nl.csv"
    df.to_csv(path, index=False)
    return path


def _fake_weather(tmp_path: Path) -> Path:
    wdir = tmp_path / "weather"
    wdir.mkdir()
    times = pd.date_range("2024-03-30", periods=72, freq="h", tz="UTC")
    for loc in ["a", "b"]:
        pd.DataFrame(
            {"time": times, "location": loc, "wind_speed_100m": 5.0, "temperature_2m": 10.0}
        ).to_csv(wdir / f"{loc}.csv", index=False)
    return wdir


def test_pipeline_merges_on_utc_hour(tmp_path):
    prices = data_prep.load_prices(_fake_prices(tmp_path))
    weather = data_prep.add_national_averages(data_prep.load_weather(_fake_weather(tmp_path)))
    data = data_prep.build_dataset(prices, weather)

    assert len(data) == 72
    assert "wind_speed_100m__mean" in data.columns
    assert data.index.tz is not None
    report = data_prep.validation_report(data, "merged")
    assert report["missing_hours"] == 0
    assert report["duplicate_timestamps"] == 0


def test_local_hour_respects_dst(tmp_path):
    prices = data_prep.load_prices(_fake_prices(tmp_path))
    data = data_prep.add_calendar_features(prices)
    # 2024-03-31 01:00 UTC is 03:00 CEST (clocks jumped from 02:00 to 03:00)
    assert data.loc["2024-03-31 01:00:00+00:00", "hour_local"] == 3
