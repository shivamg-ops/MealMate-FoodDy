"""SQL and Pandas cross-check analytics for MealMate."""

from pathlib import Path
import pandas as pd

from app.database import BASE_DIR, get_connection, setup_logging
from app.models import compute_bonus

logger = setup_logging()
QUERIES_PATH = BASE_DIR / "analysis" / "queries.sql"


def run_sql_partner_ranking(db_path: Path | str | None = None) -> pd.DataFrame:
    """Execute SQL CTE + RANK() query for delivery partner performance."""
    conn = get_connection(db_path)
    try:
        query = """
        WITH PartnerStats AS (
            SELECT
                dp.partner_id,
                dp.name AS partner_name,
                dp.partner_type,
                COUNT(d.delivery_id) AS total_deliveries,
                COALESCE(SUM(d.is_on_time), 0) AS on_time_deliveries,
                ROUND(
                    CASE WHEN COUNT(d.delivery_id) > 0
                         THEN (SUM(d.is_on_time) * 100.0) / COUNT(d.delivery_id)
                         ELSE 0.0
                    END, 2
                ) AS on_time_percentage
            FROM DeliveryPartner dp
            LEFT JOIN Delivery d ON dp.partner_id = d.partner_id
            GROUP BY dp.partner_id, dp.name, dp.partner_type
            HAVING COUNT(d.delivery_id) > 0
        )
        SELECT
            RANK() OVER (ORDER BY on_time_percentage DESC, total_deliveries DESC) AS performance_rank,
            partner_id,
            partner_name,
            partner_type,
            total_deliveries,
            on_time_deliveries,
            on_time_percentage,
            CASE
                WHEN on_time_percentage >= 95.0 THEN 2000.0
                WHEN on_time_percentage >= 90.0 THEN 1000.0
                WHEN on_time_percentage >= 80.0 THEN 500.0
                ELSE 0.0
            END AS earned_bonus_inr
        FROM PartnerStats
        ORDER BY performance_rank, partner_id;
        """
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()


def run_pandas_partner_ranking(db_path: Path | str | None = None) -> pd.DataFrame:
    """Compute delivery partner performance using Pandas groupby + merge to cross-check SQL."""
    conn = get_connection(db_path)
    try:
        partners_df = pd.read_sql_query(
            "SELECT partner_id, name AS partner_name, partner_type FROM DeliveryPartner",
            conn,
        )
        deliveries_df = pd.read_sql_query(
            "SELECT delivery_id, partner_id, is_on_time FROM Delivery",
            conn,
        )
    finally:
        conn.close()

    grouped = (
        deliveries_df.groupby("partner_id", as_index=False)
        .agg(
            total_deliveries=("delivery_id", "count"),
            on_time_deliveries=("is_on_time", "sum"),
        )
    )
    merged = pd.merge(partners_df, grouped, on="partner_id", how="inner")
    merged["on_time_percentage"] = (
        (merged["on_time_deliveries"] * 100.0) / merged["total_deliveries"]
    ).round(2)
    merged["earned_bonus_inr"] = merged["on_time_percentage"].apply(compute_bonus)
    merged = merged.sort_values(
        by=["on_time_percentage", "total_deliveries", "partner_id"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    return merged


def explain_index_plan(db_path: Path | str | None = None) -> dict:
    """Compare EXPLAIN QUERY PLAN before and after creating an index."""
    conn = get_connection(db_path)
    try:
        test_sql = "SELECT COUNT(*), SUM(is_on_time) FROM Delivery WHERE partner_id = 1"
        conn.execute("DROP INDEX IF EXISTS idx_delivery_partner_ontime;")
        before = [dict(r) for r in conn.execute(f"EXPLAIN QUERY PLAN {test_sql}").fetchall()]

        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_delivery_partner_ontime ON Delivery(partner_id, is_on_time);"
        )
        after = [dict(r) for r in conn.execute(f"EXPLAIN QUERY PLAN {test_sql}").fetchall()]
        return {"before_index": before, "after_index": after}
    finally:
        conn.close()


if __name__ == "__main__":
    sql_df = run_sql_partner_ranking()
    pd_df = run_pandas_partner_ranking()
    print("=== SQL Partner Ranking (Top 5) ===")
    print(sql_df.head(5).to_string(index=False))
    print("\n=== Pandas Cross-Check (Top 5) ===")
    print(pd_df.head(5).to_string(index=False))
    plan = explain_index_plan()
    print("\n=== EXPLAIN QUERY PLAN ===")
    print("Before:", plan["before_index"])
    print("After: ", plan["after_index"])
