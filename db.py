import os
import sqlite3
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)
DB_PATH = os.environ.get("DB_PATH", "data/prices.db")

def _connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prices (
                product_id   TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                url          TEXT NOT NULL,
                price        REAL NOT NULL,
                last_updated TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id   TEXT NOT NULL,
                price        REAL NOT NULL,
                recorded_at  TEXT NOT NULL
            )
        """)
        conn.commit()
    logger.info(f"Database ready at {DB_PATH}")

def get_stored_price(product_id):
    with _connect() as conn:
        row = conn.execute(
            "SELECT price FROM prices WHERE product_id = ?", (product_id,)
        ).fetchone()
    return row[0] if row else None

def update_price(product_id, product_name, url, price):
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute("""
            INSERT INTO prices (product_id, product_name, url, price, last_updated)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(product_id) DO UPDATE SET
                price        = excluded.price,
                last_updated = excluded.last_updated
        """, (product_id, product_name, url, price, now))
        conn.execute(
            "INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)",
            (product_id, price, now)
        )
        conn.commit()

def get_price_history(product_id, limit=30):
    with _connect() as conn:
        rows = conn.execute("""
            SELECT price, recorded_at FROM price_history
            WHERE product_id = ?
            ORDER BY recorded_at DESC LIMIT ?
        """, (product_id, limit)).fetchall()
    return [{"price": r[0], "recorded_at": r[1]} for r in rows]

def get_all_products():
    with _connect() as conn:
        rows = conn.execute(
            "SELECT product_id, product_name, url, price, last_updated FROM prices"
        ).fetchall()
    return [{"id": r[0], "name": r[1], "url": r[2], "price": r[3], "last_updated": r[4]} for r in rows]
