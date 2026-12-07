#!/usr/bin/env bash
# Step 4: copy the concert page into nginx's folder, with your name on it.
set -e
cd "$(dirname "$0")"
NAME="$1"; REG="$2"
[ -n "$NAME" ] || read -rp "Your name: " NAME
[ -n "$REG" ] || read -rp "Your register number: " REG
python3 - "$NAME" "$REG" <<'PY'
import sys, html, socket, datetime
name, reg = (html.escape(x.strip()) or "?" for x in sys.argv[1:3])
s = open("site/index.html").read()
s = (s.replace("STUDENT_NAME", name).replace("REG_NO", reg)
      .replace("SERVER_NAME", html.escape(socket.gethostname()))
      .replace("CREATED_AT", datetime.datetime.now().strftime("%d %b %Y %H:%M")))
open("/tmp/index.html", "w").write(s)
PY
sudo cp /tmp/index.html /var/www/html/index.html
sudo cp site/qrcode.js site/anirudh-stage.jpg /var/www/html/
sudo rm -f /var/www/html/index.nginx-debian.html
echo "✅ Your concert page is now in /var/www/html. Refresh the port 80 tab."
