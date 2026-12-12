"""CRUD operations for Orders and OrderItem entities."""

from datetime import datetime
from pathlib import Path
from app.database import get_connection, setup_logging, transaction

logger = setup_logging()


def place_order(
    customer_id: int,
    restaurant_id: int,
    items: list[tuple[str, int, float]],
    order_code: str | None = None,
    status: str = "Pending",
    db_path: Path | str | None = None,
) -> int:
    """Place an order with one or more OrderItems inside a single transaction."""
    if not items:
        raise ValueError("An order must contain at least one item.")

    total_amount = round(sum(qty * price for _, qty, price in items), 2)
    order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with transaction(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO Orders (order_code, customer_id, restaurant_id, order_date, total_amount, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (order_code, customer_id, restaurant_id, order_date, total_amount, status),
        )
        order_id = cur.lastrowid

        for item_name, qty, price in items:
            conn.execute(
                """
                INSERT INTO OrderItem (order_id, item_name, quantity, unit_price)
                VALUES (?, ?, ?, ?)
                """,
                (order_id, item_name.strip(), qty, price),
            )

        logger.info("Placed order ID=%s (total=%.2f)", order_id, total_amount)
        return order_id


def list_orders(limit: int = 20, db_path: Path | str | None = None) -> list[dict]:
    """List recent orders with customer and restaurant names."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT o.order_id, o.order_code, c.name AS customer_name,
                   r.name AS restaurant_name, o.order_date, o.total_amount, o.status
            FROM Orders o
            JOIN Customer c ON o.customer_id = c.customer_id
            JOIN Restaurant r ON o.restaurant_id = r.restaurant_id
            ORDER BY o.order_id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_order_status(order_id: int, status: str, db_path: Path | str | None = None) -> bool:
    """Update the status of an order."""
    with transaction(db_path) as conn:
        cur = conn.execute(
            "UPDATE Orders SET status = ? WHERE order_id = ?",
            (status, order_id),
        )
        updated = cur.rowcount > 0
        if updated:
            logger.info("Updated order ID=%s status to %s", order_id, status)
        return updated
