# Basic networking for DevOps, MLOps and Cloud

Goal: run a web server on your laptop, reach it from your phone, chat with a friend, and check a network with the five commands engineers use most.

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

## 5. Check a network: five commands

**The scenario:** your app cannot reach a server. Check it in this order, from "is it there?" to "is it listening?". Start your server from step 1 again first.

**1. `ping google.com`** (Mac: `ping -c 4 google.com`)
- You give: a name or an IP address.
- You get: `Reply from 142.251.223.238: time=4ms`.
- Remember: *"Are you there?"*. It is like calling and hearing "yes".
- Use it when: a server seems down. No reply means it is unreachable, or it ignores pings.

**2. `nslookup google.com`**
- You give: a name.
- You get: `Addresses: 142.251.223.238`, the IP address behind the name.
- Remember: *the internet's phone book* (DNS).
- Use it when: a name does not open but the IP address does. Then it is a DNS problem.

**3. `curl.exe -I https://www.google.com`** (Mac: `curl -I ...`)
- You give: a web address.
- You get: the reply's first line, `HTTP/1.1 200 OK`, and its headers.
- Remember: *knock and read the answer*.
- Use it when: you test a website or an API. `200` = OK, `404` = not found, `500` = the server failed.

**4. `tracert google.com`** (Mac: `traceroute google.com`)
- You give: a name.
- You get: one line per router on the way. The first is your gateway (the phone).
- Remember: *the route a letter takes, post office by post office*.
- Use it when: a site is slow or unreachable, to see where the path breaks.

**5. `netstat -an | findstr 8000`** (Mac: `netstat -an | grep 8000`)
- You give: a port number.
- You get: `TCP 0.0.0.0:8000 ... LISTENING`.
- Remember: *which doors on my laptop are open*.
- Use it when: your own server does not answer. If the port is not `LISTENING`, the server is not running.

Windows: type `curl.exe`, not `curl`; in PowerShell, `curl` is a different command.
