# Networking basics (CSE3091)

Goal: start a web server on your laptop and read its file from your phone and from a friend's laptop.
You will see a **process**, a **port**, an **IP address**, a **firewall** and a **request and reply**.

All commands are for **Windows PowerShell**. Mac users: see the note at the end.

## Prerequisite

Install Python:
```powershell
winget install -e --id Python.Python.3.14
```
Then close PowerShell and open a new window.

---

## Part 1. Five commands

**1. Make a folder and go into it.**
```powershell
mkdir mypage
cd mypage
```

**2. Make a small text file with your name and register number.**
```powershell
Set-Content hello.txt "Hello from Your Name, 21XXX0000"
```

**3. Start a web server on port 8000.** It keeps running and waits for visitors.
```powershell
python -m http.server 8000
```
- `python` runs Python. `-m http.server` runs the small web server that comes with Python.
- `8000` is the **port**: the door number where the server waits.
- If Windows asks "Allow access?", tick **both** boxes (Private and Public) and click **Allow**. This is the **firewall**.

**4. Open it on the same laptop.** In the browser, go to:
```
http://localhost:8000
```
You see a list of the files in your folder: `hello.txt`. Click it to read it. `localhost` means "this same laptop".
Look at the server window: it prints one line for every visit.

**5. Find your laptop's IP address.** Open a **second** PowerShell window and run:
```powershell
ipconfig
```
Find **Wireless LAN adapter Wi-Fi** and its **IPv4 Address**, for example `10.189.202.129`.

---

## Part 2. Open it from another device

**From your phone:** connect your laptop to your phone's hotspot. Then, in the phone's browser, open:
```
http://<your IPv4 address>:8000
```
Click `hello.txt`. Or open `http://<your IPv4 address>:8000/hello.txt` directly.

**From a friend:** all laptops in the group join **one** hotspot. Open your friend's address the same way.

In the server window you see the visitor's IP address. `200` means "here it is". `404` means "no such file".

To stop the server, press **Ctrl + C** in its window. Reload the page: it no longer opens, because nobody waits at the door.

---

## Part 3. Chat with a friend

Two laptops on **one** hotspot. Get the chat program (both of you):
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```
**Friend A (server)** waits for a friend at port 9000:
```powershell
python chat.py
```
**Friend B (client)** connects to A's IP address:
```powershell
python chat.py <A's IPv4 address>
```
B types first, then you take turns. Allow the firewall pop-up on A's laptop. To stop, press **Ctrl + C**.

The server waits at a port, the client connects to an IP and a port, and then both send and receive. Open `chat.py` to read how: it is about 30 lines.

---

## Extra (if there is time)

| # | Command | What it shows |
|---|---|---|
| 6 | `netstat -ano \| findstr 8000` | The process that holds port 8000 (`LISTENING`) |
| 7 | `python -m http.server 8000` (a second time, while the first runs) | One port, one program: it fails |
| 8 | `nslookup google.com` | DNS: the name google.com becomes an IP address |
| 9 | `curl.exe -I https://www.google.com` | Google's reply header: `200 OK`, like your server's |
| 10 | `python -m http.server 8000 --bind 127.0.0.1` | Only this laptop can open it now; your phone cannot |

Type `curl.exe`, not `curl`: in PowerShell, `curl` is a different command.

---

## If it does not work

| Problem | Fix |
|---|---|
| "Python was not found" or the Microsoft Store opens | Do the Prerequisite above, then open a new PowerShell window |
| The phone or friend cannot open the page | Windows marks a new hotspot as a **Public** network. Allow Python on Public networks, or set the hotspot to Private: Settings → Network & internet → Wi-Fi → (hotspot) → **Private network** |
| `Address already in use` | Another server holds port 8000. Close it, or use 8001 |
| You used `localhost` on the phone | `localhost` means the phone itself. Use the laptop's IPv4 address |

**Mac:** use `python3` instead of `python`, `echo "Hello from ..." > hello.txt` instead of `Set-Content`, and `ipconfig getifaddr en0` instead of `ipconfig`.
