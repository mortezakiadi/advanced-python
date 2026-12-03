# Threads, processes and the GIL

When threads make Python faster, when they don't, and what to use instead.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 14 of 18 · [All lessons](../README.md) · [This lesson's code](../code/14-threads-and-processes.py)*

---

## The big idea

Python can run work **concurrently** with threads, or in **parallel** with processes. In standard Python only one thread runs Python code at a time, because of the **GIL**. So threads speed up programs that wait, and processes speed up programs that compute.

---

## Concurrency, parallelism and the GIL

![Timelines: three jobs run one by one take longest; run concurrently they overlap their waiting; run in parallel on three cores they overlap everything.](images/models.png)

Two words that are often mixed up. **Concurrency** means dealing with many things at once, switching between them. **Parallelism** means doing many things at the same instant, which needs several CPU cores.

- Most programs spend their time *waiting*: for a disk, a database, a web API. For those, concurrency is enough. Nothing has to run at the same instant; you just stop waiting in a line.
- Programs that spend their time *computing* only get faster with real parallelism.

Python offers three tools: **threads** and **asyncio** for concurrency, and **processes** for parallelism. The next picture shows why threads are not parallel in standard Python.

![A timeline of three threads taking turns holding the GIL, each releasing it while it waits on I/O.](images/gil.png)

Standard Python (CPython) has a **global interpreter lock**, the GIL. A thread must hold it to run Python code, and only one thread can hold it at a time.

- Blocking I/O calls such as reading a socket, `time.sleep` or a database query *release* the GIL while they wait. So threads are great for I/O.
- Pure Python computation keeps the GIL, so several threads doing math take as long as one thread doing it all.
- C libraries like NumPy and many compression routines release the GIL during heavy work, so threads can help there too.

Python 3.13 added an experimental "free-threaded" build without the GIL, and Python 3.14 made it an officially supported but optional build ([PEP 779](https://peps.python.org/pep-0779/)). The regular `python` you install still has the GIL, which is what this lesson describes.

---

## Executors

![Measured bar chart: I/O jobs get faster with threads; CPU jobs do not get faster with threads but do with processes.](images/speed.png)

The program below runs four I/O jobs and four CPU jobs in three ways. The bars in the picture come from its real output while building this page.

*Run as its own program:*

```python
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def cpu_task(n):                    # pure Python arithmetic: needs the GIL the whole time
    return sum(i * i for i in range(n))

def io_task(seconds):               # waiting, like a network call: releases the GIL
    time.sleep(seconds)
    return seconds

def timed(label, fn):
    start = time.perf_counter()
    fn()
    print(f"{label:24} {time.perf_counter() - start:5.2f} s")

def with_pool(pool_cls, fn, items):
    with pool_cls(max_workers=4) as pool:
        return list(pool.map(fn, items))

if __name__ == "__main__":          # required: process workers re-import this file
    jobs = [10_000_000] * 4
    waits = [0.25] * 4
    timed("I/O, one by one", lambda: [io_task(w) for w in waits])
    timed("I/O, 4 threads", lambda: with_pool(ThreadPoolExecutor, io_task, waits))
    timed("CPU, one by one", lambda: [cpu_task(n) for n in jobs])
    timed("CPU, 4 threads", lambda: with_pool(ThreadPoolExecutor, cpu_task, jobs))
    timed("CPU, 4 processes", lambda: with_pool(ProcessPoolExecutor, cpu_task, jobs))
```

What it prints:

```text
I/O, one by one           1.01 s
I/O, 4 threads            0.25 s
CPU, one by one           2.21 s
CPU, 4 threads            2.14 s
CPU, 4 processes          1.02 s
```

Two details matter for processes. The work function must live at the top level of a file, because each worker process imports it. And the start-up code must sit under `if __name__ == "__main__":`, or every worker would start the whole program again.

![Jobs go into an executor pool of workers, which returns one Future per job; .result() gives each answer.](images/futures.png)

`concurrent.futures` hides the details of starting and joining threads or processes. You submit work and get a **Future**: a placeholder for a result that will arrive later.

```python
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
```

What it prints:

```text
b after 0.1s
c after 0.2s
a after 0.3s
[2, 4, 6]
```

---

## Shared data and choosing

![Two threads each read the counter as 5, add 1 and write 6, so one of the two increments is lost.](images/race.png)

Threads share memory. That is what makes them handy, and also what makes them dangerous. When two threads change the same data, the result can depend on exact timing: a **race condition**.

```python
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
```

What it prints:

```text
without a lock: 50 (should be 200)
with a lock:    200
```

The GIL does not prevent this. It protects Python's own internals, not your multi-step logic. A `Lock` used in a `with` block (Lesson 13) makes the three steps happen together. The exact wrong number changes from run to run.

![A table matching workloads to threads, asyncio or processes.](images/choose.png)

Processes have real costs: start-up time, more memory, and every argument and result must be copied between processes with `pickle`. Use them when the CPU is truly the bottleneck.



---

## New words in this lesson

- **concurrency**: Handling several tasks at once by switching between them.
- **parallelism**: Running several tasks at the same instant on different CPU cores.
- **thread**: A separate line of execution inside one process, sharing its memory.
- **process**: A separate running program with its own memory and its own interpreter.
- **GIL**: The global interpreter lock: only one thread runs Python code at a time in standard CPython.
- **I/O-bound**: Spending most of the time waiting for input or output, like network calls.
- **CPU-bound**: Spending most of the time computing.
- **executor**: A pool of worker threads or processes from `concurrent.futures`.
- **Future**: A placeholder for a result that will be ready later.
- **race condition**: A bug where the result depends on the timing of threads. Fixed with a `Lock`.

## Summary

- Concurrency overlaps waiting. Parallelism overlaps computing too.
- The GIL lets one thread run Python code at a time, but it is released during I/O.
- Threads speed up I/O-bound work. Processes speed up CPU-bound pure Python.
- `ThreadPoolExecutor` and `ProcessPoolExecutor` share one API built on Futures.
- Shared data needs a `Lock`. The GIL does not protect your own multi-step updates.

---

**Previous:** [Lesson 13: with, match and else](../13-with-match-and-else/README.md) · **Next:** [Lesson 15: async and await](../15-async-and-await/README.md) · [All lessons](../README.md)
