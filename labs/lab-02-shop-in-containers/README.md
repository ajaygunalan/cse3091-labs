# Lab 2 · The shop in containers

A home page is not a shop. Chai & Co needs a real app and a database. Installing both by hand, as in Lab 1, would take an afternoon. Containers do it with one command.

## Aim
Run the Chai & Co shop and its PostgreSQL database as containers, place an order, and find that order in the database. Then compare containers with the machine you rented in Lab 1.

## Read before the lab
- Raj, *Cloud Enterprise Architecture*: Ch 2 pp. 42–50 (**Fig 2.1, the cloud stack, p. 45**) and Ch 3 pp. 83–84.
- *Solutions Architect's Handbook*, 3rd ed.: Ch 3 pp. 65–72 (public cloud, cloud-native).
- NIST SP 500-292, *Cloud Computing Reference Architecture* (free): the five cloud actors.

## Procedure
Use the same Codespace as Lab 1. All commands run in the terminal, in the repo folder.

### Step 1 · Check that Docker is there
```bash
docker --version
```
📖 Docker (a container tool) runs apps in sealed, portable boxes.

✅ Checkpoint: you should now see `Docker version 2…` or similar.

### Step 2 · Start the shop and the database
```bash
docker compose up -d --build
```
📖 Docker Compose (a recipe file) starts several containers together.

✅ Checkpoint: after 1–2 minutes you should now see `Container chai-and-co-db-1 Healthy` and `Container chai-and-co-app-1 Started`.

> The recipe is `docker-compose.yml`. Open it and find the two services: `db` and `app`.

### Step 3 · List what is running
```bash
docker compose ps
```
📖 A container (a running copy of an image) is one sealed app.

✅ Checkpoint: you should now see two rows, `app` and `db`, both with STATUS `Up`; db says `(healthy)`.

### Step 4 · Open the shop
In the **Ports** tab, find port **8000** (Shop) and click the globe icon.

✅ Checkpoint: you should now see the menu with 8 items, Masala Chai at ₹40. The footer says `served by` and a 12-character code. Write that code down.

### Step 5 · Place an order
Click **Order** on any item. Type your name, pick your city and a quantity, then click **Place order**.

📖 The app (front end + logic) writes each order into the database.

✅ Checkpoint: you should now see **My orders** with a green "Order placed" note and your order in the table.

### Step 6 · Find your order in the database
```bash
docker compose exec db psql -U chai -d chai -c "SELECT * FROM orders;"
```
📖 psql (PostgreSQL's command line) lets you query the database directly.

✅ Checkpoint: you should now see your order as a row, with your name, city, amount and a `served_by` value.

### Step 7 · Match the container to the footer
```bash
docker compose exec app hostname
```
📖 Every container gets its own hostname (its name on the network).

✅ Checkpoint: you should now see the same 12-character code as the shop footer in Step 4.

### Step 8 · Compare the kernels
Run these two commands one after the other:
```bash
uname -r
docker compose exec app uname -r
```
📖 Containers share the host's kernel; a VM (virtual machine) brings its own.

✅ Checkpoint: you should now see the **same** kernel version twice.

### Step 9 · See how small the containers are
```bash
docker stats --no-stream
```
📖 Containers use megabytes; whole machines use gigabytes.

✅ Checkpoint: you should now see a MEM USAGE column. Note the app's memory (tens of MiB) and compare it with the machine's total from Lab 1 Step 4.

### Step 10 · Throw the containers away
```bash
docker compose down
```
📖 Containers are disposable: delete and recreate them any time.

✅ Checkpoint: you should now see `Container … Removed` for app and db. `docker compose ps` shows nothing.

### Step 11 · Bring them back and check your order survived
```bash
docker compose up -d
```
Then reload **My orders** in the browser.

📖 A volume (storage that outlives the container) keeps the database files.

✅ Checkpoint: your order is still there. The footer code has **changed**: this is a new container.

## Output
- The running shop with at least one order of yours.
- Your order as a row in PostgreSQL (Step 6).
- Your notes: footer code, the two kernel versions, the app's memory use.

### Containers versus the machine in Lab 1
| | Lab 1: the rented machine | Lab 2: containers |
|---|---|---|
| Starts in | minutes | seconds |
| Size | gigabytes (whole OS) | megabytes (app + libraries) |
| Kernel | its own | shared with the host |
| Set up by | typing commands by hand | one recipe file, repeatable |
| Thrown away and rebuilt | rarely | all the time |

## Result
Answer in 1–3 lines each.
1. In Lab 1 you installed nginx by hand. Here you ran one command. Which cloud-native idea from the Handbook (Ch 3) does that show?
2. On Raj's cloud stack (Fig 2.1, p. 45), where do containers sit: above or below the operating system? Use Step 8 to justify your answer.
3. Suppose Chai & Co moved this shop to a PaaS such as Google Cloud Run. Which files from this repo would it still need, and which jobs would the provider take over?
4. Your order survived `docker compose down` (Step 11), but the container did not. What does that tell you about where a cloud app should keep its data?

## Submit
Through the Google Form ([TODO: LA1 form link](https://forms.gle/TODO-LA1)):
- one **screenshot** that shows the psql output from Step 6 with your name in it, and your GitHub username visible (for example in the Codespace's browser tab or the bottom-left corner);
- your answers to the Result questions.

Labs 1 and 2 are graded together as **LA1**.
