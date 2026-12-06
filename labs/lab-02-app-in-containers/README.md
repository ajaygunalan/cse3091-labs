# Lab 2 · The app in containers

A home page cannot sell tickets. Ticket Rush needs a real app (the seat map, *Grab a seat*, *Buy*) and a database that remembers every seat. Installing both by hand, as in Lab 1, would take an afternoon. Containers do it with one command.

## Aim
Run the Ticket Rush app and its PostgreSQL database as containers, buy a seat, and find that order in the database. Then compare containers with the machine you rented in Lab 1.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 2 pp. 42–50 (**Fig 2.1, the cloud stack, p. 45**) and Ch 3 pp. 83–84.
- *Solutions Architect's Handbook*, 3rd ed.: Ch 3 pp. 65–72 (public cloud, cloud-native).
- NIST SP 500-292, *Cloud Computing Reference Architecture* (free): the five cloud actors.

## Procedure

**Core:** everyone does these steps; they are graded. Finished early? Go on to **⚡ Stretch** at the end (optional, not needed for marks).
Use the same Codespace as Lab 1. All commands run in the terminal, in the repo folder.

### Step 1 · Check that Docker is there
```bash
docker --version
```
📖 Docker (a container tool) runs apps in sealed, portable boxes.

✅ Checkpoint: you should now see `Docker version 2…` or similar.

### Step 2 · Start the app and the database
```bash
docker compose up -d --build
```
📖 Docker Compose (a recipe file) starts several containers together.

✅ Checkpoint: after 1–2 minutes you should now see `Container ticket-rush-db-1 Healthy` and `Container ticket-rush-app-1 Started`.

> The recipe is `docker-compose.yml`. Open it and find the two services: `db` and `app`.

### Step 3 · List what is running
```bash
docker compose ps
```
📖 A container (a running copy of an image) is one sealed app.

✅ Checkpoint: you should now see two rows, `app` and `db`, both with STATUS `Up`; db says `(healthy)`.

### Step 4 · Open the app
In the **Ports** tab, find port **8000** (Ticket Rush (one copy)) and click the globe icon.

✅ Checkpoint: you should now see **Monsoon Nights Live** and a seat map of 10 rows × 50 seats: Gold (rows A–B, ₹2500), Silver (C–E, ₹1500), Bronze (F–J, ₹800). The footer says `served by` and a 12-character code. Write that code down.

### Step 5 · Buy a seat
Type your name, pick a tier and click **Grab a seat**. Then click **Buy**.

📖 The app (front end + logic) holds the seat for 2 minutes, then writes your order into the database.

✅ Checkpoint: you should now see a green "Bought! Seat …" note, and your seat under **My tickets**. Reload the page: your seat is now an empty square (sold) on the map.

### Step 6 · Find your order in the database
```bash
docker compose exec db psql -U rush -d rush -c "SELECT * FROM orders;"
```
📖 psql (PostgreSQL's command line) lets you query the database directly.

✅ Checkpoint: you should now see your order as a row, with the seat, your name, the amount and a `served_by` value.

> Try `docker compose exec db psql -U rush -d rush -c "SELECT * FROM seats WHERE status <> 'free';"` too: the same seat, now `sold`, with you as `holder`.

### Step 7 · Match the container to the footer
```bash
docker compose exec app hostname
```
📖 Every container gets its own hostname (its name on the network).

✅ Checkpoint: you should now see the same 12-character code as the page footer in Step 4.

### Step 8 · Compare the kernels
Run these two commands one after the other:
```bash
uname -r
docker compose exec app uname -r
```
📖 Containers share the host's kernel; a VM (virtual machine) brings its own.

✅ Checkpoint: you should now see the **same** kernel version twice.

### Step 9 · See how small the containers are
```bash
docker stats --no-stream
```
📖 Containers use megabytes; whole machines use gigabytes.

✅ Checkpoint: you should now see a MEM USAGE column. Note the app's memory (tens of MiB) and compare it with the machine's total from Lab 1 Step 4.

### Step 10 · Throw the containers away
```bash
docker compose down
```
📖 Containers are disposable: delete and recreate them any time.

✅ Checkpoint: you should now see `Container … Removed` for app and db. `docker compose ps` shows nothing.

### Step 11 · Bring them back and check your ticket survived
```bash
docker compose up -d
```
Then reload the page in the browser.

📖 A volume (storage that outlives the container) keeps the database files.

✅ Checkpoint: your seat is still under **My tickets** and still an empty square on the map. The footer code has **changed**: this is a new container.

## Output
- The running app with at least one seat bought by you.
- Your order as a row in PostgreSQL (Step 6).
- Your notes: footer code, the two kernel versions, the app's memory use.

### Containers versus the machine in Lab 1
| | Lab 1: the rented machine | Lab 2: containers |
|---|---|---|
| Starts in | minutes | seconds |
| Size | gigabytes (whole OS) | megabytes (app + libraries) |
| Kernel | its own | shared with the host |
| Set up by | typing commands by hand | one recipe file, repeatable |
| Thrown away and rebuilt | rarely | all the time |

## Result
Answer in 1–3 lines each.
1. In Lab 1 you installed nginx by hand. Here you ran one command. Which cloud-native idea from the Handbook (Ch 3) does that show?
2. On Raj's cloud stack (Fig 2.1, p. 45), where do containers sit: above or below the operating system? Use Step 8 to justify your answer.
3. Suppose Ticket Rush moved this app to a PaaS such as Google Cloud Run. Which files from this repo would it still need, and which jobs would the provider take over?
4. Your ticket survived `docker compose down` (Step 11), but the container did not. What does that tell you about where a cloud app should keep its data?

## Submit
Through the Google Form ([TODO: LA1 form link](https://forms.gle/TODO-LA1)):
- one **screenshot** that shows the psql output from Step 6 with your name in it, and your GitHub username visible (for example in the Codespace's browser tab or the bottom-left corner);
- your answers to the Result questions.

Labs 1 and 2 are graded together as **LA1**.

## ⚡ Stretch (optional, for fast finishers; not needed for marks)
**S1 · Read the recipe.** Run `cat app/Dockerfile`, then `docker history ticket-rush-app`.
📖 Why it matters: each line of the Dockerfile becomes one layer of the image. Lab 3 deploys straight from this file.

**S2 · Look inside a container.** Run `docker compose exec app sh -c 'head -2 /etc/os-release; ls /app'`.
📖 Why it matters: the container has its own files and its own Linux flavour, but it shares the kernel (Step 8).

**S3 · Find where your ticket lives.** Run `docker volume ls`, then `docker volume inspect ticket-rush_pgdata`.
📖 Why it matters: the data sits outside the containers. In Lab 11 you back up exactly this, before the region goes down.
