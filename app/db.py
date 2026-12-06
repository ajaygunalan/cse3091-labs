"""Database access for the Chai & Co shop.

DATABASE_URL set   -> PostgreSQL through a small connection pool (the normal case).
DATABASE_URL unset -> a local SQLite file, only for quick tests without Docker.
"""
import os
import sqlite3
import time
from contextlib import contextmanager

DATABASE_URL = os.environ.get("DATABASE_URL")
SQLITE_PATH = os.environ.get("SQLITE_PATH", "chai-local.db")
USING_POSTGRES = bool(DATABASE_URL)

CITIES = ["Chennai", "Bengaluru", "Mumbai", "Delhi", "Kolkata", "Hyderabad"]

# (id, name, description, price in rupees)
PRODUCTS = [
    (1, "Masala Chai", "Our classic: strong tea, milk, ginger and spices.", 40),
    (2, "Ginger Chai", "Extra adrak for a sharp, warming cup.", 45),
    (3, "Elaichi Chai", "Gentle cardamom, light and fragrant.", 45),
    (4, "Filter Coffee", "South Indian decoction, frothed with hot milk.", 35),
    (5, "Lemon Tea", "Black tea, lemon and a pinch of black salt.", 30),
    (6, "Samosa", "Crisp pastry with spiced potato and peas.", 25),
    (7, "Bun Maska", "Soft bun, generous butter. Made for dipping.", 30),
    (8, "Diwali Gift Box", "Three teas, a steel tumbler and sweets.", 499),
]

SCHEMA_POSTGRES = [
    """CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        description TEXT NOT NULL,
        price INTEGER NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS orders (
        id SERIAL PRIMARY KEY,
        customer TEXT NOT NULL,
        city TEXT NOT NULL,
        product_id INTEGER NOT NULL REFERENCES products(id),
        quantity INTEGER NOT NULL,
        amount INTEGER NOT NULL,
        served_by TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
]

SCHEMA_SQLITE = [
    SCHEMA_POSTGRES[0],
    """CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        city TEXT NOT NULL,
        product_id INTEGER NOT NULL REFERENCES products(id),
        quantity INTEGER NOT NULL,
        amount INTEGER NOT NULL,
        served_by TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""",
]

_pool = None


def _get_pool():
    global _pool
    if _pool is None:
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool

        # 10 connections per copy: 3 copies stay well under Postgres's limit of 100.
        _pool = ConnectionPool(
            DATABASE_URL, min_size=1, max_size=10, kwargs={"row_factory": dict_row}, open=True
        )
    return _pool


@contextmanager
def connect():
    if USING_POSTGRES:
        with _get_pool().connection() as conn:  # commits on success
            yield conn
    else:
        conn = sqlite3.connect(SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()


def query(sql, params=()):
    """Run one statement; return rows as dicts. Write SQL with %s placeholders."""
    if not USING_POSTGRES:
        sql = sql.replace("%s", "?")
    with connect() as conn:
        cur = conn.execute(sql, params)
        rows = cur.fetchall() if cur.description else []
    return [dict(r) for r in rows]


def init_db(retries=10, wait=2.0):
    """Create tables and seed products. Retries while the database starts up."""
    schema = SCHEMA_POSTGRES if USING_POSTGRES else SCHEMA_SQLITE
    for attempt in range(1, retries + 1):
        try:
            for stmt in schema:
                query(stmt)
            for p in PRODUCTS:
                query(
                    "INSERT INTO products (id, name, description, price) VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT (id) DO NOTHING",
                    p,
                )
            return
        except Exception as exc:  # database not ready, or a sibling copy creating tables
            if attempt == retries:
                raise
            print(f"init_db attempt {attempt} failed ({exc.__class__.__name__}); retrying")
            time.sleep(wait)
