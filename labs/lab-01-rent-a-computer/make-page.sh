#!/usr/bin/env bash
# Lab 1: put YOUR Ticket Rush page on this machine's web server.
# Asks your name and register number, then copies the page into nginx's folder.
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
sudo cp site/qrcode.js /var/www/html/qrcode.js
echo "Done: your page is in /var/www/html. Open it in the browser; its QR code opens it on your phone."
