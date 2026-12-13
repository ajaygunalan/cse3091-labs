"""Lab 2 booking app: the same app as Lab 1, now able to use PostgreSQL too.

Modes (set in the compose file):
  MODE=database  bookings saved in SQLite, one file (DB_FILE)
  MODE=postgres  bookings saved in PostgreSQL, a database server (DATABASE_URL)

API (nginx forwards /api/... here):
  GET  /api/seats            how many seats are sold and left
  GET  /api/free?section=P   up to 20 free seats in a section (P = Fan Pit, G = Gold, S = Silver)
  POST /api/book             {"name": "...", "seat": "P-0042"}  books one seat
  GET  /api/doubles          seats that were sold more than once

How booking works, on purpose the simple way (Lab 3 fixes it):
  1. check: is this seat free?
  2. save the booking
  3. charge the card (takes PAYMENT_SECONDS), then confirm
Two fans who check the same seat at the same moment both see "free", so both get it.
"""
import os
import random
import socket
import sqlite3
import threading
import time
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

MODE = os.environ.get("MODE", "memory")
DB_FILE = Path(os.environ.get("DB_FILE", "/data/seats.db"))
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://concert:concert@db:5432/concert")
PAYMENT_SECONDS = float(os.environ.get("PAYMENT_SECONDS", "0.05"))
SECTIONS = {"P": ("Fan Pit", 500), "G": ("Gold", 1500), "S": ("Silver", 3000)}
ALL_SEATS = [f"{s}-{n:04d}" for s, (_, count) in SECTIONS.items() for n in range(1, count + 1)]
TOTAL = len(ALL_SEATS)
HOST = socket.gethostname()
STARTED = datetime.now().strftime("%H:%M:%S")

app = FastAPI(title="Sabrina Carpenter Live: booking app")

# ---- memory mode: a Python list, gone when the program stops ----
memory_bookings: list[dict] = []
memory_lock = threading.Lock()  # protects the list itself, not the seat check


# ---- database mode: SQLite, one file on disk ----
PG = MODE == "postgres"
P = "%s" if PG else "?"  # how each database marks a value in a query


def connect():
    if PG:
        import psycopg
        return psycopg.connect(DATABASE_URL, autocommit=True)
    # timeout: how long to wait for another booking to finish writing before giving up
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_FILE, timeout=2.0, isolation_level=None)


def init_db():
    for attempt in range(30):  # the database container may still be starting
        try:
            con = connect()
            break
        except Exception:
            time.sleep(1)
    key = "SERIAL PRIMARY KEY" if PG else "INTEGER PRIMARY KEY"
    con.execute(f"CREATE TABLE IF NOT EXISTS bookings (id {key}, seat TEXT, name TEXT, booked_at TEXT)")
    con.close()


if MODE in ("database", "postgres"):
    init_db()
DB_ERRORS = (sqlite3.OperationalError,)
if PG:
    import psycopg
    DB_ERRORS = (sqlite3.OperationalError, psycopg.Error)


def taken_seats() -> set[str]:
    if MODE in ("database", "postgres"):
        con = connect()
        rows = con.execute("SELECT seat FROM bookings").fetchall()
        con.close()
        return {r[0] for r in rows}
    with memory_lock:
        return {b["seat"] for b in memory_bookings}


def bookings_count() -> int:
    if MODE in ("database", "postgres"):
        con = connect()
        n = con.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        con.close()
        return n
    return len(memory_bookings)


@app.get("/api/seats")
def seats():
    taken = taken_seats()
    left = {SECTIONS[s][0]: sum(1 for x in ALL_SEATS if x[0] == s and x not in taken) for s in SECTIONS}
    return {
        "mode": MODE,
        "total": TOTAL,
        "sold": len(taken),
        "left": TOTAL - len(taken),
        "left_by_section": left,
        "server": HOST,
        "app_started": STARTED,
    }


@app.get("/api/free")
def free(section: str = "P"):
    taken = taken_seats()
    pool = [x for x in ALL_SEATS if x[0] == section.upper()[:1] and x not in taken]
    return {"section": section, "free": random.sample(pool, min(20, len(pool)))}


class BookIn(BaseModel):
    name: str
    seat: str | None = None


@app.post("/api/book")
def book(b: BookIn):
    name = b.name.strip()[:40] or "Fan"
    seat = b.seat
    # 1. check: is the seat free?
    taken = taken_seats()
    if seat is None:  # no seat chosen: take any free one, Fan Pit first
        free_seats = [x for x in ALL_SEATS if x not in taken]
        if not free_seats:
            return JSONResponse({"ok": False, "error": "Sold out"}, status_code=409)
        seat = free_seats[0] if free_seats[0][0] == "P" else random.choice(free_seats)
    elif seat not in ALL_SEATS:
        return JSONResponse({"ok": False, "error": "No such seat"}, status_code=404)
    elif seat in taken:
        return JSONResponse({"ok": False, "error": f"{seat} is already sold"}, status_code=409)

    now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    if MODE in ("database", "postgres"):
        con = connect()
        try:
            # 2. save the booking, 3. charge the card, then confirm (commit)
            con.execute("BEGIN")
            con.execute(f"INSERT INTO bookings (seat, name, booked_at) VALUES ({P}, {P}, {P})", (seat, name, now))
            time.sleep(PAYMENT_SECONDS)  # the payment gateway
            con.execute("COMMIT")
        except DB_ERRORS as e:  # e.g. "database is locked"
            return JSONResponse({"ok": False, "error": f"Database error: {e}"}, status_code=503)
        finally:
            con.close()
    else:
        time.sleep(PAYMENT_SECONDS)  # the payment gateway
        with memory_lock:
            memory_bookings.append({"seat": seat, "name": name, "booked_at": now})
    return {"ok": True, "seat": seat, "name": name, "booked_at": now, "mode": MODE, "server": HOST}


@app.get("/api/doubles")
def doubles():
    if MODE in ("database", "postgres"):
        con = connect()
        rows = con.execute(
            "SELECT seat, COUNT(*) FROM bookings GROUP BY seat HAVING COUNT(*) > 1 ORDER BY 2 DESC"
        ).fetchall()
        con.close()
    else:
        counts: dict[str, int] = {}
        for x in memory_bookings:
            counts[x["seat"]] = counts.get(x["seat"], 0) + 1
        rows = sorted(((s, c) for s, c in counts.items() if c > 1), key=lambda r: -r[1])
    return {"bookings": bookings_count(), "seats_sold_twice_or_more": len(rows), "worst": rows[:10]}
