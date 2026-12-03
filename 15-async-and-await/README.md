# async and await

Thousands of waiting tasks in a single thread, and the one rule that keeps them moving.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 15 of 18 · [All lessons](../README.md) · [This lesson's code](../code/15-async-and-await.py)*

---

## The big idea

`asyncio` runs many tasks in **one thread**. Each task runs until it reaches an `await`, where it would otherwise sit and wait, and the **event loop** uses that moment to run another task. It is the best fit for programs that juggle many network calls.

---

## The event loop

![An event loop runs tasks A, B and C in turn; each runs until it awaits the network, letting the next one run.](images/loop.png)

`asyncio` is concurrency in a single thread. An **event loop** keeps a list of tasks. It runs one until that task says "I'm waiting" with `await`, then runs another. When the waited-for data arrives, the first task is scheduled again.

- Tasks give up control only at an `await`. Between two awaits, nothing else can interrupt them, so many race conditions from Lesson 14 cannot happen.
- A task is far cheaper than a thread, so one program can keep thousands of network requests in flight.

This is the same pause-and-resume idea as the generators in Lesson 12. An `async def` function pauses at `await` the way a generator pauses at `yield`.

![Four rows: async def, await, asyncio.run, and gather or TaskGroup, each with what it does.](images/words.png)

Most async code uses only four pieces.

```python
import asyncio

async def greet(name, delay):
    await asyncio.sleep(delay)       # a stand-in for a network call
    return f"hi {name}"

coro = greet("ana", 0)
print(type(coro).__name__)           # calling it did not run it
print(asyncio.run(coro))
```

What it prints:

```text
coroutine
hi ana
```

`asyncio.sleep` is the async version of `time.sleep`: it pauses only this task, not the whole thread.

---

## Running tasks together

![Measured bars: three 0.3 second waits take about 0.9 s awaited one by one and about 0.3 s with gather.](images/gather.png)

`await` one call after another and you get no speed-up at all: each wait finishes before the next starts. The speed comes from starting several coroutines together.

```python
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
```

What it prints:

```text
['a', 'b', 'c']
['a', 'b', 'c']
one by one 0.91 s, together 0.30 s
```

![Three cards: blocking calls freeze the loop; async calls pause only their task; asyncio.to_thread moves blocking work to a thread.](images/blocking.png)

The event loop works only if every task gives control back quickly. A single blocking call stops everything.

```python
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
```

What it prints:

```text
  tick 0
  tick 1
  tick 2
done
```

The ticks keep printing while the blocking call runs, because it runs in a thread. Call `old_blocking_call()` directly inside `main` and the ticks would wait for it.

---

## Safer async code

![A timeout block around a TaskGroup creating two tasks, with the three possible outcomes: failure, timeout, success.](images/taskgroup.png)

Python 3.11 added two tools that make async code safer. `TaskGroup` makes sure no task is forgotten, and `asyncio.timeout` puts a time limit on a whole block.

```python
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
```

What it prints:

```text
a b
gave up after 0.2 s
errors: ['bad failed']
```

`except*` (with a star) catches errors from an *exception group*, which is how a TaskGroup reports that one or more of its tasks failed.

![An async generator that awaits between yields, consumed with async for.](images/asyncfor.png)

Streams of data that arrive over time fit an **async generator**, consumed with `async for`.

```python
import asyncio

async def ticks(n):
    for i in range(n):
        await asyncio.sleep(0.02)
        yield i

async def main():
    print([t async for t in ticks(4)])

asyncio.run(main())
```

What it prints:

```text
[0, 1, 2, 3]
```

---

## New words in this lesson

- **event loop**: The scheduler in asyncio that runs one task until it awaits, then another.
- **coroutine**: What calling an `async def` function returns: work that can pause at `await`.
- **await**: Pause this coroutine until the awaited thing is done, letting other tasks run.
- **task**: A coroutine scheduled on the event loop to run concurrently.
- **gather**: Runs several coroutines concurrently and returns all their results.
- **blocking call**: A call that holds the thread while it waits, freezing the event loop.
- **TaskGroup**: Starts tasks inside a block and guarantees they are finished, or cancelled, when it ends.
- **async generator**: An `async def` with `yield`, consumed with `async for`.

## Summary

- asyncio runs many tasks in one thread; they switch only at `await`.
- Calling an `async def` returns a coroutine; `asyncio.run` starts the loop.
- Speed comes from running coroutines together with `gather` or a `TaskGroup`.
- Never block the loop. Use async libraries, or `asyncio.to_thread` for old blocking code.
- `asyncio.timeout` and `TaskGroup` keep tasks from leaking or running forever.

---

**Previous:** [Lesson 14: Threads, processes and the GIL](../14-threads-and-processes/README.md) · **Next:** [Lesson 16: Descriptors: how attributes really work](../16-descriptors/README.md) · [All lessons](../README.md)
