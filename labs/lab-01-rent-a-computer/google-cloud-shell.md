# Lab 1 · Version B: Google Cloud Shell

[← Lab 1 start](README.md)

Your rented computer: **Cloud Shell**, a small Linux machine Google runs for you in its cloud. Free with any Gmail, no card, about 50 hours a week.

📖 Cloud Shell is meant for learning and running commands, not for hosting: it has no public address, and it is switched off after about 40 minutes idle. Only your home folder is kept.

## Part A · Start your cloud computer

### Step 1 · Open Cloud Shell
On the lab PC, open **Firefox** in a private window (`Ctrl`+`Shift`+`P`) and go to **[shell.cloud.google.com](https://shell.cloud.google.com/?show=terminal)**. Sign in with your **personal Gmail** (VIT student accounts may be blocked). Accept the terms if asked, then click **Authorize** if asked.

✅ Checkpoint: you see a terminal with a prompt like `yourname@cloudshell:~$`.

> Cloud Shell is not available to accounts under 18.

### Step 2 · Get the lab files
```bash
git clone https://github.com/ajaygunalan/cse3091-labs
cd cse3091-labs
```
✅ Checkpoint: the prompt now ends with `cse3091-labs$`.

## Part B · Look inside it
Each command asks the rented machine what you are getting.

### Step 3 · What does it run?
```bash
uname -a
```
📖 The kernel (core of the operating system) here is Linux.

✅ Checkpoint: a line starting with `Linux`.

### Step 4 · Count the CPUs
```bash
nproc
```
📖 vCPU (virtual CPU): a share of a real processor.

✅ Checkpoint: a number. Write it down.

### Step 5 · Check the memory
```bash
free -h
```
✅ Checkpoint: a `Mem:` row with a **total**. Write it down.

### Step 6 · Check the disk
```bash
df -h $HOME
```
📖 This is your 5 GB home folder, the only part Google keeps between sessions.

✅ Checkpoint: one row with **Size**. Write it down.

## Part C · Put Ticket Rush's page on a web server

### Step 7 · Install nginx
```bash
sudo apt-get update
sudo apt-get install -y nginx
```
📖 nginx (a web server) sends web pages to anyone who asks.

✅ Checkpoint: `Setting up nginx` near the end, no red `E:` lines. Lines like `policy-rc.d denied execution of start` are normal: nginx is installed but not started yet (Steps 8–9 do that).

### Step 8 · Move nginx to port 8080
Cloud Shell's Web Preview can only show ports 2000 and above, so we move nginx off port 80:
```bash
sudo sed -i 's/listen 80 default_server/listen 8080 default_server/; s/listen \[::\]:80 default_server/listen [::]:8080 default_server/' /etc/nginx/sites-enabled/default
```
📖 A port is a numbered door on the machine; a web server usually listens on door 80.

✅ Checkpoint: no output means success.

### Step 9 · Start nginx
```bash
sudo service nginx start
```
✅ Checkpoint: `Starting nginx ... done`. If it says it is already running, type `sudo service nginx restart`. If `service` gives an error, type `sudo nginx` instead.

⚠️ Don't skip Steps 8 and 9: without them nothing listens on port 8080, and Web Preview says *Unable to forward your request to a backend*.

### Step 10 · Put Ticket Rush's page in place
```bash
sudo cp labs/lab-01-rent-a-computer/site/index.html /var/www/html/index.html
curl -s http://localhost:8080 | head -5
```
✅ Checkpoint: HTML that includes `<title>Ticket Rush`.

### Step 11 · Open the page in your browser
At the top of the Cloud Shell window, click **Web Preview** (the square icon with an eye) → **Preview on port 8080**.

✅ Checkpoint: the Ticket Rush page ("sale opens soon") opens in a new tab. Its address ends in `cloudshell.dev`.

📖 Only you can open this link (it asks for your Google login). Cloud Shell has no public address. A rented virtual machine (Version C, AWS EC2) gets a public IP that anyone can open: that is the difference between a learning shell and hosting.

### Step 12 · Open it on your phone with a QR code
```bash
sudo apt-get install -y qrencode
URL=$(cloudshell get-web-preview-url -p 8080)
echo $URL
qrencode -t ansiutf8 "$URL"
```
📖 `cloudshell get-web-preview-url` prints your page's own address; `qrencode` turns it into a QR code in the terminal.

Scan the QR code with your phone camera. When it asks, sign in with the **same Gmail** you used for Cloud Shell.

✅ Checkpoint: the Ticket Rush page opens on your phone. A friend's phone gets "access denied": only your account can see it.

Take a **screenshot** of the page on your phone and on your laptop: you submit them.

## Next
➡️ Go back to **[Lab 1 start → Part D: compare prices](README.md#part-d--compare-prices-everyone)**, then Submit.

## Before you leave the lab
Type `exit` in the terminal, then close the private window.
