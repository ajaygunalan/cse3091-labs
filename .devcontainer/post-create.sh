#!/usr/bin/env bash
# Runs once when the Codespace is created: installs psql and k6.
set -euo pipefail

sudo apt-get update
sudo apt-get install -y --no-install-recommends postgresql-client

K6_VERSION=v2.4.0
curl -fsSL "https://github.com/grafana/k6/releases/download/${K6_VERSION}/k6-${K6_VERSION}-linux-amd64.tar.gz" \
  | sudo tar -xz -C /usr/local/bin --strip-components=1 "k6-${K6_VERSION}-linux-amd64/k6"

psql --version
k6 version
terraform version
aws --version
