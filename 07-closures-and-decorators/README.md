# Closures and decorators

What really happens when you put @something above a def.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 7 of 18 · [All lessons](../README.md) · [This lesson's code](../code/07-closures-and-decorators.py)*

---

## The big idea

A **closure** is a function that remembers variables from the function it was made in. A **decorator** is a function that takes your function and hands back a replacement, usually a closure that calls the original. `@timed` above `def f` is just `f = timed(f)`.

---

## Scopes and closures

![Four nested scopes: built-in around global around enclosing around local, with an arrow showing lookup goes outward.](images/legb.png)

To understand closures you first need to know how Python finds a name. It checks four places, from the inside out.

- **Local**: names assigned inside the function that is running now.
- **Enclosing**: names in any outer function this one was defined inside.
- **Global**: names at the top level of the module. **Built-in**: names Python always has, like `len`.

```python
rate = 0.2                      # global

def outer():
    label = "VAT"               # enclosing, for inner
    def inner(price):
        return f"{label}: {price * rate:.2f} ({len(label)} letters)"   # local, E, G, B
    return inner

print(outer()(50))
```

What it prints:

```text
VAT: 10.00 (3 letters)
```

The rule is decided when Python compiles the function, not when it runs. If a function *assigns* to a name anywhere in its body, that name is local everywhere in the body.

![make_counter returns step; step's __closure__ holds a cell with count = 3 that outlives the outer call.](images/closure.png)

A **closure** is a function plus the outer variables it uses. Python keeps those variables in small boxes called *cells* attached to the function.

- **1.** `count` belongs to `make_counter`. Normally it would vanish when `make_counter` returns.
- **2.** `nonlocal count` tells Python that `step` changes the *enclosing* `count`, not a new local one. Without it, `count += 1` would raise `UnboundLocalError`.
- Each call to `make_counter()` makes a fresh cell, so two counters never share a count.

```python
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
```

What it prints:

```text
1 2 3 1
('count',) 3
```

---

## Decorators

![The @timed syntax next to its meaning: slow_add = timed(slow_add). The name now points at a wrapper that calls the original.](images/decorator.png)

A **decorator** is a function that takes a function and returns a replacement. The `@` line is shorthand for one assignment.

- The decorator runs **once**, when the `def` is executed, usually when the module is imported.
- It returns a new function, often called `wrapper`. The name `slow_add` now points at the wrapper.
- The wrapper is a closure: it remembers the original function and calls it, doing extra work before and after.

```python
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
```

What it prints:

```text
slow_add took 50 ms
5
slow_add <function slow_add at 0x106a691c0>
```

`*args, **kwargs` lets the wrapper accept any arguments and pass them straight through, so one decorator fits any function.

![Two cards: without functools.wraps the wrapper shows its own name; with it, the original name and docstring are kept.](images/wraps.png)

Because the name now points at the wrapper, anything that inspects the function sees the wrapper. One line fixes that.

```python
def plain(fn):
    def wrapper(*args):
        return fn(*args)
    return wrapper

@plain
def area(r):
    """Area of a circle."""
    return 3.14159 * r * r

print(area.__name__, area.__doc__)
```

What it prints:

```text
wrapper None
```

---

## More decorator shapes

![Three boxes: retry(times=3) returns decorator, decorator(fn) returns wrapper, wrapper runs on every call.](images/factory.png)

`@timed` takes no settings. When you need some, like how many times to retry, you add one more outer function that takes the settings and returns a decorator.

```python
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
```

What it prints:

```text
attempt 1 failed: timeout
attempt 2 failed: timeout
data
```

![Two functions decorated with @step add themselves to a STEPS dict when the module is imported.](images/register.png)

A decorator does not have to wrap anything. It can just note the function down somewhere and hand it back. This is how many frameworks find your code: web routes, CLI commands, test fixtures, plug-ins.

```python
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
```

What it prints:

```text
['clean', 'dedupe'] ['apple', 'fig']
```

![Bar chart: computing fib(30) takes 2,692,537 calls without a cache and 31 calls with functools.cache.](images/cache.png)

Some decorators in the standard library are worth knowing by heart. `functools.cache` (and `lru_cache`, which has a size limit) stores each result keyed by its arguments.

```python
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
```

What it prints:

```text
plain: 2692537
832040 cached: 31 CacheInfo(hits=28, misses=31, maxsize=None, currsize=31)
```

Only cache functions whose answer depends on nothing but their arguments, and whose arguments are hashable.

---

## New words in this lesson

- **scope**: The region of code where a name can be seen: local, enclosing, global or built-in.
- **LEGB**: The order Python searches scopes: Local, Enclosing, Global, Built-in.
- **closure**: A function together with the outer variables it uses, kept alive in cells.
- **nonlocal**: Says a name belongs to the enclosing function, so the inner function can reassign it.
- **decorator**: A function that takes a function and returns a replacement. `@d` above `def f` means `f = d(f)`.
- **wrapper**: The replacement function a decorator returns; it calls the original.
- **functools.wraps**: Copies the original function's name and docstring onto the wrapper.
- **registry**: A dict or list that a decorator fills with functions so they can be found by name later.

## Summary

- Python looks up names Local, Enclosing, Global, then Built-in.
- A closure keeps the outer variables it uses alive. Use `nonlocal` to reassign one.
- `@d` above `def f` means `f = d(f)`. It runs once, at import time.
- Use `functools.wraps` on every wrapper. Add one more layer for decorators that take arguments.
- Decorators can also register functions, and `functools.cache` remembers answers.

---

**Previous:** [Lesson 6: Functions are objects](../06-functions-are-objects/README.md) · **Next:** [Lesson 8: Type hints that catch bugs](../08-type-hints/README.md) · [All lessons](../README.md)
