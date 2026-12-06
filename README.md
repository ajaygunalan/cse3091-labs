# Chai & Co · CSE3091 Cloud Ecosystem labs

Chai & Co is a small tea shop in Chennai that is going online. It grows a little every week, from one rented computer to a shop that survives the Diwali rush, and in each lab **you** build that week's step with real cloud tools.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ajaygunalan/chai-and-co)

**Click the badge, then "Create codespace".** The first start takes about 2 minutes. Everything runs in your browser; the free GitHub plan is enough. Use your **personal** GitHub account.

## 👉 This week: [Lab 1 · Rent a computer](labs/lab-01-rent-a-computer/)
**Tuesday 8 December, AB1-206.** Rent a Linux computer in the cloud, put the Chai & Co home page on the internet, open it on your phone, then compare what AWS, Azure and Google charge for the same machine.

Before the lab: make a GitHub account if you don't have one. Optional: apply for the free [GitHub Student Developer Pack](https://education.github.com/pack) with your VIT email (more Codespace hours).

## The whole course: 12 labs, one company

| Lab | Chai & Co says… | You build | Syllabus experiment | Sheet |
|---|---|---|---|---|
| 1 | "We want a website, not a server room." | A rented Linux machine serving our home page; compare IaaS providers | 1 · IaaS setup, compare providers | ✅ [open](labs/lab-01-rent-a-computer/) |
| 2 | "A page is not a shop." | The shop and its database as containers, started with one command | 3 · Cloud-native: containers | ✅ [open](labs/lab-02-shop-in-containers/) |
| 3 | "Send a receipt without running a server." | A small API deployed from the command line, then as a serverless function | 2 · PaaS deploy by CLI · 3 · serverless | coming |
| 4 | "What sells?" | 10,000 orders in PostgreSQL, a data model and a sales dashboard | 4 · Cloud data model for BI | ✅ [open](labs/lab-04-sales-dashboard/) |
| 5 | "Will Diwali crash us?" | A load test, then 3 shop copies behind a load balancer | 5 · Elasticity and scalability · 7 · load balancer | ✅ [open](labs/lab-05-diwali-rush/) |
| 6 | "Scale by itself." | Automatic scaling: copies added under load, removed after | 5 · Elasticity | coming |
| 7 | "Copies should heal themselves." | The shop on Kubernetes: self-healing, rolling updates | 3 · Online store on Kubernetes · 9 · HA | coming |
| 8 | "Every change breaks something." | A CI/CD pipeline: every `git push` is tested, built and shipped | 2 · Deploy via CLI/pipeline | coming |
| 9 | "Is the site up? Why is it slow?" | Monitoring dashboards and alerts | 5 · Monitoring · 9 · QoS | coming |
| 10 | "Bots and a leaked password." | HTTPS, a web application firewall, secrets kept out of code | 6 · Network, host and app security · 7 · SSL | coming |
| 11 | "The Chennai region floods." | A disaster-recovery drill: the shop back up somewhere else | 8 · Disaster Recovery as a Service | coming |
| 12 | "Going national." | The whole architecture, its cost, and a 5-minute live demo | 1 · Compare providers (again, at scale) | coming |

**Marks:** two labs make one lab assessment: Labs 1–2 = LA1, 3–4 = LA2, … 11–12 = LA6 (10 marks each), then the final lab exam (50). Each lab sheet ends with a **Submit** section. The reading list, with why each item matters, is in [reading.md](reading.md).

## Why Codespaces and not AWS (yet)
- An AWS account of your own needs a **credit card**, and a machine you forget to stop keeps billing you.
- **AWS Academy** gives students free AWS with no card, but the college must be approved first. We have applied and are waiting.
- **GitHub Codespaces** is free (about 60 hours a month, more with the Student Pack), needs no card, and is a real cloud machine: a Linux VM on Microsoft Azure. Everyone gets the same machine in the browser.
- The skills are the same on every cloud: Linux, the command line, containers, Git. When AWS opens, the same labs move there.

## What is in this repo

```
app/          the shop: FastAPI + Jinja2 + PostgreSQL (you run it, you do not need to edit it)
data/         make_orders.py, orders.csv (10,000 past orders), load_orders.sql
load/         rush.js, the k6 load test (500 virtual shoppers, about 1 minute)
nginx/        lb.conf, the load balancer settings
labs/         one folder per lab: lab-01-…/README.md is the sheet
docker-compose.yml           db + app; Metabase (profile "bi"); nginx (profile "lb")
docker-compose.override.yml  publishes the single shop copy on port 8000
```

## Working on your own laptop instead
Install Docker Desktop, clone this repo, open a terminal in it and follow the same lab sheets. Wherever a sheet says "Ports tab", open `http://localhost:<port>` instead. Lab 1 needs a Linux machine, so on a laptop use the Codespace for Lab 1.

## How to submit
Each lab ends with a **Submit** section. For every lab you send, through the Google Form linked there:
1. your **public link** (Lab 1) or a **screenshot** that shows your result and your GitHub username;
2. your answers to the lab's **Result** questions (3–5 short answers, in your own words).

Submit before the deadline your teacher announces. Stop your Codespace when you finish (Codespaces menu → Stop) to save your free hours.
