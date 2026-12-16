# Basic networking for DevOps, MLOps and Cloud

Goal: run a web server on your laptop, reach it from your phone, chat with a friend, and find out why a page does not open, with the five network commands engineers use most.

Windows: use **PowerShell**. Mac: use **Terminal**.

## Prerequisite

Install Python (Windows; a Mac already has it):
```powershell
winget install -e --id Python.Python.3.14
```
Then close PowerShell and open a new window.

---

## 1. Start a web server on your laptop

Make a folder with one small file in it:

Windows:
```powershell
mkdir mypage
cd mypage
Set-Content hello.txt "Hello from Your Name, 21XXX0000"
```
Mac:
```bash
mkdir mypage
cd mypage
echo "Hello from Your Name, 21XXX0000" > hello.txt
```

Start the server.

Windows:
```powershell
python -m http.server 8000
```
Mac:
```bash
python3 -m http.server 8000
```
- `http` is a folder that comes with Python, and `server` is a file in it (`server.py`). Running it starts a small web server that shares this folder.
- `8000` is the **port**: the door number where the server waits.
- Windows asks "Allow access?": tick **both** boxes and click **Allow**. That pop-up is the **firewall**.

In your browser, open `http://localhost:8000`. You see `hello.txt`; click it. `localhost` means "this same laptop".
The server window prints one line for every visit.

---

## 2. Find your IP address

Connect your laptop to your phone's hotspot. Open a **second** window.

Windows:
```powershell
ipconfig
```
The output lists every network adapter. Look only at **Wireless LAN adapter Wi-Fi**:
```
IPv4 Address. . . . . : 10.189.202.129    ← your laptop's address on this network
Subnet Mask . . . . . : 255.255.255.0     ← devices whose address starts the same (10.189.202.x) are your neighbours
Default Gateway . . . : 10.189.202.110    ← your phone: the way out to the internet
```
Ignore the rest: IPv6 lines, "Media disconnected" adapters, Bluetooth.

Mac:
```bash
ipconfig getifaddr en0
```

---

## 3. Open it from your phone

In the phone's browser, type in the address bar:
```
http://<your IPv4 address>:8000
```
Tap `hello.txt`. The server window now shows your **phone's** IP address. `200` means "here it is"; `404` means "no such file".

Press **Ctrl + C** in the server window to stop it. Reload on the phone: it no longer opens, because nobody waits at the door.

---

## 4. Chat with a friend

Both laptops join **one** hotspot. Both of you get the chat program (`curl` asks a server for a file; `-O` saves it):

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```

**User 1** (the server) waits at port 9000.

Windows:
```powershell
python chat.py
```
Mac:
```bash
python3 chat.py
```
**User 2** (the client) connects to User 1's IP address.

Windows:
```powershell
python chat.py <User 1's IP address>
```
Mac:
```bash
python3 chat.py <User 1's IP address>
```
User 2 types first; then take turns. Ctrl + C ends the chat.

---

## 5. Is my server running? (`netstat`)

Your friend says "I can't open your page". Steps 5 to 9 find out why, from your laptop outwards. Keep your server from step 1 running.

Windows:
```powershell
netstat -an | findstr 8000
```
Mac:
```bash
lsof -i :8000
```
You see (Windows):
```
TCP    0.0.0.0:8000     0.0.0.0:0     LISTENING
```
You see (Mac):
```
Python  14411  ajay ...  TCP *:8000
```
- `netstat` = *network status*: which doors on your laptop are open.
- `0.0.0.0:8000 ... LISTENING`: a program waits at door 8000, on every address of this laptop. On a Mac, the line names the program: Python.
- Lines with `TIME_WAIT` are finished visits. Ignore them.
- Break it: stop the server (Ctrl + C) and run the command again. Nothing prints: nobody waits at the door, so nobody can open your page.

---

## 6. Is the network up? (`ping`)

Ping your phone: its address is the **Default Gateway** from step 2.

Windows:
```powershell
ping 10.189.202.110
```
Mac:
```bash
ping -c 4 10.189.202.110
```
You see:
```
Reply from 10.189.202.110: bytes=32 time=3ms TTL=64
Reply from 10.189.202.110: bytes=32 time=2ms TTL=64
...
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
```
- `ping` works like a sonar: it sends a small beep and waits for the echo.
- `Reply from ...`: the phone heard you. `time=3ms`: the echo came back in 3 thousandths of a second.
- `Lost = 0`: every beep came back, so the network is fine.
- Break it: turn off the hotspot and ping again. You see `Request timed out`: no network, so no page.

---

## 7. Does the server answer? (`curl`)

Ask your own server for its file, the way your friend's browser does.

Windows:
```powershell
curl.exe http://<your IPv4 address>:8000/hello.txt
```
Mac:
```bash
curl http://<your IPv4 address>:8000/hello.txt
```
You see:
```
Hello from Ajay, 55328
```
- `curl` = *see URL*: it asks a web address and prints the reply. A browser does the same, then draws the page.
- With `-O`, curl saves the reply as a file. That is how you downloaded `chat.py` in step 4.
- Break it: ask for `/nofile.txt`. The reply contains `Error code: 404`: the server answered, but no such file exists.

---

## 8. Does the name work? (`nslookup`)

Windows and Mac:
```
nslookup google.com
```
You see:
```
Server:   ...                      ← who answered your question (your phone or router)
Name:     google.com
Address:  142.251.223.238          ← the number behind the name
```
- `nslookup` = *name server look-up*: the internet's phone book. A name goes in, a number comes out (DNS).
- Your browser connects to `142.251.223.238`, not to the word "google.com".
- Lines with colons, like `2404:6800:...`, are the newer, longer kind of address (IPv6). Ignore them.
- Break it: `nslookup no-such-site-xyz.com` gives `Non-existent domain`. When a site does not open, check the name first.

---

## 9. Which way does my request travel? (`tracert`)

Windows:
```powershell
tracert google.com
```
Mac:
```bash
traceroute google.com
```
You see:
```
 1    3 ms   10.189.202.110        ← your phone (the gateway)
 2   20 ms   192.168.124.131       ← your mobile company's routers
 3    * * *                        ← a router that does not answer (normal)
 4   14 ms   203.132.138.29
 5   15 ms   116.119.161.147
 6   19 ms   142.251.222.206       ← google.com: arrived
```
- `tracert` = *trace route*: like tracking a parcel, one stop per line.
- Each line is one router your request passes. The time grows as the request goes farther.
- Break it: turn off the phone's mobile data and run it again. It stops after line 1: the problem is after your phone, not on your laptop.

Windows: type `curl.exe`, not `curl`; in PowerShell, `curl` is a different command.
