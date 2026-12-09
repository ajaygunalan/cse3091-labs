# cse3091-labs: notes for Claude

Lab repo for CSE3091 Cloud Ecosystem (VIT Chennai). Students run ready-made scripts and commands; they never write code.

## Decided (7 Dec 2026)
- **App:** *Anirudh Live in Chennai*, a concert-ticket site: 5,000 seats, sale opens 10:00 AM, then "Kavya Maran joins on stage" sends the crowd 10× higher. (Replaces "Ticket Rush".)
- **10 labs in 4 checkpoints:** Build it (1–3), Scale it (4–5), Run it (6–8), Secure and recover (9–10). Titles are on the front page (README.md).
- **Front page:** the Anirudh–Kavya photo, then the lab list only. No course-info page, no team project, no "Do / See" labels. 👉 "This week" sits on the current lab's line; move it each week, and link Labs 1–2 (more as they are written).
- **Every lab:** a technical title, a plain-English intro of 3 paragraphs that explains every term in the title, then steps where each one shows a problem and then its fix (the next step).
- **Lab 1 (FINAL: intro and all 9 steps):** file on own PC → `python3 -m http.server` → Codespace + public port → nginx → FastAPI app behind nginx reverse proxy (memory mode) → SQLite → Locust crowd 10/100/1,000 → double-sold seats → buy vs rent maths. Scripts in `labs/lab-01-localhost-to-cloud/`.
- **Lab 2 (FINAL: intro, "What changes from Lab 1", word table and all 8 steps; app tested locally, Docker steps not yet run in a Codespace):** Docker, Docker Compose, PostgreSQL. The intro explains SQLite whole-file locking vs PostgreSQL row locking; it ends with seats still sold twice, which Lab 3 fixes.
- Labs run in GitHub Codespaces (`.devcontainer/` installs sqlite3, htop, fastapi, uvicorn, locust). AWS Academy may come later.

## Working rules
- Push with `git push origin public-main:main`. Mirror afterwards: `rsync -a --delete --exclude .git --exclude __pycache__ ./ ~/gdrive/content-creation/vit/cse3091-cloud-ecosystem/labs/cse3091-labs/`.
- Old sheets (Cloud Shell, EC2, Ticket Rush labs) are in `archive/old-plan-2026-12/`. Keep them out of the front page.
- `app/`, `docker-compose.yml`, `data/`, `nginx/` are the older PostgreSQL app, to be reused for Labs 2+.
