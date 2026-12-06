# Lab 4 · Sales dashboard

The shop has been online for a year. The owner asks: *"What sells, where, and when?"* The answer is in 10,000 past orders. Your job is to turn them into a dashboard she can read in one minute.

## Aim
Load a year of orders into PostgreSQL (the ETL step), connect Metabase to it, and build a CEO dashboard: revenue by product, by city and by hour, plus revenue over time showing the Diwali spike.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 6 pp. 183–212 (big-data infrastructure, IOA, BI middleware, data integration).
- *Solutions Architect's Handbook*, 3rd ed.: Ch 12 pp. 349–375.

## Procedure
Use your Codespace from Labs 1–2.

### Step 1 · Look at the raw data
```bash
head -5 data/orders.csv
```
📖 CSV (a plain-text table) is how most business data travels.

✅ Checkpoint: you should now see the header `order_id,order_time,product,city,quantity,unit_price,amount` and four orders from April 2025.

### Step 2 · Regenerate it yourself
```bash
python3 data/make_orders.py
```
📖 Seeded (fixed random start) data comes out identical every time.

✅ Checkpoint: you should now see `Wrote 10,000 orders`. Then `git status` shows **no** change to `orders.csv`: you made the exact same file.

### Step 3 · Make sure the database is running
```bash
docker compose up -d
```
✅ Checkpoint: you should now see `Container chai-and-co-db-1 Healthy` (or `Running`).

### Step 4 · Load the orders into PostgreSQL
```bash
docker compose exec db psql -U chai -d chai -f /data/load_orders.sql
```
📖 ETL (Extract, Transform, Load): moving data from sources into a store.

✅ Checkpoint: you should now see `COPY 10000`, then a row with `10000` orders and revenue `942468`.

> Open `data/load_orders.sql` to see the two parts: CREATE TABLE (the shape) and `\copy` (the load).

### Step 5 · Ask one question in SQL
```bash
docker compose exec db psql -U chai -d chai -c "SELECT city, SUM(amount) AS revenue FROM order_history GROUP BY city ORDER BY revenue DESC;"
```
✅ Checkpoint: you should now see six cities, with **Chennai** on top.

### Step 6 · Start Metabase
```bash
docker compose --profile bi up -d
```
📖 A profile (an optional group of services) starts only when you ask.

✅ Checkpoint: you should now see `Container chai-and-co-metabase-1 Started`.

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
| Display name | Chai & Co |
| Host | `db` |
| Port | `5432` |
| Database name | `chai` |
| Username | `chai` |
| Password | `chai` |

Click **Connect database**, then finish the setup.

📖 Inside Compose, containers find each other by service name, like `db`.

✅ Checkpoint: you should now see the Metabase home page. **Browse data → Chai & Co** lists `Order History`, `Orders` and `Products`.

### Step 10 · Chart 1: revenue by product
**+ New → Question**, pick **Chai & Co → Order History**. Under **Summarize** choose **Sum of … Amount**; under **by** choose **Product**. Click **Visualize**.

📖 A measure (a number) split by a dimension (a category).

✅ Checkpoint: you should now see a bar chart with **Masala Chai** as the tallest bar. Click **Save**, name it "Revenue by product", and add it to a **new dashboard** called "Chai & Co CEO dashboard".

### Step 11 · Chart 2: revenue by city
Repeat Step 10, but group **by City**. Save it to the same dashboard.

✅ Checkpoint: you should now see six bars, **Chennai** highest.

### Step 12 · Chart 3: revenue by hour of day
Repeat Step 10, but group **by Order Time → Hour of day**. Save it to the dashboard.

📖 Binning (grouping into buckets) turns timestamps into hours 0–23.

✅ Checkpoint: you should now see an evening peak from **18 to 21** (6–9 pm) and a smaller morning bump.

### Step 13 · Chart 4: revenue over time
Repeat Step 10, but group **by Order Time → Day**. Choose **Line** as the visualisation. Save it to the dashboard.

✅ Checkpoint: you should now see a flat line with one tall spike in **late October 2025**: the Diwali rush.

### Step 14 · Find out what spiked
Open Chart 4, add a second grouping **by Product** (or filter Order Time to 1 Oct – 10 Nov 2025).

✅ Checkpoint: you should now see that **Diwali Gift Box** drives most of the spike.

### Step 15 · Arrange the dashboard
Open "Chai & Co CEO dashboard", drag the four cards into a 2 × 2 grid and click **Save**.

✅ Checkpoint: you should now see all four charts on one screen.

## Output
- The CEO dashboard with four charts: by product, by city, by hour, over time.
- Three findings in one line each, e.g. "Masala Chai earns the most".

### Map what you built to Raj's IOA (Information-Oriented Architecture)
| What you did | IOA term (Raj Ch 6) |
|---|---|
| `orders.csv`, and the shop's live `orders` table | Data sources |
| `load_orders.sql` (CREATE TABLE + `\copy`) | Data integration (ETL) |
| PostgreSQL in the `db` container, on a volume | Data storage infrastructure |
| Metabase's database connection, data model and query engine | BI middleware |
| The CEO dashboard | BI application |

## Result
Answer in 1–3 lines each.
1. Fill the table above in your own words: which of your steps was data integration, which was storage, which was BI middleware, and which was the BI application?
2. Your ETL was one CSV loaded once. Chai & Co's live shop writes new orders every minute. What would change in the data-integration step to keep the dashboard current?
3. Using the Handbook (Ch 12), name one managed cloud service that could replace your PostgreSQL + Metabase pair, and one thing Chai & Co would lose by moving to it.
4. Give the owner one decision from your dashboard, e.g. when to add staff or what to stock before Diwali.

## Submit
Through the Google Form ([TODO: LA2 form link](https://forms.gle/TODO-LA2)):
- one **screenshot** of your full dashboard (all four charts), with your GitHub username visible;
- your three findings and your answers to the Result questions.

Labs 3 and 4 are graded together as **LA2**.
