"""Lightweight Flask Web Dashboard for MealMate (Browser Demo & Recording)."""

import sys
from pathlib import Path

from flask import Flask, redirect, render_template_string, request, url_for

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from analysis.analytics import (  # noqa: E402
    explain_index_plan,
    run_pandas_partner_ranking,
    run_sql_partner_ranking,
)
from app.customer import add_customer  # noqa: E402
from app.database import get_connection, init_db  # noqa: E402
from app.orders import list_orders, place_order  # noqa: E402
from app.payout import calculate_and_store_payouts  # noqa: E402
from app.restaurant import add_restaurant, delete_restaurant, list_restaurants  # noqa: E402
from etl.load import run_etl  # noqa: E402

app = Flask(__name__)

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MealMate – Kolkata Food Delivery Dashboard</title>
  <style>
    :root { --bg: #0f172a; --card: #1e293b; --text: #f8fafc; --muted: #94a3b8; --accent: #38bdf8; --ok: #22c55e; }
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 24px; }
    .container { max-width: 1150px; margin: 0 auto; }
    h1 { margin: 0 0 4px; font-size: 26px; }
    .sub { color: var(--muted); margin-bottom: 20px; font-size: 14px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 20px; }
    .stat { background: var(--card); padding: 14px; border-radius: 10px; border: 1px solid #334155; }
    .stat .val { font-size: 22px; font-weight: 700; color: var(--accent); }
    .stat .lbl { font-size: 12px; color: var(--muted); }
    .card { background: var(--card); padding: 18px; border-radius: 10px; border: 1px solid #334155; margin-bottom: 18px; }
    .card h2 { margin-top: 0; font-size: 17px; border-bottom: 1px solid #334155; padding-bottom: 8px; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid #334155; }
    th { color: var(--muted); font-weight: 600; }
    form.inline { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
    input, select, button { padding: 8px 10px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: var(--text); font-size: 13px; }
    button { background: var(--accent); color: #0f172a; font-weight: 600; border: none; cursor: pointer; }
    button.danger { background: #ef4444; color: #fff; padding: 4px 8px; font-size: 12px; }
    .msg { background: #064e3b; color: #a7f3d0; padding: 10px 14px; border-radius: 8px; margin-bottom: 16px; font-size: 13px; }
    .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
    @media (max-width: 800px) { .two-col { grid-template-columns: 1fr; } }
    code { background: #0f172a; padding: 2px 6px; border-radius: 4px; font-size: 12px; }
  </style>
</head>
<body>
<div class="container">
  <h1>MealMate – Food Delivery Management & Analytics</h1>
  <div class="sub">Case Study No. 5 (Variant E – Kolkata) | Student: Shivam Gupta (Roll No: 29)</div>

  {% if msg %}<div class="msg">{{ msg }}</div>{% endif %}

  <div class="grid">
    {% for tbl, cnt in counts.items() %}
      <div class="stat"><div class="val">{{ cnt }}</div><div class="lbl">{{ tbl }}</div></div>
    {% endfor %}
  </div>

  <div class="card">
    <h2>1. ETL Pipeline & Open-Meteo Weather</h2>
    <form method="post" action="{{ url_for('trigger_etl') }}" class="inline">
      <button type="submit">Run Re-Runnable ETL Pipeline (Extract → Transform → Load)</button>
    </form>
    <table>
      <tr><th>Date</th><th>Hour</th><th>Temp (°C)</th><th>Rain (mm)</th><th>Condition</th></tr>
      {% for w in weather %}
      <tr><td>{{ w.weather_date }}</td><td>{{ w.weather_hour }}:00</td><td>{{ w.temperature_c }}</td><td>{{ w.precipitation_mm }}</td><td>{{ w.weather_condition }}</td></tr>
      {% endfor %}
    </table>
  </div>

  <div class="two-col">
    <div class="card">
      <h2>2. Restaurants (CRUD)</h2>
      <form method="post" action="{{ url_for('create_restaurant') }}" class="inline">
        <input name="name" placeholder="Name" required />
        <input name="address" placeholder="Kolkata Area" required />
        <input name="cuisine" placeholder="Cuisine" value="Bengali" required />
        <input name="phone" placeholder="+9198300..." required />
        <button type="submit">Add</button>
      </form>
      <table>
        <tr><th>ID</th><th>Name</th><th>Cuisine</th><th>Rating</th><th>Action</th></tr>
        {% for r in restaurants %}
        <tr>
          <td>{{ r.restaurant_id }}</td><td>{{ r.name }}</td><td>{{ r.cuisine_type }}</td><td>{{ r.rating }}</td>
          <td><form method="post" action="{{ url_for('remove_restaurant', rid=r.restaurant_id) }}" style="margin:0"><button class="danger" type="submit">Delete</button></form></td>
        </tr>
        {% endfor %}
      </table>
    </div>

    <div class="card">
      <h2>3. Customers & Recent Orders</h2>
      <form method="post" action="{{ url_for('create_customer') }}" class="inline">
        <input name="name" placeholder="Customer Name" required />
        <input name="phone" placeholder="+9198310..." required />
        <input name="address" placeholder="Address" required />
        <button type="submit">Add Customer</button>
      </form>
      <table>
        <tr><th>Order</th><th>Customer</th><th>Restaurant</th><th>Amount</th><th>Status</th></tr>
        {% for o in orders %}
        <tr><td>{{ o.order_id }}</td><td>{{ o.customer_name }}</td><td>{{ o.restaurant_name }}</td><td>INR {{ o.total_amount }}</td><td>{{ o.status }}</td></tr>
        {% endfor %}
      </table>
    </div>
  </div>

  <div class="card">
    <h2>4. OOP Delivery Partner Payouts (FullTimePartner vs PartTimePartner)</h2>
    <form method="post" action="{{ url_for('trigger_payouts') }}" class="inline">
      <button type="submit">Recalculate Monthly Payouts (OOP)</button>
    </form>
    <table>
      <tr><th>Partner</th><th>Type</th><th>Deliveries</th><th>On-Time %</th><th>Base Pay</th><th>Bonus</th><th>Total Payout</th></tr>
      {% for p in payouts %}
      <tr>
        <td>{{ p.name }}</td><td><code>{{ p.partner_type }}</code></td><td>{{ p.total_deliveries }}</td>
        <td>{{ p.on_time_percentage }}%</td><td>INR {{ p.base_pay }}</td><td>INR {{ p.bonus_amount }}</td><td><b>INR {{ p.total_payout }}</b></td>
      </tr>
      {% endfor %}
    </table>
  </div>

  <div class="card">
    <h2>5. SQL (CTE + RANK) vs Pandas Cross-Check & EXPLAIN QUERY PLAN</h2>
    <table>
      <tr><th>Rank</th><th>Partner</th><th>Type</th><th>Total</th><th>On-Time</th><th>On-Time %</th><th>Bonus</th></tr>
      {% for row in ranking %}
      <tr>
        <td>#{{ row.performance_rank }}</td><td>{{ row.partner_name }}</td><td>{{ row.partner_type }}</td>
        <td>{{ row.total_deliveries }}</td><td>{{ row.on_time_deliveries }}</td><td>{{ row.on_time_percentage }}%</td><td>INR {{ row.earned_bonus_inr }}</td>
      </tr>
      {% endfor %}
    </table>
    <p style="font-size:12px;color:#94a3b8;margin-top:10px;">
      <b>EXPLAIN QUERY PLAN Before Index:</b> <code>{{ plan.before_index[0].detail }}</code><br/>
      <b>EXPLAIN QUERY PLAN After Index:</b> <code>{{ plan.after_index[0].detail }}</code>
    </p>
  </div>
</div>
</body>
</html>"""


@app.route("/")
def index():
    """Render the main MealMate dashboard."""
    init_db()
    msg = request.args.get("msg", "")
    conn = get_connection()
    try:
        tables = [
            "Restaurant", "Customer", "Orders", "OrderItem",
            "DeliveryPartner", "Delivery", "Weather", "PartnerPayout",
        ]
        counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
        weather = [
            dict(r)
            for r in conn.execute(
                "SELECT weather_date, weather_hour, temperature_c, precipitation_mm, weather_condition "
                "FROM Weather ORDER BY weather_id DESC LIMIT 6"
            ).fetchall()
        ]
    finally:
        conn.close()

    restaurants = list_restaurants()[:8]
    orders = list_orders(limit=8)
    payouts = calculate_and_store_payouts("2026-11")
    ranking = run_sql_partner_ranking().head(8).to_dict(orient="records")
    _ = run_pandas_partner_ranking()
    plan = explain_index_plan()

    return render_template_string(
        TEMPLATE,
        msg=msg,
        counts=counts,
        weather=weather,
        restaurants=restaurants,
        orders=orders,
        payouts=payouts,
        ranking=ranking,
        plan=plan,
    )


@app.route("/restaurants/add", methods=["POST"])
def create_restaurant():
    """Handle Add Restaurant form."""
    add_restaurant(
        request.form["name"],
        request.form["address"],
        request.form["cuisine"],
        request.form["phone"],
    )
    return redirect(url_for("index", msg="Restaurant added successfully!"))


@app.route("/restaurants/delete/<int:rid>", methods=["POST"])
def remove_restaurant(rid: int):
    """Handle Delete Restaurant button."""
    delete_restaurant(rid)
    return redirect(url_for("index", msg=f"Restaurant ID {rid} deleted."))


@app.route("/customers/add", methods=["POST"])
def create_customer():
    """Handle Add Customer form."""
    cid = add_customer(
        request.form["name"],
        request.form["phone"],
        None,
        request.form["address"],
    )
    place_order(cid, 1, [("Chicken Biryani", 1, 260.0)])
    return redirect(url_for("index", msg=f"Customer ID {cid} added with a sample order!"))


@app.route("/etl/run", methods=["POST"])
def trigger_etl():
    """Run the idempotent ETL pipeline from the browser."""
    summary = run_etl()
    return redirect(url_for("index", msg=f"ETL Complete: {summary}"))


@app.route("/payouts/run", methods=["POST"])
def trigger_payouts():
    """Recalculate OOP partner payouts."""
    res = calculate_and_store_payouts("2026-11")
    return redirect(url_for("index", msg=f"Recalculated payouts for {len(res)} partners."))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=False)
