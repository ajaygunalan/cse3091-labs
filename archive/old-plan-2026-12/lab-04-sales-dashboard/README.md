# Lab 4 · Sales dashboard

Ticket Rush has already run three concert sales, 500 seats each. The promoter asks: *"When did we sell out? Did bots win? Did we price it right?"* The answer is in 14,220 queue attempts and 1,291 tickets. Your job is to turn them into a dashboard she can read in one minute, and that ends in a decision.

> Real-world hook: in the 2024 India concert sale crash, millions joined one ticket queue at the same second. Our numbers are smaller and entirely made up, but the questions are the same.

## Aim
Load the sales history into PostgreSQL (the ETL step), connect Metabase to it, and build a promoter dashboard: when each sale sold out, what share of the traffic was bots, demand against seats, and the price that would have filled each tier.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 6 pp. 183–212 (big-data infrastructure, IOA, BI middleware, data integration).
- *Solutions Architect's Handbook*, 3rd ed.: Ch 12 pp. 349–375.

## The data (all synthetic: no real people)
| File | One row per | Key columns |
|---|---|---|
| `events.csv` | concert | `name`, `sale_opens_at` (always 10:00:00) |
| `seats.csv` | seat of a concert | `tier` (Gold / Silver / Bronze), `price` |
| `users.csv` | account (an ID, never a name) | `signed_up_on`, `is_bot` |
| `attempts.csv` | tap on "join the queue" | `joined_at`, `tier_wanted`, `seats_wanted`, `would_pay`, `outcome` |
| `tickets.csv` | seat sold | `seat_id`, `user_id`, `sold_at`, `price` |

`would_pay` is the fan's answer to one question in the queue: "the most you'd pay per seat". Bots leave it blank.

## Procedure

**Core:** everyone does these steps; they are graded. Finished early? Go on to **⚡ Stretch** at the end (optional, not needed for marks).
Use your Codespace from Labs 1–3.

### Step 1 · Look at the raw data
```bash
head -5 data/attempts.csv
```
📖 CSV (a plain-text table) is how most business data travels.

✅ Checkpoint: you should now see the header `attempt_id,event_id,user_id,joined_at,served_at,tier_wanted,seats_wanted,would_pay,outcome` and four attempts at `2025-07-12 10:00:00`, the first second of the Monsoon Nights sale.

### Step 2 · Regenerate it yourself
```bash
python3 data/make_sales.py
```
📖 Seeded (fixed random start) data comes out identical every time.

✅ Checkpoint: you should now see `Wrote 3 events, 1,500 seats, 7,071 users, 14,220 attempts and 1,291 tickets`. Then `git status` shows **no** change to the CSV files: you made the exact same files.

### Step 3 · Make sure the database is running
```bash
docker compose up -d
```
✅ Checkpoint: you should now see `Container ticket-rush-db-1 Healthy` (or `Running`).

### Step 4 · Load the history into PostgreSQL
```bash
docker compose exec db psql -U rush -d rush -f /data/load_sales.sql
```
📖 ETL (Extract, Transform, Load): moving data from sources into a store.

✅ Checkpoint: you should now see five `COPY` lines (`3`, `1500`, `7071`, `14220`, `1291`), then a table with the same five counts.

> Open `data/load_sales.sql` to see the parts: a schema called `history` (so the past never mixes with the live app's tables), five CREATE TABLEs (the shape), and five `\copy` lines (the load). Find the `UNIQUE (event_id, seat_id)` line: the database itself refuses to sell a seat twice.

### Step 5 · Ask one question in SQL: when did each sale sell out?
```bash
docker compose exec db psql -U rush -d rush -c "SELECT e.name, COUNT(*) AS tickets, MAX(t.sold_at) - e.sale_opens_at AS last_sale_after FROM history.tickets t JOIN history.events e USING (event_id) GROUP BY e.name, e.sale_opens_at ORDER BY last_sale_after;"
```
✅ Checkpoint: you should now see **Monsoon Nights** 500 tickets in about **2 minutes**, **Indie Fest** 500 in about **3 minutes**, and **Spring Finale** only **291** of 500, still selling five hours later.

### Step 6 · Start Metabase
```bash
docker compose --profile bi up -d
```
📖 A profile (an optional group of services) starts only when you ask.

✅ Checkpoint: you should now see `Container ticket-rush-metabase-1 Started`.

### Step 7 · Wait for Metabase to be ready
```bash
docker compose logs -f metabase
```
✅ Checkpoint: after 1–3 minutes you should now see `Metabase Initialization COMPLETE`. Press **Ctrl+C** to stop watching (Metabase keeps running).

### Step 8 · Open Metabase and create your account
In the **Ports** tab, open port **3000**. Click **Let's get started** and fill in a name, any email and a password.

📖 This account lives only in your Codespace; nothing is sent anywhere.

✅ Checkpoint: you should now see the step **Add your data**.

### Step 9 · Connect Metabase to PostgreSQL
Choose **PostgreSQL** and fill in:

| Field | Value |
|---|---|
| Display name | Ticket Rush |
| Host | `db` |
| Port | `5432` |
| Database name | `rush` |
| Username | `rush` |
| Password | `rush` |

Click **Connect database**, then finish the setup.

📖 Inside Compose, containers find each other by service name, like `db`.

✅ Checkpoint: you should now see the Metabase home page. **Browse data → Ticket Rush → History** lists `Attempts`, `Events`, `Seats`, `Tickets` and `Users`.

### Step 10 · Chart 1: when did it sell out?
**+ New → SQL query**, pick **Ticket Rush**, paste this and click ▶:
```sql
SELECT e.name AS event,
       EXTRACT(EPOCH FROM t.sold_at - e.sale_opens_at)::int / 10 * 10 AS seconds_after_10am,
       SUM(COUNT(*)) OVER (PARTITION BY e.name ORDER BY EXTRACT(EPOCH FROM t.sold_at - e.sale_opens_at)::int / 10 * 10) AS tickets_sold
FROM history.tickets t JOIN history.events e USING (event_id)
WHERE t.sold_at < e.sale_opens_at + INTERVAL '5 minutes'
GROUP BY e.name, seconds_after_10am
ORDER BY e.name, seconds_after_10am;
```
Choose **Line**, x-axis `seconds_after_10am`, y-axis `tickets_sold`, series by `event`.

📖 A cumulative count (a running total) shows when a line hits the ceiling: 500 = sold out.

✅ Checkpoint: you should now see two lines climb to **500** within 3 minutes, and **Spring Finale** stay flat near the bottom. **Save** it as "Sell-out curve" and add it to a **new dashboard** called "Ticket Rush promoter dashboard".

### Step 11 · Chart 2: what share of the traffic was bots?
**+ New → Question**, pick **Ticket Rush → History → Attempts**. Under **Summarize** choose **Count of rows**; under **by** choose **User → Is Bot**, then add **Event → Name**. Click **Visualize** and choose a stacked **Bar**.

📖 A measure (a number) split by a dimension (a category). Here Metabase follows the `user_id` link into Users for you: a join without SQL.

✅ Checkpoint: you should now see that about **40%** of Monsoon Nights' and Indie Fest's attempts came from bots. Save it to the same dashboard.

> Add a filter **Outcome = bought** and look again: bots were 40% of the traffic but made only a handful of purchases. Each one was 4 Gold seats, so bots still took **8%** of Monsoon Nights' Gold and **16%** of Indie Fest's. The queue's bot check blocked most of their attempts, not all.

### Step 12 · Chart 3: demand against seats
**+ New → SQL query**:
```sql
SELECT e.name || ' · ' || s.tier AS event_tier, s.seats,
       COALESCE(d.seats_wanted, 0) AS seats_wanted_by_fans
FROM (SELECT event_id, tier, COUNT(*) AS seats FROM history.seats GROUP BY 1, 2) s
JOIN history.events e USING (event_id)
LEFT JOIN (SELECT a.event_id, a.tier_wanted AS tier, SUM(a.seats_wanted) AS seats_wanted
           FROM history.attempts a JOIN history.users u USING (user_id)
           WHERE NOT u.is_bot GROUP BY 1, 2) d USING (event_id, tier)
ORDER BY e.event_id, s.seats;
```
Choose **Bar** with both `seats` and `seats_wanted_by_fans` as y-axis series. Save it to the dashboard.

📖 Supply (seats) against demand (seats humans asked for); bots are left out.

✅ Checkpoint: you should now see Monsoon Nights' fans wanting about **27 times** the Gold seats on offer, and every Spring Finale bar barely above its seats (1.3–1.7×).

### Step 13 · Chart 4: the fair price
**+ New → SQL query**:
```sql
WITH supply AS (
  SELECT event_id, tier, COUNT(*) AS seats, MIN(price) AS ticket_price
  FROM history.seats GROUP BY event_id, tier
), demand AS (
  SELECT a.event_id, a.tier_wanted AS tier, a.would_pay,
         SUM(a.seats_wanted) OVER (PARTITION BY a.event_id, a.tier_wanted
                                   ORDER BY a.would_pay DESC, a.attempt_id) AS seats_wanted_at_this_price
  FROM history.attempts a JOIN history.users u USING (user_id)
  WHERE NOT u.is_bot
)
SELECT e.name || ' · ' || s.tier AS event_tier, s.ticket_price,
       MIN(d.would_pay) FILTER (WHERE d.seats_wanted_at_this_price <= s.seats) AS fair_price
FROM supply s
JOIN history.events e USING (event_id)
JOIN demand d USING (event_id, tier)
GROUP BY e.event_id, e.name, s.tier, s.ticket_price, s.seats
HAVING MAX(d.seats_wanted_at_this_price) >= s.seats
ORDER BY e.event_id, s.ticket_price DESC;
```
Choose **Bar** with `ticket_price` and `fair_price` side by side. Save it to the dashboard.

📖 The fair (market-clearing) price: line fans up from the highest `would_pay` down; the price at which the seats run out is the price that fills the tier exactly.

✅ Checkpoint: you should now see Monsoon Nights' fair Gold price near **₹7,350** against a ticket price of ₹2,500, and every Spring Finale fair price **below** its ticket price (Gold about ₹2,150).

### Step 14 · Turn it into a decision
Open **Attempts** again: **Count of rows** by **Outcome**, filtered to **Event → Name = Spring Finale**.

✅ Checkpoint: you should now see **243** `too_pricey` attempts: fans who reached the front of the queue, saw the price and left. Chart 4 told you why.

### Step 15 · Arrange the dashboard
Open "Ticket Rush promoter dashboard", drag the four cards into a 2 × 2 grid and click **Save**.

✅ Checkpoint: you should now see all four charts on one screen.

## Output
- The promoter dashboard with four charts: sell-out curve, bot share, demand against seats, fair price.
- Three findings in one line each, e.g. "Monsoon Nights sold out in 2 minutes; fans would have paid 3× for Gold".

### Map what you built to Raj's IOA (Information-Oriented Architecture)
| What you did | IOA term (Raj Ch 6) |
|---|---|
| The five CSVs, and the live app's `orders` and `attempts` tables | Data sources |
| `load_sales.sql` (CREATE TABLE + `\copy`) | Data integration (ETL) |
| PostgreSQL in the `db` container, on a volume | Data storage infrastructure |
| Metabase's database connection, data model and query engine | BI middleware |
| The promoter dashboard | BI application |

## Result
Answer in 1–3 lines each.
1. Fill the table above in your own words: which of your steps was data integration, which was storage, which was BI middleware, and which was the BI application?
2. Your ETL was five CSVs loaded once. During a live sale, Ticket Rush writes thousands of attempts a minute. What would change in the data-integration step to watch a sale **as it happens**?
3. Using the Handbook (Ch 12), name one managed cloud service that could replace your PostgreSQL + Metabase pair, and one thing Ticket Rush would lose by moving to it.
4. Give the promoter **one decision** for the next sale from your dashboard: the price per tier, how many seats per tier, or how hard to block bots. Back it with one number.
5. Bot accounts in `users` were made 1–3 days before each sale; real fans signed up months earlier. How could the queue use that to block bots **during** the sale?

## Submit
Through the Google Form ([TODO: LA2 form link](https://forms.gle/TODO-LA2)):
- one **screenshot** of your full dashboard (all four charts), with your GitHub username visible;
- your three findings and your answers to the Result questions.

Labs 3 and 4 are graded together as **LA2**.

## ⚡ Stretch (optional, for fast finishers; not needed for marks)
**S1 · How long did fans wait in the queue?**
```bash
docker compose exec db psql -U rush -d rush -c "SELECT e.name, ROUND(percentile_cont(0.95) WITHIN GROUP (ORDER BY EXTRACT(EPOCH FROM a.served_at - a.joined_at))) AS p95_wait_s FROM history.attempts a JOIN history.events e USING (event_id) GROUP BY e.name ORDER BY p95_wait_s;"
```
📖 Why it matters: queue wait is what a fan feels. Lab 9 puts a number like this on a live alert.

**S2 · What share of the tickets did bots get?**
```bash
docker compose exec db psql -U rush -d rush -c "SELECT e.name, ROUND(100.0 * AVG(u.is_bot::int), 1) AS bot_ticket_pct FROM history.tickets t JOIN history.users u USING (user_id) JOIN history.events e USING (event_id) GROUP BY e.name ORDER BY bot_ticket_pct DESC;"
```
📖 Why it matters: Chart 2 counts bot *traffic*; this counts the seats bots actually took. Lab 10 tries to push it to zero.

**S3 · One dashboard, any sale.** In Metabase, add a **Filter** for the event to your dashboard and connect it to all four charts.
📖 Why it matters: a dashboard that serves every sale, not just one, is what a business actually uses.
