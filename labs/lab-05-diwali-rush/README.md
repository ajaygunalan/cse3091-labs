# Lab 5 · Diwali rush

Lab 4 showed the owner that orders jump five-fold in Diwali week. Can one copy of the shop survive that? You will find out with 500 fake shoppers, then fix it by adding copies behind a load balancer.

## Aim
Load-test one copy of the shop and record its speed and errors. Then run three copies behind an nginx load balancer, repeat the test, and compare before and after.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 7 pp. 227–264 (cloud types, connected clouds, broker, appliances, deployment strategy).
- *Solutions Architect's Handbook*, 3rd ed.: Ch 2 pp. 31–45 and Ch 6 pp. 199–203 (load balancer, auto-scaling).
- Free: Alex Xu, "Scale From Zero To Millions Of Users" (ByteByteGo).

## Before you start: an honest note
In a real cloud, each copy of the shop would run on its own machine. Here all copies share your one Codespace. To make the effect visible, `docker-compose.yml` caps **each** copy at half a CPU (`cpus: 0.5`). So one copy is a small server, and three copies are three small servers. The load tester also runs on the same machine, so treat your numbers as a demonstration, not a benchmark.

## Procedure

### Step 1 · Stop everything from Labs 2–3
```bash
docker compose --profile bi down
```
✅ Checkpoint: you should now see `Removed` for app, db and metabase. Your data stays on its volume.

### Step 2 · Start the shop behind the load balancer, with one copy
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=1
```
📖 A load balancer (a traffic director) spreads visitors across copies.

✅ Checkpoint: you should now see `Container chai-and-co-nginx-1 Started` and one `app` container.

> Why `-f docker-compose.yml`? It skips `docker-compose.override.yml`, which pins the shop to port 8000. Three copies cannot share one port, so in this lab only nginx is published, on port **8080**.

### Step 3 · Check the shop answers through nginx
```bash
curl -s localhost:8080/health
```
✅ Checkpoint: you should now see `{"status":"ok","served_by":"…"}`. Open port **8080** in the Ports tab too: the shop loads.

### Step 4 · Run the rush against one copy
```bash
k6 run load/rush.js
```
📖 k6 (a load tester) plays hundreds of virtual users (fake shoppers).

✅ Checkpoint: after about 1 minute you should now see a summary. Find and write down three numbers:
- `http_req_duration` → **p(95)**
- `http_req_failed` → the **%**
- `http_reqs` → the **/s** value

📖 p95 latency: 95% of requests were faster than this time.

> A red ✗ next to a threshold means the shop missed its goal (95% under 0.5 s, under 1% errors). For this "before" run, that is expected.

### Step 5 · Scale out to three copies
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=3
```
📖 Horizontal scaling (scaling out): add more copies, not a bigger machine.

✅ Checkpoint: you should now see `chai-and-co-app-2` and `chai-and-co-app-3` start. `docker compose ps` lists three `app` rows.

### Step 6 · Watch the load balancer rotate
```bash
for i in 1 2 3 4 5 6; do curl -s localhost:8080/health; echo; done
```
📖 Round robin: nginx hands each new request to the next copy.

✅ Checkpoint: you should now see three **different** `served_by` codes, repeating in turn. Reload the shop in your browser a few times: the footer's "served by" changes too.

> Only one code? Wait 5 seconds (nginx re-reads the copy list every 5 s) and try again. Still one? Run `docker compose -f docker-compose.yml --profile lb restart nginx`.

### Step 7 · Run the rush against three copies
```bash
k6 run load/rush.js
```
✅ Checkpoint: after about 1 minute, write down the same three numbers as in Step 4. The p95 should be clearly lower.

### Step 8 · Shrink back after the rush
```bash
docker compose -f docker-compose.yml --profile lb up -d --scale app=1
```
📖 Elasticity: grow for the rush, shrink after, pay for use.

✅ Checkpoint: you should now see two app containers `Removed`. Step 6's loop shows one code again.

### Step 9 · Clean up
```bash
docker compose -f docker-compose.yml --profile lb down
```
✅ Checkpoint: you should now see every container `Removed`. Stop your Codespace to save free hours.

## Output
Your before/after table:

| | 1 copy (Step 4) | 3 copies (Step 7) |
|---|---|---|
| p95 latency (ms) | | |
| Failed requests (%) | | |
| Requests per second | | |
| Thresholds passed? (✓/✗) | | |

## Result
Answer in 1–3 lines each.
1. Was your fix **horizontal** or **vertical** scaling? Give one reason a cloud architect usually prefers horizontal (Handbook Ch 2 or Xu).
2. Your nginx is now a single point of failure: if it dies, the shop dies. How do cloud load balancers (Handbook Ch 6) avoid that?
3. You scaled up and down by hand (Steps 5 and 8). What would an **auto-scaler** watch to do this by itself, and what is the link to elasticity and Opex (Raj Ch 2)?
4. Suppose Chai & Co ran its shop in a **private cloud** but rented public-cloud copies only for Diwali week. What is this called in Raj Ch 7, and what role could a cloud broker play?
5. With three copies, how could Chai & Co release a new version of the shop without closing it? Name one **deployment strategy** (Raj Ch 7) and describe it in one line.

## Submit
Through the Google Form ([TODO: LA2 form link](https://forms.gle/TODO-LA2)):
- **screenshots** of both k6 summaries (Step 4 and Step 7) and of Step 6's rotating `served_by` output, with your GitHub username visible;
- your before/after table and your answers to the Result questions.

Labs 5 and 6 are graded together as **LA3**.
