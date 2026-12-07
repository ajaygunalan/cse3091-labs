# Lab 1 · From localhost to the cloud: web hosting, reverse proxy and database under load

[← All labs](../../README.md)

You start with a web page that opens only on your own PC. To your computer, it calls itself *localhost*. To let your phone see it, you run the page through a *web server*, a program that hands pages to anyone who asks. But your PC sits inside VIT's private network, so you rent a machine in the *cloud*, a computer in someone else's data centre with a public internet address. Keeping your page online there, around the clock, is *web hosting*, and nginx is the server that does it.

Next, your page needs a "Book a seat" button that really works. A separate program, the application, handles bookings. nginx passes booking requests to it: that's a *reverse proxy*, a front door that forwards each request to the right program behind it. To make bookings survive a restart, the application saves them in a *database*, a store on disk built for many records.

Finally, you put your site *under load*: a script sends 1,000 simulated fans at the same moment, the way a real 10:00 ticket sale does. You watch it fail in two ways. Pages slow to a crawl, and some seats get sold twice.

**The sale:** *Anirudh Live in Chennai*, 5,000 seats, tickets open at 10:00 AM. Then it is announced that Kavya Maran will join him on stage.

**You need:** a lab PC, your phone, and a GitHub account (free: sign up at github.com with any email).

Every step has the same shape: **▶ Do** → **👀 See** → **⚠️ Problem** (which the next step fixes). Copy every command exactly; you never write code.

---

## Step 1 · A page on your own PC

**▶ Do.** On the lab PC, open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
mkdir -p ~/lab1 && cd ~/lab1
echo '<h1>Anirudh Live in Chennai</h1><p>Tickets open at 10:00 AM</p>' > index.html
xdg-open index.html
```
**👀 See.** Your page opens in the browser. Look at the address bar: it starts with `file://`, which means the browser read a file straight off this PC's disk.

Now type that same address into your phone's browser.

**⚠️ Problem.** The phone can't open it. The file lives only on this PC's disk, and no program is handing it out to anyone else. To be seen by others, a page needs a **server**.

## Step 2 · Your first web server

**▶ Do.** In the same terminal:
```bash
python3 -m http.server 8000
```
Open **http://localhost:8000** in the browser on the PC.

**👀 See.** Your page again, but now it came through a server: a program listening on *port* 8000 (a numbered door on the machine). The terminal prints one line for each request, e.g. `"GET / HTTP/1.1" 200`: the browser asked for `/`, and the server answered `200` (OK).

Now find the PC's address with `hostname -I` (in a second terminal) and try `http://<that address>:8000` on your phone.

**⚠️ Problem.** It most likely fails. And even when it works on campus, nobody outside VIT can reach it, because the PC sits inside VIT's private network with no public internet address. You need a machine with a public address: you **rent one from the cloud**.

Stop the server: `Ctrl`+`C`.

## Step 3 · Rent a computer in the cloud

**▶ Do.** In Firefox, open a private window (`Ctrl`+`Shift`+`P`), sign in to **github.com**, and click:

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/ajaygunalan/cse3091-labs?quickstart=1)

Then click **Create codespace**. It takes 2–3 minutes. A *Codespace* is a Linux machine that GitHub rents you on Microsoft's cloud (Azure), free for about 60 hours a month. When VS Code appears in the browser, use the **Terminal** at the bottom:
```bash
cd labs/lab-01-localhost-to-cloud/site
python3 -m http.server 8000
```
Open the **Ports** tab (next to Terminal). Right-click port **8000** → **Port Visibility** → **Public**. Then copy the link in the *Forwarded Address* column and open it on your phone.

**👀 See.** The concert page on your phone, from a machine in a data centre. This is your first page on the internet.

Now close the terminal (the 🗑 bin icon on the terminal panel) and refresh the page on your phone.

**⚠️ Problem.** It's gone. The Python server was just a program tied to your terminal window, and it died with the window. You need a proper web server that runs in the background all the time: **nginx**.

## Step 4 · nginx, a real web server

**▶ Do.** Open a new terminal (**Terminal → New Terminal**) and install nginx:
```bash
sudo apt-get update && sudo apt-get install -y nginx
sudo service nginx start
```
In the **Ports** tab, make port **80** Public and open its link.

**👀 See.** "Welcome to nginx!": nginx is listening on port 80, the standard web port. Now put the concert page in its place, with your name on it:
```bash
bash labs/lab-01-localhost-to-cloud/put-site.sh "Your Name" YOURREGNO
```
Refresh: it's your concert page. **Close this terminal and refresh again: the page stays up.** nginx is a *service*, so it runs in the background, not inside your window.

Open a new terminal and watch nginx work live:
```bash
sudo tail -f /var/log/nginx/access.log
```
Ask a friend to scan the QR code on your page with their phone. Each visit appears as one line: their address, the file they asked for, and the answer (`200`). This log is what *hosting* is: a program answering requests, all day.

**⚠️ Problem.** Type your name on the page and click **Book a seat**. It fails, and the log shows a `404` for `POST /api/book`. nginx can only hand out files that already exist. A booking needs a program that **thinks and remembers**. Press `Ctrl`+`C` to stop watching the log.

## Step 5 · The booking application, behind a reverse proxy

**▶ Do.**
```bash
bash labs/lab-01-localhost-to-cloud/start-app.sh memory
```
This starts the booking application (Python FastAPI) on port 8000, inside the machine. It also changes nginx's settings: files are still served by nginx, but every request to `/api/...` is **forwarded** to the application. nginx is now a *reverse proxy*. (Read the settings: `cat /etc/nginx/sites-enabled/default`.)

**👀 See.** Refresh your page. The seat count shows **5,000**. Book a seat: ✅ and the count drops. Book a few more and ask friends to book on yours.

Now restart the application (in a real company this happens with every update or crash):
```bash
bash labs/lab-01-localhost-to-cloud/start-app.sh memory
```
**⚠️ Problem.** Refresh: back to 5,000. **Every booking is gone.** The application kept bookings in its *memory* (RAM), which is wiped when the program stops. Bookings must be saved to disk: in a **database**.

## Step 6 · A database: bookings that survive

**▶ Do.**
```bash
bash labs/lab-01-localhost-to-cloud/start-app.sh database
```
Now every booking is saved in **SQLite**, a database that is a single file on disk (`~/seats.db`).

**👀 See.** Book 2–3 seats, restart the application (run the same command again) and refresh: **the bookings are still there.** Look inside the database yourself:
```bash
sqlite3 ~/seats.db "SELECT * FROM bookings;"
```
Each row is one booking: number, seat, name, time. That's SQL, the language databases speak.

You now have a real booking system on one rented machine: **page → nginx → application → database**.

**⚠️ The question.** It works for you and a few friends. What happens at 10:00 AM, when thousands click at once?

## Step 7 · The crowd arrives

**▶ Do.** Start the crowd. *Locust* is a load-testing tool: it runs thousands of simulated fans, each one opening the page, looking for a Fan Pit seat and clicking Book.
```bash
bash labs/lab-01-localhost-to-cloud/crowd.sh
```
In the **Ports** tab, open port **8089** in the browser: Locust's live dashboard. Open a **second terminal** and run `htop`: the machine's CPU and memory, live.

In Locust, set **Number of users = 10**, **Ramp up = 2**, and click **Start**. Open the **Charts** tab. Then raise the crowd with **Edit**:

| Crowd | When | Write down: requests/s, 95%ile response time (ms), failures (%) |
|---|---|---|
| 10 fans | a normal morning | |
| 100 fans | 10:00 AM, the sale opens | |
| 1,000 fans | ⚡ "Kavya joins Anirudh on stage!" | |

**👀 See.** Three lines on the charts tell the story:
- **Requests per second**: how much work the site gets through. At some point it **stops rising**, no matter how many fans you add.
- **Response time (95th percentile)**: how long the slowest 5 % of fans wait. It climbs from milliseconds to **seconds**.
- **Failures**: open the **Failures** tab. You'll see `Database error: database is locked` (SQLite saves only one booking at a time, so the others wait in line until they give up) and timeouts (fans who waited more than 5 seconds).

In `htop`, the CPU bars sit near 100 %.

**⚠️ Problem.** One machine has a ceiling. Write down the crowd size where response time first went above 1 second: that's your **breaking point**. Click **Stop** in Locust, then `Ctrl`+`C` in its terminal.

## Step 8 · The worse problem: seats sold twice

**▶ Do.**
```bash
bash labs/lab-01-localhost-to-cloud/check-double.sh
```
**👀 See.** A list of seats sold to two, three or more fans. Under the rush, two fans checked the same seat at the same moment, both saw "free", and both bookings were saved. In a real sale that's angry fans at the gate, refunds and headlines.

**⚠️ Problem.** The crowd broke two different things:
1. **Speed**: slow pages and errors. Fixed by more machines sharing the work (Scale it, Labs 4–5).
2. **Correctness**: the same seat sold twice. Fixed by locking the seat before selling it (Lab 3).

## Step 9 · The business maths

Use your breaking point from Step 7.

1. 50,000 fans arrive at 10:00. How many machines like yours do you need? *50,000 ÷ your breaking point = ___ machines.*
2. **Buy them:** a server costs about ₹2 lakh, so ___ machines × ₹2 lakh = ₹___. They sit idle 364 days a year.
3. **Rent them:** a similar 2-vCPU cloud machine costs about ₹4 an hour (AWS Mumbai, t3.medium, on-demand). For a 2-hour sale: ___ machines × 2 h × ₹4 = ₹___. You hand them back when the sale ends.

That gap is why ticket sites rent: pay for the rush only while it lasts (*elasticity*, from Monday's lecture).

## Submit

Through the form your teacher shares, send:
1. A screenshot of your Locust **Charts** at 1,000 fans.
2. Your table from Step 7, your breaking point and your Step 9 answers.
3. The output of `check-double.sh`.
4. In 2–3 lines: what broke first, and why?

## Before you leave

1. Bottom-left **Codespaces** menu → **Stop Current Codespace** (saves your free hours).
2. Close the private Firefox window.

## Stuck?

| You see | Do this |
|---|---|
| Phone shows a GitHub sign-in page | The port is still Private: Ports tab → right-click → Port Visibility → Public |
| `502 Bad Gateway` after Step 5 | The application isn't running: run `start-app.sh` again and read `cat ~/app.log` |
| Page shows "—" for seats | Normal before Step 5. After Step 5: hard-refresh (`Ctrl`+`Shift`+`R`) |
| Codespace says "you are offline" on VIT WiFi | Tell your teacher (the campus firewall); use your phone's hotspot meanwhile |
| Want to start the sale again from zero | `bash labs/lab-01-localhost-to-cloud/reset.sh`, then `start-app.sh database` |
