# Lab 2 · Containerising the stack: Docker, Docker Compose and PostgreSQL

[← All labs](../../README.md)

In Lab 1 you built your site by hand, in nine steps on one machine. A ticket sale needs ten machines, and doing those nine steps ten times means ten chances for a mistake. On top of that, it worked on yours, but will it work on mine? So you pack each part of your site (nginx, the application, the database) into a *container*, a sealed box holding a program plus everything it needs to run, so it behaves the same on any machine. *Docker* builds and runs these boxes, and *Docker Compose* starts all of them together from one file with one command: `docker compose up`.

Next you replace SQLite with *PostgreSQL*, the database most companies run. The difference is in how they lock. SQLite is a single file, and while one fan's booking is being saved, the whole file is locked. A fan booking a completely different seat must wait, or gets a "database locked" error. PostgreSQL is a database server that locks only the row being changed. Fan A saving seat 10 and Fan B saving seat 45 don't block each other, and each request gets its own worker running in parallel on the machine's processor cores.

You send the same 1,000-fan crowd as in Lab 1. The "database locked" errors are gone, and the site holds up better. But a few seats are still sold twice. Two fans reaching for the *same* seat both read "free" before either one locks it, so both bookings go through. Locking the seat *before* checking it is the next lab's job.

---
*The steps for this lab come next week.*
