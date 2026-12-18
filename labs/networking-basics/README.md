# Basic Networking for MLOps, CloudOps and DevOps · Part 1

[All labs](../../README.md) · [Part 2 →](part-2.md)

Goal: run a web server on your laptop, reach it from your phone, chat between two laptops, and find out why a webpage does not open, with the five network commands engineers use most.

Windows: use **PowerShell**. Mac: use **Terminal**.

## Prerequisite

Install Python. Then close the window and open a new one.

Windows:
```powershell
winget install -e --id Python.Python.3.14
```
Mac:
```bash
xcode-select --install
```
Check it. Windows: `python --version`. Mac: `python3 --version`. You see `Python 3.x.x`.

---

## 1. Start a web server on your laptop

Make a folder with one small file in it:

Windows:
```powershell
mkdir mywebpage
cd mywebpage
Set-Content hello.txt "Hello from Your Name, 21XXX0000"
```
Mac:
```bash
mkdir mywebpage
cd mywebpage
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
- `8000` is the **port**: the number of the "door" where the server listens.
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
The output lists every network adapter. Look only at the **Wireless LAN adapter Wi-Fi** (or **WiFi**) that has an IPv4 Address:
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
Tap `hello.txt`. The server window now shows your **phone's** IP address, for example `::ffff:10.189.202.57`: the IP address comes after `::ffff:`. `200` means "here it is"; `404` means "no such file".

Press **Ctrl + C** in the server window to stop it. Reload on the phone: it no longer opens, because no server listens on port 8000.

---

## 4. Chat between two laptops

Both laptops join **one** hotspot. Both of you get the chat program (`curl` asks a server for a file; `-O` saves it):

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```

**User 1 (server)** listens on port 9000.

Windows:
```powershell
python chat.py
```
Mac:
```bash
python3 chat.py
```
**User 2 (client)** connects to User 1's IP address.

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

## Why does the webpage not open?

You both join **one** hotspot. User 1 (server) starts the server from step 1. User 2 (client) opens `http://<User 1's IP address>:8000` and sees `hello.txt`.

Now the webpage breaks, five times, for five different causes. Each time:
1. One of you breaks one thing. Do not tell the other user what you did.
2. The other user says what they see.
3. You run one command, read its output, find the cause and fix it.
4. **Before the next break, check that User 2 (client) can open the webpage again.**

---

## 5. Is my server listening on its port? (`netstat`)

**Break it:** User 1 (server) presses Ctrl + C in the server window.

**User 2 (client) says:** "Your webpage does not open. My browser says *This site can't be reached*."

**Run:** User 1 (server), on its own computer.

Windows:
```powershell
netstat -an | findstr 8000 | findstr LISTENING
```
Mac:
```bash
lsof -nP -iTCP:8000 -sTCP:LISTEN
```
- `netstat` = *network status*: the ports on your computer. `findstr LISTENING` keeps only the ports where a server listens.
- `lsof` = *list open files*: on a Mac, a port is an open file. `-sTCP:LISTEN` keeps only the listening ones.

**Output:** nothing prints.

**Cause:** no server listens on port 8000.

**Fix:** User 1 (server) starts the server again (step 1) and runs the command again.

Windows:
```
TCP    0.0.0.0:8000     0.0.0.0:0     LISTENING
TCP    [::]:8000        [::]:0        LISTENING
```
Mac:
```
Python  4632  ajay  4u  IPv6 ...  TCP *:8000 (LISTEN)
```
- `0.0.0.0:8000 ... LISTENING`: a program listens on port 8000, on every IPv4 address of this computer.
- `[::]:8000`: the same server, on IPv6 addresses. One program, two lines.
- On a Mac, one line: one IPv6 socket serves both kinds of address, and the line names the program, Python.

User 2 (client) reloads: the webpage opens.

---

## 6. Can I reach the network? (`ping`)

**Break it:** User 2 (client) turns off Wi-Fi, or joins a different Wi-Fi network.

**User 2 (client) says:** "Your webpage does not open, and no other website opens."

**Run:** User 2 (client) pings the phone. Its address is the **Default Gateway** from step 2.

Windows:
```powershell
ping <gateway>
```
Mac:
```bash
ping -c 4 <gateway>
```

**Output:** no reply line. For example:

Windows:
```
Request timed out.
Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
```
Mac:
```
Request timeout for icmp_seq 0
4 packets transmitted, 0 packets received, 100.0% packet loss
```
You may also see `Destination host unreachable`, `General failure` or `No route to host`. All of them mean the same: no line with `time=`, so no network.

**Cause:** User 2 (client) is not on the hotspot, so it cannot reach anything on it.

**Fix:** User 2 (client) joins the hotspot again and pings again.

Windows:
```
Reply from 10.189.202.110: bytes=32 time=3ms TTL=64
```
Mac:
```
64 bytes from 10.189.202.110: icmp_seq=0 ttl=64 time=2.7 ms
```
- `ping` works like a sonar: it sends a small beep and waits for the echo.
- Why ping the phone and not User 1's computer? If User 1 runs Windows, it blocks ping by default, so it does not reply even when it works. A Mac replies.

---

## 7. Does the server reply? (`curl`)

Two breaks, two different symptoms.

**Break A:** User 2 (client) asks for a file that is not there.

**User 2 (client) says:** "The webpage opens, but it says *404 File not found*."

**Run:** User 2 (client).

Windows:
```powershell
curl.exe http://<User 1's IP address>:8000/nofile.txt
```
Mac:
```bash
curl http://<User 1's IP address>:8000/nofile.txt
```

**Output:** `Error code: 404`.

**Cause:** the server replies, but the file is not there.

**Fix:** ask for `hello.txt`.

**Break B (User 1 on Windows):** User 1 (server) stops the server and starts it on port 8001.

Windows:
```powershell
python -m http.server 8001
```
Then User 1 opens a **second** PowerShell as Administrator (right-click PowerShell → *Run as administrator*) and blocks port 8001 in the firewall:
```powershell
New-NetFirewallRule -DisplayName "lab block 8001" -Direction Inbound -Protocol TCP -LocalPort 8001 -Action Block
```
- Why not click Cancel on a pop-up? In step 1 you allowed Python, and Windows allows it on every port. So no pop-up comes for port 8001.
- If User 1 has a Mac, swap roles for this break: the Mac firewall is off by default, so there is nothing to block.

**User 2 (client) says:** "Your webpage on port 8001 loads forever and never opens."

**Run:** User 2 (client). `-m 10` makes curl stop after 10 seconds.

Windows:
```powershell
curl.exe -m 10 http://<User 1's IP address>:8001/hello.txt
```
Mac:
```bash
curl -m 10 http://<User 1's IP address>:8001/hello.txt
```

**Output:**
```
curl: (28) Connection timed out after 10006 milliseconds
```

**Cause:** the firewall on User 1's computer drops the request without a reply.

**Fix:** User 1 (server) removes the block, in the Administrator PowerShell:
```powershell
Remove-NetFirewallRule -DisplayName "lab block 8001"
```
User 2 (client) runs curl again: `hello.txt` arrives. Then User 1 presses Ctrl + C and starts the server on port 8000 again (step 1).

Compare the two failures:
- **User 1 on a Mac:** a stopped server fails at once ("Could not connect"). A firewall makes curl wait.
- **User 1 on Windows:** both make curl wait, because the Windows firewall also drops requests to a stopped server. So run step 5 on User 1 to tell them apart.

---

## 8. Does the name resolve to an IP address? (`nslookup`)

**Break it:** User 1 (server) tells User 2 to open `google.cmo` (a typo: `.cmo`, not `.com`).

**User 2 (client) says:** "That website does not open. My browser says *server IP address could not be found*."

**Run:** User 2 (client).

Windows and Mac:
```
nslookup google.cmo
```

**Output:**

Windows:
```
*** ... can't find google.cmo: Non-existent domain
```
Mac:
```
** server can't find google.cmo: NXDOMAIN
```
Both mean: no such name.

**Cause:** no IP address exists for that name. DNS, the internet's phone book, has no entry for it.

**Fix:** `nslookup google.com` gives an address such as `142.251.223.238`. The number changes with place and time. Your browser connects to that number, not to the name.

---

## 9. Where does my request stop? (`tracert`)

**Break it:** the phone owner turns off mobile data, but keeps the hotspot on.

**User 2 (client) says:** "Your webpage opens, but google.com does not."

**Run:** User 2 (client). Trace to `8.8.8.8`, Google's DNS server: an IP address, because without the internet the name google.com does not resolve either (step 8). `5` stops it after 5 stops.

Windows:
```powershell
tracert -h 5 8.8.8.8
```
Mac:
```bash
traceroute -m 5 8.8.8.8
```

**Output:**

Windows:
```
  1     3 ms     2 ms     3 ms  10.189.202.110      ← the phone
  2     *        *        *     Request timed out.  ← nothing after the phone
```
Mac:
```
 1  10.189.202.110 (10.189.202.110)  3.1 ms  2.2 ms  2.5 ms
 2  * * *
```
- Each line is one stop. The three times are three tries.

**Cause:** User 2's computer reaches the phone, but the phone cannot reach the internet.

**Fix:** turn mobile data on. Run it again: the list goes stop by stop toward 8.8.8.8.

---

Windows: type `curl.exe`, not `curl`; in PowerShell, `curl` is a different command.
