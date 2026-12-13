# Lab 5 · The 10:00:00 rush

Lab 4 showed Summer Nights selling out in under 2 minutes, with most fans arriving in the first second. In the November 2022 Taylor Swift presale, Ticketmaster buckled at exactly that moment. Can one copy of Ticket Rush survive 500 fans tapping *Grab a seat* at once, without selling any seat twice? You will find out with a load test, fix the double-selling bug, then add copies behind a load balancer.

## Aim
Load-test one copy of the app and record its speed, errors and **seats sold twice**. Fix the seat claim so no seat can be sold twice. Then run three copies behind an nginx load balancer, repeat the test, and compare.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 7 pp. 227–264 (cloud types, connected clouds, broker, appliances, deployment strategy).
- *Solutions Architect's Handbook*, 3rd ed.: Ch 2 pp. 31–45 and Ch 6 pp. 199–203 (load balancer, auto-scaling).
- Free: Alex Xu, "Scale From Zero To Millions Of Users" (ByteByteGo).

## Before you start: an honest note
In a real cloud, each copy of the app would run on its own machine. Here all copies share your one Codespace. To make the effect visible, `docker-compose.yml` caps **each** copy at half a CPU (`cpus: 0.5`). So one copy is a small server, and three copies are three small servers. The load tester also runs on the same machine, so treat your numbers as a demonstration, not a benchmark.

## The bug you will see
Open `app/main.py` and find `claim_naive` and `claim_safe`.
- **Naive:** read a free seat → check the fan's queue token → write "held by me". Between the read and the write, other requests read the **same** free seat. Every one of them is told "it's yours".
- **Safe:** one statement, `UPDATE … WHERE id = (SELECT … FOR UPDATE SKIP LOCKED)`. The first request locks the seat row; every other request **skips** it and takes the next free seat.

`CLAIM_MODE=naive` switches the app to the buggy version.

## Procedure

**Core:** everyone does these steps; they are graded. Finished early? Go on to **⚡ Stretch** at the end (optional, not needed for marks).

### Step 1 · Stop everything from Labs 2–4
```bash
docker compose --profile bi down
```
✅ Checkpoint: you should now see `Removed` for app, db and metabase. Your data stays on its volume.

### Step 2 · Start the naive app behind the load balancer, with one copy
```bash
CLAIM_MODE=naive docker compose -f docker-compose.yml --profile lb up -d --scale app=1
```
📖 A load balancer (a traffic director) spreads visitors across copies.

✅ Checkpoint: you should now see `Container ticket-rush-nginx-1 Started` and one `app` container.

> Why `-f docker-compose.yml`? It skips `docker-compose.override.yml`, which pins the app to port 8000. Three copies cannot share one port, so in this lab only nginx is published, on port **8080**.

### Step 3 · Check the app answers through nginx
```bash
curl -s localhost:8080/health
```
✅ Checkpoint: you should now see `{"status":"ok","served_by":"…","claim_mode":"naive",…}`. Open port **8080** in the Ports tab too: the seat map loads.

### Step 4 · Run the rush against the naive copy
```bash
docker compose -f docker-compose.yml exec app python db.py reset && k6 run load/rush.js
```
📖 k6 (a load tester) plays hundreds of virtual users: here 500 fans who all arrive in 2 seconds, and 50 bot scripts among them.

✅ Checkpoint: after about 40 seconds you should now see a summary. Find and write down:
- `http_req_duration` → **p(95)**
- `http_req_failed` → the **%**
- `http_reqs` → the **/s** value
- the line `claim_mode=naive  seats sold=…  orders=…  seats sold twice=…`

📖 p95 latency: 95% of requests were faster than this time.

> Expect a red ✗ next to `seats_sold_twice`: **more orders than seats**. Hundreds of fans paid for a seat someone else also paid for. "Sold out" (409) and "limit reached" (429) replies do not count as failures: they are honest answers.

### Step 5 · See the double sale in the database
```bash
docker compose -f docker-compose.yml exec db psql -U rush -d rush -c "SELECT seat_id, COUNT(*) AS times_sold, STRING_AGG(buyer, ', ') AS buyers FROM orders GROUP BY seat_id HAVING COUNT(*) > 1 ORDER BY times_sold DESC LIMIT 5;"
```
📖 A race condition: two requests read, then both write, and the last write wins.

✅ Checkpoint: you should now see seats sold 2, 3 or more times, each to different fans.

### Step 6 · Fix it: switch to the safe claim and rerun on one copy
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=1
docker compose -f docker-compose.yml exec app python db.py reset && k6 run load/rush.js
```
📖 Without `CLAIM_MODE=naive`, Compose recreates the app in its default `safe` mode. A row lock (`FOR UPDATE`) lets one request at a time change a seat.

✅ Checkpoint: the last line now says `claim_mode=safe  seats sold=500/500  orders=500  seats sold twice=0`, and `seats_sold_twice` has a green ✓. Write down the same numbers as in Step 4.

### Step 7 · Scale out to three copies
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=3
```
📖 Horizontal scaling (scaling out): add more copies, not a bigger machine.

✅ Checkpoint: you should now see `ticket-rush-app-2` and `ticket-rush-app-3` start. `docker compose -f docker-compose.yml ps` lists three `app` rows.

### Step 8 · Watch the load balancer rotate
```bash
for i in 1 2 3 4 5 6; do curl -s localhost:8080/health; echo; done
```
📖 Round robin: nginx hands each new request to the next copy.

✅ Checkpoint: you should now see three **different** `served_by` codes, repeating in turn. Reload the seat map a few times: the footer's "served by" changes too.

> Only one code? Wait 5 seconds (nginx re-reads the copy list every 5 s) and try again. Still one? Run `docker compose -f docker-compose.yml --profile lb restart nginx`.

### Step 9 · Run the rush against three copies
```bash
docker compose -f docker-compose.yml exec app python db.py reset && k6 run load/rush.js
```
✅ Checkpoint: after about 40 seconds, write down the same numbers. The p95 should be clearly lower, and still **0** seats sold twice: three copies share one database, and the row lock works across all of them.

### Step 10 · Shrink back after the rush
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=1
```
📖 Elasticity: grow for the rush, shrink after, pay for use.

✅ Checkpoint: you should now see two app containers `Removed`. Step 8's loop shows one code again.

### Step 11 · Clean up
```bash
docker compose -f docker-compose.yml --profile lb down
```
✅ Checkpoint: you should now see every container `Removed`. Stop your Codespace to save free hours.

## Output
Your before/after table:

| | Naive, 1 copy (Step 4) | Safe, 1 copy (Step 6) | Safe, 3 copies (Step 9) |
|---|---|---|---|
| p95 latency (ms) | | | |
| Failed requests (%) | | | |
| Requests per second | | | |
| Orders / seats sold | | | |
| Seats sold twice | | | |
| Thresholds passed? (✓/✗) | | | |

## Result
Answer in 1–3 lines each.
1. Adding copies made the app faster. Would adding copies have fixed the double sale in Step 4? Why not? (Hint: where does the seat's truth live?)
2. The fix lives in the app code. Name one guard the **database** itself could enforce so that even buggy code cannot sell a seat twice. (Hint: look at the `history.tickets` table in `data/load_sales.sql`.)
3. Was your speed fix **horizontal** or **vertical** scaling? Give one reason a cloud architect usually prefers horizontal (Handbook Ch 2 or Xu).
4. Your nginx is now a single point of failure: if it dies, the sale dies at 10:00:01. How do cloud load balancers (Handbook Ch 6) avoid that?
5. A sale is a spike you can see coming: you know it starts at 10:00:00. What would you tell an **auto-scaler** to do at 09:55, and what is the link to elasticity and Opex (Raj Ch 2)?
6. Suppose Ticket Rush ran in a **private cloud** but rented public-cloud copies only for the ten minutes of a big sale. What is this called in Raj Ch 7, and what role could a cloud broker play?
7. With three copies, how could Ticket Rush release a new version without stopping a sale? Name one **deployment strategy** (Raj Ch 7) and describe it in one line.

## Submit
Through the Google Form ([TODO: LA3 form link](https://forms.gle/TODO-LA3)):
- **screenshots** of the k6 summaries from Steps 4 and 9 (with the `seats sold twice` line), of Step 5's double-sold seats, and of Step 8's rotating `served_by` output, with your GitHub username visible;
- your before/after table and your answers to the Result questions.

Labs 5 and 6 are graded together as **LA3**.

## ⚡ Stretch (optional, for fast finishers; not needed for marks)
**S1 · More copies.** Scale to 5 with `docker compose -f docker-compose.yml --profile lb up -d --scale app=5`, then run the rush again (Step 9's command). Does p95 keep improving?
📖 Why it matters: each copy is capped at half a CPU and the machine has 2. Past about 4 copies you are sharing the same cores. Scaling out has a limit on one machine.

**S2 · Bigger copies instead.** Run `APP_CPUS=1 docker compose -f docker-compose.yml --profile lb up -d --scale app=2` and rerun the rush. Compare it with 3 copies at half a CPU.
📖 Why it matters: this is vertical against horizontal scaling, on the same total CPU.

**S3 · Watch the machine during the rush.** In a second terminal, run `docker stats` while the rush runs.
📖 Why it matters: you will see which copy is busy. Lab 6 turns this signal into automatic scaling.
