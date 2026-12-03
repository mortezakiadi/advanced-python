# with, match and else

Cleanup that always runs, matching on the shape of data, and the else nobody expects.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 13 of 18 · [All lessons](../README.md) · [This lesson's code](../code/13-with-match-and-else.py)*

---

## The big idea

Three statements that make control flow clearer. `with` guarantees cleanup through a **context manager**. `match` picks a branch by the **shape** of a value and pulls out its parts. And `else` on loops and `try` blocks runs only when nothing unusual happened.

---

## Context managers

![A with statement calls __enter__, runs the body, and calls __exit__ whether the body finished or raised.](images/with.png)

Resources like files, locks and connections need to be released even when something goes wrong. The `with` statement guarantees it, using two special methods. An object that has them is a **context manager**.

```python
import time

class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self                         # bound to the name after "as"
    def __exit__(self, exc_type, exc, tb):
        self.ms = (time.perf_counter() - self.start) * 1000
        print(f"took {self.ms:.0f} ms, error: {exc_type.__name__ if exc_type else None}")

with Timer():
    time.sleep(0.02)

try:
    with Timer():
        1 / 0
except ZeroDivisionError:
    print("the error still reached us, after cleanup")
```

What it prints:

```text
took 21 ms, error: None
took 0 ms, error: ZeroDivisionError
the error still reached us, after cleanup
```

![A cd generator decorated with @contextmanager; the lines before yield act as __enter__ and the finally block as __exit__.](images/contextmanager.png)

Writing a class with two methods is often more than you need. `contextlib.contextmanager` turns a generator from Lesson 12 into a context manager.

```python
import os
from contextlib import contextmanager, suppress

@contextmanager
def cd(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield path
    finally:
        os.chdir(old)

start = os.getcwd()
with cd("/"):
    print(os.getcwd())
print(os.getcwd() == start)

with suppress(FileNotFoundError):     # a ready-made one: ignore this error
    os.remove("no-such-file.txt")
print("carried on")
```

What it prints:

```text
/
True
carried on
```

---

## Pattern matching

![A subject value tested against six case patterns in order: a literal list, a capture, a guard, a mapping, a class pattern and the wildcard.](images/match.png)

`match` (Python 3.10+) is not a switch on one value. It checks the **shape** of a value, a list of a certain length, a dict with certain keys, an object of a certain class, and pulls out the parts you name.

```python
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

def handle(command):
    match command:
        case ["quit"]:
            return "bye"
        case ["go", direction]:
            return f"going {direction}"
        case ["drop", *items] if items:
            return f"dropping {', '.join(items)}"
        case {"action": "say", "text": str(t)}:
            return f"saying {t!r}"
        case Point(x=0, y=0):
            return "at the origin"
        case Point(x=x, y=y):
            return f"at {x},{y}"
        case _:
            return "unknown"

for c in [["quit"], ["go", "north"], ["drop"], ["drop", "key", "map"],
          {"action": "say", "text": "hi", "extra": 1}, Point(0, 0), Point(2, 5), 42]:
    print(f"{c!r:38} -> {handle(c)}")
```

What it prints:

```text
['quit']                               -> bye
['go', 'north']                        -> going north
['drop']                               -> unknown
['drop', 'key', 'map']                 -> dropping key, map
{'action': 'say', 'text': 'hi', 'extra': 1} -> saying 'hi'
Point(x=0, y=0)                        -> at the origin
Point(x=2, y=5)                        -> at 2,5
42                                     -> unknown
```

Note `['drop']` falls through to `unknown`: the guard `if items` rejected it. A mapping pattern ignores extra keys, so the dict with `extra` still matched.

---

## The other else

![Four rows: for-else and while-else run without break, try-else runs without an exception, try-finally always runs.](images/else.png)

`else` on a loop confuses many people. Read it as "no break": it runs only when the loop ended normally.

```python
def find(items, target):
    for i, x in enumerate(items):
        if x == target:
            print(f"found at {i}")
            break
    else:
        print("not found")

find([3, 7, 9], 7)
find([3, 7, 9], 4)

def parse(text):
    try:
        n = int(text)
    except ValueError:
        print(f"{text!r} is not a number")
    else:
        print(f"parsed {n}")          # only the risky line sits inside try
    finally:
        print("  checked", repr(text))

parse("42")
parse("forty-two")
```

What it prints:

```text
found at 1
not found
parsed 42
  checked '42'
'forty-two' is not a number
  checked 'forty-two'
```

`try ... else` keeps only the line that can fail inside `try`. That way an unrelated error later in the code is not caught by mistake.

---

## New words in this lesson

- **context manager**: An object with `__enter__` and `__exit__`, used by `with` to guarantee setup and cleanup.
- **@contextmanager**: Turns a generator into a context manager: before `yield` is enter, after is exit.
- **match statement**: Compares a value against patterns in order and runs the first case that fits.
- **pattern**: A shape to match: a literal, a sequence, a mapping, a class, or a capture name.
- **capture**: A name in a pattern that is bound to the matching part of the value.
- **guard**: An `if` after a case pattern that must also be true.
- **for-else**: An `else` block that runs only if the loop did not `break`.

## Summary

- `with` calls `__enter__`, runs the body, and always calls `__exit__`.
- `@contextmanager` builds a context manager from a generator with `try/finally` around `yield`.
- `match` checks the shape of a value and captures parts. Cases are tried top to bottom.
- Loop `else` means "no break". `try ... else` runs when nothing was raised.
- Keep `try` blocks to the one line that can fail; put the rest in `else`.

---

**Previous:** [Lesson 12: Iterators, generators and coroutines](../12-iterators-and-generators/README.md) · **Next:** [Lesson 14: Threads, processes and the GIL](../14-threads-and-processes/README.md) · [All lessons](../README.md)
