"""Ticket Rush: sell 500 concert seats at 10:00:00 and never sell one twice.

FastAPI + Jinja2 + PostgreSQL. The API:
    GET  /seats    the seat map (counts per tier and every seat's status)
    POST /hold     {"buyer": "...", "tier": "Silver"} -> holds one free seat for 2 minutes
    POST /buy      {"buyer": "...", "seat": "C-14"}   -> pays for a held seat
    GET  /tickets  ?buyer=...                          -> that buyer's orders
    GET  /stats    the sale so far, including seats sold twice
    GET  /         the page fans use

CLAIM_MODE=naive  reads a free seat, waits, then writes: two fans can get one seat (Lab 5's bug).
CLAIM_MODE=safe   claims the seat in one locked step (the default, and the fix).
"""
import os
import socket
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

import db

HERE = Path(__file__).parent
HOSTNAME = socket.gethostname()  # in Docker: the container ID, different for every copy
CLAIM_MODE = os.environ.get("CLAIM_MODE", "safe")
HOLD_SECONDS = 120          # a held seat goes back on sale after 2 minutes
MAX_SEATS_PER_BUYER = 4     # the simplest bot brake: one account, at most 4 seats
CHECK_SECONDS = float(os.environ.get("CHECK_SECONDS", "0.05"))     # verify the fan's queue token
PAYMENT_SECONDS = float(os.environ.get("PAYMENT_SECONDS", "0.1"))  # charge the card
TIER_NAMES = [t[0] for t in db.TIERS]
TOTAL_SEATS = sum(1 for _ in db.all_seats())  # 500


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield


app = FastAPI(title="Ticket Rush", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
templates = Jinja2Templates(directory=HERE / "templates")


@app.middleware("http")
async def add_served_by(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Served-By"] = HOSTNAME
    return response


class HoldIn(BaseModel):
    buyer: str
    tier: str | None = None


class BuyIn(BaseModel):
    buyer: str
    seat: str


def error(status, message):
    return JSONResponse({"error": message, "served_by": HOSTNAME}, status_code=status)


def check_queue_token():
    """Stand-in for real work between reading and writing (here: a short wait)."""
    time.sleep(CHECK_SECONDS)


def charge_card():
    """Stand-in for the payment gateway (here: a short wait)."""
    time.sleep(PAYMENT_SECONDS)


# A seat is up for grabs if it is free, or its hold has run out.
UP_FOR_GRABS = "(status = 'free' OR (status = 'held' AND held_until < %s))"


def claim_naive(buyer, tier, now):
    """THE BUG: read a free seat, do some work, then write. Others read the same seat meanwhile."""
    tier_sql, args = ("AND tier = %s", [tier]) if tier else ("", [])
    rows = db.query(f"SELECT id, tier, price FROM seats WHERE {UP_FOR_GRABS} {tier_sql} "
                    "ORDER BY id LIMIT 1", [now, *args])
    if not rows:
        return None
    check_queue_token()  # <- the gap: another request can pick the same seat right now
    db.query("UPDATE seats SET status = 'held', holder = %s, held_until = %s WHERE id = %s",
             (buyer, now + HOLD_SECONDS, rows[0]["id"]))
    return rows[0]


def claim_safe(buyer, tier, now):
    """THE FIX: find and take the seat in ONE statement. FOR UPDATE locks the row we pick;
    SKIP LOCKED makes every other request skip it and take the next free seat instead."""
    check_queue_token()  # same work as naive mode, but done before the claim
    tier_sql, args = ("AND tier = %s", [tier]) if tier else ("", [])
    rows = db.query(
        "UPDATE seats SET status = 'held', holder = %s, held_until = %s "
        f"WHERE id = (SELECT id FROM seats WHERE {UP_FOR_GRABS} {tier_sql} "
        "             ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) "
        "RETURNING id, tier, price",
        [buyer, now + HOLD_SECONDS, now, *args])
    return rows[0] if rows else None


def log_attempt(buyer, tier, outcome, seat_id=None):
    db.query("INSERT INTO attempts (buyer, tier, outcome, seat_id, served_by) "
             "VALUES (%s, %s, %s, %s, %s)", (buyer, tier, outcome, seat_id, HOSTNAME))


@app.get("/seats")
def seats():
    now = time.time()
    rows = db.query(
        "SELECT id, tier, price, CASE WHEN status = 'held' AND held_until < %s THEN 'free' "
        "ELSE status END AS status FROM seats ORDER BY id", (now,))
    tiers = []
    for name, price, _ in db.TIERS:
        mine = [r for r in rows if r["tier"] == name]
        tiers.append({"tier": name, "price": price, "seats": len(mine),
                      "free": sum(r["status"] == "free" for r in mine)})
    return {"event": db.EVENT, "free": sum(r["status"] == "free" for r in rows),
            "held": sum(r["status"] == "held" for r in rows),
            "sold": sum(r["status"] == "sold" for r in rows),
            "tiers": tiers, "seats": [{"id": r["id"], "tier": r["tier"], "status": r["status"]}
                                      for r in rows],
            "served_by": HOSTNAME}


@app.post("/hold")
def hold(req: HoldIn):
    buyer = req.buyer.strip()[:40]
    if not buyer:
        return error(400, "Please type your name.")
    if req.tier and req.tier not in TIER_NAMES:
        return error(400, f"Tier must be one of {', '.join(TIER_NAMES)}.")
    now = time.time()
    mine = db.query("SELECT COUNT(*) AS n FROM seats WHERE holder = %s AND "
                    "(status = 'sold' OR (status = 'held' AND held_until >= %s))", (buyer, now))
    if mine[0]["n"] >= MAX_SEATS_PER_BUYER:
        log_attempt(buyer, req.tier, "limit")
        return error(429, f"Limit reached: {MAX_SEATS_PER_BUYER} seats per person.")

    claim = claim_naive if CLAIM_MODE == "naive" else claim_safe
    seat = claim(buyer, req.tier, now)
    if not seat:
        log_attempt(buyer, req.tier, "sold_out")
        return error(409, f"Sold out{' in ' + req.tier if req.tier else ''}.")
    log_attempt(buyer, seat["tier"], "held", seat["id"])
    return {"seat": seat["id"], "tier": seat["tier"], "price": seat["price"],
            "hold_seconds": HOLD_SECONDS, "served_by": HOSTNAME}


@app.post("/buy")
def buy(req: BuyIn):
    buyer = req.buyer.strip()[:40]
    if CLAIM_MODE == "naive":
        # THE BUG again: check, pay, then write. Two fans holding one seat both get through.
        rows = db.query("SELECT status, price FROM seats WHERE id = %s", (req.seat,))
        if not rows or rows[0]["status"] == "sold":
            return error(409, "Sorry, that seat is already sold.")
        charge_card()
        with db.connect() as conn:
            db.run(conn, "UPDATE seats SET status = 'sold', holder = %s WHERE id = %s",
                   (buyer, req.seat))
            order = db.run(conn, "INSERT INTO orders (seat_id, buyer, amount, served_by) "
                                 "VALUES (%s, %s, %s, %s) RETURNING id",
                           (req.seat, buyer, rows[0]["price"], HOSTNAME))
    else:
        # THE FIX: lock this seat's row, check it is still OUR hold, pay, sell, commit.
        with db.connect() as conn:
            rows = db.run(conn, "SELECT price FROM seats WHERE id = %s AND holder = %s AND "
                                "status = 'held' AND held_until >= %s FOR UPDATE",
                          (req.seat, buyer, time.time()))
            if not rows:
                return error(409, "Your hold has run out or is not yours.")
            charge_card()  # the row stays locked until we commit, so nobody can sneak in
            db.run(conn, "UPDATE seats SET status = 'sold' WHERE id = %s", (req.seat,))
            order = db.run(conn, "INSERT INTO orders (seat_id, buyer, amount, served_by) "
                                 "VALUES (%s, %s, %s, %s) RETURNING id",
                           (req.seat, buyer, rows[0]["price"], HOSTNAME))
    return {"order": order[0]["id"], "seat": req.seat, "amount": rows[0]["price"],
            "served_by": HOSTNAME}


@app.get("/tickets")
def tickets(buyer: str = ""):
    rows = db.query("SELECT o.id, o.seat_id, s.tier, o.amount, o.created_at FROM orders o "
                    "JOIN seats s ON s.id = o.seat_id WHERE o.buyer = %s ORDER BY o.id",
                    (buyer.strip(),))
    for r in rows:
        r["created_at"] = str(r["created_at"])[:19]
    return {"buyer": buyer, "tickets": rows}


@app.get("/stats")
def stats():
    orders = db.query("SELECT COUNT(*) AS orders, COUNT(DISTINCT seat_id) AS seats_sold "
                      "FROM orders")[0]
    twice = db.query("SELECT COUNT(*) AS n FROM (SELECT seat_id FROM orders GROUP BY seat_id "
                     "HAVING COUNT(*) > 1) AS t")[0]["n"]
    outcomes = {r["outcome"]: r["n"] for r in db.query(
        "SELECT outcome, COUNT(*) AS n FROM attempts GROUP BY outcome ORDER BY outcome")}
    return {"claim_mode": CLAIM_MODE, "seats": TOTAL_SEATS, "seats_sold": orders["seats_sold"],
            "orders": orders["orders"], "seats_sold_twice": twice,
            "extra_orders": orders["orders"] - orders["seats_sold"],
            "attempts": outcomes, "served_by": HOSTNAME}


@app.get("/")
def page(request: Request):
    data = seats()
    rows = {}
    for s in data["seats"]:
        rows.setdefault(s["id"][0], []).append(s)
    return templates.TemplateResponse(
        request, "index.html",
        {"event": db.EVENT, "tiers": data["tiers"], "rows": rows, "free": data["free"],
         "sold": data["sold"], "served_by": HOSTNAME, "claim_mode": CLAIM_MODE})


@app.get("/health")
def health():
    try:
        db.query("SELECT 1")
        return {"status": "ok", "served_by": HOSTNAME, "claim_mode": CLAIM_MODE,
                "database": "postgres" if db.USING_POSTGRES else "sqlite"}
    except Exception as exc:
        return JSONResponse({"status": "error", "served_by": HOSTNAME, "detail": str(exc)},
                            status_code=503)
