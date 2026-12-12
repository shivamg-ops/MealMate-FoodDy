"""ETL Extract step: Generate synthetic dirty CSV (>=1000 rows) and fetch Open-Meteo weather."""

import csv
import json
import os
import random
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import requests

from app.database import BASE_DIR, setup_logging

logger = setup_logging()

RAW_DIR = BASE_DIR / "data" / "raw"
RAW_ORDERS_CSV = RAW_DIR / "raw_orders.csv"
RAW_WEATHER_JSON = RAW_DIR / "kolkata_weather.json"

OPEN_METEO_URL = os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com/v1/forecast")
KOLKATA_LAT = float(os.getenv("MEALMATE_LAT", "22.5726"))
KOLKATA_LON = float(os.getenv("MEALMATE_LON", "88.3639"))


def generate_synthetic_orders_csv(
    output_path: Path = RAW_ORDERS_CSV,
    num_unique_orders: int = 1100,
) -> Path:
    """Generate >=1,000 synthetic order records with realistic data-quality issues."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rng = random.Random(101)

    restaurants = [
        "Arsalan Biryani", "  arsalan biryani ", "ARSALAN BIRYANI",
        "Bhojohori Manna", "bhojohori manna", "Peter Cat", "peter cat ",
        "Oh! Calcutta", "oh! calcutta", "Aminia", "Kasturi", "Flurys",
    ]
    items = [
        ("Chicken Biryani", 260.0),
        ("Mutton Kosha", 340.0),
        ("Fish Fry", 180.0),
        ("Paneer Tikka", 220.0),
        ("Chilli Chicken", 210.0),
    ]

    base_dt = datetime(2026, 11, 1, 11, 0, 0)
    rows = []

    for i in range(1, num_unique_orders + 1):
        order_code = f"ORD-ETL-{i:04d}"
        cust_id = rng.randint(1, 30)
        rest_name = rng.choice(restaurants)
        partner_id = rng.randint(1, 12)
        order_dt = base_dt + timedelta(minutes=i * 20)
        promised_dt = order_dt + timedelta(minutes=35)
        delay = rng.choice([-4, -2, 0, 0, 2, 5, 10, 15])
        actual_dt = promised_dt + timedelta(minutes=delay)

        item_name, unit_price = rng.choice(items)
        qty = rng.randint(1, 3)
        total_amount = round(qty * unit_price, 2)

        # Inject realistic missing values (~4% missing delivery time, ~3% missing total_amount)
        actual_str = "" if rng.random() < 0.04 else actual_dt.strftime("%Y-%m-%d %H:%M:%S")
        amount_str = "" if rng.random() < 0.03 else str(total_amount)

        row = {
            "order_code": order_code,
            "customer_id": cust_id,
            "restaurant_name": rest_name,
            "partner_id": partner_id,
            "order_date": order_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "promised_delivery_time": promised_dt.strftime("%Y-%m-%d %H:%M:%S"),
            "actual_delivery_time": actual_str,
            "item_name": item_name,
            "quantity": qty,
            "unit_price": unit_price,
            "total_amount": amount_str,
        }
        rows.append(row)

        # Inject ~8% duplicate order records
        if rng.random() < 0.08:
            rows.append(dict(row))

    fieldnames = list(rows[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    logger.info("Extracted %d synthetic raw order rows to %s", len(rows), output_path)
    return output_path


def fetch_kolkata_weather(output_path: Path = RAW_WEATHER_JSON) -> Path:
    """Fetch Kolkata hourly weather data from Open-Meteo API with error handling."""
    parsed = urlparse(OPEN_METEO_URL)
    if parsed.scheme != "https" or parsed.netloc != "api.open-meteo.com":
        raise ValueError(f"Untrusted weather API URL: {OPEN_METEO_URL}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    params = {
        "latitude": KOLKATA_LAT,
        "longitude": KOLKATA_LON,
        "hourly": "temperature_2m,precipitation,weathercode",
        "timezone": "Asia/Kolkata",
        "forecast_days": 3,
    }
    try:
        response = requests.get(OPEN_METEO_URL, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        logger.info("Fetched Kolkata weather data from Open-Meteo API.")
    except requests.RequestException as exc:
        logger.error("Open-Meteo API request failed: %s", exc)
        raise RuntimeError(f"Failed to fetch Open-Meteo weather data: {exc}") from exc

    return output_path


if __name__ == "__main__":
    generate_synthetic_orders_csv()
    fetch_kolkata_weather()
