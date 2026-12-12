"""CRUD operations for Customer entity."""

from pathlib import Path
from app.database import get_connection, setup_logging, transaction

logger = setup_logging()


def add_customer(
    name: str,
    phone: str,
    email: str | None,
    address: str,
    db_path: Path | str | None = None,
) -> int:
    """Insert a new customer and return customer_id."""
    with transaction(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO Customer (name, phone, email, address)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), phone.strip(), email.strip() if email else None, address.strip()),
        )
        logger.info("Added customer: %s (ID=%s)", name, cur.lastrowid)
        return cur.lastrowid


def list_customers(db_path: Path | str | None = None) -> list[dict]:
    """Return all customers ordered by customer_id."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT customer_id, name, phone, email, address FROM Customer ORDER BY customer_id"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_customer(
    customer_id: int,
    address: str | None = None,
    phone: str | None = None,
    db_path: Path | str | None = None,
) -> bool:
    """Update customer address and/or phone."""
    fields = []
    params = []
    if address is not None:
        fields.append("address = ?")
        params.append(address.strip())
    if phone is not None:
        fields.append("phone = ?")
        params.append(phone.strip())
    if not fields:
        return False

    params.append(customer_id)
    with transaction(db_path) as conn:
        cur = conn.execute(
            f"UPDATE Customer SET {', '.join(fields)} WHERE customer_id = ?",
            tuple(params),
        )
        updated = cur.rowcount > 0
        if updated:
            logger.info("Updated customer ID=%s", customer_id)
        return updated


def delete_customer(customer_id: int, db_path: Path | str | None = None) -> bool:
    """Delete a customer by ID."""
    with transaction(db_path) as conn:
        cur = conn.execute("DELETE FROM Customer WHERE customer_id = ?", (customer_id,))
        deleted = cur.rowcount > 0
        if deleted:
            logger.info("Deleted customer ID=%s", customer_id)
        return deleted
