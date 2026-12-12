"""Unit and integration tests for MealMate Food Delivery Management System."""

import sqlite3
from pathlib import Path

import pytest

from analysis.analytics import (
    explain_index_plan,
    run_pandas_partner_ranking,
    run_sql_partner_ranking,
)
from app.customer import add_customer, delete_customer, list_customers, update_customer
from app.models import FullTimePartner, PartTimePartner, compute_bonus
from app.orders import list_orders, place_order
from app.payout import calculate_and_store_payouts
from app.restaurant import (
    add_restaurant,
    delete_restaurant,
    list_restaurants,
    update_restaurant,
)
from etl.extract import generate_synthetic_orders_csv
from etl.load import load_orders_to_db
from etl.transform import transform_orders


def test_restaurant_crud(temp_db: Path) -> None:
    """Verify Create, Read, Update, Delete for Restaurant."""
    rid = add_restaurant("Test Kitchen", "Park Street, Kolkata", "Bengali", "+919999900001", 4.5, temp_db)
    assert rid > 0
    restaurants = list_restaurants(temp_db)
    assert any(r["name"] == "Test Kitchen" for r in restaurants)

    assert update_restaurant(rid, address="Salt Lake, Kolkata", rating=4.8, db_path=temp_db)
    assert delete_restaurant(rid, db_path=temp_db)


def test_customer_crud(temp_db: Path) -> None:
    """Verify Create, Read, Update, Delete for Customer."""
    cid = add_customer("Test User", "+919999900002", "test@mealmate.in", "Howrah, Kolkata", temp_db)
    assert cid > 0
    customers = list_customers(temp_db)
    assert any(c["name"] == "Test User" for c in customers)

    assert update_customer(cid, address="New Town, Kolkata", db_path=temp_db)
    assert delete_customer(cid, db_path=temp_db)


def test_place_order_and_fk_constraint(temp_db: Path) -> None:
    """Verify order placement and foreign key enforcement."""
    oid = place_order(1, 1, [("Chicken Biryani", 2, 250.0)], order_code="ORD-TEST-1", db_path=temp_db)
    assert oid > 0
    orders = list_orders(limit=5, db_path=temp_db)
    assert any(o["order_code"] == "ORD-TEST-1" and o["total_amount"] == 500.0 for o in orders)

    with pytest.raises(sqlite3.IntegrityError):
        place_order(99999, 1, [("Fish Fry", 1, 180.0)], db_path=temp_db)


def test_oop_partner_payout_hierarchy() -> None:
    """Verify FullTimePartner and PartTimePartner inheritance and overridden payouts."""
    ft = FullTimePartner(1, "Rahul", "+919800000001", "WB02AB1001", base_salary=15000.0)
    pt = PartTimePartner(2, "Amit", "+919800000002", "WB02AB1002", base_salary=0.0)

    ft_payout = ft.calculate_payout(total_deliveries=100, on_time_percentage=96.0)
    pt_payout = pt.calculate_payout(total_deliveries=100, on_time_percentage=92.0)

    assert ft_payout["base_pay"] == 16500.0
    assert ft_payout["bonus_amount"] == 2000.0
    assert ft_payout["total_payout"] == 18500.0

    assert pt_payout["base_pay"] == 5500.0
    assert pt_payout["bonus_amount"] == 1000.0
    assert pt_payout["total_payout"] == 6500.0
    assert compute_bonus(75.0) == 0.0


def test_payout_persistence(temp_db: Path) -> None:
    """Verify OOP payouts are calculated and stored in PartnerPayout."""
    results = calculate_and_store_payouts("2026-11", db_path=temp_db)
    assert len(results) == 12


def test_etl_cleaning_and_idempotency(tmp_path: Path, temp_db: Path) -> None:
    """Verify Pandas cleans >=1000 rows and re-running ETL load creates no duplicates."""
    raw_csv = tmp_path / "raw_orders.csv"
    clean_csv = tmp_path / "cleaned_orders.csv"

    generate_synthetic_orders_csv(output_path=raw_csv, num_unique_orders=1050)
    df_clean = transform_orders(raw_csv_path=raw_csv, output_csv_path=clean_csv)

    assert len(df_clean) == 1050
    assert df_clean["actual_delivery_time"].isna().sum() == 0
    assert df_clean["total_amount"].isna().sum() == 0

    first_load = load_orders_to_db(orders_csv=clean_csv, db_path=temp_db)
    second_load = load_orders_to_db(orders_csv=clean_csv, db_path=temp_db)

    assert first_load == 1050
    assert second_load == 0


def test_sql_and_pandas_crosscheck(temp_db: Path) -> None:
    """Verify SQL CTE/RANK results match Pandas groupby/merge results."""
    sql_df = run_sql_partner_ranking(db_path=temp_db)
    pd_df = run_pandas_partner_ranking(db_path=temp_db)

    assert len(sql_df) == len(pd_df)
    assert list(sql_df["partner_id"]) == list(pd_df["partner_id"])
    assert list(sql_df["on_time_percentage"]) == list(pd_df["on_time_percentage"])
    assert list(sql_df["earned_bonus_inr"]) == list(pd_df["earned_bonus_inr"])

    plan = explain_index_plan(db_path=temp_db)
    assert len(plan["before_index"]) > 0
    assert len(plan["after_index"]) > 0
