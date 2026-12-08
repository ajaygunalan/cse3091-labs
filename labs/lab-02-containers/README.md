# Lab 2 · Containerising the stack: Docker, Docker Compose and PostgreSQL

[← All labs](../../README.md)

In Lab 1 you built your site by hand on one machine. You installed nginx, Python libraries and the database straight onto it, and typed every setting yourself, so it works only on that machine, the way you set it up. A ticket sale needs ten machines, and repeating those nine steps ten times means ten chances for a mistake. And something that works on yours may not work on mine.

In Lab 2 the site doesn't change: same page, same app, same crowd. What changes is *how it's packaged*. Each part (nginx, the application, the database) goes into its own *container*, a sealed box holding a program plus everything it needs to run, so it behaves the same on any machine. *Docker* builds each box from a recipe (a *Dockerfile*) and runs it. *Docker Compose* starts all the boxes together from one plan file with one command, `docker compose up`. The whole site now starts on any machine in seconds, with no manual install, and that's what later lets you start ten copies for the rush.

The one change to the site itself is the database: SQLite is replaced by *PostgreSQL*, the database most companies run. The difference is in how they lock. SQLite is a single file, and while one fan's booking is being saved, the whole file is locked. A fan booking a completely different seat must wait, or gets a "database locked" error. PostgreSQL is a database server that locks only the row being changed. Fan A saving seat 10 and Fan B saving seat 45 don't block each other, and each request gets its own worker running in parallel on the machine's processor cores.

You send the same 1,000-fan crowd as in Lab 1. The "database locked" errors are gone, and the site holds up better. But a few seats are still sold twice. Two fans reaching for the *same* seat both read "free" before either one locks it, so both bookings go through. Locking the seat *before* checking it is the next lab's job.

## The words, and how they connect

| Word | What it is |
|---|---|
| **Container** | A running Linux process, isolated by the kernel (its own processes, network, hostname and files; limited CPU and memory). It shares the host's kernel: *OS-level virtualization*, so it starts in about a second. A VM instead emulates a whole machine and boots its own kernel |
| **Image** | The read-only files a container runs from: stacked filesystem layers (OS files, libraries, your app) plus a config saying which command to start. Unlike a VM disk image or ISO, it has **no kernel**. Image is to container as program is to process |
| **Docker Hub** | A registry: an online store of ready-made images (`nginx`, `postgres`, `ubuntu`, `python`) |
| **Docker** | The tool that pulls, builds and runs images and containers |
| **Dockerfile** | Build instructions (`FROM`, `COPY`, `RUN`, `CMD`) for **one** image. Read by `docker build`, at build time |
| **Compose file** | YAML describing **several** containers that run together: which image each uses, their ports, settings and volumes, and how they reach each other by name. Read by `docker compose up`, at run time |
| **Volume** | Storage kept outside a container's own writable layer, so data survives when the container is deleted |
| **PostgreSQL** | A database server; locks one row at a time, not the whole file |

The chain: **Dockerfile** → `docker build` → **image** → `docker run` → **container**. A **Compose file** does the last step for several containers at once, connected (`docker compose up`), and a **volume** keeps their data.

---

**You need:** a GitHub account. Every folder below is in this repo; copy every command exactly.

## Step 1 · A fresh machine knows nothing

Create a **new** Codespace (don't reuse Lab 1's): open the repo's green **Code** button → **Codespaces** → **+**. In its terminal:
```bash
nginx -v
curl -s localhost || echo "Nothing is running here"
ls ~/seats.db
```
`nginx: command not found`, nothing running, no database. Everything you set up in Lab 1 lives only on Lab 1's machine.

**Problem:** to run the site here, you'd redo all of Lab 1's installs and settings by hand. Ten machines means ten chances for a mistake. You need a way to ship the site *together with* everything it needs.

## Step 2 · Your first container

```bash
docker run -d -p 80:80 --name first nginx
```
In the **Ports** tab, open port **80**: "Welcome to nginx!", and you never installed nginx. Docker fetched the **nginx image** from Docker Hub and started a **container** from it. (`-p 80:80` connects the machine's port 80 to the container's port 80.)

Now look at what you have:
```bash
docker images     # the packages you have downloaded
docker ps         # the containers running now
```
Start a second copy from the same image, on port 81, and open it from the Ports tab:
```bash
docker run -d -p 81:80 --name second nginx
docker ps
```
One image, two containers, in a second each.

**Problem:** it's plain nginx with its default page, not our concert site. Remove both: `docker rm -f first second`.

## Step 3 · Your own image, from a Dockerfile

Go to this lab's folder and read the two recipes:
```bash
cd labs/lab-02-containers
cat web/Dockerfile
cat app/Dockerfile
```
The web recipe says: start from nginx, copy in our concert page and our nginx settings. The app recipe says: start from Python, install the libraries, copy in `app.py`, and run it. That's Lab 1's installing, written down once.

Build both images and look at them:
```bash
docker build -t concert-web ./web
docker build -t concert-app ./app
docker images
```
Run the web image:
```bash
docker run -d -p 80:80 --name web concert-web
```
Open port 80: **your concert page**, from your own image. Click **Book a seat**: it fails (`502`), because the booking app isn't running, and nobody told the two containers how to find each other.

**Problem:** starting each container by hand, with the right ports, settings and connections, is Lab 1's mess all over again. You need one plan that starts them all together. Remove it: `docker rm -f web`.

## Step 4 · One command for the whole site: Docker Compose

Read the plan, then run it:
```bash
cat compose-1-sqlite.yaml
docker compose -f compose-1-sqlite.yaml up -d --build
docker compose -f compose-1-sqlite.yaml ps
```
Two containers start: **web** (nginx and the page) and **app** (the booking app, with SQLite inside it). Compose names them, so nginx reaches the app simply as `app` (see `web/nginx.conf`). Open port 80, book a few seats, and look under your QR code: the page shows which container served it.

The whole of Lab 1 is now one command.

## Step 5 · Delete it all and start again

```bash
docker compose -f compose-1-sqlite.yaml down
docker compose -f compose-1-sqlite.yaml up -d
```
`down` deletes the containers, and `up` makes new ones from the same images. Refresh: the site is back in seconds.

**Problem:** the count is back to 5,000. **Every booking is gone.** The database file was *inside* the app container, so deleting the container deleted it. The fix is a **volume**, storage that lives outside the container:
```bash
docker compose -f compose-1-sqlite.yaml down
diff compose-1-sqlite.yaml compose-2-volume.yaml
docker compose -f compose-2-volume.yaml up -d
```
`diff` shows the only change: a volume called `seats`, mounted at `/data`. Book a few seats, then `down` and `up` again with `compose-2-volume.yaml`. **The bookings survive.**

## Step 6 · PostgreSQL, a real database server

```bash
docker compose -f compose-2-volume.yaml down
diff compose-2-volume.yaml compose-3-postgres.yaml
docker compose -f compose-3-postgres.yaml up -d
docker compose -f compose-3-postgres.yaml ps
```
Now there are **three** containers: web, app, and **db**, PostgreSQL, straight from Docker Hub (`image: postgres:17`; no Dockerfile needed). Its data lives in its own volume, `pgdata`.

Book a few seats, then ask the database yourself, in SQL:
```bash
docker compose -f compose-3-postgres.yaml exec db psql -U concert -d concert -c "SELECT * FROM bookings;"
```
Same rows as Lab 1, now in a database server.

## Step 7 · The crowd again

```bash
bash crowd.sh
```
Open port **8089** (Locust). Run **10 → 100 → 1,000** fans, exactly as in Lab 1, and fill in the same table:

| Crowd | Requests/s | 95%ile response time (ms) | Failures (%) |
|---|---|---|---|
| 10 | | | |
| 100 | | | |
| 1,000 | | | |

Compare with your Lab 1 table. With PostgreSQL, **"database is locked" is gone**: bookings for different seats are saved side by side, so "book a seat" stays fast long after SQLite gave up. Stop Locust when done (**Stop**, then `Ctrl`+`C`).

## Step 8 · Still sold twice

```bash
bash check-double.sh
```
Some seats are still sold to two or more fans. PostgreSQL locks a row only while *writing* it. Two fans who *read* "seat P-0042 is free" at the same moment both go on to write a booking.

**Problem:** speed got better, but correctness didn't. **Lab 3** fixes it by locking the seat *before* checking it, so the second fan waits and then sees "sold".

## Submit

Through the form your teacher shares:
1. A screenshot of `docker compose -f compose-3-postgres.yaml ps` showing the three containers.
2. Your Step 7 table next to your Lab 1 table, and 2 lines: what changed, and why.
3. The output of `check-double.sh`.

## Before you leave

```bash
docker compose -f compose-3-postgres.yaml down
```
Then **Codespaces** menu (bottom-left) → **Stop Current Codespace**, and close the private window.

## Stuck?

| You see | Do this |
|---|---|
| `port is already allocated` | Something still uses port 80: `docker ps`, then `docker rm -f <name>`, or `docker compose -f <the file you used> down` |
| `502 Bad Gateway` | The app container is still starting or crashed: `docker compose -f <file> logs app` |
| Bookings vanished after Step 6 | Normal: PostgreSQL starts with an empty database |
| Phone shows a GitHub sign-in page | Make the port Public: Ports tab → right-click → Port Visibility → Public |
