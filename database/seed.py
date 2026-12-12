"""Seed script to populate MealMate SQLite database with Kolkata synthetic data."""

import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.database import init_db, transaction  # noqa: E402

KOLKATA_AREAS = [
    "Park Street", "Salt Lake", "New Town", "Ballygunge", "Gariahat",
    "Howrah", "Dum Dum", "Jadavpur", "Behala", "Alipore",
    "Tollygunge", "Esplanade", "Rajarhat", "Shyambazar", "Kankurgachi",
]

CUISINES = ["Bengali", "North Indian", "Mughlai", "Chinese", "South Indian", "Fast Food", "Biryani"]

RESTAURANT_PREFIXES = [
    "Bengal", "Kolkata", "Royal", "Spice", "Bhojohori", "Arsalan", "Oh!",
    "Dada", "Nizam", "Flurys", "Kasturi", "Peter", "Golden", "Saffron",
    "Tandoor", "Momo", "Haka", "Koshe", "6 Ballygunge", "Aminia",
]

RESTAURANT_SUFFIXES = [
    "Kitchen", "Bites", "Darbar", "Express", "Hub", "Palace", "Corner", "Dine", "Zaika", "Point"
]


def seed_database(db_path: Path | str | None = None, num_restaurants: int = 50) -> None:
    """Initialize schema and insert synthetic Kolkata records idempotently."""
    init_db(db_path)

    with transaction(db_path) as conn:
        existing = conn.execute("SELECT COUNT(*) FROM Restaurant").fetchone()[0]
        if existing > 0:
            return

        rng = random.Random(42)

        # 1. Seed 50 Kolkata Restaurants
        used_names = set()
        for i in range(1, num_restaurants + 1):
            while True:
                name = f"{rng.choice(RESTAURANT_PREFIXES)} {rng.choice(RESTAURANT_SUFFIXES)} {i}"
                if name not in used_names:
                    used_names.add(name)
                    break
            area = rng.choice(KOLKATA_AREAS)
            cuisine = rng.choice(CUISINES)
            phone = f"+9198300{i:05d}"
            rating = round(rng.uniform(3.5, 4.9), 1)
            conn.execute(
                """
                INSERT INTO Restaurant (name, address, cuisine_type, phone, rating)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, f"{rng.randint(1, 250)}, {area}, Kolkata", cuisine, phone, rating),
            )

        # 2. Seed 30 Customers
        first_names = ["Aarav", "Ananya", "Rohan", "Sneha", "Vikram", "Pooja", "Siddharth", "Ritika", "Kunal", "Meera"]
        last_names = ["Sen", "Chatterjee", "Roy", "Banerjee", "Mukherjee", "Das", "Ghosh", "Bose", "Dutta", "Sarkar"]
        for i in range(1, 31):
            name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
            phone = f"+9198310{i:05d}"
            email = f"customer{i}@mealmate.in"
            area = rng.choice(KOLKATA_AREAS)
            conn.execute(
                """
                INSERT INTO Customer (name, phone, email, address)
                VALUES (?, ?, ?, ?)
                """,
                (name, phone, email, f"Flat {rng.randint(101, 905)}, {area}, Kolkata"),
            )

        # 3. Seed 12 Delivery Partners (6 full-time, 6 part-time)
        partner_names = [
            "Rahul Sharma", "Amit Verma", "Priya Das", "Suresh Mondal",
            "Bikash Roy", "Rakesh Kumar", "Deepak Singh", "Neha Sen",
            "Arjun Ghosh", "Karan Patel", "Manoj Tiwari", "Soumya Bose",
        ]
        for idx, pname in enumerate(partner_names, start=1):
            ptype = "full_time" if idx <= 6 else "part_time"
            base_salary = 15000.0 if ptype == "full_time" else 0.0
            conn.execute(
                """
                INSERT INTO DeliveryPartner (name, phone, partner_type, vehicle_number, base_salary)
                VALUES (?, ?, ?, ?, ?)
                """,
                (pname, f"+9198320{idx:05d}", ptype, f"WB02AB{1000 + idx}", base_salary),
            )

        # 4. Seed 60 Sample Orders + OrderItems + Deliveries
        base_dt = datetime(2026, 11, 1, 12, 0, 0)
        menu_items = [
            ("Kolkata Chicken Biryani", 260.0),
            ("Mutton Kosha", 340.0),
            ("Paneer Butter Masala", 220.0),
            ("Chilli Chicken", 210.0),
            ("Fish Fry", 180.0),
            ("Veg Fried Rice", 160.0),
        ]
        for i in range(1, 61):
            cust_id = rng.randint(1, 30)
            rest_id = rng.randint(1, num_restaurants)
            partner_id = rng.randint(1, 12)
            order_dt = base_dt + timedelta(hours=i * 3, minutes=rng.randint(0, 45))
            item_name, unit_price = rng.choice(menu_items)
            qty = rng.randint(1, 3)
            total_amt = round(unit_price * qty, 2)

            cur = conn.execute(
                """
                INSERT INTO Orders (order_code, customer_id, restaurant_id, order_date, total_amount, status)
                VALUES (?, ?, ?, ?, ?, 'Delivered')
                """,
                (f"ORD-SEED-{i:04d}", cust_id, rest_id, order_dt.strftime("%Y-%m-%d %H:%M:%S"), total_amt),
            )
            order_id = cur.lastrowid

            conn.execute(
                """
                INSERT INTO OrderItem (order_id, item_name, quantity, unit_price)
                VALUES (?, ?, ?, ?)
                """,
                (order_id, item_name, qty, unit_price),
            )

            promised_dt = order_dt + timedelta(minutes=35)
            delay = rng.choice([-5, -2, 0, 0, 3, 8, 12])
            actual_dt = promised_dt + timedelta(minutes=delay)
            is_on_time = 1 if actual_dt <= promised_dt else 0

            conn.execute(
                """
                INSERT INTO Delivery (
                    order_id, partner_id, promised_delivery_time,
                    actual_delivery_time, delay_minutes, is_on_time
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    partner_id,
                    promised_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    actual_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    float(max(0, delay)),
                    is_on_time,
                ),
            )


if __name__ == "__main__":
    seed_database()
    print("MealMate database initialized and seeded successfully.")
