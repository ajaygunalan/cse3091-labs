# Basic Docker for MLOps, CloudOps and DevOps

[← Networking Part 2](../networking-basics/part-2.md) · [All labs](../../README.md)

In Networking Part 2, many users came, and one server was not enough. **You need more servers.** So how do you start the same server on another computer?

You copy `server.py` to it. It does not run, because that computer has no Python, or a different version.

**Docker solves this.** It packs `server.py` **and** Python into one box. Any computer with Docker can run the box.

**Today:** you see a program that cannot run on your laptop, and you run it with Docker. Then you pack your own server into a box, and start three servers from it.

| Word | Meaning |
|---|---|
| **Dockerfile** | the recipe |
| **Image** | the packed box, made from the recipe. It does not run yet. |
| **Container** | a running copy of the image |

Windows: open **PowerShell** normally, not as administrator. Mac: use **Terminal**. Commands without a label are the same on both.

## Install Docker (once)

> [!CAUTION]
> **This is the last lab on Windows. All later labs use Linux.**
> Docker needs Linux. On Windows and Mac, **Docker Desktop** adds it: open it, leave it open, and type every command in PowerShell or Terminal.

Docker Desktop needs Windows 10 (22H2) or Windows 11 (23H2) or newer, with 8 GB RAM, or one of the last three macOS versions.

The download is about 600 MB.

**Windows**
1. Right-click PowerShell, choose *Run as administrator*, and run:
   ```powershell
   wsl --install --no-distribution
   ```
   If WSL is already on your laptop, run `wsl --update` instead.
2. Restart the laptop.
3. Open PowerShell and run:
   ```powershell
   winget install -e --id Docker.DockerDesktop
   ```
4. Open **Docker Desktop** from the Start menu and accept the terms. You can skip the sign-in.

**Mac**
1. Download Docker Desktop from [docker.com](https://www.docker.com/products/docker-desktop/). For M1 or later, choose **Apple silicon**. For an older Mac, choose **Intel chip**.
2. Open the file and drag Docker to *Applications*.
3. Open **Docker** and accept the terms. You can skip the sign-in.

Wait until Docker Desktop says that the engine is running. Then open a new window and check:
```
docker run hello-world
```
You see `Hello from Docker!`.

---

## 1. A program that does not run on your laptop

This one-line program runs **only on Python 2**. Your laptop has Python 3. Try it.

Windows:
```powershell
python -c "print 'Hello from Python 2'"
```
Mac:
```bash
python3 -c "print 'Hello from Python 2'"
```
You see `SyntaxError: Missing parentheses in call to 'print'`.

**Why?** The program is correct, but your Python is the wrong version. So what can you do? You could install Python 2 too, but then you have two versions on one laptop, and you must do the same on every other computer.

**Fix:** run the same program in a box that has Python 2:
```
docker run --rm python:2.7-slim python -c "print 'Hello from Python 2'"
```
You see `Hello from Python 2`. The first time, Docker downloads the box. (`--rm` deletes the container when it ends.)

Check your laptop again. Windows: `python --version`. Mac: `python3 --version`. It still has Python 3. Docker did not change it.

**What you learned:** what a program needs to run, such as the right Python version, is called a **dependency**. Docker packs the program **with** its dependencies, so the version always matches.

---

## 2. Pack your server into a box

**Step 1: make a folder, and get three files.** `server.py` and `crowd.py` are the programs from Networking Part 2. `Dockerfile` is new.

Windows:
```powershell
cd ~
mkdir mydocker
cd mydocker
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/docker-basics/Dockerfile
```
Mac:
```bash
cd ~
mkdir mydocker
cd mydocker
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/docker-basics/Dockerfile
```

**Step 2: read the recipe.**
```
cat Dockerfile
```

| Line | Meaning |
|---|---|
| `FROM python:3.12-slim` | start with a small Linux that has Python 3.12 |
| `COPY server.py /server.py` | put your server in the box |
| `CMD ["python", "-u", "/server.py", "10"]` | when the box starts, run the server with 10 workers |

**Step 3: make the box.** The dot at the end means "this folder":
```
docker build -t myserver .
```
The first time, Docker downloads Python for the box. You now have an **image** with the name `myserver`.

---

## 3. Run your server from the box

If `server.py` still runs in another window, stop it there with **Ctrl + C**. Then:
```
docker run -d -p 8000:8000 --name server1 myserver
```
Open `http://localhost:8000`. You see `Hello from the server`. This is a **container**.

| Part of the command | Meaning |
|---|---|
| `-d` | run in the background |
| `-p 8000:8000` | port 8000 on your laptop leads to port 8000 in the box |
| `--name server1` | call this container `server1` |
| `myserver` | the image to run |

**Send 20 users**, as before.

Windows:
```powershell
python crowd.py 20
```
Mac:
```bash
python3 crowd.py 20
```
`Users served: 20 of 20`.

**Whose Python runs the server?** Ask the box:
```
docker exec server1 python --version
```
You see `Python 3.12`. It is the box's own Python, not your laptop's. So the box also runs on a computer that has no Python.

---

## 4. Start more servers

One server is not enough, so start a second one from the same image:
```
docker run -d -p 8000:8000 --name server2 myserver
```
You get a long error. Find `port is already allocated` in it.

**Why?** `server1` already uses port 8000 on your laptop. One port can have only one owner.

**Fix:** remove the failed container, and use other laptop ports:
```
docker rm server2
docker run -d -p 8001:8000 --name server2 myserver
docker run -d -p 8002:8000 --name server3 myserver
docker ps
```
Open `http://localhost:8001` and `http://localhost:8002`. Both work.

**What you learned:** you now have **three servers from one image**, and each one took one command. This is how the cloud handles many users: it starts more containers.

---

## 5. The server runs, but the webpage does not open

This time, forget the `-p`:
```
docker run -d --name server4 myserver
docker ps
```
`server4` runs. But look at the `PORTS` column:
```
PORTS                      NAMES
                           server4
0.0.0.0:8002->8000/tcp     server3
0.0.0.0:8001->8000/tcp     server2
0.0.0.0:8000->8000/tcp     server1
```
**Why can you not open it?** `server4` has no arrow `->`, so no port on your laptop leads to it. (You may also see `[::]`: the same port on IPv6.)

**Fix:** remove it, and start it again with `-p`:
```
docker rm -f server4
docker run -d -p 8003:8000 --name server4 myserver
```
Open `http://localhost:8003`. It opens. Keep only `server1`:
```
docker rm -f server2 server3 server4
```

---

## 6. Stop a container, and start it again

When you stop a container, is it deleted? Find out.

**Step 1: stop it.** This needs about 10 seconds:
```
docker stop server1
```
Reload `http://localhost:8000`. The webpage does not open.

**Step 2: look for it.** `docker ps` shows only the running containers, so `server1` is not in the list. Add `-a` (all) to see the stopped ones too:
```
docker ps
docker ps -a
```
`server1` is still there, and it says `Exited`. So it is stopped, **not deleted**.

**Step 3: start it again.**
```
docker start server1
```
Reload. The webpage opens again.

| Command | What it does |
|---|---|
| `docker run` | makes a **new** container and starts it |
| `docker stop` | stops it, but keeps it |
| `docker start` | starts the **same** container again |
| `docker rm` | deletes it |

---

## 7. Put your name on the webpage

The webpage says `Hello from the server`. You want it to say your name.

**Step 1: change the file on your laptop.**

Windows:
```powershell
notepad server.py
```
Mac:
```bash
open -e server.py
```
Find `Hello from the server`. Change only `the server` to your name, and save the file.

Reload `http://localhost:8000`. **Nothing changed.**

**Why?** The box has its own copy of `server.py`. Docker made that copy when you built the image. You changed only the file on your laptop.

**Step 2: build the image again.** Now the new file goes into the box:
```
docker build -t myserver .
```
Reload. **Still nothing changed.**

**Why?** `server1` is an old container. It started from the old image.

**Step 3: replace the old container with a new one.**
```
docker rm -f server1
docker run -d -p 8000:8000 --name server1 myserver
```
Reload. You see your name.

**Remember:** change the file → **build** the image → **run** a new container. This is how teams update a real website.

---

## 8. Two containers talk to each other

A real website often has two containers: a **server** that shows the pages, and a **database** that stores the data, such as users and orders.

**Why two, and not one?**
- Many users come: you start more servers, but you keep **one** database.
- You update the server: the data stays safe, because it is in the other container.

So the server must find the database. How? Think of each container as a **small computer**. Put both on the same network, and one finds the other **by its name**.

Here, `server1` is the one to find. A second, very small container, `alpine`, visits it.

**Step 1: make a network, and put `server1` on it.**
```
docker network create mynet
docker network connect mynet server1
```

**Step 2: visit `server1` from the second container.**
```
docker run --rm --network mynet alpine wget -qO- http://server1:8000
```
You see the text of your webpage. `alpine` found `server1` by its name.

| Part of the command | Meaning |
|---|---|
| `docker run` | make a new container and start it |
| `--rm` | **remove** the container when it finishes |
| `--network mynet` | put it on the same network as `server1` |
| `alpine` | the image: a very small Linux |
| `wget -qO-` | visit an address and print the page, like `curl` |
| `http://server1:8000` | the address: the container's **name**, then the port |

Everything **before** `alpine` is for Docker. Everything **after** it runs inside the new container.

**Step 3: now visit `localhost`.**
```
docker run --rm --network mynet alpine wget -qO- http://localhost:8000
```
You see `Connection refused`. This is the **expected** result. (Ignore the "What's next" message from Docker.)

**Why?** Localhost always means "this same computer". You saw it in [Networking Part 2, exercise 3](../networking-basics/part-2.md#3-localhost-or-local-network): `localhost` on the phone is the phone, not your laptop. It is the same here:

| Where you type `localhost` | What it means |
|---|---|
| on your laptop | your laptop |
| on your phone | your phone |
| inside the `alpine` container | the `alpine` container, and no server runs there |

**Remember:** to reach another container, use the **same network** and its **name**, not `localhost`.

---

## Clean up

```
docker rm -f server1
docker network rm mynet
docker rmi myserver
```

## Stuck?

| You see | Do this |
|---|---|
| `The term 'docker' is not recognized` | Close PowerShell and open a new window. If it still fails, restart the laptop |
| `failed to connect to the docker API` or `Cannot connect to the Docker daemon` | Open Docker Desktop and wait until the engine runs |
| `The container name "/server1" is already in use` | `docker rm -f server1`, then run the command again |
| `port is already allocated` or `ports are not available` | Exercise 4: use another laptop port |
| Docker Desktop says virtualization is off (Windows) | Turn on virtualization in the BIOS, then restart |
| The browser shows an old webpage | Reload with Ctrl + Shift + R (Mac: Cmd + Shift + R) |

## What you can now explain

| Word | Meaning |
|---|---|
| Dockerfile | The recipe that builds an image |
| Image | The packed box: your program and what it needs |
| Container | A running copy of an image |
| `-p 8001:8000` | Laptop port 8001 leads to container port 8000 |
| Dependency | What a program needs to run, such as the right Python version |
| Docker network | Lets containers find each other by name |

**Think:** in exercise 4 you had three servers on three ports. But users know only one address. Who sends each user to a free server? A **load balancer**, a later topic.

**Next:** [Lab 2: Containerising the stack](../lab-02-containers/README.md)
