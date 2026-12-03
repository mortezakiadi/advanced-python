"""Illustrated Advanced Python, lesson 13: with, match and else.

Run it with: python 13-with-match-and-else.py
"""

# ---- Context managers ----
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

# ---- Context managers ----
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

# ---- Pattern matching ----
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

# ---- The other else ----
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
