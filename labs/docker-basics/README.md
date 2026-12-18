# Basic Docker for MLOps, CloudOps and DevOps

[← Networking Part 2](../networking-basics/part-2.md) · [All labs](../../README.md)

**The story so far:** the ticket website was slow, and more workers made it fast. For a very big crowd, one computer is not enough. You need the same server on many computers, but on each new computer Python is missing, or it is a different version.

**Docker solves this.** It packs a program together with everything it needs, into one box. Any computer with Docker can run the box with one command.

**Today, in three parts:**

| Part | Exercises | What you do |
|---|---|---|
| A. Run a ready-made box | 1–4 | Start a web server, stop it, and fix two port problems |
| B. Make your own box | 5–6 | Lose a change, then pack your own webpage so that it stays |
| C. Run the ticket website from a box | 7–8 | Connect two containers, then start three copies of the ticket server |

**Three words to know:**

| Word | Meaning |
|---|---|
| **Dockerfile** | the recipe |
| **Image** | the packed box, made from the recipe. It does not run yet. |
| **Container** | a running copy of the image |

**You need:** your laptop. Do [Basic Networking, Part 2](../networking-basics/part-2.md) first: you will use ports again.

Windows: open **PowerShell** normally, not as administrator. Mac: use **Terminal**. Commands without a label are the same on both.

## Install Docker (once)

Docker Desktop needs Windows 10 (22H2) or Windows 11 (23H2) or newer, with 8 GB RAM, or one of the last three macOS versions.

The download is large.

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

# Part A. Run a ready-made box

## 1. Run a web server without installing it

`nginx` is a famous web server. You do not have it on your laptop. Run it anyway:
```
docker run -d -p 8080:80 --name web nginx:alpine
```
Open `http://localhost:8080`. You see **Welcome to nginx!**

**What happened?** Docker downloaded the image `nginx:alpine` and started a container from it. You installed nothing.

| Part of the command | Meaning |
|---|---|
| `-d` | run in the background |
| `-p 8080:80` | port 8080 on your laptop leads to port 80 in the container |
| `--name web` | call this container `web` |
| `nginx:alpine` | the image to run |

---

## 2. Look at it, stop it, start it

**Step 1: look.** List the running containers:
```
docker ps
```
You see `web`. Now see what the program printed; the last lines are the visits from your browser:
```
docker logs web
```

**Step 2: stop.**
```
docker stop web
```
Reload the browser. The webpage does not open.

**Step 3: is it deleted?** List all containers, also the stopped ones:
```
docker ps -a
```
`web` is still there, and it says `Exited`. It is stopped, not deleted.

**Step 4: start it again.**
```
docker start web
```
Reload. The webpage opens again.

---

## 3. Two containers want the same port

You want a second web server. Use the same command with a new name:
```
docker run -d -p 8080:80 --name web2 nginx:alpine
```
You get a long error. Find `port is already allocated` in it.

**Why?** `web` already uses port 8080 on your laptop. One port can have only one owner.

**Fix:** remove the failed container, and use laptop port **8081**:
```
docker rm web2
docker run -d -p 8081:80 --name web2 nginx:alpine
```
Open `http://localhost:8081`. Now two containers run from **one image**.

---

## 4. The container runs, but the webpage does not open

This time, forget the `-p`:
```
docker run -d --name web3 nginx:alpine
docker ps
```
`web3` runs. But look at the `PORTS` column:
```
PORTS                    NAMES
80/tcp                   web3
0.0.0.0:8081->80/tcp     web2
0.0.0.0:8080->80/tcp     web
```
**Why can you not open it?** `web3` has no arrow `->`. It listens on port 80 **inside** the container, but no port on your laptop leads to it. (You may also see lines with `[::]`: the same port on IPv6.)

**Fix:** remove it, and start it again with `-p`:
```
docker rm -f web3
docker run -d -p 8082:80 --name web3 nginx:alpine
```
Open `http://localhost:8082`. It opens. Now remove the two extra containers:
```
docker rm -f web2 web3
```

---

# Part B. Make your own box

## 5. Change the webpage, and lose the change

**Step 1: go inside the container.**
```
docker exec -it web sh
```
The prompt changes: you are now inside the box. Type these one at a time:
```
hostname
ps
echo "Changed inside" > /usr/share/nginx/html/index.html
exit
```
- `hostname` prints the container's own name, not your laptop's.
- `ps` lists only the container's own programs.

Reload `http://localhost:8080`. You see `Changed inside`.

**Step 2: delete the container, and make a new one.**
```
docker rm -f web
docker run -d -p 8080:80 --name web nginx:alpine
```
Reload. **Welcome to nginx!** is back. Your change is gone.

**Why?** You changed the container, not the image. A new container always starts from the image.

So how do you keep a change? Put it in the image. Remove this container, and go to exercise 6:
```
docker rm -f web
```

---

## 6. Pack your own webpage into an image

**Step 1: write the webpage and the recipe.** The recipe is a file with the name `Dockerfile`.

Windows:
```powershell
cd ~
mkdir mypage
cd mypage
Set-Content index.html "<h1>Hello from Your Name</h1>"
Set-Content Dockerfile "FROM nginx:alpine", "COPY index.html /usr/share/nginx/html/"
Get-Content Dockerfile
```
Mac:
```bash
cd ~
mkdir mypage
cd mypage
echo "<h1>Hello from Your Name</h1>" > index.html
echo "FROM nginx:alpine" > Dockerfile
echo "COPY index.html /usr/share/nginx/html/" >> Dockerfile
cat Dockerfile
```
The recipe has two lines: `FROM` starts from nginx, and `COPY` adds your webpage.

**Step 2: build the image.** The dot at the end means "this folder":
```
docker build -t mypage .
```

**Step 3: run it.**
```
docker run -d -p 8080:80 --name web mypage
```
Open `http://localhost:8080`. You see your own webpage.

**Step 4: delete it, and run it again.**
```
docker rm -f web
docker run -d -p 8080:80 --name web mypage
```
Reload. Your webpage is **still there**, because now it is in the image.

---

# Part C. Run the ticket website from a box

## 7. Two containers talk to each other

A real website has more than one container, for example a website and its database. How does one find the other? **By name**, if both are on the same Docker network.

**Step 1: make a network, and put `web` on it.**
```
docker rm -f web
docker network create mynet
docker run -d --name web --network mynet mypage
```

**Step 2: ask `web` from a second container.**
```
docker run --rm --network mynet alpine wget -qO- http://web
```
You see `<h1>Hello from Your Name</h1>`. Docker turned the name `web` into an IP address. (`--rm` deletes the second container when it ends.)

**Step 3: now ask `localhost`.**
```
docker run --rm --network mynet alpine wget -qO- http://localhost
```
You see `Connection refused`.

**Why?** You know this from Networking Part 2: localhost means "this same computer". Inside a container, localhost is **that container**, not your laptop and not `web`. So use the name.

---

## 8. The ticket website in a box

Back to the story. You pack `server.py` **with its own Python**, and then you start three copies of it.

**Step 1: get the files.** Stay in the `mypage` folder. In a new window, type `cd ~/mypage` first.

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/docker-basics/Dockerfile.tickets
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/docker-basics/Dockerfile.tickets
```
Open `Dockerfile.tickets` and read the recipe: start from Python, copy in `server.py`, and run it with 10 workers.

**Step 2: build the image, and run it.** If `server.py` still runs in another window, stop it first with Ctrl + C.
```
docker build -t tickets -f Dockerfile.tickets .
docker run -d -p 8000:8000 --name tickets tickets
```

**Step 3: send 20 users.**

Windows:
```powershell
python crowd.py 20
```
Mac:
```bash
python3 crowd.py 20
```
`Users served: 20 of 20`. The ticket website now runs in a box.

**Step 4: start two more copies.** Each copy needs its own laptop port:
```
docker run -d -p 8001:8000 --name tickets2 tickets
docker run -d -p 8002:8000 --name tickets3 tickets
docker ps
```
Open `http://localhost:8001` and `http://localhost:8002`. Both say `Here is your ticket`.

**What you learned:** you started two more servers with two commands, and you installed nothing. On another computer with Docker, the same recipe gives the same server. This is how the cloud handles a big crowd: it starts more containers.

**Look:** how much CPU and memory does each container use?
```
docker stats --no-stream
```

**Think:** you now have three servers on three ports. But the users know only one address. Who sends each user to a free server? That is a **load balancer**, a later topic.

---

## Clean up

```
docker rm -f web tickets tickets2 tickets3
docker network rm mynet
docker rmi mypage tickets
```

## Stuck?

| You see | Do this |
|---|---|
| `failed to connect to the docker API` or `Cannot connect to the Docker daemon` | Open Docker Desktop and wait until the engine runs |
| `The container name "/web" is already in use` | `docker rm -f web`, then run the command again |
| `port is already allocated` or `ports are not available` | Exercise 3: use another laptop port |
| Docker Desktop says virtualization is off (Windows) | Turn on virtualization in the BIOS, then restart |
| The browser shows an old webpage | Reload with Ctrl + Shift + R (Mac: Cmd + Shift + R) |

## What you can now explain

| Word | Meaning |
|---|---|
| Image | A packed program with the files it needs |
| Container | A running copy of an image |
| Dockerfile | The recipe that builds an image |
| `-p 8080:80` | Laptop port 8080 leads to container port 80 |
| Docker network | Lets containers find each other by name |

**Next:** [Lab 2: Containerising the stack](../lab-02-containers/README.md)
