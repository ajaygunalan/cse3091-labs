"""Make Ticket Rush's sales history: three past concert sales, 500 seats each.

    python3 data/make_sales.py        # writes five CSV files next to this script

Everything is synthetic and seeded, so everyone gets the same files. There are no
real people: a fan is only an ID like U00042, a home city and a sign-up date.

The files (one row per ...):
  events.csv    ... concert: name, date, when the sale opened (always 10:00:00)
  seats.csv     ... seat of each concert: tier (Gold/Silver/Bronze) and price
  users.csv     ... account; is_bot says whether it was later found to be a bot script
  attempts.csv  ... tap on "join the queue": when, which tier, how many seats, the
                    most the fan said they would pay (bots leave it blank), and the outcome
  tickets.csv   ... seat sold: who bought it and when

Patterns built in:
  * Summer Nights is hot (sells out in minutes), Indie Fest is warm, Spring Finale
    never sells out;
  * bots join in the first seconds and make a large share of the traffic; the queue
    blocks most of their attempts, but some get through and buy Gold;
  * the queue is fair (first in, first served) at 25 fans a second, so a long wait
    makes fans give up;
  * for the hot sale, fans would have paid far more than the ticket price; for the
    cold one, many reached the front, saw the price and left (outcome too_pricey).
"""
import csv
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

SEED = 2026
HERE = Path(__file__).parent

TIERS = [("Gold", 100, "AB"), ("Silver", 60, "CDE"), ("Bronze", 32, "FGHIJ")]   # US dollars
SEATS_PER_ROW = 50
MAX_SEATS_PER_ACCOUNT = 4
QUEUE_RATE = 25          # fans served per second
BOT_PASS = 0.006         # chance that one bot attempt slips past the queue's bot check

# id, name, concert day, sale day, human fans, bot accounts, attempts per bot,
# mean arrival delay of a fan after 10:00:00 (s), how much fans value it (x ticket price)
EVENTS = [
    (1, "Summer Nights", date(2025, 8, 9), date(2025, 7, 12), 6000, 40, 100, 30, 1.6),
    (2, "Indie Fest", date(2025, 11, 15), date(2025, 10, 18), 2200, 25, 60, 90, 1.1),
    (3, "Spring Finale", date(2026, 2, 21), date(2026, 1, 24), 400, 6, 20, 1800, 0.9),
]
CITIES = {"Memphis": 22, "Nashville": 30, "Atlanta": 18, "Chicago": 10, "New York": 8,
          "Dallas": 6, "Los Angeles": 6}
N_HUMANS = 7000


def seat_map():
    for tier, price, rows in TIERS:
        for row in rows:
            for n in range(1, SEATS_PER_ROW + 1):
                yield f"{row}-{n:02d}", tier, row, n, price


def main():
    rng = random.Random(SEED)
    price_of = {t: p for t, p, _ in TIERS}

    # Accounts. Humans signed up in the year before the first sale; bots are made
    # per sale, 1-3 days before it (see the event loop).
    users = []
    for i in range(1, N_HUMANS + 1):
        city = rng.choices(list(CITIES), weights=list(CITIES.values()))[0]
        users.append([f"U{i:05d}", city, date(2024, 7, 1) + timedelta(rng.randrange(365)), False])
    humans = [u[0] for u in users]

    events, seats, attempts, tickets = [], [], [], []
    for ev_id, name, day, sale_day, n_fans, n_bots, bot_tries, mean_delay, value in EVENTS:
        opens = datetime(sale_day.year, sale_day.month, sale_day.day, 10, 0, 0)
        events.append([ev_id, name, "Open-Air Theatre", f"{day} 19:00:00", f"{opens}", 500])
        free = {t: [] for t, _, _ in TIERS}
        for seat_id, tier, row, n, price in seat_map():
            seats.append([ev_id, seat_id, tier, row, n, price])
            free[tier].append(seat_id)

        # Who joins the queue, and when.
        queue = []
        for uid in rng.sample(humans, n_fans):
            delay = rng.expovariate(1 / mean_delay)
            tier = rng.choices([t for t, _, _ in TIERS], weights=[25, 35, 40])[0]
            qty = rng.choices([1, 2, 3, 4], weights=[45, 40, 10, 5])[0]
            would_pay = round(price_of[tier] * value * rng.lognormvariate(0, 0.35) / 2) * 2
            queue.append([delay, uid, tier, qty, would_pay, False])
        for _ in range(n_bots):
            uid = f"U{len(users) + 1:05d}"
            users.append([uid, rng.choice(list(CITIES)), sale_day - timedelta(rng.randrange(1, 4)), True])
            for _ in range(bot_tries):
                queue.append([rng.uniform(0, 20), uid, "Gold", 4, None, True])
        queue.sort(key=lambda q: q[0])

        # Serve the queue in arrival order.
        clock, owned = 0.0, {}
        for delay, uid, tier, qty, would_pay, bot in queue:
            clock = max(clock + 1 / QUEUE_RATE, delay)
            wait = clock - delay
            if bot and rng.random() > BOT_PASS:
                outcome = "blocked"
            elif owned.get(uid, 0) + qty > MAX_SEATS_PER_ACCOUNT:
                outcome = "limit"
            elif not bot and rng.random() < min(0.6, wait / 600):
                outcome = "gave_up"           # waited too long in the queue
            elif len(free[tier]) < qty:
                outcome = "sold_out"
            elif not bot and would_pay < price_of[tier]:
                outcome = "too_pricey"        # reached the front, saw the price, left
            else:
                outcome = "bought"
            attempt_id = len(attempts) + 1
            joined = opens + timedelta(seconds=delay)
            served = opens + timedelta(seconds=clock)
            attempts.append([attempt_id, ev_id, uid, f"{joined:%Y-%m-%d %H:%M:%S.%f}"[:-3],
                             f"{served:%Y-%m-%d %H:%M:%S.%f}"[:-3], tier, qty,
                                      "" if would_pay is None else would_pay, outcome])
            if outcome == "bought":
                owned[uid] = owned.get(uid, 0) + qty
                paid = served + timedelta(seconds=rng.uniform(20, 90))   # time to pay
                for _ in range(qty):
                    seat_id = free[tier].pop(0)
                    tickets.append([len(tickets) + 1, ev_id, seat_id, uid, attempt_id,
                                    f"{paid:%Y-%m-%d %H:%M:%S}", price_of[tier]])

    write("events.csv", ["event_id", "name", "venue", "starts_at", "sale_opens_at", "capacity"], events)
    write("seats.csv", ["event_id", "seat_id", "tier", "seat_row", "seat_number", "price"], seats)
    write("users.csv", ["user_id", "home_city", "signed_up_on", "is_bot"], users)
    write("attempts.csv", ["attempt_id", "event_id", "user_id", "joined_at", "served_at",
                           "tier_wanted", "seats_wanted", "would_pay", "outcome"], attempts)
    write("tickets.csv", ["ticket_id", "event_id", "seat_id", "user_id", "attempt_id",
                          "sold_at", "price"], tickets)
    print(f"Wrote {len(events)} events, {len(seats):,} seats, {len(users):,} users, "
          f"{len(attempts):,} attempts and {len(tickets):,} tickets to {HERE}")


def write(name, header, rows):
    with (HERE / name).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows([[str(v).lower() if isinstance(v, bool) else v for v in r] for r in rows])


if __name__ == "__main__":
    main()
