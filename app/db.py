"""Database access for Ticket Rush.

DATABASE_URL set   -> PostgreSQL through a small connection pool (the normal case).
DATABASE_URL unset -> a local SQLite file, only for quick tests without Docker.

Reset the sale (every seat free again, orders and attempts deleted):
    python db.py reset            # in Docker: docker compose exec app python db.py reset
"""
import os
import sqlite3
import sys
import time
from contextlib import contextmanager

DATABASE_URL = os.environ.get("DATABASE_URL")
SQLITE_PATH = os.environ.get("SQLITE_PATH", "ticketrush-local.db")
USING_POSTGRES = bool(DATABASE_URL)

EVENT = {
    "name": "Monsoon Nights Live",
    "venue": "Open-Air Theatre",
    "sale_opens": "10:00:00",
}

# Ten rows of 50 seats: A-B Gold, C-E Silver, F-J Bronze. 500 seats in all.
TIERS = [("Gold", 2500, "AB"), ("Silver", 1500, "CDE"), ("Bronze", 800, "FGHIJ")]
SEATS_PER_ROW = 50


def all_seats():
    """(seat id, tier, price) for every seat, e.g. ("A-01", "Gold", 2500)."""
    for tier, price, rows in TIERS:
        for row in rows:
            for n in range(1, SEATS_PER_ROW + 1):
                yield (f"{row}-{n:02d}", tier, price)


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS seats (
        id TEXT PRIMARY KEY,                  -- "C-14"
        tier TEXT NOT NULL,
        price INTEGER NOT NULL,               -- rupees
        status TEXT NOT NULL DEFAULT 'free' CHECK (status IN ('free', 'held', 'sold')),
        holder TEXT,                          -- who holds or bought it
        held_until DOUBLE PRECISION           -- Unix seconds; an old hold counts as free
    )""",
    # Note: nothing stops two orders for one seat. The app code must (see main.py).
    """CREATE TABLE IF NOT EXISTS orders (
        id SERIAL PRIMARY KEY,
        seat_id TEXT NOT NULL REFERENCES seats(id),
        buyer TEXT NOT NULL,
        amount INTEGER NOT NULL,
        served_by TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
    # Every tap on "Grab a seat", and what happened to it.
    """CREATE TABLE IF NOT EXISTS attempts (
        id SERIAL PRIMARY KEY,
        buyer TEXT NOT NULL,
        tier TEXT,
        outcome TEXT NOT NULL,                -- held / sold_out / limit
        seat_id TEXT,
        served_by TEXT NOT NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )""",
]


def _sqlite(sql):
    """Translate our PostgreSQL to SQLite for the no-Docker test mode."""
    return (sql.replace("%s", "?")
               .replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
               .replace("TIMESTAMPTZ NOT NULL DEFAULT now()", "TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP")
               .replace(" FOR UPDATE SKIP LOCKED", "")   # SQLite lets one writer in at a time anyway
               .replace(" FOR UPDATE", ""))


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
    """One connection = one transaction: commits at the end, rolls back on an error."""
    if USING_POSTGRES:
        with _get_pool().connection() as conn:
            yield conn
    else:
        conn = sqlite3.connect(SQLITE_PATH, timeout=30)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def run(conn, sql, params=()):
    """Run one statement inside an open transaction; return rows as dicts."""
    if not USING_POSTGRES:
        sql = _sqlite(sql)
    cur = conn.execute(sql, params)
    return [dict(r) for r in cur.fetchall()] if cur.description else []


def query(sql, params=()):
    """Run one statement in its own transaction. Write SQL with %s placeholders."""
    with connect() as conn:
        return run(conn, sql, params)


def init_db(retries=10, wait=2.0):
    """Create tables and the 500 seats. Retries while the database starts up."""
    for attempt in range(1, retries + 1):
        try:
            with connect() as conn:
                for stmt in SCHEMA:
                    run(conn, stmt)
                if run(conn, "SELECT COUNT(*) AS n FROM seats")[0]["n"] == 0:
                    for seat in all_seats():
                        run(conn, "INSERT INTO seats (id, tier, price) VALUES (%s, %s, %s) "
                                  "ON CONFLICT (id) DO NOTHING", seat)
            return
        except Exception as exc:  # database not ready, or a sibling copy creating tables
            if attempt == retries:
                raise
            print(f"init_db attempt {attempt} failed ({exc.__class__.__name__}); retrying")
            time.sleep(wait)


def reset_sale():
    """Start the sale again: every seat free, no orders, no attempts."""
    with connect() as conn:
        run(conn, "DELETE FROM orders")
        run(conn, "DELETE FROM attempts")
        run(conn, "UPDATE seats SET status = 'free', holder = NULL, held_until = NULL")


if __name__ == "__main__":
    if sys.argv[1:] == ["reset"]:
        init_db()
        reset_sale()
        print("Sale reset: 500 seats free, 0 orders.")
    else:
        print(__doc__)
