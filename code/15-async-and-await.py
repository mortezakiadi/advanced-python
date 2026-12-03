"""Illustrated Advanced Python, lesson 15: async and await.

Run it with: python 15-async-and-await.py
"""

# ---- The event loop ----
import asyncio

async def greet(name, delay):
    await asyncio.sleep(delay)       # a stand-in for a network call
    return f"hi {name}"

coro = greet("ana", 0)
print(type(coro).__name__)           # calling it did not run it
print(asyncio.run(coro))

# ---- Running tasks together ----
import asyncio
import time

async def fetch(name):
    await asyncio.sleep(0.3)
    return name

async def one_by_one():
    return [await fetch("a"), await fetch("b"), await fetch("c")]

async def together():
    return await asyncio.gather(fetch("a"), fetch("b"), fetch("c"))

start = time.perf_counter(); print(asyncio.run(one_by_one())); seq_s = time.perf_counter() - start
start = time.perf_counter(); print(asyncio.run(together()));   par_s = time.perf_counter() - start
print(f"one by one {seq_s:.2f} s, together {par_s:.2f} s")

# ---- Running tasks together ----
import asyncio
import time

def old_blocking_call():
    time.sleep(0.2)
    return "done"

async def ticker():
    for i in range(3):
        print("  tick", i)
        await asyncio.sleep(0.05)

async def main():
    result, _ = await asyncio.gather(asyncio.to_thread(old_blocking_call), ticker())
    print(result)

asyncio.run(main())

# ---- Safer async code ----
import asyncio

async def fetch(name, delay=0.1, fail=False):
    await asyncio.sleep(delay)
    if fail:
        raise ValueError(f"{name} failed")
    return name

async def main():
    async with asyncio.TaskGroup() as tg:
        a = tg.create_task(fetch("a"))
        b = tg.create_task(fetch("b"))
    print(a.result(), b.result())

    try:
        async with asyncio.timeout(0.2):
            await fetch("slow", delay=5)
    except TimeoutError:
        print("gave up after 0.2 s")

    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(fetch("ok", 0.3))
            tg.create_task(fetch("bad", fail=True))
    except* ValueError as group:
        print("errors:", [str(e) for e in group.exceptions])

asyncio.run(main())

# ---- Safer async code ----
import asyncio

async def ticks(n):
    for i in range(n):
        await asyncio.sleep(0.02)
        yield i

async def main():
    print([t async for t in ticks(4)])

asyncio.run(main())
