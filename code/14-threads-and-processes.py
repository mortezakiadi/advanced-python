"""Illustrated Advanced Python, lesson 14: Threads, processes and the GIL.

Run it with: python 14-threads-and-processes.py

More examples from this lesson, in their own files:
  14-threads-and-processes-program-1.py (run it with python)
"""

# ---- Executors ----
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch(name, seconds):
    time.sleep(seconds)                 # stands in for a slow network call
    return f"{name} after {seconds}s"

with ThreadPoolExecutor(max_workers=3) as pool:
    futures = [pool.submit(fetch, n, s) for n, s in [("a", 0.3), ("b", 0.1), ("c", 0.2)]]
    for f in as_completed(futures):     # in the order they finish
        print(f.result())
    print(list(pool.map(lambda x: x * 2, [1, 2, 3])))   # map keeps the input order

# ---- Shared data and choosing ----
import threading
import time

count = 0
def unsafe_add():
    global count
    for _ in range(50):
        value = count          # read
        time.sleep(0.001)      # a tiny pause: another thread runs here
        count = value + 1      # write

threads = [threading.Thread(target=unsafe_add) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print("without a lock:", count, "(should be 200)")

count = 0
lock = threading.Lock()
def safe_add():
    global count
    for _ in range(50):
        with lock:             # only one thread at a time inside this block
            value = count
            time.sleep(0.001)
            count = value + 1

threads = [threading.Thread(target=safe_add) for _ in range(4)]
for t in threads: t.start()
for t in threads: t.join()
print("with a lock:   ", count)
