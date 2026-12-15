#!/usr/bin/env bash
# Step 8 (run on the rented machine): ask the database which seats were sold more than once.
DB="$HOME/seats.db"
command -v sqlite3 >/dev/null || apt-get install -y -qq sqlite3 >/dev/null
echo "Total bookings:"
sqlite3 -cmd ".timeout 10000" "$DB" "SELECT COUNT(*) FROM bookings;"
echo
echo "Seats sold more than once (seat | times sold):"
sqlite3 -cmd ".timeout 10000" "$DB" "SELECT seat, COUNT(*) FROM bookings GROUP BY seat HAVING COUNT(*) > 1 ORDER BY 2 DESC LIMIT 15;"
echo
echo "How many seats were sold twice or more:"
sqlite3 -cmd ".timeout 10000" "$DB" "SELECT COUNT(*) FROM (SELECT seat FROM bookings GROUP BY seat HAVING COUNT(*) > 1);"
