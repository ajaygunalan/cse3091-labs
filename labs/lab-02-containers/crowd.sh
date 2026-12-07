#!/usr/bin/env bash
# Step 7: the same crowd as Lab 1, against the containers. Dashboard on port 8089.
cd "$(dirname "$0")"
command -v locust >/dev/null || pip install -q locust
echo "Open the Ports tab → port 8089 → 🌐. Press Ctrl+C here to stop the crowd."
exec locust -f locustfile.py --host http://localhost --web-port 8089
