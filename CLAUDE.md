# cse3091-labs: notes for Claude

Lab repo for CSE3091 Cloud Ecosystem. Students run ready-made scripts and commands; they never write code.

## Now (31 Dec 2026): AWS labs from the terminal
- The labs run on **real AWS**, through AWS Academy (course Cloud Architecting). Students copy a new CLI key each session (`new-key.sh`), then use the terminal only. The three exercises (networking, performance, Docker) are the prerequisites. The simulator labs 1 and 2 are retired: last at commit `19e37d6`.
- **Style (Ajay):** students are complete beginners. One simple command at a time: no `&&`, no `$( )`, no shell variables. Say what each part means and what they will see. One hand-drawn D2 picture at the top and one per step (`pictures/*.d2`, shared `style.d2`; render with `d2 x.d2 x.svg`). Work that teaches nothing goes into a small script or an order form (`.yaml`).
- Each lab ends with `start-again.sh`, which deletes what the student made, so they can repeat it.
- AWS's lab text and app are AWS's copyright: write our own words, download the app from AWS, never commit it.
- **What the café lab's account refuses (tested):** `create-key-pair`, EC2 Instance Connect, `deregister-image`, `delete-snapshot`. The ready key pair `vockey` works with the PEM from AWS Details.

## Older plan (7 Dec 2026), for the retired simulator labs
- **App (changed 13 Dec 2026):** *Sabrina Carpenter Live in Nashville*, a concert-ticket site: 5,000 seats, presale opens 10:00 AM (Central), then the presale link goes viral and sends the crowd 10× higher. The concert is the lab's made-up scenario: never invent what a real person does (no surprise guests, no quotes). Money in USD (a ticket is $85). Keep every example US-based (names, cities, money, cloud regions). (Replaces the earlier app and "Ticket Rush".)
- **10 labs in 4 checkpoints:** Build it (1–3), Scale it (4–5), Run it (6–8), Secure and recover (9–10). Titles are on the front page (README.md).
- **Front page:** the Nashville concert-crowd photo (Wikimedia Commons, CC BY-SA 4.0, credited under it), then the lab list only. No course-info page, no team project, no "Do / See" labels. 👉 "This week" sits on the current lab's line; move it each week, and link Labs 1–2 (more as they are written).
- **Every lab:** a technical title, a plain-English intro of 3 paragraphs that explains every term in the title, then steps where each one shows a problem and then its fix (the next step).
- **Lab 1 (FINAL: intro and all 9 steps):** file on own PC → `python3 -m http.server` → Codespace + public port → nginx → FastAPI app behind nginx reverse proxy (memory mode) → SQLite → Locust crowd 10/100/1,000 → double-sold seats → buy vs rent maths. Scripts in `labs/lab-01-localhost-to-cloud/`.
- **Lab 2 (FINAL: intro, "What changes from Lab 1", word table and all 8 steps; app tested locally, Docker steps not yet run in a Codespace):** Docker, Docker Compose, PostgreSQL. The intro explains SQLite whole-file locking vs PostgreSQL row locking; it ends with seats still sold twice, which Lab 3 fixes.
- Labs run in GitHub Codespaces (`.devcontainer/` installs sqlite3, htop, fastapi, uvicorn, locust). AWS Academy may come later.

## Working rules
- Push with `git push origin public-main:main`. Mirror afterwards: `rsync -a --delete --exclude .git --exclude __pycache__ ./ ~/gdrive/content-creation/vit/cse3091-cloud-ecosystem/labs/cse3091-labs/`.
- Old sheets (Cloud Shell, EC2, Ticket Rush labs) are in `archive/old-plan-2026-12/`. Keep them out of the front page.
- `app/`, `docker-compose.yml`, `data/`, `nginx/` are the older PostgreSQL app, to be reused for Labs 2+.
