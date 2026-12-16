# Basics of networking and virtualization (CSE3091)

Goal: start a web server on your laptop, read its file from your phone, chat with a friend, then see why a program built on one system does not run on another.

Windows: use **PowerShell**. Mac: use **Terminal**.

## Prerequisite

Install Python.

Windows:
```powershell
winget install -e --id Python.Python.3.14
```
Then close PowerShell and open a new window.

Mac: Python is already there. Use `python3` wherever this page says `python`.

---

## Part 1. Your own laptop

**1. Make a folder and go into it.**

Windows and Mac:
```
mkdir mypage
cd mypage
```

**2. Make a small text file with your name and register number.**

Windows:
```powershell
Set-Content hello.txt "Hello from Your Name, 21XXX0000"
```
Mac:
```bash
echo "Hello from Your Name, 21XXX0000" > hello.txt
```

**3. Start a web server on port 8000.** It keeps running and waits for visitors.

Windows:
```powershell
python -m http.server 8000
```
Mac:
```bash
python3 -m http.server 8000
```
- `http` is a folder that comes with Python, and `server` is a file in it (`server.py`). `-m http.server` runs that file: a small web server.
- `8000` is the **port**: the door number where the server waits.
- Windows asks "Allow access?": tick **both** boxes (Private and Public) and click **Allow**. This is the **firewall**.

**4. Open it on the same laptop.** In the browser, go to:
```
http://localhost:8000
```
You see a list of the files in your folder: `hello.txt`. Click it to read it. `localhost` means "this same laptop".
Look at the server window: it prints one line for every visit.

**5. Find your laptop's IP address.** Open a **second** window. `ipconfig` shows this laptop's network addresses.

Windows:
```powershell
ipconfig
```
Find **Wireless LAN adapter Wi-Fi** and its **IPv4 Address**, for example `10.189.202.129`.

Mac:
```bash
ipconfig getifaddr en0
```

---

## Part 2. Open it from your phone

1. Turn on your phone's hotspot. Connect your laptop to it.
2. Find your laptop's IP address again (step 5): it is a new address on the hotspot.
3. In the phone's browser, type in the address bar:
```
http://<your laptop's IP address>:8000
```
4. Tap `hello.txt` and read your message.

The server window shows your phone's IP address. `200` means "here it is". `404` means "no such file".

To stop the server, press **Ctrl + C** in its window. Reload the page on the phone: it no longer opens, because nobody waits at the door.

---

## Part 3. Chat with a friend

Both laptops join **one** hotspot. Both of you get the chat program. `curl` asks a server for a file; `-O` saves it in your folder.

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```

**User 1 (server)** waits at port 9000:
```
python chat.py
```
**User 2 (client)** connects to User 1's IP address:
```
python chat.py <User 1's IP address>
```
User 2 types first, then you take turns. Allow the firewall pop-up on User 1's laptop. To stop, press **Ctrl + C**.

The server waits at a port, the client connects to an IP and a port, and then both send and receive. Open `chat.py` to read how: it is about 30 lines.

---

## Part 4. Five networking commands

The five commands DevOps and MLOps engineers use most to check a network. Keep your server from Part 1 running for command 5.

| # | Windows | Mac | What it tells you |
|---|---|---|---|
| 1 | `ping google.com` | `ping -c 4 google.com` | Is that machine reachable, and how many milliseconds a reply takes |
| 2 | `nslookup google.com` | `nslookup google.com` | The IP address behind a name (DNS: the internet's phone book) |
| 3 | `curl.exe -I https://www.google.com` | `curl -I https://www.google.com` | The server's reply header: `200 OK` means "here it is" |
| 4 | `tracert google.com` | `traceroute google.com` | Every router a message passes on the way. The first one is your phone |
| 5 | `netstat -an \| findstr 8000` | `netstat -an \| grep 8000` | Which port is open and waiting (`LISTENING`): your server's door |

On Windows, type `curl.exe`, not `curl`: in PowerShell, `curl` is a different command.

---

## Part 5. A program from another system

Get a small program. It was compiled on **Linux**.

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/hello-linux
.\hello-linux
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/hello-linux
chmod +x hello-linux
./hello-linux
```
It does not run. The file is fine, but it was built for Linux, and your laptop runs Windows or macOS.
A program needs the system it was built for underneath it. Your teacher now runs it in a **virtual machine** and in a **container**.
