"""CRUD operations for DeliveryPartner entity."""

from pathlib import Path
from app.database import get_connection, setup_logging, transaction

logger = setup_logging()


def add_delivery_partner(
    name: str,
    phone: str,
    partner_type: str,
    vehicle_number: str,
    base_salary: float = 0.0,
    db_path: Path | str | None = None,
) -> int:
    """Insert a new delivery partner and return partner_id."""
    with transaction(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO DeliveryPartner (name, phone, partner_type, vehicle_number, base_salary)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name.strip(), phone.strip(), partner_type.strip(), vehicle_number.strip(), base_salary),
        )
        logger.info("Added delivery partner: %s (%s)", name, partner_type)
        return cur.lastrowid


def list_delivery_partners(db_path: Path | str | None = None) -> list[dict]:
    """Return all delivery partners."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT partner_id, name, phone, partner_type, vehicle_number, base_salary, is_active
            FROM DeliveryPartner
            ORDER BY partner_id
            """
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
