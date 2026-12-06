"""Chai & Co: a tiny online tea shop (FastAPI + Jinja2 + PostgreSQL)."""
import socket
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import db

HERE = Path(__file__).parent
HOSTNAME = socket.gethostname()  # in Docker: the container ID, different for every copy


@asynccontextmanager
async def lifespan(app):
    db.init_db()
    yield


app = FastAPI(title="Chai & Co", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")
templates = Jinja2Templates(directory=HERE / "templates")
templates.env.globals["served_by"] = HOSTNAME
# Postgres returns datetimes, SQLite returns text: show both as "2026-01-15 18:42".
templates.env.filters["when"] = lambda t: t.strftime("%Y-%m-%d %H:%M") if hasattr(t, "strftime") else str(t)[:16]


@app.middleware("http")
async def add_served_by(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Served-By"] = HOSTNAME
    return response


def products():
    return db.query("SELECT id, name, description, price FROM products ORDER BY id")


@app.get("/")
def product_list(request: Request):
    return templates.TemplateResponse(request, "products.html", {"products": products()})


@app.get("/order")
def order_form(request: Request, product_id: int = 1):
    return templates.TemplateResponse(
        request,
        "order.html",
        {"products": products(), "cities": db.CITIES, "selected": product_id,
         "name": request.cookies.get("customer", ""), "error": None},
    )


@app.post("/order")
def place_order(
    request: Request,
    customer: str = Form(...),
    city: str = Form(...),
    product_id: int = Form(...),
    quantity: int = Form(...),
):
    customer = customer.strip()[:40]
    found = db.query("SELECT price FROM products WHERE id = %s", (product_id,))
    error = None
    if not customer:
        error = "Please tell us your name."
    elif city not in db.CITIES:
        error = "Please pick a city from the list."
    elif not found:
        error = "That product does not exist."
    elif not 1 <= quantity <= 10:
        error = "Quantity must be between 1 and 10."
    if error:
        return templates.TemplateResponse(
            request,
            "order.html",
            {"products": products(), "cities": db.CITIES, "selected": product_id,
             "name": customer, "error": error},
            status_code=400,
        )

    db.query(
        "INSERT INTO orders (customer, city, product_id, quantity, amount, served_by) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (customer, city, product_id, quantity, quantity * found[0]["price"], HOSTNAME),
    )
    response = RedirectResponse("/my-orders?placed=1", status_code=303)
    response.set_cookie("customer", customer, max_age=30 * 24 * 3600)
    return response


@app.get("/my-orders")
def my_orders(request: Request, name: str = "", placed: int = 0):
    customer = (name or request.cookies.get("customer", "")).strip()
    rows = []
    if customer:
        rows = db.query(
            "SELECT o.id, p.name AS product, o.quantity, o.amount, o.city, o.created_at "
            "FROM orders o JOIN products p ON p.id = o.product_id "
            "WHERE o.customer = %s ORDER BY o.id DESC LIMIT 50",
            (customer,),
        )
    return templates.TemplateResponse(
        request,
        "my_orders.html",
        {"customer": customer, "orders": rows, "placed": bool(placed),
         "total": sum(r["amount"] for r in rows)},
    )


@app.get("/health")
def health():
    try:
        db.query("SELECT 1")
        return {"status": "ok", "served_by": HOSTNAME,
                "database": "postgres" if db.USING_POSTGRES else "sqlite"}
    except Exception as exc:
        return JSONResponse({"status": "error", "served_by": HOSTNAME, "detail": str(exc)},
                            status_code=503)
