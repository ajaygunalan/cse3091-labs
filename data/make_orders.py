"""Make Chai & Co's order history for 2025-26 (1 Apr 2025 to 31 Mar 2026).

    python3 data/make_orders.py            # writes data/orders.csv

Seeded, so everyone gets the same 10,000 rows. Patterns built in:
  * a Diwali rush around 20 Oct 2025 (late Oct / early Nov),
  * an evening peak from 6 pm to 9 pm, and a smaller morning one,
  * Chennai (the home city) orders the most,
  * Masala Chai is the top seller.
"""
import csv
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 2025
N_ORDERS = 10_000
START, END = date(2025, 4, 1), date(2026, 3, 31)
DIWALI = date(2025, 10, 20)

PRODUCTS = {  # name: (unit price in rupees, normal weight, festive weight)
    "Masala Chai": (40, 30, 26),
    "Ginger Chai": (45, 14, 12),
    "Elaichi Chai": (45, 10, 10),
    "Filter Coffee": (35, 14, 10),
    "Lemon Tea": (30, 7, 5),
    "Samosa": (25, 15, 14),
    "Bun Maska": (30, 9, 7),
    "Diwali Gift Box": (499, 1, 16),
}
CITIES = {"Chennai": 27, "Bengaluru": 20, "Mumbai": 17, "Delhi": 14, "Hyderabad": 12, "Kolkata": 10}
# Relative orders per hour of day, 0..23 (shop open 7 am to 11 pm).
HOURS = [0, 0, 0, 0, 0, 0, 0, 4, 6, 5, 3, 3, 4, 4, 3, 3, 4, 6, 10, 12, 11, 9, 4, 2]


def day_weight(d):
    """How busy a day is: slow growth over the year, busier weekends, a big Diwali bump."""
    growth = 1 + 0.4 * (d - START).days / (END - START).days
    weekend = 1.25 if d.weekday() >= 5 else 1.0
    diwali = 4.5 * math.exp(-((d - DIWALI).days / 6) ** 2 / 2)  # about +/- 2 weeks
    return growth * weekend + diwali


def festive(d):
    return abs((d - DIWALI).days) <= 14


def main():
    rng = random.Random(SEED)
    days = [START + timedelta(n) for n in range((END - START).days + 1)]
    chosen_days = rng.choices(days, weights=[day_weight(d) for d in days], k=N_ORDERS)

    rows = []
    for d in chosen_days:
        hour = rng.choices(range(24), weights=HOURS)[0]
        t = datetime(d.year, d.month, d.day, hour, rng.randrange(60), rng.randrange(60))
        col = 2 if festive(d) else 1
        product = rng.choices(list(PRODUCTS), weights=[w[col] for w in PRODUCTS.values()])[0]
        price = PRODUCTS[product][0]
        quantity = 1 if product == "Diwali Gift Box" else rng.choices([1, 2, 3, 4, 5], [40, 30, 15, 10, 5])[0]
        city = rng.choices(list(CITIES), weights=list(CITIES.values()))[0]
        rows.append((t, product, city, quantity, price, quantity * price))

    rows.sort(key=lambda r: r[0])
    out = Path(__file__).with_name("orders.csv")
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "order_time", "product", "city", "quantity", "unit_price", "amount"])
        for i, (t, *rest) in enumerate(rows, start=1):
            w.writerow([i, t.strftime("%Y-%m-%d %H:%M:%S"), *rest])
    print(f"Wrote {len(rows):,} orders to {out}")


if __name__ == "__main__":
    main()
