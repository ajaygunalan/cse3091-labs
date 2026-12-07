#!/usr/bin/env bash
# Runs once when the Codespace is created: the tools the labs use.
set -euo pipefail

sudo apt-get update
sudo apt-get install -y --no-install-recommends postgresql-client sqlite3 htop
pip install --no-cache-dir fastapi uvicorn locust

psql --version
sqlite3 --version
locust --version
terraform version
aws --version
