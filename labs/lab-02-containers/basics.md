# Lab 2 · Basics you can see: containers and networking

[← Lab 2](README.md) · [All labs](../../README.md)

Seven short exercises, a few minutes each. Each one shows one idea from class on your own screen: what the operating system (OS) gives a program, how a container is fenced, how it compares with a virtual machine (VM), and how the parts of the concert site find each other.

**You need:** Docker (Docker Desktop on your laptop, or the lab PC), and this repo in `~/cse3091-labs`. Copy every command exactly. Each exercise ends with a ✅ check. On Windows, run the commands in WSL (Ubuntu) or Git Bash.

Start the Lab 2 site first, with its three containers (web, app, db):
```bash
cd ~/cse3091-labs/labs/lab-02-containers
docker compose -f compose-3-postgres.yaml up -d --build
```
✅ **http://localhost:8080** shows *Sabrina Carpenter Live in Nashville*.

Every command below starts with `docker compose -f compose-3-postgres.yaml`. To type less, set a short name for it once:
```bash
alias dc='docker compose -f compose-3-postgres.yaml'
```

## 1 · Namespaces: what a container can see

The kernel gives every program a process, memory and files. A container is an ordinary process, but the kernel fences what it can see. Look from inside the web container, then from outside:
```bash
dc exec web ps          # inside: the processes web can see
dc top web              # outside: the same processes, as the machine sees them
dc exec web hostname    # inside: its own name
```
✅ Inside, nginx is **PID 1** and `ps` lists only nginx. Outside, the same nginx has a large PID (for example 4115), among all the machine's processes. The hostname is a short code, not your laptop's name. That fence is a set of *namespaces*: process IDs (PID), network, files (mount) and hostname (UTS).

## 2 · cgroups: what a container can use

*Control groups* (cgroups) cap how much CPU and memory a process may use. Give a container 50 MB, then ask it for 200 MB:
```bash
docker run --rm --memory 50m alpine cat /sys/fs/cgroup/memory.max
docker run --rm --memory 50m alpine sh -c 'cat /dev/zero | head -c 200m | tail'; echo "exit code $?"
```
✅ The first line prints `52428800` (50 MB, in bytes): the cap the kernel keeps. The second prints `Killed` and `exit code 137`: the kernel stopped the process at its cap.

## 3 · Start-up time: a VM against a container

A container has no kernel of its own, so nothing has to boot:
```bash
docker run --rm alpine true                 # the first run downloads alpine (about 4 MB)
time docker run --rm alpine true            # now time it
```
✅ `real` is well under a second (0.12 s on the slide's laptop).

Now time a VM. On a laptop, Docker itself runs inside a small Linux VM. Quit Docker Desktop (whale icon → Quit), then:
```bash
open -a Docker                              # Mac. Windows: start Docker Desktop from the Start menu, then run the next line at once
time (until docker info >/dev/null 2>&1; do sleep 0.5; done)
```
> 🍎 Mac with Colima instead of Docker Desktop: `colima stop`, then `time colima start`.
> 🐧 Lab PC (Linux): Docker runs straight on Linux here, with no VM. Use the slide's number (10 s).

✅ The VM takes several seconds (10 s on the slide's laptop): it boots a whole Linux kernel.

## 4 · Memory: a VM against a container

```bash
docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}'
```
✅ Each container of the site uses tens of MB (the slide's laptop: web 4 MB, app 39 MB, db 65 MB). A VM needs hundreds of MB for its own idle Linux before any app runs (435 MB on the slide's laptop).

## 5 · A noisy neighbour, then tenant isolation

Time a job alone, then beside containers that burn CPU, then with those neighbours capped by cgroups:
```bash
JOB='i=0; while [ $i -lt 3000000 ]; do i=$((i+1)); done'
time docker run --rm --cpus 1 alpine sh -c "$JOB"                        # alone

N=$(( 2 * $(docker info -f '{{.NCPU}}') ))                               # twice as many neighbours as CPUs
for n in $(seq $N); do docker run -d --name hog$n alpine sh -c 'while :; do :; done'; done
time docker run --rm --cpus 1 alpine sh -c "$JOB"                        # beside the noisy neighbours

docker update --cpus 0.2 $(docker ps -q --filter name=hog)              # cap each neighbour
time docker run --rm --cpus 1 alpine sh -c "$JOB"                        # neighbours capped

docker rm -f $(docker ps -aq --filter name=hog)                          # clean up
```
✅ Three `real` times. The slide's laptop: 2.6 s alone, 6.1 s beside the neighbours, 2.8 s once they were capped. Your numbers differ, but the middle one is clearly the slowest.

## 6 · Ports: which door the browser knocks on

The Compose file says `ports: ["8080:80"]`: your machine's port 8080 is joined to the web container's port 80.
```bash
dc port web 80                              # which machine port leads to web's port 80
curl -s localhost:8080 | grep '<title>'     # through the joined door
curl -s localhost:8081; echo "exit code $?" # a door nobody listens on
```
✅ `dc port` prints `0.0.0.0:8080`. Port 8080 returns the concert page's title. Port 8081 gives `exit code 7`: *connection refused*, because no program listens there.

## 7 · Names, IP addresses and the `localhost` trap

Each container has its own IP address on the site's private network, and Docker's own DNS (the Domain Name System) turns a container's name into its address:
```bash
dc exec web getent hosts app db                         # name → IP address
dc exec web wget -qO- app:8000/api/seats; echo          # web reaches app by its name
dc exec web wget -qO- -T 3 localhost:8000; echo "exit code $?"   # but localhost, inside web, is web itself
```
✅ Two lines such as `172.18.0.3 app` and `172.18.0.2 db`. The second command prints the seat counts from the app. The third fails with *Connection refused*: inside a container, `localhost` is that container, and nothing in web listens on 8000. That is why the Compose file says `db:5432`, not `localhost:5432`.

### ⚡ Stretch: scale out, and watch the fans spread

Run three copies of the app. Docker's DNS now answers `app` with three addresses, and nginx spreads requests across them:
```bash
dc up -d --scale app=3
dc exec web nslookup app 127.0.0.11 | grep Address
sleep 11                                                # nginx looks the name up again every 10 s
for i in $(seq 9); do curl -s localhost:8080/api/seats | grep -o '"server":"[^"]*"'; sleep 1; done | sort | uniq -c
dc up -d --scale app=1
```
✅ `nslookup` lists three addresses (and the DNS server, 127.0.0.11). The loop names two or three different servers: one site, several copies. This is *scaling out*; Lab 4 does it properly, with a load balancer.

## Before you leave

```bash
docker compose -f compose-3-postgres.yaml down -v
```

## Stuck?

| You see | Do this |
|---|---|
| `alias` does nothing on Windows (PowerShell) | Use WSL or Git Bash, or type the whole `docker compose -f compose-3-postgres.yaml` each time |
| `service "web" is not running` | Start the site first (top of this page) |
| `port is already allocated` | Something else holds port 8080: `docker ps`, then `docker rm -f <name>` |
| Exercise 5 leaves your laptop slow | You skipped the clean-up line: `docker rm -f $(docker ps -aq --filter name=hog)` |
| `docker: Cannot connect to the Docker daemon` (exercise 3) | Docker is still starting: wait, and run the command again |
