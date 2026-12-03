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
