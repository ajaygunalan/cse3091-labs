"""Smoke test for the shop. Run from the repo root:

    uv run --with-requirements app/requirements.txt --with pytest --with httpx pytest -q tests

Uses SQLite unless DATABASE_URL is set.
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
os.environ.setdefault("SQLITE_PATH", os.path.join(tempfile.mkdtemp(), "test.db"))

from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402


def test_shop_pages():
    with TestClient(main.app) as client:
        r = client.get("/")
        assert r.status_code == 200
        assert "Masala Chai" in r.text and "₹40" in r.text
        assert f"served by <code>{main.HOSTNAME}</code>" in r.text
        assert r.headers["X-Served-By"] == main.HOSTNAME

        r = client.get("/order?product_id=2")
        assert r.status_code == 200 and 'value="2" selected' in r.text

        r = client.post("/order", data={"customer": "Test Priya", "city": "Chennai",
                                         "product_id": "1", "quantity": "3"},
                        follow_redirects=False)
        assert r.status_code == 303 and r.headers["location"].startswith("/my-orders")

        r = client.get("/my-orders?placed=1")  # cookie carries the name
        assert "Order placed" in r.text and "Test Priya" in r.text and "₹120" in r.text

        r = client.post("/order", data={"customer": "X", "city": "Paris",
                                         "product_id": "1", "quantity": "1"})
        assert r.status_code == 400 and "pick a city" in r.text

        r = client.get("/health")
        assert r.status_code == 200 and r.json()["status"] == "ok"
