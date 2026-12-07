#!/usr/bin/env bash
# Step 8: ask PostgreSQL which seats were sold more than once.
cd "$(dirname "$0")"
q() { docker compose -f compose-3-postgres.yaml exec -T db psql -U concert -d concert -c "$1"; }
q "SELECT COUNT(*) AS total_bookings FROM bookings;"
q "SELECT seat, COUNT(*) AS times_sold FROM bookings GROUP BY seat HAVING COUNT(*) > 1 ORDER BY 2 DESC LIMIT 15;"
q "SELECT COUNT(*) AS seats_sold_twice_or_more FROM (SELECT seat FROM bookings GROUP BY seat HAVING COUNT(*) > 1) t;"
