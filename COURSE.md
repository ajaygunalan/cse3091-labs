# CSE3091 Cloud Ecosystem labs: course information

[← Back to this week's lab](README.md)

**The app:** *Anirudh Live in Chennai*, a concert-ticket site. 5,000 seats go on sale at 10:00 AM: never sell a seat twice, survive the crowd, stop the bots, survive a region failure mid-sale. It grows a little every week, from one page on a rented computer to a system that survives anything. The list of all 10 labs is on the [front page](README.md).

**Every lab has two parts:** **Core** (everyone does it, graded) and **⚡ Stretch** (optional extras for fast finishers, not needed for marks).

**Marks:** as announced by your teacher: lab assessments through the semester, then the final lab exam (50). Each lab sheet ends with a **Submit** section. The reading list, with why each item matters, is in [reading.md](reading.md).

## Your team project: where does each part run?
Your team builds its own idea (not the concert sale). For **every part** of it (web front end, API, database, file storage, login, email, scheduled jobs…), name the column it runs in and give the deciding factor. Use this table; one ✓ is not enough, say which row decided it.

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
nginx/        lb.conf, the load balancer settings
labs/         one folder per lab: lab-01-…/README.md is the sheet, with its scripts
archive/      earlier drafts of the labs (not used)
docker-compose.yml           db + app; Metabase (profile "bi"); nginx (profile "lb")
docker-compose.override.yml  publishes the single app copy on port 8000
```

## Working on your own laptop instead
Install Docker Desktop, clone this repo, open a terminal in it and follow the same lab sheets. Wherever a sheet says "Ports tab", open `http://localhost:<port>` instead. Lab 1 needs a Linux machine, so on a laptop use the Codespace for Lab 1.

## How to submit
Each lab ends with a **Submit** section. For every lab you send, through the Google Form linked there:
1. a **screenshot** that shows your result and your GitHub username;
2. your answers to the lab's **Result** questions (3–5 short answers, in your own words).

Submit before the deadline your teacher announces. Stop your Codespace when you finish (bottom-left **Codespaces** menu → **Stop Current Codespace**) to save your free hours. On a lab PC, then close the private window.
