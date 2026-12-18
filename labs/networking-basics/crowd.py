# Sends a crowd of users to your own server, all at the same moment.
#   One user:   python crowd.py 1
#   20 users:   python crowd.py 20
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8000"  # 127.0.0.1 = this same laptop
USERS = min(int(sys.argv[1]) if len(sys.argv) > 1 else 1, 100)


def visit(_):
    start = time.perf_counter()
    try:
        urllib.request.urlopen(URL, timeout=30).read()
    except OSError:
        return None
    return time.perf_counter() - start


start = time.perf_counter()
with ThreadPoolExecutor(USERS) as crowd:
    waits = list(crowd.map(visit, range(USERS)))
total = time.perf_counter() - start

served = sorted(w for w in waits if w is not None)
if not served:
    sys.exit("No reply. Is server.py running in the other window?")
print(f"Users served:         {len(served)} of {USERS}")
print(f"Fastest user waited:  {served[0]:.1f} s")
print(f"Slowest user waited:  {served[-1]:.1f} s")
print(f"Requests per second:  {len(served) / total:.0f}")
