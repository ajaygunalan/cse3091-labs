#!/usr/bin/env bash
# Lab 1, Part F: build the whole web server in one command.
# Usage: bash setup.sh "Your Name" YOURREGNO
set -e
cd "$(dirname "$0")"
PORT=80
if [ "$CLOUD_SHELL" = "true" ] || command -v cloudshell >/dev/null 2>&1; then PORT=8080; fi
echo "1/4 installing nginx..."
sudo apt-get update -qq >/dev/null
sudo apt-get install -y -qq nginx >/dev/null 2>&1
echo "2/4 setting port $PORT..."
if [ "$PORT" != 80 ]; then
  sudo sed -i "s/listen 80 default_server/listen $PORT default_server/; s/listen \[::\]:80 default_server/listen [::]:$PORT default_server/" /etc/nginx/sites-enabled/default
fi
echo "3/4 starting nginx..."
sudo service nginx restart >/dev/null 2>&1 || sudo nginx
echo "4/4 putting your page in place..."
bash make-page.sh "$@"
curl -s "http://localhost:$PORT" | grep -q "Ticket Rush" && echo "✅ Serving Ticket Rush on port $PORT"
