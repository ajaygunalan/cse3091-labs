# Networking basics (CSE3091)

Goal: start a web server on your laptop, read its file from your phone, then chat with a friend.
You will see a **process**, a **port**, an **IP address**, a **firewall** and a **request and reply**.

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
- `-m http.server` runs the small web server that comes with Python.
- `8000` is the **port**: the door number where the server waits.
- Windows asks "Allow access?": tick **both** boxes (Private and Public) and click **Allow**. This is the **firewall**.

**4. Open it on the same laptop.** In the browser, go to:
```
http://localhost:8000
```
You see a list of the files in your folder: `hello.txt`. Click it to read it. `localhost` means "this same laptop".
Look at the server window: it prints one line for every visit.

**5. Find your laptop's IP address.** Open a **second** window.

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

Both laptops join **one** hotspot. Both of you get the chat program:

Windows:
```powershell
curl.exe -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```
Mac:
```bash
curl -O https://raw.githubusercontent.com/ajaygunalan/cse3091-labs/main/labs/networking-basics/chat.py
```

**Friend A (server)** waits for a friend at port 9000:
```
python chat.py
```
**Friend B (client)** connects to A's IP address:
```
python chat.py <A's IP address>
```
B types first, then you take turns. Allow the firewall pop-up on A's laptop. To stop, press **Ctrl + C**.

The server waits at a port, the client connects to an IP and a port, and then both send and receive. Open `chat.py` to read how: it is about 30 lines.
