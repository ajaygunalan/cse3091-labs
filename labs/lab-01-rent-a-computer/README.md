# Lab 1 · Put a web page on a rented cloud computer

**Today:** rent a Linux computer in the cloud, put Ticket Rush's first page on it, and open that page on your phone. About 60 minutes.

[← Back to the start page](../../README.md)

## Contents
| | What you do | Steps |
|---|---|---|
| [Part A](#part-a--start-your-cloud-computer) | Start your cloud computer | 1 |
| [Part B](#part-b--look-inside-it) | Look inside it: CPUs, memory, disk | 2–5 |
| [Part C](#part-c--put-ticket-rushs-page-on-the-internet) | Put the page on the internet | 6–13 |
| [Part D](#part-d--compare-prices) | Compare prices at AWS, Azure, Google | 14 |
| [Submit](#submit) | Send your link and answers | |
| [⚡ Stretch](#-done-early-stretch-tasks) | Done early? Optional extras | |
| [📚 Reading](#-reading-for-this-lab) | Book pages behind this lab | |

## Part A · Start your cloud computer

### Step 1 · Start your Codespace
On the lab PC (Linux Mint; nothing to install), open **Firefox** in a private window (`Ctrl`+`Shift`+`P`) and sign in to **github.com** with your personal account. Keep your phone near: GitHub may ask for a sign-in code.
Then open the [repo's README](../../README.md), click **Open in GitHub Codespaces**, then **Create codespace**. The first start takes about 2 minutes.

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

### Step 9 · Put Ticket Rush's first page in place
```bash
sudo cp labs/lab-01-rent-a-computer/site/index.html /var/www/html/index.html
```
📖 `/var/www/html` is nginx's web root (the folder it serves).

✅ Checkpoint: no output means success. `ls /var/www/html` should list `index.html`.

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
Copy the forwarded address. Open it on your phone (mobile data or Wi-Fi), or in a second browser where you are not signed in to GitHub.

✅ Checkpoint: you should now see the same page without signing in to GitHub. This is your **live link**.

## Part D · Compare prices

### Step 14 · Compare IaaS providers
Your Codespace is one rented machine. Find the same kind of machine at the three big providers. You only read their public price pages; no account is needed.

| | Your Codespace | AWS EC2 | Microsoft Azure | Google Cloud |
|---|---|---|---|---|
| Price page | [GitHub Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) | [EC2 on-demand](https://aws.amazon.com/ec2/pricing/on-demand/) | [Linux VMs](https://azure.microsoft.com/en-in/pricing/details/virtual-machines/linux/) | [VM pricing](https://cloud.google.com/compute/vm-instance-pricing) |
| Smallest machine with 2 vCPUs: its name | 2-core | | | |
| Memory (GB) | from Step 4 | | | |
| Price per hour (USD), Mumbai region where offered | | | | |
| Free tier (what, how long) | | | | |

📖 vCPU = one virtual CPU, a share of a real core. Every provider rents the same three things you measured in Steps 3–5: CPU, memory, disk.

✅ Checkpoint: your table has a name and a price in every cell.

## What you should have now
- A live link to the Ticket Rush page, served by nginx from your rented machine.
- Your machine's numbers: CPUs, memory, disk size.
- Your provider comparison table (Step 14).

## Result questions (graded)
Answer in 1–3 lines each.
1. Look at the service-model picture (Handbook Fig 3.1, p. 66). Which layers did **you** manage in this lab, and which did the provider manage? Why does that make this IaaS (Infrastructure as a Service: you rent raw machines)?
2. If Ticket Rush used PaaS (Platform as a Service: you bring only code) instead, which of Steps 6–9 would disappear? What would SaaS (Software as a Service: you just use the app) remove?
3. Name the five NIST cloud actors (consumer, provider, carrier, broker, auditor) in what you just did. Who or what plays each role? Write "nobody yet" if a role is empty.
4. From your Step 14 table: which provider would you pick to run Ticket Rush, and why? Give one reason that is not the price.
5. Nobody bought this machine. Using Capex→Opex, explain in one line why that suits an app that is quiet most days and swamped at 10:00:00 on sale day.

## Submit
Through the Google Form ([TODO: LA1 form link](https://forms.gle/TODO-LA1)):
- your **public link** from Step 13 (keep the Codespace running until your teacher checks it, or attach a screenshot of the page with the URL bar visible);
- your machine's numbers (CPUs, memory, disk);
- your Step 14 table (a screenshot is fine);
- your answers to the Result questions.

Labs 1 and 2 are graded together as **LA1**.

## Before you leave the lab
1. If your teacher has checked your live link, stop the Codespace: bottom-left **Codespaces** menu → **Stop Current Codespace**. (A stopped Codespace keeps your files; it just stops using your free hours.)
2. Close the private window, so nobody else can use your GitHub login.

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

📖 Why it matters: a bigger machine is vertical scaling. It also uses your free hours twice as fast: check how that matches the prices in your Step 14 table.

## 📚 Reading for this lab
All pages below are in the Module 1 reading PDF (`module-1-introduction-to-cloud-ecosystem.pdf`).
- Raj, *Cloud Enterprise Architecture*: Ch 2 pp. 41–50 (why cloud, Capex→Opex, elasticity; **Fig 2.1, the cloud stack, p. 45**) and Ch 3 pp. 82–85.
- *Solutions Architect's Handbook*, 3rd ed.: Ch 3 pp. 63–71 (public cloud, who manages what, cloud-native).
- NIST SP 800-145, *The NIST Definition of Cloud Computing* (free): pp. 2–3, the five characteristics and service models.
- NIST SP 500-292, *Cloud Computing Reference Architecture* (free): pp. 3–9, the five cloud actors.
