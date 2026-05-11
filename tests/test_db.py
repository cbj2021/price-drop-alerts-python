"""Scaffold tests for the project's database module.

These tests are intentionally lightweight and focus on common responsibilities
for a price-drop alerts database layer. Update function names as needed once
the concrete database module API is finalized.
"""

from __future__ import annotations

import importlib
from pathlib import Path

import pytest


def _load_db_module():
    """Try common module names and skip tests if none are present yet."""
    for module_name in ("db", "database"):
        try:
            return importlib.import_module(module_name)
        except ModuleNotFoundError:
            continue
    pytest.skip(
        "No local database module found (expected `db.py` or `database.py`). "
        "Create the module, then update these tests to match its API."
    )


@pytest.fixture
def db_module():
    return _load_db_module()


@pytest.fixture
def temp_db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_prices.sqlite3"


def test_database_module_exposes_core_api(db_module):
    """Scaffold expectation for core DB API functions."""
    expected = ("init_db", "get_connection")
    missing = [name for name in expected if not hasattr(db_module, name)]

    assert not missing, (
        "Database module is missing expected function(s): "
        f"{', '.join(missing)}. Update this test if your API differs."
    )


def test_init_db_creates_database_artifact(db_module, temp_db_path: Path):
    """Scaffold behavior: initializing DB should create a file or usable connection."""
    init_db = getattr(db_module, "init_db", None)
    if init_db is None:
        pytest.skip("`init_db` is not implemented yet.")

    init_db(str(temp_db_path))

    assert temp_db_path.exists(), (
        "Expected `init_db` to create a database artifact at the provided path."
    )


def test_get_connection_returns_connection_like_object(db_module, temp_db_path: Path):
    """Scaffold behavior: connection factory should return a usable connection object."""
    init_db = getattr(db_module, "init_db", None)
    get_connection = getattr(db_module, "get_connection", None)
    if init_db is None or get_connection is None:
        pytest.skip("`init_db` and/or `get_connection` are not implemented yet.")

    init_db(str(temp_db_path))
    conn = get_connection(str(temp_db_path))

    assert conn is not None, "Expected a connection object, got None."
    assert hasattr(conn, "cursor"), "Connection object should expose `cursor()`."

    conn.close()
