# Iterators, generators and coroutines

What a for loop really calls, and functions that pause in the middle.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 12 of 18 · [All lessons](../README.md) · [This lesson's code](../code/12-iterators-and-generators.py)*

---

## The big idea

Every `for` loop asks an object for an **iterator** and then calls `next()` on it until it runs out. A **generator** is the easy way to write one: a function that pauses at each `yield` and picks up where it left off. Chain them, and you can process data far bigger than memory.

---

## The iterator protocol

![iter() turns a list into an iterator; next() returns a, b, c, then raises StopIteration; a for loop is that in a while loop.](images/protocol.png)

Every `for` loop in Python uses two small special methods. Knowing them lets you write your own things to loop over.

- An **iterable** is anything with `__iter__`: lists, dicts, files, ranges. Calling `iter()` on it gives an iterator.
- An **iterator** has `__next__`. Each `next()` returns the next item; at the end it raises `StopIteration`, which the `for` loop catches quietly.
- An iterator is used up after one pass. The iterable can make a fresh one every time.

```python
items = ["a", "b", "c"]
it = iter(items)
print(next(it), next(it), next(it))
next(it)          # raises
```

What it prints:

```text
a b c
Traceback (most recent call last):
  ...
StopIteration
```

```python
it = iter([1, 2, 3])
print(list(it), list(it))     # the second pass is empty: the iterator is used up
```

What it prints:

```text
[1, 2, 3] []
```

---

## Generators

![A timeline between caller and a countdown generator: each next() resumes it until the next yield, which hands a value back.](images/yield.png)

A function with `yield` in it is a **generator function**. Calling it does not run the body. It returns a generator, an iterator that runs the body a bit at a time.

- Each `next()` runs the body until it reaches a `yield`. The value after `yield` is handed back, and the function *freezes*, keeping all its local variables.
- The next `next()` continues from exactly that point. When the body ends, the generator raises `StopIteration`.

```python
def countdown(n):
    print("  starting")
    while n > 0:
        yield n
        n -= 1
    print("  done")

g = countdown(3)
print("made g")
for x in g:
    print("got", x)
```

What it prints:

```text
made g
  starting
got 3
got 2
got 1
  done
```

Compare this with the hand-written iterator protocol above: a generator writes `__iter__` and `__next__` for you.

![Four generator stages chained: read_lines, parse, only_errors, islice of 3.](images/pipeline.png)

Because generators produce values only when asked, you can chain them into a pipeline. Each stage pulls one item from the stage before it.

```python
from itertools import islice

with open("app.log", "w", encoding="utf-8") as f:
    for i in range(1, 10_001):
        level = "ERROR" if i % 1000 == 0 else "INFO"
        f.write(f"{i} {level} event {i}\n")

def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")

def parse(lines):
    for line in lines:
        n, level, *msg = line.split()
        yield {"n": int(n), "level": level, "msg": " ".join(msg)}

def only_errors(rows):
    return (r for r in rows if r["level"] == "ERROR")    # a generator expression

for row in islice(only_errors(parse(read_lines("app.log"))), 3):
    print(row)
```

What it prints:

```text
{'n': 1000, 'level': 'ERROR', 'msg': 'event 1000'}
{'n': 2000, 'level': 'ERROR', 'msg': 'event 2000'}
{'n': 3000, 'level': 'ERROR', 'msg': 'event 3000'}
```

`(r for r in rows if ...)` is a **generator expression**: a list comprehension with round brackets, lazy instead of eager.

---

## Iterator tools and coroutines

![A table of itertools: chain, islice, accumulate, groupby, pairwise and batched, with examples.](images/itertools.png)

Before writing a loop that keeps a running total or splits items into chunks, check `itertools`.

```python
from itertools import chain, islice, count, accumulate, groupby, pairwise, batched

print(list(chain("ab", "cd")), list(islice(count(), 2, 5)), list(accumulate([1, 2, 3, 4])))
print([(k, len(list(g))) for k, g in groupby("aabbb")])
print(list(pairwise([1, 2, 3])), list(batched("abcde", 2)))

def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)     # hand over to a sub-generator
        else:
            yield item
print(list(flatten([1, [2, [3, 4]], 5])))
```

What it prints:

```text
['a', 'b', 'c', 'd'] [2, 3, 4] [1, 3, 6, 10]
[('a', 2), ('b', 3)]
[(1, 2), (2, 3)] [('a', 'b'), ('c', 'd'), ('e',)]
[1, 2, 3, 4, 5]
```

`yield from` passes every value of another iterable through, which makes recursive generators like `flatten` short.

![A caller sends values into an averager generator, which yields the running average back.](images/send.png)

A `yield` can also be an expression that *receives* a value: `x = yield result`. The caller passes it with `g.send(x)`. A generator used this way is called a **classic coroutine**.

```python
def averager():
    total = count = 0
    average = None
    while True:
        value = yield average
        total += value
        count += 1
        average = total / count

avg = averager()
next(avg)                       # "prime" it: run to the first yield
print(avg.send(10), avg.send(20), avg.send(60))
```

What it prints:

```text
10.0 15.0 30.0
```

You will rarely write these today, but they explain Lesson 15: an `async def` function is a coroutine that pauses at `await` the way this one pauses at `yield`.

---

## New words in this lesson

- **iterable**: An object with `__iter__` that can produce an iterator: lists, dicts, files.
- **iterator**: An object with `__next__` that returns items one by one and raises `StopIteration` at the end.
- **StopIteration**: The exception that signals an iterator has no more items.
- **generator function**: A function containing `yield`. Calling it returns a generator instead of running.
- **generator**: An iterator made by a generator function; it pauses at each `yield`.
- **lazy**: Producing values only when they are asked for, instead of all at once.
- **generator expression**: `(f(x) for x in xs)`: a lazy comprehension.
- **yield from**: Hands over to another iterable, yielding all its values.
- **classic coroutine**: A generator that receives values through `send()`.

## Summary

- `for` calls `iter()` once, then `next()` until `StopIteration`.
- A generator function pauses at each `yield` and keeps its local variables.
- Chained generators form lazy pipelines that use the memory of one item.
- `itertools` and `yield from` save writing loops by hand.
- `send()` turns a generator into a coroutine, the ancestor of `async def`.

---

**Previous:** [Lesson 11: Inheritance, for better or worse](../11-inheritance-and-composition/README.md) · **Next:** [Lesson 13: with, match and else](../13-with-match-and-else/README.md) · [All lessons](../README.md)
