"""ETL Load step: Idempotently load cleaned orders and weather data into SQLite."""

from pathlib import Path

import pandas as pd

from app.database import setup_logging, transaction
from etl.transform import CLEANED_ORDERS_CSV, CLEANED_WEATHER_CSV

logger = setup_logging()


def load_weather_to_db(
    weather_csv: Path = CLEANED_WEATHER_CSV,
    db_path: Path | str | None = None,
) -> int:
    """Load cleaned weather records into SQLite using UPSERT (idempotent)."""
    if not weather_csv.exists():
        return 0

    df = pd.read_csv(weather_csv)
    with transaction(db_path) as conn:
        for _, row in df.iterrows():
            conn.execute(
                """
                INSERT INTO Weather (weather_date, weather_hour, temperature_c, precipitation_mm, weather_condition)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(weather_date, weather_hour) DO UPDATE SET
                    temperature_c = excluded.temperature_c,
                    precipitation_mm = excluded.precipitation_mm,
                    weather_condition = excluded.weather_condition
                """,
                (
                    row["weather_date"],
                    int(row["weather_hour"]),
                    float(row["temperature_c"]),
                    float(row["precipitation_mm"]),
                    row["weather_condition"],
                ),
            )
    logger.info("Loaded %d weather rows into SQLite (idempotent).", len(df))
    return len(df)


def load_orders_to_db(
    orders_csv: Path = CLEANED_ORDERS_CSV,
    db_path: Path | str | None = None,
) -> int:
    """Load cleaned orders, order items, and deliveries into SQLite without duplicates."""
    df = pd.read_csv(orders_csv)
    inserted_count = 0

    with transaction(db_path) as conn:
        # Build a lookup of restaurant_name -> restaurant_id
        rest_rows = conn.execute("SELECT restaurant_id, name FROM Restaurant").fetchall()
        rest_map = {r["name"]: r["restaurant_id"] for r in rest_rows}
        default_rest_id = rest_rows[0]["restaurant_id"] if rest_rows else 1

        # Build a lookup of (weather_date, weather_hour) -> weather_id
        weather_rows = conn.execute("SELECT weather_id, weather_date, weather_hour FROM Weather").fetchall()
        weather_map = {(w["weather_date"], int(w["weather_hour"])): w["weather_id"] for w in weather_rows}

        for idx, row in df.iterrows():
            rest_id = rest_map.get(row["restaurant_name"], default_rest_id)

            # INSERT OR IGNORE prevents duplicate order_code on re-runs
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO Orders (
                    order_code, customer_id, restaurant_id, order_date, total_amount, status
                )
                VALUES (?, ?, ?, ?, ?, 'Delivered')
                """,
                (
                    row["order_code"],
                    int(row["customer_id"]),
                    rest_id,
                    row["order_date"],
                    float(row["total_amount"]),
                ),
            )

            if cur.rowcount == 0:
                # Already exists from a previous ETL run
                continue

            inserted_count += 1
            order_id = cur.lastrowid

            conn.execute(
                """
                INSERT INTO OrderItem (order_id, item_name, quantity, unit_price)
                VALUES (?, ?, ?, ?)
                """,
                (order_id, row["item_name"], int(row["quantity"]), float(row["unit_price"])),
            )

            order_dt_str = str(row["order_date"])
            w_date = order_dt_str[:10]
            w_hour = int(order_dt_str[11:13])
            weather_id = weather_map.get((w_date, w_hour))

            conn.execute(
                """
                INSERT OR IGNORE INTO Delivery (
                    order_id, partner_id, weather_id, promised_delivery_time,
                    actual_delivery_time, delay_minutes, is_on_time
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    int(row["partner_id"]),
                    weather_id,
                    row["promised_delivery_time"],
                    row["actual_delivery_time"],
                    float(row["delay_minutes"]),
                    int(row["is_on_time"]),
                ),
            )

    logger.info("Loaded %d new orders into SQLite (skipped existing).", inserted_count)
    return inserted_count


def run_etl(db_path: Path | str | None = None) -> dict:
    """Run the full Extract -> Transform -> Load pipeline."""
    from etl.extract import fetch_kolkata_weather, generate_synthetic_orders_csv
    from etl.transform import transform_orders, transform_weather

    generate_synthetic_orders_csv()
    try:
        fetch_kolkata_weather()
        transform_weather()
        weather_loaded = load_weather_to_db(db_path=db_path)
    except RuntimeError as exc:
        logger.warning("Weather API skipped during ETL: %s", exc)
        weather_loaded = 0

    df_clean = transform_orders()
    orders_loaded = load_orders_to_db(db_path=db_path)
    return {
        "clean_rows": len(df_clean),
        "orders_loaded": orders_loaded,
        "weather_loaded": weather_loaded,
    }


if __name__ == "__main__":
    summary = run_etl()
    print(f"ETL Summary: {summary}")
