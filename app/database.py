"""Database connection, transaction management, and logging utilities."""

import logging
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DEFAULT_DB_PATH = BASE_DIR / os.getenv("MEALMATE_DB_PATH", "database/mealmate.db")
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
LOG_DIR = BASE_DIR / "logs"


def setup_logging(log_name: str = "mealmate.log") -> logging.Logger:
    """Configure and return application logger."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_level = os.getenv("MEALMATE_LOG_LEVEL", "INFO").upper()

    logger = logging.getLogger("mealmate")
    if not logger.handlers:
        logger.setLevel(getattr(logging, log_level, logging.INFO))
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        file_handler = logging.FileHandler(LOG_DIR / log_name, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Create a SQLite connection with foreign keys enabled and Row factory."""
    target = Path(db_path) if db_path else DEFAULT_DB_PATH
    if str(target) != ":memory:":
        target.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def transaction(
    db_path: Path | str | None = None,
) -> Generator[sqlite3.Connection, None, None]:
    """Context manager for safe commit/rollback transactions."""
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path | str | None = None) -> None:
    """Initialize database tables using schema.sql."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with transaction(db_path) as conn:
        conn.executescript(schema_sql)
        conn.execute("PRAGMA foreign_keys = ON;")
