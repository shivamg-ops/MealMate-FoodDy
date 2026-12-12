"""Pytest fixtures for MealMate using a temporary SQLite database."""

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from database.seed import seed_database  # noqa: E402


@pytest.fixture()
def temp_db(tmp_path: Path) -> Path:
    """Create and seed an isolated temporary SQLite database for each test."""
    db_file = tmp_path / "test_mealmate.db"
    seed_database(db_path=db_file, num_restaurants=10)
    return db_file
