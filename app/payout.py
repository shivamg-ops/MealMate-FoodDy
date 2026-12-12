"""Delivery partner payout calculation using OOP class hierarchy."""

from pathlib import Path
from app.database import get_connection, setup_logging, transaction
from app.models import create_partner_instance

logger = setup_logging()


def calculate_and_store_payouts(
    payout_month: str = "2026-11",
    db_path: Path | str | None = None,
) -> list[dict]:
    """Calculate payouts for all delivery partners using FullTimePartner/PartTimePartner."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT
                dp.partner_id,
                dp.name,
                dp.phone,
                dp.partner_type,
                dp.vehicle_number,
                dp.base_salary,
                COUNT(d.delivery_id) AS total_deliveries,
                COALESCE(SUM(d.is_on_time), 0) AS on_time_deliveries
            FROM DeliveryPartner dp
            LEFT JOIN Delivery d ON dp.partner_id = d.partner_id
            GROUP BY dp.partner_id
            ORDER BY dp.partner_id
            """
        ).fetchall()
    finally:
        conn.close()

    results = []
    with transaction(db_path) as conn:
        for row in rows:
            row_dict = dict(row)
            total_del = int(row_dict["total_deliveries"])
            on_time_del = int(row_dict["on_time_deliveries"])
            on_time_pct = round((on_time_del / total_del) * 100.0, 2) if total_del > 0 else 0.0

            partner_obj = create_partner_instance(row_dict)
            payout = partner_obj.calculate_payout(total_del, on_time_pct)
            payout["total_deliveries"] = total_del
            payout["on_time_deliveries"] = on_time_del
            payout["on_time_percentage"] = on_time_pct

            conn.execute(
                """
                INSERT INTO PartnerPayout (
                    partner_id, payout_month, total_deliveries, on_time_deliveries,
                    on_time_percentage, base_pay, bonus_amount, total_payout
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(partner_id, payout_month) DO UPDATE SET
                    total_deliveries = excluded.total_deliveries,
                    on_time_deliveries = excluded.on_time_deliveries,
                    on_time_percentage = excluded.on_time_percentage,
                    base_pay = excluded.base_pay,
                    bonus_amount = excluded.bonus_amount,
                    total_payout = excluded.total_payout,
                    calculated_at = datetime('now')
                """,
                (
                    payout["partner_id"],
                    payout_month,
                    total_del,
                    on_time_del,
                    on_time_pct,
                    payout["base_pay"],
                    payout["bonus_amount"],
                    payout["total_payout"],
                ),
            )
            results.append(payout)

    logger.info("Calculated payouts for %d partners for month %s", len(results), payout_month)
    return results
