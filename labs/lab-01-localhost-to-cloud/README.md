# Lab 1 · From localhost to the cloud: web hosting, reverse proxy and database under load

[← All labs](../../README.md)

You start with a web page that opens only on your own PC. To your computer, it calls itself *localhost*. To let other people see it, you run the page through a *web server*, a program that hands pages to anyone who asks. But your PC sits inside the campus private network, so you rent a machine in the *cloud*, a computer in someone else's data center. Keeping your page online there, around the clock, is *web hosting*, and nginx is the server that does it.

Next, your page needs a "Book a seat" button that really works. A separate program, the application, handles bookings. nginx passes booking requests to it: that's a *reverse proxy*, a front door that forwards each request to the right program behind it. To make bookings survive a restart, the application saves them in a *database*, a store on disk built for many records.

Finally, you put your site *under load*: a script sends 1,000 simulated fans at the same moment, the way a real 10:00 ticket sale does. You watch it fail in two ways. Pages slow to a crawl, and some seats get sold twice.

**The sale:** *Sabrina Carpenter Live in Nashville*, 5,000 seats, the presale opens at 10:00 AM (Central). Then the presale link goes viral on social media.

**You need:** a lab PC (Linux). Copy every command exactly; you never write code. Every step ends with a ✅ check: do not go on until you see it.

---

## Before you start

Skip this if you did it on the [front page](../../README.md). Otherwise, open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs ~/cse3091-labs
echo 'export PATH=~/cse3091-labs/bin:$PATH' >> ~/.bashrc && source ~/.bashrc
docker run --rm hello-world
bash ~/cse3091-labs/bin/lab-pull &
```
> 🍎 Mac: open a terminal with `Cmd`+`Space`, "Terminal"; in line 2, write `~/.zshrc` for `~/.bashrc` (both times)

✅ `Hello from Docker!` appears. The last line downloads the lab's software in the background while you do Steps 1–2. If `hello-world` fails, call your teacher.

## Step 1 · A page on your own PC

```bash
mkdir -p ~/lab1 && cd ~/lab1
echo '<h1>Sabrina Carpenter Live in Nashville</h1><p>Tickets open at 10:00 AM</p>' > index.html
xdg-open index.html
```
> 🍎 Mac: `open index.html`

✅ Your page opens in the browser. The address starts with `file://`: the browser read a file straight off this PC's disk.

Now ask your neighbor to type that same address on **their** PC.

**Problem:** It fails on their PC. The file is only on your disk, and no program hands it out. To be seen by others, a page needs a **server**.

## Step 2 · Your first web server

```bash
python3 -m http.server 8000
```
Open **http://localhost:8000** in your browser. Find your PC's address in a second terminal:
```bash
hostname -I
```
> 🍎 Mac: `ipconfig getifaddr en0`

Your address is the first number, for example `10.30.12.45`. Ask your neighbor to open `http://<your address>:8000` on their PC.

✅ Your page opens on your neighbor's PC. Each visit prints one line in your terminal, for example `"GET / HTTP/1.1" 200`: the browser asked for `/`, and the server answered `200` (OK). The server listens on *port* 8000, a numbered door on the machine.

**Problem:** This works only inside the campus network. Your address starts with `10.` (or `172.`/`192.168.`), a *private* address: nobody outside the campus can reach it, and the page dies when you switch off the PC. You need a machine that is always on and that the internet can reach: you **rent one from the cloud**.

Stop the server: `Ctrl`+`C`.

## Step 3 · Rent a computer in the cloud

Today, the cloud is **Floci**, a free program that simulates Amazon Web Services (AWS) on your own PC. You use the same `aws` commands as on real AWS. Each machine you rent is a real Linux machine (Floci runs it as a container on your PC). Real AWS would give it a public internet address; Floci gives it doors (ports) on your lab PC instead.

**3a. Open your cloud account.** Start Floci, then check that it answers:
```bash
docker run -d --name floci -u root -p 4566:4566 -v /var/run/docker.sock:/var/run/docker.sock \
  -e FLOCI_SERVICES_EC2_SOCAT_IMAGE=alpine/socat:1.8.1.3 public.ecr.aws/floci/floci:2.6.0
aws sts get-caller-identity
```
✅ You see `"Account": "000000000000"`: your (simulated) AWS account. The first `aws` command takes about 30 seconds, because it downloads the AWS command line.

Open the **AWS console** in the browser: **http://localhost:4566/_floci/ui**. Keep this tab open.

**3b. Make a key and a firewall.** A *key pair* lets you log in without a password: AWS keeps the lock, you keep the key file. A *security group* is the machine's firewall: it lists the doors that may open.
```bash
cd ~/lab1
aws ec2 create-key-pair --key-name lab1-key --query KeyMaterial --output text > lab1-key.pem
chmod 600 lab1-key.pem
SG=$(aws ec2 create-security-group --group-name lab1-web --description "Lab 1 web server" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0
```
✅ Each `authorize` command prints `"Return": true`. Port 22 is for SSH (remote login), port 80 is for the web.

**3c. Rent the machine.** An EC2 *instance* is one rented computer. You choose its operating system (the *AMI*, here Ubuntu 24.04) and its size (*t3.small*: 2 CPUs, 2 GB of memory).
```bash
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small \
  --key-name lab1-key --security-group-ids $SG \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-web}]' \
  --query 'Instances[0].InstanceId' --output text
```
It prints your instance ID, for example `i-0a1b2c3d4e5f67890`. In the console tab, open **Compute** (EC2): your machine `lab1-web` is in the list. Wait about 90 seconds, then:
```bash
lab-ports
```
✅ `lab-ports` shows an `SSH` line, for example `ssh -i <your key>.pem -p 2200 root@localhost`, and `port 80: http://localhost:30000`. Write down both numbers. If it says `not ready yet`, wait 20 seconds and run it again. (The rest of this sheet uses 2200 and 30000; use your own numbers if they differ.)

**3d. Upload your site and log in.**
```bash
scp -P 2200 -i lab1-key.pem -r ~/cse3091-labs/labs/lab-01-localhost-to-cloud root@localhost:lab1
ssh -i lab1-key.pem -p 2200 root@localhost
```
Type `yes` at the question about the host's fingerprint. Your prompt changes to `root@…`: you are now **inside the rented machine**. Run the same server as in Step 2, but on port 80:
```bash
apt-get update -qq && apt-get install -y -qq python3 > /dev/null
cd ~/lab1/site && python3 -m http.server 80
```
Open **http://\<your address\>:30000** in your browser (your PC address from Step 2). Ask your neighbor to open the same link.

✅ The concert page, served by the rented machine. Your lab PC's door 30000 leads to the machine's door 80.

Now close this terminal window (the ✕ at the top), and refresh the page.

**Problem:** The page is gone. The Python server was a program tied to your SSH session, and it died with the window. You need a proper web server that runs in the background all the time: **nginx**.

## Step 4 · nginx, a real web server

Open a new terminal, log in again and install nginx:
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
apt-get install -y -qq nginx > /dev/null && service nginx start
```
✅ Refresh the page: "Welcome to nginx!". nginx listens on port 80, the standard web port.

Now put the concert page in its place, with your name on it:
```bash
bash ~/lab1/put-site.sh "Your Name" YOURREGNO
```
✅ Refresh: your concert page, with your name. **Close this terminal and refresh again: the page stays up.** nginx is a *service*: it runs in the background, not inside your window.

Open a new terminal, log in, and watch nginx work live:
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
tail -f /var/log/nginx/access.log
```
Ask your neighbor to open your page (or scan its QR code with a phone on the campus Wi-Fi). ✅ Each visit adds one line: the time, the file asked for, and the answer (`200`). (Every line shows the same sender address: Floci's port forwarder, which carries each visit from your PC's door 30000 to the machine.) This log is what *hosting* is: a program that answers requests, all day.

**Problem:** Type your name on the page and click **Book a seat**. It fails, and the log shows `404` for `POST /api/book`. nginx can only hand out files that already exist. A booking needs a program that **thinks and remembers**. Press `Ctrl`+`C` to stop the log.

## Step 5 · The booking application, behind a reverse proxy

Still inside the rented machine:
```bash
bash ~/lab1/start-app.sh memory
```
This starts the booking application (Python FastAPI) on port 8000, inside the machine. It also changes nginx's settings: nginx still serves the files, but it **forwards** every request for `/api/...` to the application. nginx is now a *reverse proxy*. Read the settings: `cat /etc/nginx/sites-enabled/default`.

✅ The script prints `Booking app running in memory mode`. Refresh your page: it shows **5,000** seats left. Book a seat: the count drops. Ask your neighbor to book on your page too.

Now restart the application (a real company does this at every update or crash):
```bash
bash ~/lab1/start-app.sh memory
```
**Problem:** Refresh: back to 5,000. **Every booking is gone.** The application kept the bookings in its *memory* (RAM), and the operating system wipes that memory when the program stops. Bookings must go to disk: into a **database**.

## Step 6 · A database: bookings that survive

```bash
bash ~/lab1/start-app.sh database
```
Now the application saves every booking in **SQLite**, a database that is one file on disk (`~/seats.db`).

Book 2–3 seats on your page. Restart the application (run the same command again) and refresh.

✅ **The bookings are still there.** Look inside the database yourself:
```bash
sqlite3 ~/seats.db "SELECT * FROM bookings;"
```
Each row is one booking: number, seat, name, time. That language is SQL, the language of databases.

You now have a real booking system on one rented machine: **page → nginx → application → database**.

**The question:** It works for you and a few friends. What happens at 10:00 AM, when thousands click at once?

## Step 7 · The crowd arrives

*Locust* is a load-testing tool: it runs thousands of simulated fans. Each fan opens the page, looks for a Fan Pit seat and clicks **Book**. Open a new terminal **on the lab PC** (not inside the rented machine) and start the crowd, with your port from Step 3c:
```bash
bash ~/cse3091-labs/labs/lab-01-localhost-to-cloud/crowd.sh 30000
```
Open **http://localhost:8089**: Locust's live dashboard. In another terminal on the lab PC, watch your machine's CPU live:
```bash
docker stats $(docker ps -q --filter name=floci-aws-ec2-i)
```
(Floci runs your rented machine as a container, so `docker stats` shows its load. 200 % means both of its 2 CPUs are busy.)

In Locust, set **Number of users = 10**, **Ramp up = 2**, and click **Start**. Open the **Charts** tab. After 30 seconds, click **Edit** and raise the crowd:

| Crowd | When | Requests/s | 95%ile response time (ms) | Failures (%) |
|---|---|---|---|---|
| 10 fans | a normal morning | | | |
| 100 fans (ramp 10) | 10:00 AM, the sale opens | | | |
| 1,000 fans (ramp 100) | ⚡ "The presale link goes viral!" | | | |

✅ Three lines on the charts tell the story:
- **Requests per second**: how much work the site gets through. At some point it **stops rising**, however many fans you add.
- **Response time (95th percentile)**: how long the slowest 5 % of fans wait. It climbs from milliseconds to **seconds**.
- **Failures**: open the **Failures** tab. You see `Database error: database is locked` (SQLite saves only one booking at a time, so the others wait in line until they give up) and timeouts (fans who waited more than 5 seconds).

**Problem:** One machine has a ceiling. Write down the crowd size where the 95%ile response time first went above 1 second: that is your **breaking point**. Click **Stop** in Locust, then press `Ctrl`+`C` in its terminal and in the `docker stats` terminal.

## Step 8 · The worse problem: seats sold twice

Inside the rented machine:
```bash
bash ~/lab1/check-double.sh
```
✅ A list of seats sold to two, three or more fans. Under the rush, two fans checked the same seat at the same moment, both saw "free", and the application saved both bookings. In a real sale that means angry fans at the gate, refunds and headlines.

**Problem:** The crowd broke two different things:
1. **Speed**: slow pages and errors. More machines that share the work fix it (Scale it, Labs 4–5).
2. **Correctness**: the same seat sold twice. Locking the seat before selling it fixes it (Lab 3).

## Step 9 · The business maths

Use your breaking point from Step 7.

1. 50,000 fans arrive at 10:00. How many machines like yours do you need? *50,000 ÷ your breaking point = ___ machines.*
2. **Buy them:** a server costs about $2,500, so ___ machines × $2,500 = $___. They sit idle 364 days a year.
3. **Rent them:** a 2-vCPU cloud machine like yours costs about $0.02 an hour (AWS US East (N. Virginia), t3.small, on-demand). For a 2-hour sale: ___ machines × 2 h × $0.02 = $___. You give them back when the sale ends.

✅ Your two totals differ by a factor of thousands. That gap is why ticket sites rent: they pay for the rush only while it lasts (*elasticity*, from Monday's lecture).

## ⚡ Stretch (optional): a machine that builds itself

In Steps 3–4 you typed every install by hand. Real AWS can run a script at the machine's first boot: *UserData*. On the lab PC:
```bash
cd ~/lab1
printf '#!/bin/bash\nuntil command -v sshd >/dev/null; do sleep 2; done\napt-get update -qq && apt-get install -y -qq nginx\necho "<h1>Built by UserData</h1>" > /var/www/html/index.html\nservice nginx start\n' > boot.sh
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small --key-name lab1-key \
  --security-group-ids $(aws ec2 describe-security-groups --group-names lab1-web --query 'SecurityGroups[0].GroupId' --output text) \
  --user-data "$(cat boot.sh)" --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-auto}]' \
  --query 'Instances[0].InstanceId' --output text
```
Wait 2 minutes, run `lab-ports`, and open the new machine's port 80 link. ✅ "Built by UserData", and you never logged in. Question: what would you change in `boot.sh` to set up the whole booking site? Lab 2 answers it in a better way.

## Submit

Through the form your teacher shares, send:
1. A screenshot of your Locust **Charts** at 1,000 fans.
2. Your table from Step 7, your breaking point and your Step 9 answers.
3. The output of `check-double.sh`.
4. In 2–3 lines: what broke first, and why?

## Before you leave

If Lab 2 comes next, keep everything running. Otherwise, on the lab PC, give the machines back and stop Floci:
```bash
cd ~/lab1
aws ec2 terminate-instances --instance-ids $(aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text)
docker rm -f floci floci-aws-ui
```

## Stuck?

| You see | Do this |
|---|---|
| `docker: permission denied` | Your account cannot use Docker: call your teacher |
| `docker: Conflict. The container name "/floci" is already in use` | Floci already runs: go on with the next command |
| `Could not connect to the endpoint URL` | Floci is not running: run the `docker run … floci` command of Step 3a again |
| `lab-ports` says `not ready yet` for more than 3 minutes | The machine cannot download its software: `docker logs floci 2>&1 \| tail`, and call your teacher |
| `ssh: Connection refused` or `Connection closed` | The machine is still starting: wait 30 s, run `lab-ports`, try again |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED` | A new machine got an old port number: `ssh-keygen -R "[localhost]:2200"` (your port), then log in again |
| Page does not open on your neighbor's PC | Use your PC address (`hostname -I`), not `localhost`. Your neighbor's `localhost` is their own PC |
| `502 Bad Gateway` after Step 5 | The application is not running: run `start-app.sh` again and read `cat ~/app.log` |
| nginx does not start in Step 4 | The Python server of Step 3 still holds port 80: `pkill -f http.server`, then `service nginx start` |
| Page shows "—" for seats | Normal before Step 5. After Step 5: hard-refresh (`Ctrl`+`Shift`+`R`) |
| Want to start the sale again from zero | Inside the machine: `bash ~/lab1/reset.sh`, then `bash ~/lab1/start-app.sh database` |

> 🍎 Mac: for `hostname -I`, run `ipconfig getifaddr en0`; hard-refresh is `Cmd`+`Shift`+`R`
