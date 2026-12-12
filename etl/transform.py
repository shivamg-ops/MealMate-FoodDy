"""ETL Transform step: Clean raw orders CSV using Pandas and parse weather JSON."""

import json
from pathlib import Path

import pandas as pd

from app.database import BASE_DIR, setup_logging
from etl.extract import RAW_ORDERS_CSV, RAW_WEATHER_JSON

logger = setup_logging()

PROCESSED_DIR = BASE_DIR / "data" / "processed"
CLEANED_ORDERS_CSV = PROCESSED_DIR / "cleaned_orders.csv"
CLEANED_WEATHER_CSV = PROCESSED_DIR / "cleaned_weather.csv"


def _map_weather_code(code: int) -> str:
    """Map WMO weather code to a human-readable condition."""
    if code == 0:
        return "Clear"
    if code in (1, 2, 3):
        return "Cloudy"
    if code in (45, 48):
        return "Fog"
    if 51 <= code <= 67:
        return "Rain"
    if 80 <= code <= 99:
        return "Thunderstorm"
    return "Other"


def transform_orders(
    raw_csv_path: Path = RAW_ORDERS_CSV,
    output_csv_path: Path = CLEANED_ORDERS_CSV,
) -> pd.DataFrame:
    """Clean raw orders data using Pandas and save to processed CSV."""
    output_csv_path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(raw_csv_path)
    raw_count = len(df)

    # 1. Remove duplicate orders based on order_code
    df = df.drop_duplicates(subset=["order_code"], keep="first").copy()

    # 2. Standardize restaurant names (strip whitespace, title case)
    df["restaurant_name"] = df["restaurant_name"].astype(str).str.strip().str.title()

    # 3. Impute missing total_amount using quantity * unit_price
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce").fillna(0.0)
    calculated_amount = (df["quantity"] * df["unit_price"]).round(2)
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce").fillna(calculated_amount)

    # 4. Convert date/time columns using pd.to_datetime
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["promised_delivery_time"] = pd.to_datetime(df["promised_delivery_time"])
    df["actual_delivery_time"] = pd.to_datetime(df["actual_delivery_time"], errors="coerce")

    # 5. Handle missing actual_delivery_time by imputing with promised_delivery_time + median delay
    valid_delays = (df["actual_delivery_time"] - df["promised_delivery_time"]).dt.total_seconds() / 60.0
    median_delay = float(valid_delays.median()) if not valid_delays.dropna().empty else 0.0
    missing_mask = df["actual_delivery_time"].isna()
    df.loc[missing_mask, "actual_delivery_time"] = (
        df.loc[missing_mask, "promised_delivery_time"] + pd.to_timedelta(median_delay, unit="m")
    )

    # 6. Calculate delay_minutes (clamped at 0 for early deliveries) and is_on_time flag
    raw_delay = (df["actual_delivery_time"] - df["promised_delivery_time"]).dt.total_seconds() / 60.0
    df["delay_minutes"] = raw_delay.clip(lower=0.0).round(2)
    df["is_on_time"] = (df["actual_delivery_time"] <= df["promised_delivery_time"]).astype(int)

    # Format timestamps back to ISO strings for SQLite
    for col in ["order_date", "promised_delivery_time", "actual_delivery_time"]:
        df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")

    df.to_csv(output_csv_path, index=False)
    logger.info(
        "Transformed orders: %d raw rows -> %d clean rows (removed %d duplicates)",
        raw_count,
        len(df),
        raw_count - len(df),
    )
    return df


def transform_weather(
    raw_json_path: Path = RAW_WEATHER_JSON,
    output_csv_path: Path = CLEANED_WEATHER_CSV,
) -> pd.DataFrame:
    """Transform Open-Meteo JSON into a clean tabular DataFrame."""
    output_csv_path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.loads(raw_json_path.read_text(encoding="utf-8"))
    hourly = payload.get("hourly", {})

    df = pd.DataFrame({
        "timestamp": hourly.get("time", []),
        "temperature_c": hourly.get("temperature_2m", []),
        "precipitation_mm": hourly.get("precipitation", []),
        "weathercode": hourly.get("weathercode", []),
    })
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["weather_date"] = df["timestamp"].dt.strftime("%Y-%m-%d")
    df["weather_hour"] = df["timestamp"].dt.hour
    df["weather_condition"] = df["weathercode"].astype(int).apply(_map_weather_code)

    clean_df = df[["weather_date", "weather_hour", "temperature_c", "precipitation_mm", "weather_condition"]]
    clean_df.to_csv(output_csv_path, index=False)
    logger.info("Transformed %d hourly weather rows.", len(clean_df))
    return clean_df


if __name__ == "__main__":
    transform_orders()
    if RAW_WEATHER_JSON.exists():
        transform_weather()
