# Ticket Rush · CSE3091 Cloud Ecosystem labs

In the labs, everyone builds the same app: **Ticket Rush**. 500 concert seats go on sale at exactly 10:00:00 through a fair queue: never sell a seat twice, stop the bots, survive a region failure mid-sale, and show on a dashboard how fast it sold out, demand against seats, the bot share and a fair price. The real story: in September 2024 a big concert sale in India crashed its ticket site at opening, and bot and resale complaints followed. It grows a little every week, from one page on a rented computer to an app that 70 of you hit at once from your phones. In each lab **you** build that week's step with real cloud tools.

Your **team project** is separate: your team builds its own idea and justifies where every part runs (see [below](#your-team-project-where-does-each-part-run)).

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ajaygunalan/cse3091-labs)

**Click the badge, then "Create codespace".** The first start takes about 2 minutes. Everything runs in your browser; the free GitHub plan is enough. Use your **personal** GitHub account.

### In the lab (AB1-206): you install nothing
The lab PCs run **Linux Mint** and have no AWS or cloud tools. You don't need any: your Codespace is the cloud computer, and the lab PC is only the screen.
1. On the lab PC, open **Firefox** in a **private window** (`Ctrl`+`Shift`+`P`), so your login is not left on a shared PC.
2. Go to **github.com** and sign in with your personal account. Keep your **phone** with you: GitHub may ask for a sign-in code.
3. Come back to this page and click the **Open in GitHub Codespaces** badge.
4. **Before you leave:** stop your Codespace (bottom-left **Codespaces** menu → **Stop Current Codespace**), then close the private window.

Nothing is saved on the lab PC. Your work lives in your Codespace, so you can carry on from any computer.

## 👉 This week: [Lab 1 · Rent a computer](labs/lab-01-rent-a-computer/)
**Tuesday 8 December, AB1-206.** Rent a Linux computer in the cloud, put Ticket Rush's first page on the internet, open it on your phone, then compare what AWS, Azure and Google charge for the same machine.

Before the lab: make a GitHub account if you don't have one. Optional: apply for the free [GitHub Student Developer Pack](https://education.github.com/pack) with your VIT email (more Codespace hours).

## The whole course: 12 labs, one app

| Lab | Ticket Rush needs… | You build | Syllabus experiment | Sheet |
|---|---|---|---|---|
| 1 | "A home before sale day." | A rented Linux machine serving the app's first page; compare IaaS providers | 1 · IaaS setup, compare providers | ✅ [open](labs/lab-01-rent-a-computer/) |
| 2 | "A page cannot sell a seat." | Ticket Rush and its database as containers, started with one command | 3 · Cloud-native: containers | ✅ [open](labs/lab-02-app-in-containers/) |
| 3 | "Email each ticket without running a server." | A small API deployed from the command line, then as a serverless function | 2 · PaaS deploy by CLI · 3 · serverless | coming |
| 4 | "Two people, one seat." | Seats and orders in PostgreSQL that never sell a seat twice, a data model, and a dashboard: sell-out time, demand vs seats, bot share, fair price | 4 · Cloud data model for BI | ✅ [open](labs/lab-04-sales-dashboard/) |
| 5 | "10:00:00, everyone at once." | A load test, then 3 app copies behind a load balancer | 5 · Elasticity and scalability · 7 · load balancer | ✅ [open](labs/lab-05-ten-oclock-rush/) |
| 6 | "Grow for the sale, shrink after." | Automatic scaling: copies added under load, removed after | 5 · Elasticity | coming |
| 7 | "Copies should heal themselves." | Ticket Rush on Kubernetes: self-healing, rolling updates | 3 · Online store on Kubernetes · 9 · HA | coming |
| 8 | "A fix two hours before the sale." | A CI/CD pipeline: every `git push` is tested, built and shipped | 2 · Deploy via CLI/pipeline | coming |
| 9 | "Is the queue moving? Why is it slow?" | Monitoring dashboards and alerts | 5 · Monitoring · 9 · QoS | coming |
| 10 | "Bots took every seat." | HTTPS, a web application firewall, secrets kept out of code | 6 · Network, host and app security · 7 · SSL | coming |
| 11 | "The region went down mid-sale." | A disaster-recovery drill: Ticket Rush back up in another region, no seat sold twice | 8 · Disaster Recovery as a Service | coming |
| 12 | "Show your project." | Your team project: its architecture, cost per part, and a 5-minute live demo | 1 · Compare providers (again, at scale) | coming |

**Every lab has two parts:** **Core** (everyone does it, graded) and **⚡ Stretch** (optional extras for fast finishers, not needed for marks).

**Marks:** two labs make one lab assessment: Labs 1–2 = LA1, 3–4 = LA2, … 11–12 = LA6 (10 marks each), then the final lab exam (50). Each lab sheet ends with a **Submit** section. The reading list, with why each item matters, is in [reading.md](reading.md).

## Your team project: where does each part run?
Your team builds its own idea (not Ticket Rush). For **every part** of it (web front end, API, database, file storage, login, email, scheduled jobs…), name the column it runs in and give the deciding factor. Use this table; one ✓ is not enough, say which row decided it.

| Deciding factor | On-prem | IaaS (rent a machine) | PaaS (bring code) | SaaS (use the app) | FaaS (one function) |
|---|---|---|---|---|---|
| Load is steady and predictable | ✓ cheapest at scale | ~ with reservations | ~ | ✓ | ✗ per-call price adds up |
| Load is spiky, seasonal or unknown | ✗ you over-buy | ✓ autoscale | ✓ | ✓ | ✓ scales to zero |
| You must customise the OS, kernel or GPU | ✓ | ✓ | ~ the platform decides | ✗ | ✗ |
| The team has few ops people | ✗ | ~ you still patch the OS | ✓ | ✓ | ✓ |
| Data must stay in India | ✓ | ✓ if an India region exists | ✓ if in India | ~ check the vendor | ✓ if in India |
| Very large, constant volume | ✓ | ✗ unless committed | ~ | ~ per-seat costs grow | ✗ |
| Ship fast | ✗ buying takes weeks | ~ | ✓ | ✓ fastest | ✓ |
| Lock-in risk | lowest | low–medium | medium–high | high | highest |
| Is this part your core business? | — | ✓ if yes | ✓ if yes | ✓ if no: buy it | — |

Real cases to cite: 37signals left AWS for its own servers (steady load); Disney+ Hotstar runs on rented AWS machines for 25 M viewers at once (spiky load); SMC Finance uses Google Cloud Run (few ops staff); India Cements moved mail to Zoho Workplace (not core business); Coca-Cola Freestyle runs on AWS Lambda (ship in 100 days, tiny bursty calls).

## Why Codespaces and not AWS (yet)
- An AWS account of your own needs a **credit card**, and a machine you forget to stop keeps billing you.
- **AWS Academy** gives students free AWS with no card, but the college must be approved first. We have applied and are waiting.
- **GitHub Codespaces** is free (about 60 hours a month, more with the Student Pack), needs no card, and is a real cloud machine: a Linux VM on Microsoft Azure. Everyone gets the same machine in the browser.
- The skills are the same on every cloud: Linux, the command line, containers, Git. When AWS opens, the same labs move there.

## What is in this repo

```
app/          the web app: FastAPI + Jinja2 + PostgreSQL (you run it, you do not need to edit it)
data/         sample data and the SQL to load it
load/         rush.js, the k6 load test (many virtual phones, about 1 minute)
nginx/        lb.conf, the load balancer settings
labs/         one folder per lab: lab-01-…/README.md is the sheet
docker-compose.yml           db + app; Metabase (profile "bi"); nginx (profile "lb")
docker-compose.override.yml  publishes the single app copy on port 8000
```

## Working on your own laptop instead
Install Docker Desktop, clone this repo, open a terminal in it and follow the same lab sheets. Wherever a sheet says "Ports tab", open `http://localhost:<port>` instead. Lab 1 needs a Linux machine, so on a laptop use the Codespace for Lab 1.

## How to submit
Each lab ends with a **Submit** section. For every lab you send, through the Google Form linked there:
1. your **public link** (Lab 1) or a **screenshot** that shows your result and your GitHub username;
2. your answers to the lab's **Result** questions (3–5 short answers, in your own words).

Submit before the deadline your teacher announces. Stop your Codespace when you finish (bottom-left **Codespaces** menu → **Stop Current Codespace**) to save your free hours. On a lab PC, then close the private window.
