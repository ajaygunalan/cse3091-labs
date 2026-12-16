# Basic Networking for MLOps, CloudOps and DevOps

Goal: run a web server on your laptop, reach it from your phone, chat with a friend, and find out why a webpage does not open, with the five network commands engineers use most.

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

Press **Ctrl + C** in the server window to stop it. Reload on the phone: it no longer opens, because no server listens on port 8000.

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

**The problem:** User 2 (client) types User 1's address, but the webpage does not open. Why? Each of the next steps checks one possible cause.

**Set up:** you both join **one** hotspot. User 1 (server) starts the server from step 1.
- User 1 (server): its laptop listens on port 8000 for requests.
- User 2 (client): its laptop sends a request for the webpage.

**Who runs what:**
- Step 5, User 1 (server): is my server listening on port 8000?
- Step 6, User 2 (client): can I reach the network at all?
- Step 7, User 2 (client): does User 1's server reply?
- Steps 8 and 9, either user: does a name resolve to an IP address, and which route does a request take?

---

## 5. Is my server listening on its port? (`netstat`)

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
- User 1 (server) runs this on its own laptop. It shows only that laptop's ports.
- `netstat` = *network status*: which ports on your laptop are open.
- `0.0.0.0:8000 ... LISTENING`: a program listens on port 8000, on every address of this laptop. On a Mac, the line names the program: Python.
- Lines with `TIME_WAIT` are finished visits. Ignore them.
- Break it: stop the server (Ctrl + C) and run the command again. Nothing prints: no server listens on port 8000, so nobody can open your webpage.

---

## 6. Can I reach another machine? (`ping`)

**User 2 (client)** pings the phone: its address is the **Default Gateway** from step 2. `ping` checks the **machine**: can User 2 reach it at all? Step 7 checks the **program** on it.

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
- Break it: turn off the hotspot and ping again. You see `Request timed out`: no network, so no webpage.

---

## 7. Does the server reply to a request? (`curl`)

**User 2 (client)** asks User 1's server for its file, the way a browser does. `ping` can work while this fails: the machine is reachable, but its server is stopped.

Windows:
```powershell
curl.exe http://<User 1's IP address>:8000/hello.txt
```
Mac:
```bash
curl http://<User 1's IP address>:8000/hello.txt
```
You see:
```
Hello from Your Name, 21XXX0000
```
- `curl` = *see URL*: it asks a web address and prints the reply. A browser does the same, then draws the webpage.
- With `-O`, curl saves the reply as a file. That is how you downloaded `chat.py` in step 4.

Break it, three ways. Each failure looks different and points to a different cause:
- **No such file:** ask for `/nofile.txt`. The reply contains `Error code: 404`. The server answered, but the file is not there.
- **Server stopped:** User 1 (server) presses Ctrl + C. User 2 (client) runs curl again:
  ```
  curl: (7) Failed to connect to 10.189.202.129:8000 after 2125 ms: Could not connect to server
  ```
  The laptop is there, but no server listens on port 8000. User 1 starts the server again.
- **Firewall:** User 1 (server) starts the server on a port the firewall has not allowed, `python -m http.server 8001`, and clicks **Cancel** on the pop-up. User 2 asks `:8001` and adds `-m 10` (give up after 10 seconds):
  ```
  curl.exe -m 10 http://<User 1's IP address>:8001/hello.txt
  curl: (28) Connection timed out after 10006 milliseconds
  ```
  No answer at all: the firewall drops the request silently. Compare: "Could not connect" (server stopped) comes back at once; a firewall makes you wait.

---

## 8. Does the name resolve to an IP address? (`nslookup`)

Now the webpage is on a real website, google.com. Two more causes: the name (step 8) and the route (step 9).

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

## 9. Which route does my request take? (`tracert`)

Your request to google.com does not jump there in one go. It passes from router to router, like a parcel from post office to post office. `tracert` (*trace route*) lists every stop on the way **from your laptop to google.com**.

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
 1    3 ms   10.189.202.110        ← stop 1: your phone (the gateway)
 2   20 ms   192.168.124.131       ← stop 2: your mobile company's router
 3    * * *                        ← a router that did not say its name (normal)
 4   14 ms   203.132.138.29        ← more routers on the way
 5   15 ms   116.119.161.147
 6   19 ms   142.251.222.206       ← google.com: arrived
```
- Each line is one stop. The IP address is that router's address.
- The milliseconds are how long that stop took to answer your laptop. Farther stops usually take longer.
- Break it: turn off the phone's mobile data and run it again. It stops after line 1: your laptop reaches the phone, but the phone cannot reach the internet.

Windows: type `curl.exe`, not `curl`; in PowerShell, `curl` is a different command.
