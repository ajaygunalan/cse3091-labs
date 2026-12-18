# Basic Docker for MLOps, CloudOps and DevOps

[← Networking Part 2](../networking-basics/part-2.md) · [All labs](../../README.md)

**The story so far:** the ticket website was slow, and more workers made it fast. For a very big crowd, one computer is not enough, so you must run the same server on many computers. Docker packs the server with everything it needs, so it starts the same way on each one. You first practise with a ready-made web server. In exercise 8, you pack your own ticket server.

Goal: run a web server in a container, break it, fix it, and pack your own webpage into an image. Eight short exercises.

**You need:** your laptop. Do [Basic Networking, Part 2](../networking-basics/part-2.md) first: you will use ports again.

Windows: use **PowerShell**. Mac: use **Terminal**. Commands without a label are the same on both.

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

## 1. Run a web server without installing it

**Run:**
```
docker run -d -p 8080:80 --name web nginx:alpine
```
Open `http://localhost:8080`. You see **Welcome to nginx!**

- `nginx:alpine` is the **image**: a packed program with the files it needs. Docker downloads it the first time.
- The **container** is the running copy of the image.
- `-d` runs it in the background. `--name web` gives it a name.
- `-p 8080:80` joins port 8080 on your laptop to port 80 in the container.

---

## 2. Look at it, stop it, start it

**Run** these one at a time:
```
docker ps
docker logs web
docker stop web
```
- `docker ps` lists the running containers.
- `docker logs` shows what the program printed. The last lines are the visits from your browser.

Reload the browser: the webpage does not open. **Run:**
```
docker ps -a
docker start web
```
- `docker ps -a` also lists stopped containers. `web` says `Exited`.
- After `docker start web`, the webpage opens again.

---

## 3. Two containers want the same port

**Break it:**
```
docker run -d -p 8080:80 --name web2 nginx:alpine
```

**Output:** a long error. Find `port is already allocated` in it.

**Cause:** `web` already uses port 8080 on your laptop.

**Fix:** remove the failed container and use another laptop port.
```
docker rm web2
docker run -d -p 8081:80 --name web2 nginx:alpine
```
Open `http://localhost:8081`. One image now runs as two containers.

---

## 4. The container runs, but the webpage does not open

**Break it:** start a container without `-p`.
```
docker run -d --name web3 nginx:alpine
```

**Run:**
```
docker ps
```
**Output**, in the last two columns:
```
PORTS                    NAMES
80/tcp                   web3
0.0.0.0:8081->80/tcp     web2
0.0.0.0:8080->80/tcp     web
```
You may also see `[::]:8080->80/tcp`: the same port on IPv6.

**Cause:** `web3` listens on port 80 **inside** the container. No laptop port leads to it.

**Fix:**
```
docker rm -f web3
docker run -d -p 8082:80 --name web3 nginx:alpine
```
Open `http://localhost:8082`. Then remove two of the containers:
```
docker rm -f web2 web3
```

---

## 5. Go inside, change the webpage, lose the change

**Run:** open a shell inside the container.
```
docker exec -it web sh
```
The prompt changes: you are now inside. Type these one at a time:
```
hostname
ps
echo "Changed inside" > /usr/share/nginx/html/index.html
exit
```
- `hostname` prints the container's own name, not your laptop's.
- `ps` lists only the container's own programs.

Reload `http://localhost:8080`. You see `Changed inside`.

**Break it:** delete the container and make a new one.
```
docker rm -f web
docker run -d -p 8080:80 --name web nginx:alpine
```
Reload. **Welcome to nginx!** is back, and your change is gone.

**Cause:** the change was in the container, not in the image. A new container starts from the image.

Remove it: `docker rm -f web`.

---

## 6. Pack your own webpage into an image

Make a folder with a webpage and a **Dockerfile**. A Dockerfile is the recipe for an image.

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
You see two lines: start from nginx, then copy in my webpage.

**Run** (the dot at the end means "this folder"):
```
docker build -t mypage .
docker run -d -p 8080:80 --name web mypage
```
Open `http://localhost:8080`. You see your own webpage.

**Try:** delete the container (`docker rm -f web`). Type the `docker run` command again. Your webpage is still there, because it is now in the image.

---

## 7. Two containers talk to each other

Containers on the same Docker network find each other by **name**.

**Run:**
```
docker rm -f web
docker network create mynet
docker run -d --name web --network mynet mypage
docker run --rm --network mynet alpine wget -qO- http://web
```
**Output:** `<h1>Hello from Your Name</h1>`. The second container, `alpine`, asked the first one, `web`. Docker's own DNS turned the name `web` into an IP address. `--rm` deletes the second container when it ends.

**Break it:** ask for `localhost`.
```
docker run --rm --network mynet alpine wget -qO- http://localhost
```
**Output:** `wget: can't connect to remote host: Connection refused`.

**Cause:** inside a container, `localhost` is **that container**, not your laptop and not `web`.

**Fix:** use the container's name.

---

## 8. Put the ticket server in a container

You used `server.py` in Basic Networking, Part 2. Now it runs in a container. Stay in the `mypage` folder (in a new window, type `cd ~/mypage` first). Get the files:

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

First stop any `server.py` that still runs. Then **run:**
```
docker build -t tickets -f Dockerfile.tickets .
docker run -d -p 8000:8000 --name tickets tickets
```
Send 20 users: `python crowd.py 20` (Mac: `python3 crowd.py 20`).

**Output:** `Users served: 20 of 20`.

**Run:** see how much CPU and memory each container uses.
```
docker stats --no-stream
```
- The container has its own Python. The same Dockerfile works on Windows, on a Mac and in the cloud.

---

## Clean up

```
docker rm -f web tickets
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
