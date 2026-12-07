#!/usr/bin/env bash
# Start the sale again from zero: deletes every booking in ~/seats.db.
rm -f "$HOME/seats.db" && echo "All bookings deleted. Restart the app: bash start-app.sh database"
