#!/usr/bin/env bash
# Step 7 (run on the lab PC, not on the rented machine): start Locust, the crowd of simulated fans.
#   bash crowd.sh 30000     30000 = the lab PC port that leads to your rented machine's port 80 (see lab-ports)
# Locust runs from its official container image; its live dashboard is http://localhost:8089
cd "$(dirname "$0")"
PORT="${1:-30000}"
docker rm -f crowd >/dev/null 2>&1
echo "The crowd attacks http://localhost:$PORT . Open http://localhost:8089 . Press Ctrl+C here to stop the crowd."
exec docker run --rm --name crowd --network host -v "$PWD/crowd:/mnt/crowd" locustio/locust:2.43.3 \
  -f /mnt/crowd/locustfile.py --host "http://localhost:$PORT" --web-port 8089
