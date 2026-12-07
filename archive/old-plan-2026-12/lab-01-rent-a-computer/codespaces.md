# Lab 1 · Version A: GitHub Codespaces

[← Lab 1 start](README.md)

Your rented computer: a **Codespace**, a Linux machine GitHub runs for you on Microsoft Azure. Free, about 60 hours a month.

## Part A · Start your cloud computer

### Step 1 · Start your Codespace
On the lab PC (Linux Mint; nothing to install), open **Firefox** in a private window (`Ctrl`+`Shift`+`P`) and sign in to **github.com** with your personal account. Keep your phone near: GitHub may ask for a sign-in code.
Then click this button, then **Create codespace** (about 2 minutes):

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ajaygunalan/cse3091-labs)

📖 A Codespace is a Linux computer GitHub rents you by the hour.

✅ Checkpoint: you should now see VS Code in your browser, with a **Terminal** panel at the bottom.

> Strictly, a Codespace is a container on a rented Azure virtual machine. For this lab it behaves exactly like a rented computer.

## Part B · Look inside it
Each command asks the rented machine what you are paying for.

### Step 2 · Ask the machine what it runs
In the terminal, type:
```bash
uname -a
```
📖 The kernel (core of the operating system) here is Linux.

✅ Checkpoint: you should now see a line starting with `Linux`, with `x86_64` near the end.

### Step 3 · Count the CPUs
```bash
nproc
```
📖 vCPU (virtual CPU): a share of a real processor you rent.

✅ Checkpoint: you should now see a number, usually `2`. Write it down.

### Step 4 · Check the memory
```bash
free -h
```
📖 `-h` means human-readable: sizes in Gi, not raw bytes.

✅ Checkpoint: you should now see a `Mem:` row with a **total** of about `7.8Gi`. Write it down.

### Step 5 · Check the disk
```bash
df -h /
```
📖 Block storage (a rented virtual hard disk) holds your files.

✅ Checkpoint: you should now see one row with **Size**, **Used** and **Avail**. Write down Size.

## Part C · Put Ticket Rush's page on the internet

### Step 6 · Refresh the list of software
```bash
sudo apt-get update
```
📖 A package manager (Linux's app store) installs software by name.

✅ Checkpoint: you should now see lines ending with `Reading package lists... Done`.

### Step 7 · Install nginx
```bash
sudo apt-get install -y nginx
```
📖 nginx (a web server) sends web pages to anyone who asks.

✅ Checkpoint: you should now see `Setting up nginx` near the end, and no red `E:` lines.

### Step 8 · Start nginx
```bash
sudo service nginx start
```
📖 A service (a program that runs in the background) keeps serving pages.

✅ Checkpoint: you should now see `Starting nginx ... done`. A pop-up about **port 80** may appear; you can close it.

### Step 9 · Put YOUR Ticket Rush page in place
```bash
bash labs/lab-01-rent-a-computer/make-page.sh
```
It asks your **name** and **register number**, puts them on the page, and copies the page into `/var/www/html`, nginx's web root (the folder it serves).

✅ Checkpoint: `Done: your page is in /var/www/html.`

### Step 10 · Test it from inside the machine
```bash
curl -s http://localhost | head -5
```
📖 `localhost` means "this same machine".

✅ Checkpoint: you should now see HTML that includes `<title>Ticket Rush`.

### Step 11 · Open the page in your browser
Open the **Ports** tab (next to Terminal). Find port **80**, hover its **Forwarded Address** and click the globe icon.

📖 Port forwarding (a tunnel) carries the machine's port 80 to your browser.

✅ Checkpoint: you should now see the Ticket Rush page ("sale opens soon") in a new tab.

> No port 80 in the list? Click **Forward a Port**, type `80`, press Enter.

### Step 12 · Make the page public
In the **Ports** tab, right-click port 80 → **Port Visibility** → **Public**.

📖 Public means anyone with the link can open it, no login.

✅ Checkpoint: the Visibility column for port 80 now says **Public**.

### Step 13 · Prove it is public
Scan the **QR code on your page** with your phone camera (mobile data or Wi-Fi). It opens the same address.

✅ Checkpoint: your page, with your name, opens on your phone without signing in to GitHub. Anyone can scan it. This is your **live link**.

## Next
➡️ Go back to **[Lab 1 start → Part D](README.md#part-d--look-closer-compute-storage-network-everyone)** and do Parts D, E, F, then Submit.

## Before you leave the lab
1. Stop the Codespace: bottom-left **Codespaces** menu → **Stop Current Codespace**. (It keeps your files; it just stops using your free hours.)
2. Close the private window.

## ⚡ Done early? Stretch tasks
Optional, not needed for marks.
Keep nginx running from Step 8. Each task takes 5–10 minutes.

**S1 · Time your page.** Ask curl how long each part of the request took, first from inside the machine, then through your public link from Step 13:
```bash
curl -o /dev/null -s -w 'connect %{time_connect}s · first byte %{time_starttransfer}s · total %{time_total}s\n' http://localhost
curl -o /dev/null -s -w 'connect %{time_connect}s · first byte %{time_starttransfer}s · total %{time_total}s\n' https://YOUR-LINK-80.app.github.dev
```
📖 Why it matters: the gap between the two lines is the network (the carrier). In Lab 5 you measure this time under a crowd of 500.

**S2 · Show which machine served the page.** Write a second page with the machine's own details, then open `/server.html` on your public link:
```bash
cat <<EOF | sudo tee /var/www/html/server.html
<!doctype html><title>Ticket Rush · server</title>
<h1>Ticket Rush · served by</h1>
<p>Host: $(hostname)</p>
<p>vCPUs: $(nproc) · memory: $(free -h | awk '/Mem:/{print $2}')</p>
<p>Up: $(uptime -p)</p>
<p>Time on the server: $(date)</p>
EOF
```
Run it again to refresh the numbers.

📖 Why it matters: in Lab 5, three copies of the app each print their own host, and that is how you see the load balancer take turns.

**S3 · The same page, in a container.** Start a second nginx, this time packed in a container, serving the same folder on port 8081:
```bash
docker run -d --name rush-page -p 8081:80 -v /var/www/html:/usr/share/nginx/html:ro nginx:alpine
curl -s http://localhost:8081 | head -5
docker rm -f rush-page
```
📖 Why it matters: you installed nginx by hand in Steps 6–8; here one command did it. That is Lab 2.

**S4 · A bigger machine.** At [github.com/codespaces](https://github.com/codespaces), open **⋯** next to your codespace → **Change machine type** → **4-core**. When it restarts, run `nproc` and `free -h` again. Switch back to 2-core afterwards.

📖 Why it matters: a bigger machine is vertical scaling. It also uses your free hours twice as fast: check how that matches the prices in your Part D table.
