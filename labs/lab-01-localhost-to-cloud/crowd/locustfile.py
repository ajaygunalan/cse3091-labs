"""Step 7: a crowd of simulated fans for the Nashville concert presale.

Each simulated fan does what a real fan does:
  1. opens the page and checks how many seats are left (often),
  2. looks at free Fan Pit seats and tries to book one (most fans want the Fan Pit).
Requests slower than 5 seconds count as failures: a real fan gives up.
"""
import random

from locust import HttpUser, between, task


class Fan(HttpUser):
    wait_time = between(1, 3)  # a fan pauses 1-3 seconds between clicks

    def on_start(self):
        self.name = f"fan{random.randint(1, 999999)}"

    @task(3)
    def look(self):
        self.client.get("/", name="open page", timeout=5)
        self.client.get("/api/seats", name="seats left", timeout=5)

    @task(2)
    def book(self):
        section = "P" if random.random() < 0.7 else random.choice("GS")
        r = self.client.get(f"/api/free?section={section}", name="free seats", timeout=5)
        try:
            free = r.json()["free"]
        except Exception:
            return
        if not free:
            return
        seat = random.choice(free[:5])  # everyone wants the best few seats
        with self.client.post("/api/book", json={"name": self.name, "seat": seat},
                              name="book a seat", timeout=5, catch_response=True) as resp:
            if resp.status_code == 409:   # seat already sold: the system said no, correctly
                resp.success()
            elif resp.status_code >= 500:  # show the app's own error, e.g. "database is locked"
                try:
                    resp.failure(resp.json().get("error") or resp.status_code)
                except Exception:
                    resp.failure(f"{resp.status_code} {resp.reason}")
