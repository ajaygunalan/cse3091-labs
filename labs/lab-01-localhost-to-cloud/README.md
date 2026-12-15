# Lab 1 · From localhost to the cloud: web hosting, reverse proxy and database under load

[← All labs](../../README.md)

Your web page opens only on your own PC, which calls itself *localhost*. A *web server* is a program that gives the page to anyone who asks. You rent an always-on computer in the *cloud* and serve the page from it. That is *web hosting*.

Next, you make the "Book a seat" button work. A separate program, the application, books the seats. nginx forwards each booking request to it: nginx is now a *reverse proxy*. A *database* keeps the bookings on disk.

Last, you put the site *under load*: 1,000 pretend fans click at the same moment. The pages get slow, and some seats are sold twice.

**The sale:** *Sabrina Carpenter Live in Nashville*, 5,000 seats. The presale opens at 10:00 AM (Central). Then the presale link goes viral.

**You need:** a lab PC (Linux). Copy each command exactly. Do not go to the next step until you see the check.

---

## Before you start

Skip this if you did it on the [front page](../../README.md). Open a terminal (`Ctrl`+`Alt`+`T`) and paste:
```bash
git clone https://github.com/ajaygunalan/cse3091-labs ~/cse3091-labs
echo 'export PATH=~/cse3091-labs/bin:$PATH' >> ~/.bashrc && source ~/.bashrc
docker run --rm hello-world
bash ~/cse3091-labs/bin/lab-pull &
```
> 🍎 Mac: open a terminal with `Cmd`+`Space`, "Terminal"; in line 2, write `~/.zshrc` for `~/.bashrc` (both times)

Check: you see `Hello from Docker!`. If not, call your teacher.

## Step 1 · A page on your own PC

Make a page and open it.
```bash
mkdir -p ~/lab1 && cd ~/lab1
echo '<h1>Sabrina Carpenter Live in Nashville</h1><p>Tickets open at 10:00 AM</p>' > index.html
xdg-open index.html
```
> 🍎 Mac: `open index.html`

Check: the page opens. The address starts with `file://`.

**Problem →** Your neighbor types the same address on their PC. It fails: the file is only on your disk. You need a **server**.

## Step 2 · Your first web server

Start a web server, then find your PC's address in a second terminal.
```bash
python3 -m http.server 8000
```
```bash
hostname -I
```
> 🍎 Mac: `ipconfig getifaddr en0`

The server prints `Serving HTTP on 0.0.0.0 port 8000`: it waits for visitors. Your address is the first number from `hostname -I`, for example `10.30.12.45`. Your neighbor opens `http://<your address>:8000`.

Check: the page opens on your neighbor's PC. Each visit prints a line like `"GET / HTTP/1.1" 200` (200 = OK).

**Problem →** It works only on the campus network, and only while your PC is on. You need an always-on computer: **rent one in the cloud**. Stop the server: `Ctrl`+`C`.

## Step 3 · Rent a computer in the cloud

Your page needs a computer that is always on. You rent one in the cloud and serve your page from it.

**3a. Start the cloud.** Run Floci, a pretend AWS on your PC, and check that it answers.
```bash
docker run -d --name floci -u root -p 4566:4566 -v /var/run/docker.sock:/var/run/docker.sock \
  -e FLOCI_SERVICES_EC2_SOCAT_IMAGE=alpine/socat:1.8.1.3 public.ecr.aws/floci/floci:2.6.0
aws sts get-caller-identity
```
The `docker run` line prints a long code, such as `3f9c1e…`. It is the ID of your Floci container: Floci started.

Check: after about 30 seconds you see `"Account": "000000000000"`. This is your pretend AWS account: the cloud is ready.
- `aws` says "Connection was closed"? Wait 5 seconds and run it again. Floci is still starting.
- `docker run` says the name "floci" is in use? Run `docker rm -f floci` first.

The AWS console is at **http://localhost:4566/_floci/ui**.

**3b. Get a key and a firewall.** The key logs you in. The firewall opens two doors: 22 (login) and 80 (web).
```bash
cd ~/lab1
aws ec2 create-key-pair --key-name lab1-key --query KeyMaterial --output text > lab1-key.pem
chmod 600 lab1-key.pem
SG=$(aws ec2 create-security-group --group-name lab1-web --description "Lab 1 web server" --query GroupId --output text)
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 22 --cidr 0.0.0.0/0
aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 80 --cidr 0.0.0.0/0
```
The first four lines print nothing: the key goes into the file `lab1-key.pem`, and the firewall ID goes into `$SG`.

Check: each `authorize` command prints `"Return": true` and its door (`"FromPort": 22`, then `80`). The door is open.

**3c. Rent the computer.** Rent one Ubuntu machine, then write down its login door and web door.
```bash
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small \
  --key-name lab1-key --security-group-ids $SG \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-web}]' \
  --query 'Instances[0].InstanceId' --output text
```
You see one code that starts with `i-`. It is the ID of your rented machine.

Wait about 90 seconds, then:
```bash
lab-ports
```
Check: you see lines like these:
```text
i-0a1b2c3d4e5f
   SSH  : ssh -i <your key>.pem -p 2200 root@localhost
   port 80: http://localhost:30000
```
2200 is your login door. 30000 is your web door. Write down both numbers. This sheet uses 2200 and 30000: use your own numbers.

`not ready yet`? Wait 20 seconds and run `lab-ports` again.

**3d. Put your page on it.** Copy the page up, log in, and start the server.
```bash
scp -P 2200 -i lab1-key.pem -r ~/cse3091-labs/labs/lab-01-localhost-to-cloud root@localhost:lab1
ssh -i lab1-key.pem -p 2200 root@localhost
```
`scp` prints nothing. Type `yes` if `ssh` asks. Your prompt changes to `root@…`: you are on the rented machine.
```bash
apt-get update -qq && apt-get install -y -qq python3 > /dev/null
cd ~/lab1/site && python3 -m http.server 80
```
The server prints `Serving HTTP on 0.0.0.0 port 80`. It waits for visitors.

Check: the concert page opens at **http://localhost:30000**. Your neighbor opens `http://<your address>:30000`.

**Problem →** Close the login window (✕) and refresh. The page is gone: the server died with the window. You need **nginx**, a server that keeps running in the background.

## Step 4 · nginx, a real web server

Open a new terminal, log in again and start nginx.
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
apt-get install -y -qq nginx > /dev/null && service nginx start
```
Check: refresh the page. You see "Welcome to nginx!".

Put the concert page in its place, with your name:
```bash
bash ~/lab1/put-site.sh "Your Name" YOURREGNO
```
The script prints `✅ Your concert page is now in /var/www/html`.

Check: refresh. You see your concert page with your name. Close the terminal and refresh again: the page stays up.

Open a new terminal, log in, and watch the visits live:
```bash
cd ~/lab1 && ssh -i lab1-key.pem -p 2200 root@localhost
tail -f /var/log/nginx/access.log
```
Check: your neighbor opens your page. Each visit adds one line with `200`.

**Problem →** Type your name and click **Book a seat**. It fails: the log shows `404` for `POST /api/book`. nginx only gives out files. A booking needs a **program**. Stop the log: `Ctrl`+`C`.

## Step 5 · The booking application, behind a reverse proxy

Start the booking application. nginx now forwards each booking request to the application, which books the seat. The application keeps the bookings in memory.
```bash
bash ~/lab1/start-app.sh memory
```
To see the forwarding rule: `cat /etc/nginx/sites-enabled/default`.

Check: the script prints `Booking app running in memory mode`. Refresh: **5,000** seats left. Book a seat: the count drops.

Restart the application (companies do this at each update or crash):
```bash
bash ~/lab1/start-app.sh memory
```
**Problem →** Refresh: back to 5,000. All bookings are gone, because memory is wiped when a program stops. You need a **database**.

## Step 6 · A database: bookings that survive

Start the application with a database. It saves each booking in SQLite, one file on disk (`~/seats.db`).
```bash
bash ~/lab1/start-app.sh database
```
Book 2–3 seats. Run the same command again to restart, and refresh.

Check: the bookings are still there. Look inside the database:
```bash
sqlite3 ~/seats.db "SELECT * FROM bookings;"
```
Each row is one booking: number, seat, name, time.

You now have **page → nginx → application → database** on one rented machine.

**Problem →** It works for a few friends. What happens at 10:00 AM, when thousands click at once?

## Step 7 · The crowd arrives

Start a pretend crowd with Locust. Open a new terminal **on the lab PC** (not on the rented machine). Use your web door from Step 3c.
```bash
bash ~/cse3091-labs/labs/lab-01-localhost-to-cloud/crowd.sh 30000
```
Open **http://localhost:8089** (the Locust dashboard). In another lab PC terminal, watch the machine's CPU (200 % = both CPUs busy):
```bash
docker stats $(docker ps -q --filter name=floci-aws-ec2-i)
```
In Locust, set **Number of users = 10**, **Ramp up = 2**, and click **Start**. Open the **Charts** tab. After 30 seconds, click **Edit** and raise the crowd:

| Crowd | When | Requests/s | 95%ile response time (ms) | Failures (%) |
|---|---|---|---|---|
| 10 fans | a normal morning | | | |
| 100 fans (ramp 10) | 10:00 AM, the sale opens | | | |
| 1,000 fans (ramp 100) | ⚡ "The presale link goes viral!" | | | |

Check:
- **Requests/s** stops rising.
- **95%ile response time** climbs to seconds.
- The **Failures** tab shows `database is locked` and timeouts.

**Problem →** One machine has a limit. Your **breaking point** is the crowd where the 95%ile time first goes above 1 second. Write it down. Click **Stop**, then `Ctrl`+`C` in both terminals.

## Step 8 · The worse problem: seats sold twice

On the rented machine:
```bash
bash ~/lab1/check-double.sh
```
Check: you see seats sold to two or more fans. Two fans saw the same seat "free" at the same moment, and both got it.

**Problem →** The crowd broke two things:
1. **Speed**: more machines fix it (Labs 4–5).
2. **Correctness**: locking the seat fixes it (Lab 3).

## Step 9 · The business maths

Use your breaking point from Step 7.

1. 50,000 fans arrive at 10:00. *50,000 ÷ your breaking point = ___ machines.*
2. **Buy:** ___ machines × $2,500 = $___. They sit idle 364 days a year.
3. **Rent** (AWS US East, t3.small, $0.02 an hour), 2-hour sale: ___ machines × 2 h × $0.02 = $___.

Check: the totals differ by thousands of times. You pay for the rush only while it lasts: *elasticity*.

## ⚡ Stretch (optional): a machine that builds itself

A start-up script (*UserData*) installs everything at the first boot. On the lab PC:
```bash
cd ~/lab1
printf '#!/bin/bash\nuntil command -v sshd >/dev/null; do sleep 2; done\napt-get update -qq && apt-get install -y -qq nginx\necho "<h1>Built by UserData</h1>" > /var/www/html/index.html\nservice nginx start\n' > boot.sh
aws ec2 run-instances --image-id ami-ubuntu2404-amd64 --instance-type t3.small --key-name lab1-key \
  --security-group-ids $(aws ec2 describe-security-groups --group-names lab1-web --query 'SecurityGroups[0].GroupId' --output text) \
  --user-data "$(cat boot.sh)" --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=lab1-auto}]' \
  --query 'Instances[0].InstanceId' --output text
```
Wait 2 minutes, run `lab-ports`, and open the new port 80 link. Check: "Built by UserData". Question: what would you add to `boot.sh` for the full booking site?

## Submit

Through your teacher's form, send:
1. A screenshot of the Locust **Charts** at 1,000 fans.
2. Your Step 7 table, breaking point and Step 9 answers.
3. The output of `check-double.sh`.
4. In 2–3 lines: what broke first, and why?

## Before you leave

If Lab 2 is next, keep everything running. If not, on the lab PC:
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
