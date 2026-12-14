#!/usr/bin/env bash
# Step 7: the same crowd as Lab 1, now against the containers on this lab PC (port 8080).
# Locust runs from its official container image; its live dashboard is http://localhost:8089
cd "$(dirname "$0")"
PORT="${1:-8080}"
docker rm -f crowd >/dev/null 2>&1
echo "The crowd attacks http://localhost:$PORT . Open http://localhost:8089 . Press Ctrl+C here to stop the crowd."
exec docker run --rm --name crowd --network host -v "$PWD:/mnt/crowd" locustio/locust:2.43.3 \
  -f /mnt/crowd/locustfile.py --host "http://localhost:$PORT" --web-port 8089
