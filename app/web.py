"""MealMate Premium Food-Tech SaaS Web Dashboard."""

import math
import os
import secrets
import sqlite3
import sys
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analysis.analytics import (  # noqa: E402
    explain_index_plan,
    run_pandas_partner_ranking,
    run_sql_partner_ranking,
)
from app.customer import add_customer, list_customers  # noqa: E402
from app.database import get_connection, init_db  # noqa: E402
from app.orders import list_orders, place_order  # noqa: E402
from app.payout import calculate_and_store_payouts  # noqa: E402
from app.restaurant import add_restaurant, delete_restaurant, list_restaurants  # noqa: E402
from etl.load import run_etl  # noqa: E402

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.getenv("MEALMATE_SECRET_KEY") or secrets.token_hex(32)


def _get_csrf_token() -> str:
    """Return or generate a per-session CSRF token."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


@app.context_processor
def inject_csrf_token() -> dict:
    """Make csrf_token available in all Jinja templates."""
    return {"csrf_token": _get_csrf_token()}


@app.before_request
def verify_csrf_token() -> None:
    """Enforce CSRF token validation on all state-changing POST requests."""
    if request.method == "POST":
        token = session.get("csrf_token")
        form_token = request.form.get("csrf_token")
        if not token or not form_token or not secrets.compare_digest(token, form_token):
            abort(403, description="Invalid or missing CSRF token.")


def _get_counts() -> dict:
    """Fetch real row counts for all core tables."""
    conn = get_connection()
    try:
        tables = ["Restaurant", "Customer", "Orders", "OrderItem", "DeliveryPartner", "Delivery", "Weather", "PartnerPayout"]
        return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
    finally:
        conn.close()


@app.route("/")
def index():
    """Overview dashboard."""
    init_db()
    msg = request.args.get("msg", "")
    counts = _get_counts()
    orders = list_orders(limit=6)
    ranking = run_sql_partner_ranking().to_dict(orient="records")

    conn = get_connection()
    try:
        top_restaurants = [
            dict(r)
            for r in conn.execute(
                """
                SELECT r.name, ROUND(SUM(o.total_amount), 2) AS revenue
                FROM Orders o
                JOIN Restaurant r ON o.restaurant_id = r.restaurant_id
                GROUP BY r.restaurant_id
                ORDER BY revenue DESC
                LIMIT 6
                """
            ).fetchall()
        ]
    finally:
        conn.close()

    return render_template(
        "overview.html",
        active_page="overview",
        msg=msg,
        counts=counts,
        orders=orders,
        ranking=ranking,
        top_restaurants=top_restaurants,
    )


@app.route("/restaurants")
def restaurants_page():
    """Restaurants CRUD page with search and pagination."""
    init_db()
    q = request.args.get("q", "").strip().lower()
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1
    per_page = 10

    all_rests = list_restaurants()
    if q:
        all_rests = [r for r in all_rests if q in r["name"].lower() or q in r["cuisine_type"].lower()]

    total_pages = max(1, math.ceil(len(all_rests) / per_page))
    start = (page - 1) * per_page
    return render_template(
        "restaurants.html",
        active_page="restaurants",
        msg=request.args.get("msg", ""),
        restaurants=all_rests[start:start + per_page],
        q=q,
        page=page,
        total_pages=total_pages,
    )


@app.route("/customers")
def customers_page():
    """Customers page."""
    init_db()
    return render_template(
        "customers.html",
        active_page="customers",
        msg=request.args.get("msg", ""),
        customers=list_customers()[:30],
    )


@app.route("/orders")
def orders_page():
    """Orders page with search filter."""
    init_db()
    q = request.args.get("q", "").strip().lower()
    orders = list_orders(limit=50)
    if q:
        orders = [
            o for o in orders
            if q in o["customer_name"].lower() or q in o["restaurant_name"].lower()
        ]
    return render_template(
        "orders.html",
        active_page="orders",
        msg=request.args.get("msg", ""),
        orders=orders[:25],
    )


@app.route("/partners")
def partners_page():
    """Delivery partners & OOP payouts page."""
    init_db()
    payouts = calculate_and_store_payouts("2026-11")
    return render_template(
        "partners.html",
        active_page="partners",
        msg=request.args.get("msg", ""),
        payouts=payouts,
    )


@app.route("/analytics")
def analytics_page():
    """SQL CTE, RANK(), Pandas cross-check, and EXPLAIN QUERY PLAN page."""
    init_db()
    ranking = run_sql_partner_ranking().to_dict(orient="records")
    _ = run_pandas_partner_ranking()
    plan = explain_index_plan()
    return render_template(
        "analytics.html",
        active_page="analytics",
        msg=request.args.get("msg", ""),
        ranking=ranking,
        plan=plan,
    )


@app.route("/etl")
def etl_page():
    """ETL monitoring & Open-Meteo weather page."""
    init_db()
    conn = get_connection()
    try:
        weather = [
            dict(r)
            for r in conn.execute(
                "SELECT weather_date, weather_hour, temperature_c, precipitation_mm, weather_condition "
                "FROM Weather ORDER BY weather_id DESC LIMIT 12"
            ).fetchall()
        ]
    finally:
        conn.close()
    return render_template(
        "etl.html",
        active_page="etl",
        msg=request.args.get("msg", ""),
        weather=weather,
    )


@app.route("/settings")
def settings_page():
    """System settings page."""
    return render_template("settings.html", active_page="settings", msg=request.args.get("msg", ""))


@app.route("/restaurants/add", methods=["POST"])
def create_restaurant():
    """Handle Add Restaurant form."""
    try:
        add_restaurant(
            request.form["name"],
            request.form["address"],
            request.form["cuisine"],
            request.form["phone"],
        )
        return redirect(url_for("restaurants_page", msg="Restaurant added successfully!"))
    except (ValueError, sqlite3.IntegrityError) as exc:
        return redirect(url_for("restaurants_page", msg=f"Error: {exc}"))


@app.route("/restaurants/delete/<int:rid>", methods=["POST"])
def remove_restaurant(rid: int):
    """Handle Delete Restaurant button."""
    delete_restaurant(rid)
    return redirect(url_for("restaurants_page", msg=f"Restaurant ID {rid} deleted."))


@app.route("/customers/add", methods=["POST"])
def create_customer():
    """Handle Add Customer form."""
    try:
        cid = add_customer(request.form["name"], request.form["phone"], None, request.form["address"])
        place_order(cid, 1, [("Chicken Biryani", 1, 260.0)])
        return redirect(url_for("customers_page", msg=f"Customer ID {cid} added with a sample order!"))
    except (ValueError, sqlite3.IntegrityError) as exc:
        return redirect(url_for("customers_page", msg=f"Error: {exc}"))


@app.route("/etl/run", methods=["POST"])
def trigger_etl():
    """Run the idempotent ETL pipeline."""
    summary = run_etl()
    return redirect(url_for("etl_page", msg=f"ETL Complete: {summary}"))


@app.route("/payouts/run", methods=["POST"])
def trigger_payouts():
    """Recalculate OOP partner payouts."""
    res = calculate_and_store_payouts("2026-11")
    return redirect(url_for("partners_page", msg=f"Recalculated payouts for {len(res)} partners."))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
