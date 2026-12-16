# Basic networking for DevOps, MLOps and Cloud

Goal: run a web server on your laptop, reach it from your phone, chat with a friend, and find out why a page does not open, with the five network commands engineers use most.

Windows: use **PowerShell**. Mac: use **Terminal** and type `python3` wherever this page says `python`.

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

Start the server:
```
python -m http.server 8000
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

**User 1** (the server) waits at port 9000:
```
python chat.py
```
**User 2** (the client) connects to User 1's IP address:
```
python chat.py <User 1's IP address>
```
User 2 types first; then take turns. Ctrl + C ends the chat.

---

## 5. "I can't open your page": find out why

Your friend cannot open your page. Five commands find the problem, from your laptop outwards.
For each one, first see it work, then break it on purpose and see what "broken" looks like.

**1. Is my server running? → `netstat`** (*net status*: which doors on my laptop are open)
```powershell
netstat -an | findstr 8000        # Mac: netstat -an | grep 8000
```
- Works: `TCP 0.0.0.0:8000 ... LISTENING`, a program waits at door 8000.
- Break it: stop the server (Ctrl + C) and run it again. Nothing prints: nobody waits at the door, so nobody can open your page.

**2. Is the network up? → `ping`** (like a sonar: send a beep, wait for the echo)
```powershell
ping 10.189.202.110               # your Default Gateway (the phone), from step 2. Mac: ping -c 4 ...
```
- Works: `Reply from 10.189.202.110: time=5ms`, the phone heard you and answered in 5 milliseconds.
- Break it: turn off the hotspot and ping again: `Request timed out`. No network, no page.

**3. Does the server answer? → `curl`** (*see URL*: ask a web address and print the reply)
```powershell
curl.exe http://<friend's IP>:8000/hello.txt
```
- Works: it prints your friend's message. A browser does the same, then draws the page.
- Break it: ask for a file that is not there, `/nofile.txt`: the reply says `404 File not found`.
- With `-O`, curl saves the reply as a file: that is how you downloaded `chat.py`.

**4. Does the name work? → `nslookup`** (the internet's phone book: a name in, a number out)
```powershell
nslookup google.com
```
- Works: `Address: 142.251.223.238`. Your browser uses this number, not the name.
- Break it: `nslookup no-such-site-xyz.com` gives `Non-existent domain`. When a site will not open, check the name first.

**5. Which way does my request travel? → `tracert`** (*trace route*: like tracking a parcel, stop by stop)
```powershell
tracert google.com                # Mac: traceroute google.com
```
- Works: line 1 is your phone, the next lines are your mobile company's routers, and the last line is Google.
- Break it: turn off the phone's mobile data and run it again. It stops after line 1: the problem is after your phone, not on your laptop.

Windows: type `curl.exe`, not `curl`; in PowerShell, `curl` is a different command.
