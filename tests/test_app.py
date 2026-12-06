"""Smoke test for Ticket Rush. Run from the repo root:

    uv run --with-requirements app/requirements.txt --with pytest --with httpx pytest -q tests

Uses SQLite unless DATABASE_URL is set.
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
os.environ.setdefault("SQLITE_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))
os.environ.setdefault("CHECK_SECONDS", "0")
os.environ.setdefault("PAYMENT_SECONDS", "0")

from fastapi.testclient import TestClient  # noqa: E402

import db  # noqa: E402
import main  # noqa: E402


def test_hold_buy_and_limits():
    with TestClient(main.app) as client:
        db.reset_sale()
        r = client.get("/")
        assert r.status_code == 200 and "Monsoon Nights Live" in r.text
        assert f"served by <code>{main.HOSTNAME}</code>" in r.text
        assert r.headers["X-Served-By"] == main.HOSTNAME

        seats = client.get("/seats").json()
        assert seats["free"] == 500 and len(seats["seats"]) == 500
        assert [t["seats"] for t in seats["tiers"]] == [100, 150, 250]

        r = client.post("/hold", json={"buyer": "Test Priya", "tier": "Silver"})
        assert r.status_code == 200 and r.json()["seat"] == "C-01" and r.json()["price"] == 1500
        r = client.post("/buy", json={"buyer": "Someone Else", "seat": "C-01"})
        assert r.status_code == 409                      # not your hold
        r = client.post("/buy", json={"buyer": "Test Priya", "seat": "C-01"})
        assert r.status_code == 200 and r.json()["amount"] == 1500
        r = client.post("/buy", json={"buyer": "Test Priya", "seat": "C-01"})
        assert r.status_code == 409                      # cannot pay twice

        tickets = client.get("/tickets?buyer=Test Priya").json()["tickets"]
        assert [t["seat_id"] for t in tickets] == ["C-01"]

        for _ in range(3):
            assert client.post("/hold", json={"buyer": "bot-1", "tier": "Gold"}).status_code == 200
        assert client.post("/hold", json={"buyer": "bot-1"}).status_code == 200
        r = client.post("/hold", json={"buyer": "bot-1"})
        assert r.status_code == 429                      # 4 seats per person

        assert client.post("/hold", json={"buyer": "x", "tier": "VIP"}).status_code == 400

        stats = client.get("/stats").json()
        assert stats["orders"] == 1 and stats["seats_sold_twice"] == 0
        assert stats["attempts"]["limit"] == 1
        assert client.get("/health").json()["status"] == "ok"


def test_sold_out():
    with TestClient(main.app) as client:
        db.reset_sale()
        db.query("UPDATE seats SET status = 'sold' WHERE tier = 'Gold'")
        r = client.post("/hold", json={"buyer": "late fan", "tier": "Gold"})
        assert r.status_code == 409 and "Sold out" in r.json()["error"]
        db.reset_sale()
