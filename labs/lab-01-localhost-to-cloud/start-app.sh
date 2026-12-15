#!/usr/bin/env bash
# Steps 5 and 6 (run on the rented machine): (re)start the booking app and connect nginx to it.
#   bash start-app.sh memory     bookings kept in the app's memory (RAM)
#   bash start-app.sh database   bookings saved in SQLite (~/seats.db)
set -e
cd "$(dirname "$0")"
SUDO=; [ "$(id -u)" = 0 ] || SUDO=sudo
MODE="${1:-memory}"
case "$MODE" in memory|database) ;; *) echo "Use: bash start-app.sh memory   or   bash start-app.sh database"; exit 1;; esac

python3 -c "import fastapi, uvicorn" 2>/dev/null || { echo "Installing the app's libraries (FastAPI, Uvicorn, SQLite)…";
  DEBIAN_FRONTEND=noninteractive $SUDO apt-get install -y -qq python3-fastapi python3-uvicorn sqlite3 >/dev/null; }

# stop the old copy of the app, if one is running
pkill -f "uvicorn app:app" 2>/dev/null && echo "Stopped the running app." || true
pkill -f "http.server" 2>/dev/null || true
$SUDO pkill -f "TCP-LISTEN:80," 2>/dev/null || true   # Floci on a Mac: its metadata relay holds port 80; nginx needs it
sleep 1

# start the app in the background, so closing the terminal doesn't stop it
cd app
MODE="$MODE" setsid nohup python3 -m uvicorn app:app --host 127.0.0.1 --port 8000 > "$HOME/app.log" 2>&1 < /dev/null &
cd ..

# tell nginx: serve files yourself, but forward /api/ requests to the app on port 8000
$SUDO tee /etc/nginx/sites-enabled/default > /dev/null <<'NGINX'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    root /var/www/html;
    index index.html;

    location / {
        try_files $uri $uri/ =404;          # files: nginx hands them out itself
    }
    location /api/ {
        proxy_pass http://127.0.0.1:8000;   # bookings: forwarded to the app (reverse proxy)
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
NGINX
$SUDO nginx -t -q && ($SUDO service nginx restart >/dev/null 2>&1 || $SUDO nginx)

for i in $(seq 1 20); do curl -sf localhost/api/seats >/dev/null && break; sleep 0.5; done
if curl -s localhost/api/seats | grep -q '"mode"'; then
  echo "✅ Booking app running in $MODE mode, behind nginx. Its log: tail -f ~/app.log"
  curl -s localhost/api/seats; echo
else
  echo "❌ The app did not start. Look at its log: cat ~/app.log"
fi
