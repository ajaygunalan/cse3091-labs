#!/usr/bin/env bash
# Step 4 (run on the rented machine): copy the concert page into nginx's folder, with your name on it.
set -e
SUDO=; [ "$(id -u)" = 0 ] || SUDO=sudo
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
$SUDO cp /tmp/index.html /var/www/html/index.html
$SUDO cp site/qrcode.js site/*.jpg /var/www/html/
$SUDO rm -f /var/www/html/index.nginx-debian.html
echo "✅ Your concert page is now in /var/www/html. Refresh your page (port 30000 on the lab PC)."
