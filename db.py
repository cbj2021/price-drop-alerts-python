"""Database utilities for the price-drop alerts project."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


def get_connection(db_path: str) -> sqlite3.Connection:
    """Return a SQLite connection for the provided database path."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: str) -> None:
    """Create and initialize the SQLite database if it does not exist."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection(str(path))
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL UNIQUE,
                title TEXT,
                price REAL,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price REAL NOT NULL,
                checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(product_id) REFERENCES products(id)
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_product_by_url(db_path: str, url: str) -> dict[str, Any] | None:
    """Return product row by URL, or None if missing."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            "SELECT id, url, title, price, last_seen FROM products WHERE url = ?",
            (url,),
        ).fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        conn.close()


def upsert_product(db_path: str, url: str, title: str | None, price: float) -> dict[str, Any]:
    """Insert or update a product record and return the latest row."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO products (url, title, price)
            VALUES (?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                title = COALESCE(excluded.title, products.title),
                price = excluded.price,
                last_seen = CURRENT_TIMESTAMP
            """,
            (url, title, price),
        )
        row = conn.execute(
            "SELECT id, url, title, price, last_seen FROM products WHERE url = ?",
            (url,),
        ).fetchone()
        conn.commit()
        return dict(row)
    finally:
        conn.close()


def add_price_history(db_path: str, product_id: int, price: float) -> None:
    """Write a price check event to history."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO price_history (product_id, price) VALUES (?, ?)",
            (product_id, price),
        )
        conn.commit()
    finally:
        conn.close()
