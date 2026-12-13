# Lab 1 · Put a web page on a rented cloud computer

**Today:** rent a Linux computer in the cloud, put your own Ticket Rush page on it, open it on your phone, then test its compute, storage and network, rebuild it in one command, and work out the sale-day bill. About 100 minutes.

[← Back to the start page](../../README.md)

## Step 0 · Pick your version
All three teach the same thing. Use the one your teacher names.

| Version | Your rented computer | Sign in with | Public link? | Sheet |
|---|---|---|---|---|
| **A** | GitHub Codespaces | GitHub account | ✅ yes | **[Open A](codespaces.md)** |
| **B** | Google Cloud Shell | personal Gmail | ❌ only you can see it | **[Open B](google-cloud-shell.md)** |
| **C** | AWS EC2 (Amazon's rented virtual machines) | AWS Academy invite, or your own AWS account | ✅ yes, a real public IP | **[Open C](aws-ec2.md)** |

Every version has the same parts:

| | What you do |
|---|---|
| Part A | Start your cloud computer (your version's sheet) |
| Part B | Look inside it: CPUs, memory, disk (your version's sheet) |
| Part C | Put the page on the internet (your version's sheet) |
| [Part D](#part-d--look-closer-compute-storage-network-everyone) | Look closer: compute, storage, network, a sale-day load test (below, everyone) |
| [Part E](#part-e--lose-the-server-rebuild-it-in-one-command-everyone) | Lose the server, rebuild it in one command (below) |
| [Part F](#part-f--prices-and-sale-day-cost-everyone) | Compare prices; work out the sale-day bill (below) |
| [Submit](#submit) | Send your link or screenshot and answers (below) |

## Part D · Look closer: compute, storage, network (everyone)
Stay in your machine's terminal. First set your web port:
```bash
P=80        # Version B (Cloud Shell): type P=8080 instead
```
Write each answer in your notes; you need them for the Result questions.

### D1 · Compute: what does a vCPU buy you?
```bash
nproc
time python3 -c "sum(i*i for i in range(30_000_000))"
time (for k in 1 2 3 4; do python3 -c "sum(i*i for i in range(30_000_000))" & done; wait)
```
📖 The first `time` runs one job; the second runs four jobs at once. Look at `real` (wall-clock seconds).

❓ How long did 1 job take? 4 jobs? Use your `nproc` number to explain why 4 jobs did not take the same time as 1.

### D2 · Storage: a rented disk
```bash
dd if=/dev/zero of=$HOME/big.file bs=1M count=500 conv=fdatasync
df -h $HOME
rm $HOME/big.file
```
📖 `dd` writes a 500 MB file and prints the speed (MB/s). This disk is block storage: a virtual hard disk the provider rents you.

❓ What write speed did you get? Which of your files survive if the machine is restarted? (Cloud Shell: only your home folder. Codespace: `/workspaces`. EC2: the whole disk, until you terminate the instance.)

### D3 · Network: where is your machine?
```bash
curl -s https://checkip.amazonaws.com
for r in us-west-2 eu-west-1 us-east-1; do printf "%-11s " $r; curl -o /dev/null -s -w "%{time_connect}s\n" https://ec2.$r.amazonaws.com; done
```
📖 The first line is your machine's public IP address. The loop times a connection from your machine to AWS in Oregon (`us-west-2`), Ireland (`eu-west-1`) and Virginia (`us-east-1`).

❓ Which region is nearest your machine? Why do providers build regions in many countries, close to their users?

### D4 · Network: the open door
```bash
sudo apt-get install -y -qq iproute2 >/dev/null 2>&1
ss -tln
```
📖 `LISTEN` lines are ports (numbered doors) where a program waits for visitors.

✅ Checkpoint: a `LISTEN` line on port `80` (Cloud Shell: `8080`). That is nginx.

### D5 · Sale day: 10:00:00
```bash
sudo apt-get install -y -qq apache2-utils >/dev/null 2>&1
ab -n 5000 -c 100 http://localhost:$P/ | grep -E "Requests per second|Failed requests|Time per request"
```
📖 `ab` (Apache Bench) sends 5,000 requests, 100 at a time, like fans refreshing at 10:00:00.

❓ How many requests per second did your one machine handle? If 50,000 fans arrive in the same second, roughly how many machines like yours would you need? (Lab 5 does this for real.)

## Part E · Lose the server, rebuild it in one command (everyone)
Pretend the machine broke: remove nginx and your page.
```bash
sudo service nginx stop; sudo apt-get purge -y -qq nginx nginx-common >/dev/null 2>&1; sudo rm -f /var/www/html/*
curl -s http://localhost:$P || echo "Ticket Rush is DOWN"
```
Now rebuild everything with one script (Version C: start the path with `cse3091-labs/`):
```bash
time bash labs/lab-01-rent-a-computer/setup.sh "Your Name" YOURREGNO
```
✅ Checkpoint: `✅ Serving Ticket Rush on port …`, and your page loads again.

❓ How long did Parts A–C take you by hand? How long did the script take? Why do companies write server setup as a script instead of typing it? (Lab 8 does this with Terraform.)

## Part F · Prices and sale-day cost (everyone)
Your machine is one rented computer. Find the same kind of machine at the three big providers. You only read their public price pages; no account is needed.

| | Your machine | AWS EC2 | Microsoft Azure | Google Cloud |
|---|---|---|---|---|
| Price page | A: [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces) · B: free · C: see AWS EC2 | [EC2 on-demand](https://aws.amazon.com/ec2/pricing/on-demand/) | [Linux VMs](https://azure.microsoft.com/en-in/pricing/details/virtual-machines/linux/) | [VM pricing](https://cloud.google.com/compute/vm-instance-pricing) |
| Smallest machine with 2 vCPUs: its name | | | | |
| Memory (GB) | from Part B | | | |
| Price per hour (USD), N. Virginia region where offered | | | | |
| Free tier (what, how long) | | | | |

📖 vCPU = one virtual CPU, a share of a real core. Every provider rents the same three things you measured: CPU, memory, disk.

Then use the **AWS price per hour** from your table:
1. Ticket Rush normally runs on **1 machine all month** (730 hours). Monthly cost?
2. On sale day it needs **20 machines for 2 hours**. Extra cost of sale day?
3. If you had **bought** 20 machines instead, to be ready for sale day, how many would sit idle the rest of the month?

✅ Checkpoint: your table has a name and a price in every cell, and you have three numbers for the questions above.

## Result questions (graded)
Answer in 1–3 lines each.
1. Look at the service-model picture (Handbook Fig 3.1, p. 66). Which layers did **you** manage in this lab, and which did the provider manage? Why does that make this IaaS (Infrastructure as a Service: you rent raw machines)?
2. If Ticket Rush used PaaS (Platform as a Service: you bring only code) instead, which of your steps (install nginx, start it, copy the page) would disappear? What would SaaS (Software as a Service: you just use the app) remove?
3. Name the five NIST cloud actors (consumer, provider, carrier, broker, auditor) in what you just did. Who or what plays each role? Write "nobody yet" if a role is empty.
4. From your Part F table: which provider would you pick to run Ticket Rush, and why? Give one reason that is not the price.
5. Nobody bought this machine. Using Capex→Opex, explain in one line why that suits an app that is quiet most days and swamped at 10:00:00 on sale day.

## Submit
Through the Google Form ([TODO: LA1 form link](https://forms.gle/TODO-LA1)):
- **Version A or C:** your **public link** (keep the machine running until your teacher checks it). **Version B:** a **screenshot** of the page with the URL bar visible;
- your machine's numbers (CPUs, memory, disk) and your Part D results (times, MB/s, requests per second);
- your Part F table and three cost numbers;
- your answers to the ❓ questions in Parts D and E;
- your answers to the Result questions.

Labs 1 and 2 are graded together as **LA1**.

## 📚 Reading for this lab
All pages below are in the Module 1 reading PDF (`module-1-introduction-to-cloud-ecosystem.pdf`).
- Raj, *Cloud Enterprise Architecture*: Ch 2 pp. 41–50 (why cloud, Capex→Opex, elasticity; **Fig 2.1, the cloud stack, p. 45**) and Ch 3 pp. 82–85.
- *Solutions Architect's Handbook*, 3rd ed.: Ch 3 pp. 63–71 (public cloud, who manages what, cloud-native).
- NIST SP 800-145, *The NIST Definition of Cloud Computing* (free): pp. 2–3, the five characteristics and service models.
- NIST SP 500-292, *Cloud Computing Reference Architecture* (free): pp. 3–9, the five cloud actors.
