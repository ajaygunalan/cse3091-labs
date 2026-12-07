#!/usr/bin/env bash
# Step 7: start Locust, the crowd of simulated fans, with its live dashboard on port 8089.
set -e
cd "$(dirname "$0")"
command -v locust >/dev/null || pip install -q locust
echo "Open the Ports tab → port 8089 → 🌐 (Open in Browser). Press Ctrl+C here to stop the crowd."
exec locust -f crowd/locustfile.py --host http://localhost --web-port 8089
