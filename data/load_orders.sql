-- Load Chai & Co's 2025-26 order history into PostgreSQL (the "load" in ETL).
-- Run from the repo root:
--   docker compose exec db psql -U chai -d chai -f /data/load_orders.sql
-- (inside the db container, ./data is mounted at /data)

DROP TABLE IF EXISTS order_history;

CREATE TABLE order_history (
    order_id    INTEGER PRIMARY KEY,
    order_time  TIMESTAMP NOT NULL,
    product     TEXT      NOT NULL,
    city        TEXT      NOT NULL,
    quantity    INTEGER   NOT NULL,
    unit_price  INTEGER   NOT NULL,  -- rupees
    amount      INTEGER   NOT NULL   -- quantity * unit_price, rupees
);

\copy order_history FROM '/data/orders.csv' WITH (FORMAT csv, HEADER true)

-- Quick check: expect 10000 rows and about 9.4 lakh rupees.
SELECT COUNT(*) AS orders, SUM(amount) AS revenue_inr FROM order_history;
