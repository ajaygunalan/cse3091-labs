# Lab 2 · Containerising the stack: Docker, Docker Compose and PostgreSQL

[← All labs](../../README.md)

In Lab 1 you built your site by hand on one machine. You installed nginx, Python libraries and the database straight onto it, and typed every setting yourself, so it works only on that machine, the way you set it up. A ticket sale needs ten machines, and repeating those steps ten times means ten chances for a mistake. And something that works on yours may not work on mine.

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

You already met a container in Lab 1: Floci ran your rented machine as one. Today you build your own.

**Want to see each idea for yourself?** [Basics you can see](basics.md): seven short exercises on namespaces, cgroups, VM against container, ports, names and the `localhost` trap, on this same site.

---

**You need:** the lab PC with Lab 1's *Before you start* done (the repo in `~/cse3091-labs`, Docker working). Copy every command exactly. Every step ends with a ✅ check.

## Step 1 · A fresh machine knows nothing

Rent a **new** machine, with the key and firewall from Lab 1. On the lab PC:
```bash
cd ~/lab1
docker start floci 2>/dev/null || echo "Floci is not running: do Lab 1, Steps 3a–3b first"
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small --key-name lab1-key \
  --security-group-ids $(aws ec2 describe-security-groups --group-names lab1-web --query 'SecurityGroups[0].GroupId' --output text) \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab2-fresh}]' \
  --query 'Instances[0].InstanceId' --output text
```
Wait about 90 seconds, then run `lab-ports` and log in to the **new** machine (the new SSH port, for example 2201):
```bash
ssh -i lab1-key.pem -p 2201 root@localhost 'nginx -v; ls ~/seats.db; curl -s localhost || echo "Nothing is running here"'
```
✅ `nginx: command not found`, `No such file or directory`, `Nothing is running here`. Everything you set up in Lab 1 lives only on Lab 1's machine.

**Problem:** to run the site here, you would redo all of Lab 1's installs and settings by hand. Ten machines means ten chances for a mistake. You need a way to ship the site *together with* everything it needs. Give this machine back (use its instance ID):
```bash
aws ec2 terminate-instances --instance-ids <the lab2-fresh instance ID> --query 'TerminatingInstances[0].CurrentState.Name'
```

From here on, your lab PC plays the server: it runs Docker, the same tool every cloud machine runs.

## Step 2 · Your first container

```bash
docker run -d -p 8080:80 --name first nginx
```
✅ Open **http://localhost:8080**: "Welcome to nginx!", and you never installed nginx. Docker fetched the **nginx image** from Docker Hub and started a **container** from it. (`-p 8080:80` connects the PC's port 8080 to the container's port 80.)

Now look at what you have:
```bash
docker images     # the packages you have downloaded
docker ps         # the containers running now
```
Start a second copy from the same image, on port 8081:
```bash
docker run -d -p 8081:80 --name second nginx
docker ps
```
✅ **http://localhost:8081** works too, and `docker ps` lists two containers. One image, two containers, each started in about a second.

**Problem:** it's plain nginx with its default page, not our concert site. Remove both: `docker rm -f first second`.

## Step 3 · Your own image, from a Dockerfile

Go to this lab's folder and read the two recipes:
```bash
cd ~/cse3091-labs/labs/lab-02-containers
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
✅ `docker images` lists `concert-web` and `concert-app`. Run the web image:
```bash
docker run -d -p 8080:80 --name web concert-web
```
✅ Open **http://localhost:8080**: **your concert page**, from your own image. Click **Book a seat**: it fails (`502`), because the booking app isn't running, and nobody told the two containers how to find each other.

**Problem:** starting each container by hand, with the right ports, settings and connections, is Lab 1's mess all over again. You need one plan that starts them all together. Remove it: `docker rm -f web`.

## Step 4 · One command for the whole site: Docker Compose

Read the plan, then run it:
```bash
cat compose-1-sqlite.yaml
docker compose -f compose-1-sqlite.yaml up -d --build
docker compose -f compose-1-sqlite.yaml ps
```
✅ `ps` lists two containers: **web** (nginx and the page) and **app** (the booking app, with SQLite inside it). Compose names them, so nginx reaches the app simply as `app` (see `web/nginx.conf`). Open **http://localhost:8080**, book a few seats, and look under the QR code: the page shows which container served it.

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
`diff` shows the only change: a volume called `seats`, mounted at `/data`. Book a few seats, then run `down` and `up -d` again with `compose-2-volume.yaml`.

✅ **The bookings survive.**

## Step 6 · PostgreSQL, a real database server

```bash
docker compose -f compose-2-volume.yaml down
diff compose-2-volume.yaml compose-3-postgres.yaml
docker compose -f compose-3-postgres.yaml up -d
docker compose -f compose-3-postgres.yaml ps
```
✅ Now `ps` lists **three** containers: web, app, and **db**, PostgreSQL, straight from Docker Hub (`image: postgres:17`; no Dockerfile needed). Its data lives in its own volume, `pgdata`.

Book a few seats, then ask the database yourself, in SQL:
```bash
docker compose -f compose-3-postgres.yaml exec db psql -U concert -d concert -c "SELECT * FROM bookings;"
```
✅ The same rows as in Lab 1, now in a database server.

## Step 7 · The crowd again

```bash
bash crowd.sh
```
Open **http://localhost:8089** (Locust). In a second terminal, watch the three containers work: `docker stats`. Run **10 → 100 → 1,000** fans, exactly as in Lab 1 (ramp 2, 10, 100), and fill in the same table:

| Crowd | Requests/s | 95%ile response time (ms) | Failures (%) |
|---|---|---|---|
| 10 | | | |
| 100 | | | |
| 1,000 | | | |

✅ Compare with your Lab 1 table. With PostgreSQL, **"database is locked" is gone**: bookings for different seats are saved side by side. Stop Locust when done (**Stop**, then `Ctrl`+`C`).

## Step 8 · Still sold twice

```bash
bash check-double.sh
```
✅ Some seats are still sold to two or more fans. PostgreSQL locks a row only while *writing* it. Two fans who *read* "seat P-0042 is free" at the same moment both go on to write a booking.

**Problem:** speed got better, but correctness didn't. **Lab 3** fixes it by locking the seat *before* checking it, so the second fan waits and then sees "sold".

## ⚡ Stretch (optional): the rented machine as code, with Terraform

In Lab 1 you rented a machine by typing five `aws` commands. *Terraform* lets you write down the machines you want in one file, and then makes the cloud match it: that's *Infrastructure as Code* (Lab 10). Get Terraform and point it at Floci:
```bash
cd ~/cse3091-labs/labs/lab-02-containers/terraform
curl -fsSLo tf.zip https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip
python3 -m zipfile -e tf.zip . && chmod +x terraform && rm tf.zip
cat main.tf
./terraform init
./terraform apply
```
> 🍎 Mac: in line 2, write `darwin_arm64` for `linux_amd64` (`darwin_amd64` on an Intel Mac)

Type `yes`. ✅ `Apply complete! Resources: 2 added` (a firewall and one machine). Wait 2 minutes, run `lab-ports`, and open the new machine's port 80 link: "Web server 1, built by Terraform".

Now ask for three machines, and watch Terraform add only the missing two:
```bash
./terraform apply -var machines=3
```
✅ `Plan: 2 to add, 0 to change, 0 to destroy`. Finally, remove it all: `./terraform destroy` (type `yes`).

## Submit

Through the form your teacher shares:
1. A screenshot of `docker compose -f compose-3-postgres.yaml ps` showing the three containers.
2. Your Step 7 table next to your Lab 1 table, and 2 lines: what changed, and why.
3. The output of `check-double.sh`.

## Before you leave

```bash
cd ~/cse3091-labs/labs/lab-02-containers
docker compose -f compose-3-postgres.yaml down -v
cd ~/lab1
aws ec2 terminate-instances --instance-ids $(aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text)
docker rm -f floci floci-aws-ui
```

## Stuck?

| You see | Do this |
|---|---|
| `docker: unknown command: docker compose` | Compose is missing on this PC: call your teacher |
| `port is already allocated` | Something still uses port 8080: `docker ps`, then `docker rm -f <name>`, or `docker compose -f <the file you used> down` |
| `502 Bad Gateway` | The app container is still starting or crashed: `docker compose -f <file> logs app` |
| `docker build` stops at `pip install` with a timeout | The download failed: run the same command again |
| Bookings vanished after Step 6 | Normal: PostgreSQL starts with an empty database |
| `InvalidKeyPair.NotFound` or `InvalidGroup.NotFound` in Step 1 | Floci was restarted and forgot Lab 1: do Lab 1, Step 3b again |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED` | A new machine got an old port number: `ssh-keygen -R "[localhost]:2201"` (your port), then log in again |
