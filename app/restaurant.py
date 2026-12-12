"""CRUD operations for Restaurant entity."""

from pathlib import Path
from app.database import get_connection, setup_logging, transaction

logger = setup_logging()


def add_restaurant(
    name: str,
    address: str,
    cuisine_type: str,
    phone: str,
    rating: float = 4.0,
    db_path: Path | str | None = None,
) -> int:
    """Insert a new restaurant and return its restaurant_id."""
    with transaction(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO Restaurant (name, address, cuisine_type, phone, rating)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name.strip(), address.strip(), cuisine_type.strip(), phone.strip(), rating),
        )
        logger.info("Added restaurant: %s (ID=%s)", name, cur.lastrowid)
        return cur.lastrowid


def list_restaurants(db_path: Path | str | None = None) -> list[dict]:
    """Return all restaurants ordered by restaurant_id."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT restaurant_id, name, address, cuisine_type, phone, rating FROM Restaurant ORDER BY restaurant_id"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_restaurant(
    restaurant_id: int,
    address: str | None = None,
    rating: float | None = None,
    db_path: Path | str | None = None,
) -> bool:
    """Update restaurant address and/or rating. Returns True if a row was updated."""
    fields = []
    params = []
    if address is not None:
        fields.append("address = ?")
        params.append(address.strip())
    if rating is not None:
        fields.append("rating = ?")
        params.append(rating)
    if not fields:
        return False

    params.append(restaurant_id)
    with transaction(db_path) as conn:
        cur = conn.execute(
            f"UPDATE Restaurant SET {', '.join(fields)} WHERE restaurant_id = ?",
            tuple(params),
        )
        updated = cur.rowcount > 0
        if updated:
            logger.info("Updated restaurant ID=%s", restaurant_id)
        return updated


def delete_restaurant(restaurant_id: int, db_path: Path | str | None = None) -> bool:
    """Delete a restaurant by ID. Returns True if deleted."""
    with transaction(db_path) as conn:
        cur = conn.execute("DELETE FROM Restaurant WHERE restaurant_id = ?", (restaurant_id,))
        deleted = cur.rowcount > 0
        if deleted:
            logger.info("Deleted restaurant ID=%s", restaurant_id)
        return deleted
