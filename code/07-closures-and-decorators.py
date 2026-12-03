"""Illustrated Advanced Python, lesson 7: Closures and decorators.

Run it with: python 07-closures-and-decorators.py
"""

# ---- Scopes and closures ----
rate = 0.2                      # global

def outer():
    label = "VAT"               # enclosing, for inner
    def inner(price):
        return f"{label}: {price * rate:.2f} ({len(label)} letters)"   # local, E, G, B
    return inner

print(outer()(50))

# ---- Scopes and closures ----
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step

tick = make_counter()
tock = make_counter()
print(tick(), tick(), tick(), tock())
print(tick.__code__.co_freevars, tick.__closure__[0].cell_contents)

# ---- Decorators ----
import functools
import time

def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        ms = (time.perf_counter() - start) * 1000
        print(f"{fn.__name__} took {ms:.0f} ms")
        return result
    return wrapper

@timed
def slow_add(a, b):
    time.sleep(0.05)
    return a + b

print(slow_add(2, 3))
print(slow_add.__name__, slow_add.__wrapped__)

# ---- Decorators ----
def plain(fn):
    def wrapper(*args):
        return fn(*args)
    return wrapper

@plain
def area(r):
    """Area of a circle."""
    return 3.14159 * r * r

print(area.__name__, area.__doc__)

# ---- More decorator shapes ----
import functools

def retry(times):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except ConnectionError as e:
                    print(f"attempt {attempt} failed: {e}")
            raise ConnectionError(f"gave up after {times} tries")
        return wrapper
    return decorator

calls = iter([False, False, True])

@retry(times=3)
def fetch():
    if not next(calls):
        raise ConnectionError("timeout")
    return "data"

print(fetch())

# ---- More decorator shapes ----
STEPS = {}

def step(name):
    def register(fn):
        STEPS[name] = fn
        return fn                 # unchanged
    return register

@step("clean")
def clean(rows):
    return [r.strip().lower() for r in rows]

@step("dedupe")
def dedupe(rows):
    return list(dict.fromkeys(rows))

rows = ["  Apple", "apple ", "Fig"]
for name in ["clean", "dedupe"]:
    rows = STEPS[name](rows)
print(sorted(STEPS), rows)

# ---- More decorator shapes ----
from functools import cache

calls = 0
def fib(n):
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)
fib(30)
print("plain:", calls)

calls = 0
@cache
def fib(n):
    global calls
    calls += 1
    return n if n < 2 else fib(n - 1) + fib(n - 2)
print(fib(30), "cached:", calls, fib.cache_info())
