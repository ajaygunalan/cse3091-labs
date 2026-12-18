# Basic Networking for MLOps, CloudOps and DevOps · Part 2: IP addresses, ports and performance

[← Part 1](README.md) · [All labs](../../README.md) · [Docker basics →](../docker-basics/README.md)

Goal: see on your own laptop what an IP address, a port and a "slow website" are. Six short exercises.

**You need:** your laptop, connected to your phone's hotspot or to the same Wi-Fi as your phone. Do [Part 1](README.md) first.

Windows: use **PowerShell**. Mac: use **Terminal**. Your numbers will differ from the ones printed here.

## Prepare

Make two folders with one file in each, and get two small programs.

Windows:
```powershell
mkdir nethome
cd nethome
mkdir shop, kitchen
Set-Content shop/hello.txt "I am the shop"
Set-Content kitchen/hello.txt "I am the kitchen"
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
```
Mac:
```bash
mkdir nethome
cd nethome
mkdir shop kitchen
echo "I am the shop" > shop/hello.txt
echo "I am the kitchen" > kitchen/hello.txt
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/server.py
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/crowd.py
```
Each new window starts in your home folder. Type `cd nethome` first.

---

## 1. Two IP addresses: private and public

**Run:** find your laptop's address on your Wi-Fi.

Windows (read the **IPv4 Address** of the Wi-Fi adapter):
```powershell
ipconfig
```
Mac:
```bash
ipconfig getifaddr en0
```

**Run:** ask a website which address it sees.

Windows:
```powershell
curl.exe https://api.ipify.org
```
Mac:
```bash
curl https://api.ipify.org
```

**Output:** two different addresses, for example `192.168.1.23` and `203.0.113.40`. In PowerShell, the second one can print on the same line as the next `PS C:\...>`.

- The first is your **private** address. It works only inside your home.
- The second is your **public** address. The internet sees this one.
- Private addresses start with `10.`, `192.168.`, or `172.16.` to `172.31.`.

**Try:** on your phone, on the same Wi-Fi, open `https://api.ipify.org`. It normally shows the **same** public address. Your router shares one public address between all devices at home. This is **NAT** (network address translation).

---

## 2. One address, many ports

Start two servers on one laptop. Use two windows. In each one, type `cd nethome` first if you are not in that folder.

Window 1, Windows:
```powershell
python -m http.server 8000 -d shop
```
Window 1, Mac:
```bash
python3 -m http.server 8000 -d shop
```
Window 2, Windows:
```powershell
python -m http.server 8001 -d kitchen
```
Window 2, Mac:
```bash
python3 -m http.server 8001 -d kitchen
```
`-d shop` shares the folder `shop`.

In your browser, open `http://localhost:8000/hello.txt`, then `http://localhost:8001/hello.txt`.

**Output:** `I am the shop`, then `I am the kitchen`.

- The IP address finds the **computer**. The port finds the **server** on it.

**Break it:** open `http://localhost:8005/hello.txt`. The webpage does not open.

**Cause:** no server listens on port 8005.

Press **Ctrl + C** in both windows.

---

## 3. Localhost or local network?

Your webpage opens on your laptop, but not on your phone. The server runs, and the port is correct. So what is wrong?

**The idea:** when you start a server, you choose who can open it.

| You type | Your laptop | Your phone |
|---|---|---|
| `--bind 127.0.0.1` (localhost) | opens | does **not** open |
| `--bind 0.0.0.0` (local network) | opens | opens |

Now see it yourself. Connect your laptop to your phone's hotspot, and find your laptop's IP address again (exercise 1): it changes with the network.

**Step 1: only your laptop.**

Windows:
```powershell
python -m http.server 8000 -d shop --bind 127.0.0.1
```
Mac:
```bash
python3 -m http.server 8000 -d shop --bind 127.0.0.1
```
- On the laptop, open `http://localhost:8000/hello.txt`. It opens.
- On the phone, open `http://<your laptop's IP address>:8000/hello.txt`. It does **not** open.

**Why?** `127.0.0.1` is **localhost**: "this same computer". The server listens only there, so no other device can reach it.

**Step 2: your phone too.** Press **Ctrl + C**. Change only the last part:

Windows:
```powershell
python -m http.server 8000 -d shop --bind 0.0.0.0
```
Mac:
```bash
python3 -m http.server 8000 -d shop --bind 0.0.0.0
```
Wait until you see `Serving HTTP`. Then reload on the phone. Now it opens.

**Why?** `0.0.0.0` means "all the IP addresses of this laptop". The phone uses one of them.

- `--bind` sets the **bind address**: the address where the server listens.
- Real use: a database often listens only on localhost, so other computers cannot open it.

**Phone still does not open it?**
- Check that the laptop is on the phone's hotspot, and that you typed the laptop's new IP address.
- On Windows, open the Start menu and search for *Allow an app through Windows Firewall*. Click *Change settings* and tick **both** boxes for every Python line.

Press **Ctrl + C**.

---

## 4. Latency: how long is one trip?

**Run:** ping your router, then `8.8.8.8`, Google's DNS server on the internet. Your router is the **Default Gateway** in `ipconfig`. On a Mac, run `route -n get default` and read the `gateway:` line.

Windows:
```powershell
ping <gateway>
ping 8.8.8.8
```
Mac:
```bash
ping -c 4 <gateway>
ping -c 4 8.8.8.8
```

**Output:** read the `time=` values. For example, 4 ms to the router and 22 ms to `8.8.8.8`.

- **Latency** is the time for one trip there and back. Farther usually means slower.

**Try:** walk to the room farthest from your router and ping the router again. Does the time change?

---

## 5. Bandwidth: how much arrives each second?

**Run:** download 25 MB and throw it away. This uses 25 MB of your data. Nothing prints until the download ends; slow Wi-Fi can need a minute.

Windows:
```powershell
curl.exe -s -o NUL -w "%{speed_download} bytes per second, %{time_total} seconds\n" "https://speed.cloudflare.com/__down?bytes=25000000"
```
Mac:
```bash
curl -s -o /dev/null -w "%{speed_download} bytes per second, %{time_total} seconds\n" "https://speed.cloudflare.com/__down?bytes=25000000"
```

**Output:** for example `15601286 bytes per second, 1.602432 seconds`. That is 15.6 megabytes (MB) per second.

- `-o NUL` (Mac: `-o /dev/null`) throws the file away. `-w` prints the speed at the end.
- **Bandwidth** is how much data arrives each second.
- Internet plans use mega**bits** (Mb). One byte is 8 bits, so 15.6 MB per second is about 125 Mb per second.
- Latency is the length of the road. Bandwidth is the number of lanes.

---

## 6. Load: why does a website become slow?

`server.py` needs 0.2 seconds of work for each user. `crowd.py` sends many users at the same moment.

**Run:** in window 1, stop any old server with Ctrl + C. Then start the server with **one worker**.

Windows:
```powershell
python server.py 1
```
Mac:
```bash
python3 server.py 1
```

**Run:** in window 2, send 1 user, then 20 users.

Windows:
```powershell
python crowd.py 1
python crowd.py 20
```
Mac:
```bash
python3 crowd.py 1
python3 crowd.py 20
```

**Output** for 20 users:
```
Users served:         20 of 20
Fastest user waited:  0.2 s
Slowest user waited:  4.1 s
Requests per second:  5
```

**Cause:** one worker serves one user at a time. The other users wait in a queue: 20 × 0.2 s = 4 s.

**Fix:** in window 1, press Ctrl + C. Start it with **ten workers**: `python server.py 10` (Mac: `python3 server.py 10`). Send 20 users again.
```
Slowest user waited:  0.4 s
Requests per second:  46
```

- The network did not change. The server got more workers, so the queue became short.
- This is **scaling**. Cloud companies do the same with more servers.

**Try:** first guess the slowest wait for 50 users and ten workers. Then run it. (Ten at a time: 50 ÷ 10 × 0.2 s = about 1 s.)

Press **Ctrl + C** in window 1.

---

## What you can now explain

| Word | Meaning |
|---|---|
| Private IP address | Your address inside your home network |
| Public IP address | The address the internet sees |
| Port | The number of the "door" where a server listens |
| Localhost (`127.0.0.1`) | This same computer; no other device can reach it |
| Bind address | The address where a server listens; `0.0.0.0` means all addresses of the computer |
| Latency | Time for one trip there and back |
| Bandwidth | How much data arrives each second |
| Load | How many users ask at the same time |

**Next:** [Docker basics](../docker-basics/README.md)
