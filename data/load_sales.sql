-- Load Ticket Rush's sales history (three past concerts) into PostgreSQL: the "load" in ETL.
-- Run from the repo root:
--   docker compose exec db psql -U rush -d rush -f /data/load_sales.sql
-- (inside the db container, ./data is mounted at /data)
--
-- The history lives in its own schema, "history", so it never mixes with the live
-- app's tables (public.seats, public.orders, public.attempts).

DROP SCHEMA IF EXISTS history CASCADE;
CREATE SCHEMA history;

CREATE TABLE history.events (
    event_id       INTEGER PRIMARY KEY,
    name           TEXT      NOT NULL,
    venue          TEXT      NOT NULL,
    starts_at      TIMESTAMP NOT NULL,
    sale_opens_at  TIMESTAMP NOT NULL,   -- always 10:00:00
    capacity       INTEGER   NOT NULL
);

CREATE TABLE history.seats (
    event_id     INTEGER NOT NULL REFERENCES history.events(event_id),
    seat_id      TEXT    NOT NULL,       -- "C-14"
    tier         TEXT    NOT NULL,       -- Gold / Silver / Bronze
    seat_row     TEXT    NOT NULL,
    seat_number  INTEGER NOT NULL,
    price        INTEGER NOT NULL,       -- US dollars
    PRIMARY KEY (event_id, seat_id)
);

CREATE TABLE history.users (
    user_id       TEXT    PRIMARY KEY,   -- "U00042": an ID, never a real person
    home_city     TEXT    NOT NULL,
    signed_up_on  DATE    NOT NULL,
    is_bot        BOOLEAN NOT NULL       -- found out after the sale
);

CREATE TABLE history.attempts (          -- one row per tap on "join the queue"
    attempt_id    INTEGER   PRIMARY KEY,
    event_id      INTEGER   NOT NULL REFERENCES history.events(event_id),
    user_id       TEXT      NOT NULL REFERENCES history.users(user_id),
    joined_at     TIMESTAMP NOT NULL,    -- millisecond precision
    served_at     TIMESTAMP NOT NULL,    -- reached the front of the queue
    tier_wanted   TEXT      NOT NULL,
    seats_wanted  INTEGER   NOT NULL,
    would_pay     INTEGER,               -- most the fan would pay per seat; blank for bots
    outcome       TEXT      NOT NULL     -- bought / sold_out / too_pricey / gave_up / blocked / limit
);

CREATE TABLE history.tickets (           -- one row per seat sold
    ticket_id   INTEGER   PRIMARY KEY,
    event_id    INTEGER   NOT NULL,
    seat_id     TEXT      NOT NULL,
    user_id     TEXT      NOT NULL REFERENCES history.users(user_id),
    attempt_id  INTEGER   NOT NULL REFERENCES history.attempts(attempt_id),
    sold_at     TIMESTAMP NOT NULL,
    price       INTEGER   NOT NULL,      -- US dollars
    FOREIGN KEY (event_id, seat_id) REFERENCES history.seats(event_id, seat_id),
    UNIQUE (event_id, seat_id)           -- a seat is sold once. The database promises it.
);

\copy history.events   FROM '/data/events.csv'   WITH (FORMAT csv, HEADER true)
\copy history.seats    FROM '/data/seats.csv'    WITH (FORMAT csv, HEADER true)
\copy history.users    FROM '/data/users.csv'    WITH (FORMAT csv, HEADER true)
\copy history.attempts FROM '/data/attempts.csv' WITH (FORMAT csv, HEADER true, NULL '')
\copy history.tickets  FROM '/data/tickets.csv'  WITH (FORMAT csv, HEADER true)

-- Quick check: rows per table.
SELECT 'events' AS table_name, COUNT(*) AS rows FROM history.events
UNION ALL SELECT 'seats', COUNT(*) FROM history.seats
UNION ALL SELECT 'users', COUNT(*) FROM history.users
UNION ALL SELECT 'attempts', COUNT(*) FROM history.attempts
UNION ALL SELECT 'tickets', COUNT(*) FROM history.tickets;
