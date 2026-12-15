# Lab 1 · From localhost to the cloud: web hosting, reverse proxy and database under load

[← All labs](../../README.md)

Your web page opens only on your own PC, which calls itself *localhost*. A *web server* is a program that gives the page to anyone who asks. You rent an always-on computer in the *cloud* and serve the page from it. That is *web hosting*.

Next, you make the "Book a seat" button work. A separate program, the application, books the seats. nginx forwards each booking request to it: nginx is now a *reverse proxy*. A *database* keeps the bookings on disk.

Last, you put the site *under load*: 1,000 pretend fans click at the same moment. The pages get slow, and some seats are sold twice.

**The sale:** *Sabrina Carpenter Live in Nashville*, 5,000 seats. The presale opens at 10:00 AM (Central). Then the presale link goes viral.

**You need:** a lab PC (Linux). Copy each command exactly. Do not go to the next step until you see the check.

---

## Before you start

You need the lab files and Docker on your PC. Skip this if you did it on the [front page](../../README.md).

Open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs ~/cse3091-labs
echo 'export PATH=~/cse3091-labs/bin:$PATH' >> ~/.bashrc && source ~/.bashrc
docker run --rm hello-world
bash ~/cse3091-labs/bin/lab-pull &
```
> 🍎 Mac: open a terminal with `Cmd`+`Space`, "Terminal"; in line 2, write `~/.zshrc` for `~/.bashrc` (both times)

- `git clone` copies the lab files to `~/cse3091-labs`.
- Line 2 lets you type the lab commands (`aws`, `lab-ports`) from any folder.
- `docker run --rm hello-world` tests Docker.
- `lab-pull &` downloads the lab images in the background.

Check: you see `Hello from Docker!`. Docker works. If not, call your teacher.

## Step 1 · localhost: a page on your own PC

Every website starts as a file. You make the concert page on your own PC and open it in your browser.

```bash
mkdir -p ~/lab1 && cd ~/lab1
echo '<h1>Sabrina Carpenter Live in Nashville</h1><p>Tickets open at 10:00 AM</p>' > index.html
xdg-open index.html
```
> 🍎 Mac: `open index.html`

- `mkdir -p ~/lab1 && cd ~/lab1` makes a folder and goes into it.
- `echo '…' > index.html` writes the page into the file `index.html`.
- `xdg-open` opens the file in your browser.

Check: the page opens. The address starts with `file://`: the browser reads it from your disk.

**Problem →** Your neighbor types the same address on their PC. It fails: the file is only on your disk. You need a **server**.

## Step 2 · A web server (Python http.server)

A web server waits for visitors and gives them the page. You start one on your PC, and your neighbor visits it.

Start the server:
```bash
python3 -m http.server 8000
```
It prints `Serving HTTP on 0.0.0.0 port 8000`. The server waits for visitors on port 8000 (a port is a numbered door on a machine; each program listens on its own number).

In a second terminal, find your PC's address:
```bash
hostname -I
```
> 🍎 Mac: `ipconfig getifaddr en0`

Your address is the first number, for example `10.30.12.45`. Your neighbor opens `http://<your address>:8000`.

Check: the page opens on your neighbor's PC. The server prints a line like `"GET / HTTP/1.1" 200` for each visit. `GET /` = "give me the page". `200` = OK.

**Problem →** It works only on the campus network, and only while your PC is on. You need an always-on computer: **rent one in the cloud**. Stop the server: `Ctrl`+`C`.

## Step 3 · Cloud hosting on EC2: rent a computer in the cloud

Your PC cannot stay on for every user. So you rent a computer from a cloud company, AWS. In this lab, Floci plays AWS on your own PC, so it costs nothing.

### 3a · Start the cloud (Floci, a simulated AWS)

First, start Floci. Then ask it "who am I?" to see that it answers.
```bash
docker run -d --name floci -u root -p 4566:4566 -v /var/run/docker.sock:/var/run/docker.sock \
  -e FLOCI_SERVICES_EC2_SOCAT_IMAGE=alpine/socat:1.8.1.3 public.ecr.aws/floci/floci:2.6.0
aws sts get-caller-identity
```
- `docker run -d` starts Floci in the background. `-p 4566:4566` opens its door 4566 on your PC.
- `aws sts get-caller-identity` asks the cloud which account you use.

You see:
- A long code, such as `3f9c1e…`. It is the ID of the Floci container: Floci started.
- After about 30 seconds, `"Account": "000000000000"`. It is your pretend AWS account.

Check: you see `"Account": "000000000000"`. The cloud is ready.
- `aws` says "Connection was closed"? Floci is still starting. Wait 5 seconds and run it again.
- `docker run` says the name "floci" is in use? Run `docker rm -f floci` first.

You can also look at the AWS console: **http://localhost:4566/_floci/ui**.

### 3b · Key pair and security group (login key and firewall)

The cloud answers. Now you need a way in, and a guard at the door. The key logs you in. The firewall (security group) opens only two doors:
- port 22, the login door (SSH: you type commands on the machine from your PC).
- port 80, the web door (HTTP: browsers ask for your page here).
```bash
cd ~/lab1
aws ec2 create-key-pair --key-name lab1-key --query KeyMaterial --output text > lab1-key.pem
chmod 600 lab1-key.pem
SG=$(aws ec2 create-security-group --group-name lab1-web --description "Lab 1 web server" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0
```
- `create-key-pair … --query KeyMaterial --output text > lab1-key.pem` makes a key and saves its private half in the file `lab1-key.pem`.
- `chmod 600` lets only you read the key. `ssh` refuses a key that others can read.
- `SG=$(…)` makes the firewall and keeps its ID in `$SG` for the next lines.
- `authorize-security-group-ingress … --port 22` opens one door. `--cidr 0.0.0.0/0` = from anywhere.

The first four lines print nothing. Each `authorize` line prints:
- `"Return": true` = the door is open.
- `"FromPort": 22` (then `80`) = which door: 22 for login, 80 for the web.
- `"CidrIpv4": "0.0.0.0/0"` = anyone may knock.
- `"GroupId": "sg-…"` = your firewall's ID.

Check: both `authorize` lines print `"Return": true`.

### 3c · Launch an EC2 instance (rent the machine)

You have a key and a firewall. Now rent one Ubuntu machine that uses them. Floci then gives you two doors on your PC that lead to it.
```bash
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small \
  --key-name lab1-key --security-group-ids $SG \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-web}]' \
  --query 'Instances[0].InstanceId' --output text
```
- `--image-id ami-ubuntu2404-amd64` = the machine runs Ubuntu 24.04.
- `--instance-type t3.small` = a small machine: 2 CPUs, 2 GB memory.
- `--key-name` and `--security-group-ids` = use your key and your firewall.
- `--tag-specifications … Value=lab1-web` gives the machine the name `lab1-web`.

You see one code that starts with `i-`. It is the ID of your rented machine (instance).

Wait about 90 seconds while it starts. Then ask for its doors:
```bash
lab-ports
```
You see lines like these:
```text
i-0a1b2c3d4e5f
   SSH  : ssh -i <your key>.pem -p 2200 root@localhost
   port 80: http://localhost:30000
```
- `-p 2200` = your login door. It leads to door 22 on the machine.
- `http://localhost:30000` = your web door. It leads to door 80 on the machine.

Check: you see both doors. Write down both numbers. This sheet uses 2200 and 30000: use your own numbers.

`not ready yet`? Wait 20 seconds and run `lab-ports` again.

> 🍎 Mac (Apple chip): the machine runs through an emulator, so it takes 2–4 minutes to start.

### 3d · Upload with scp, log in with SSH

The machine is on, but it is empty. Copy the lab files up, log in through the login door, and start the same server as in Step 2.
```bash
scp -P 2200 -i lab1-key.pem -r ~/cse3091-labs/labs/lab-01-localhost-to-cloud root@localhost:lab1
ssh -i lab1-key.pem -p 2200 root@localhost
```
- `scp` copies files to the machine. `-P 2200` = login door, `-i lab1-key.pem` = your key, `-r` = the whole folder. It lands in `lab1` on the machine.
- `ssh` logs you in through the same door with the same key.

Type `yes` if `ssh` asks. Your prompt changes to `root@…`: you are on the rented machine. Now start the server:
```bash
apt-get update -qq && apt-get install -y -qq python3 > /dev/null
cd ~/lab1/site && python3 -m http.server 80
```
- `apt-get install … python3` installs Python on the machine. `-qq` and `> /dev/null` hide the long output.
- `python3 -m http.server 80` serves the page on door 80, the web door.

It prints `Serving HTTP on 0.0.0.0 port 80`. The server waits for visitors.

Check: the concert page opens at **http://localhost:30000**. Your neighbor opens `http://<your address>:30000`.

**Problem →** Close the login window (✕) and refresh. The page is gone: the server died with the window. You need **nginx**, a server that keeps running in the background.

## Step 4 · nginx, a real web server (runs in the background)

Real websites use a web server that runs in the background, such as nginx. It keeps running when you log out. It also writes a line in a log for each visit.

Open a new terminal, log in again and start nginx:
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
apt-get install -y -qq nginx > /dev/null && service nginx start
```
- `apt-get install … nginx` installs nginx.
- `service nginx start` starts it in the background, on door 80.

Check: refresh the page. You see "Welcome to nginx!": nginx answers now.

Now put the concert page in its place, with your name:
```bash
bash ~/lab1/put-site.sh "Your Name" YOURREGNO
```
It prints `✅ Your concert page is now in /var/www/html`. That folder holds the files nginx gives out.

Check: refresh. You see your concert page with your name. Close the terminal and refresh again: the page stays up.

Last, watch the visits live. Open a new terminal and log in:
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
tail -f /var/log/nginx/access.log
```
`tail -f` shows the end of the log and keeps adding new lines.

Check: your neighbor opens your page. Each visit adds one line with `200` (OK).

**Problem →** Type your name and click **Book a seat**. It fails: the log shows `404` (not found) for `POST /api/book`. nginx only gives out files. A booking needs a **program**. Stop the log: `Ctrl`+`C`.

## Step 5 · The booking application, behind a reverse proxy

A booking needs a program that picks a free seat and writes your name on it. That is the booking application. nginx still gives out the page, and it forwards each booking request to the application. nginx is now a *reverse proxy*.

Start the application. For now it keeps the bookings in memory.
```bash
bash ~/lab1/start-app.sh memory
```
The script starts the application and gives nginx the forwarding rule. It prints:
- `✅ Booking app running in memory mode` = the application answers through nginx.
- `"left":5000` = 5,000 seats are free.

To see the forwarding rule: `cat /etc/nginx/sites-enabled/default`. The `location /api/` part sends bookings to the application.

Check: refresh the page. You see **5,000** seats left. Book a seat: the count drops.

Now restart the application. Companies do this at each update or crash.
```bash
bash ~/lab1/start-app.sh memory
```
**Problem →** Refresh: back to 5,000. All bookings are gone, because memory is wiped when a program stops. You need a **database**.

## Step 6 · SQLite database: bookings that survive

A database saves data on disk, so it survives a restart. You use SQLite: the whole database is one file, `~/seats.db`.

Start the application with the database:
```bash
bash ~/lab1/start-app.sh database
```
It prints `✅ Booking app running in database mode`.

Book 2–3 seats. Then run the same command again to restart the application, and refresh.

Check: the bookings are still there. Now look inside the database:
```bash
sqlite3 ~/seats.db "SELECT * FROM bookings;"
```
`SELECT * FROM bookings` = "show every row of the bookings table". Each row is one booking, such as `1|P-0001|Your Name|10:02:15.123`: number, seat, name, time.

You now have **page → nginx → application → database** on one rented machine.

**Problem →** It works for a few friends. What happens at 10:00 AM, when thousands click at once?

## Step 7 · Load test with Locust: the crowd arrives

You cannot call 1,000 friends. Locust is a program that plays a crowd of pretend fans. They all open the page and book seats at the same time.

Open a new terminal **on the lab PC** (not on the rented machine). Start the crowd. Use your web door from Step 3c.
```bash
bash ~/cse3091-labs/labs/lab-01-localhost-to-cloud/crowd.sh 30000
```
It prints `The crowd attacks http://localhost:30000`. Open **http://localhost:8089**: this is the Locust dashboard.

In another lab PC terminal, watch the machine's CPU:
```bash
docker stats $(docker ps -q --filter name=floci-aws-ec2-i)
```
`docker stats` shows the machine's CPU and memory live. `CPU %` near 200 % = both CPUs are busy.

In Locust, set **Number of users = 10** and **Ramp up = 2**, then click **Start**. Open the **Charts** tab. After 30 seconds, click **Edit** and raise the crowd. Fill in the table:

| Crowd | When | Requests/s | 95%ile response time (ms) | Failures (%) |
|---|---|---|---|---|
| 10 fans | a normal morning | | | |
| 100 fans (ramp 10) | 10:00 AM, the sale opens | | | |
| 1,000 fans (ramp 100) | ⚡ "The presale link goes viral!" | | | |

- **Requests/s** = how many requests the machine answers each second.
- **95%ile response time** = 95 of each 100 fans wait less than this.
- **Failures** = requests that got an error.

Check:
- **Requests/s** stops rising.
- **95%ile response time** climbs to seconds.
- The **Failures** tab shows `database is locked` and timeouts.

**Problem →** One machine has a limit. Your **breaking point** is the crowd where the 95%ile time first goes above 1 second. Write it down. Click **Stop**, then `Ctrl`+`C` in both terminals.

## Step 8 · Race condition: seats sold twice

Slow pages are bad. Wrong bookings are worse. Ask the database if it sold a seat to two fans.

On the rented machine:
```bash
bash ~/lab1/check-double.sh
```
It prints three answers:
- `Total bookings` = how many bookings the crowd made.
- `Seats sold more than once` = each line is a seat and how many fans got it, such as `P-0001|3`.
- `How many seats were sold twice or more` = the number of seats with this problem.

Check: you see seats sold to two or more fans. Two fans saw the same seat "free" at the same moment, and both got it.

**Problem →** The crowd broke two things:
1. **Speed**: more machines fix it (Labs 4–5).
2. **Correctness**: locking the seat fixes it (Lab 3).

## Step 9 · Elasticity: buy or rent?

How many machines do you need, and should you buy them or rent them? Use your breaking point from Step 7.

1. 50,000 fans arrive at 10:00. *50,000 ÷ your breaking point = ___ machines.*
2. **Buy:** ___ machines × $2,500 = $___. They sit idle 364 days a year.
3. **Rent** (AWS US East, t3.small, $0.02 an hour), 2-hour sale: ___ machines × 2 h × $0.02 = $___.

Check: the totals differ by thousands of times. You pay for the rush only while it lasts: *elasticity*.

## ⚡ Stretch (optional): a machine that builds itself

In Step 3 you set up the machine by hand. A start-up script (*UserData*) can do it for you at the first boot. On the lab PC:
```bash
cd ~/lab1
printf '#!/bin/bash\nuntil command -v sshd >/dev/null; do sleep 2; done\napt-get update -qq && apt-get install -y -qq nginx\necho "<h1>Built by UserData</h1>" > /var/www/html/index.html\npkill -f TCP-LISTEN:80,\nservice nginx start\n' > boot.sh
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small --key-name lab1-key \
  --security-group-ids $(aws ec2 describe-security-groups --group-names lab1-web --query 'SecurityGroups[0].GroupId' --output text) \
  --user-data "$(cat boot.sh)" --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-auto}]' \
  --query 'Instances[0].InstanceId' --output text
```
- `printf … > boot.sh` writes the start-up script: install nginx, write a page, start nginx.
- `pkill -f TCP-LISTEN:80,` stops a Floci helper that holds door 80 on a Mac, so nginx can start there.
- `--user-data "$(cat boot.sh)"` gives the script to the new machine.

Wait 2 minutes, run `lab-ports`, and open the new port 80 link. Check: "Built by UserData". Question: what would you add to `boot.sh` for the full booking site?

## Submit

Through your teacher's form, send:
1. A screenshot of the Locust **Charts** at 1,000 fans.
2. Your Step 7 table, breaking point and Step 9 answers.
3. The output of `check-double.sh`.
4. In 2–3 lines: what broke first, and why?

## Before you leave

If Lab 2 is next, keep everything running. If not, stop the rented machines and Floci. On the lab PC:
```bash
cd ~/lab1
aws ec2 terminate-instances --instance-ids $(aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text)
docker rm -f floci floci-aws-ui
```

## Stuck?

| You see | Do this |
|---|---|
| `docker: permission denied` | Call your teacher |
| `The container name "/floci" is already in use` | Run `docker rm -f floci`, then the Step 3a commands again |
| `Connection was closed` from `aws` | Floci is still starting: wait 5 seconds, run it again |
| `Could not connect to the endpoint URL` | Floci is not running: run the Step 3a commands again |
| `lab-ports` says `not ready yet` for more than 3 minutes | Run `docker logs floci 2>&1 \| tail` and call your teacher |
| `ssh: Connection refused` or `Connection closed` | The machine is still starting: wait 30 s, run `lab-ports`, try again |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED` | Run `ssh-keygen -R "[localhost]:2200"` (your port), then log in again |
| Page does not open on your neighbor's PC | Use your PC address (`hostname -I`), not `localhost` |
| `502 Bad Gateway` after Step 5 | Run `start-app.sh` again and read `cat ~/app.log` |
| nginx does not start in Step 4 | Run `pkill -f http.server`, then `service nginx start` |
| Page shows "—" for seats | Normal before Step 5. After Step 5: hard-refresh (`Ctrl`+`Shift`+`R`) |
| Start the sale again from zero | On the machine: `bash ~/lab1/reset.sh`, then `bash ~/lab1/start-app.sh database` |

> 🍎 Mac: for `hostname -I`, run `ipconfig getifaddr en0`; hard-refresh is `Cmd`+`Shift`+`R`
