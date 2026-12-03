# Functions are objects

Pass functions in, return them, keep them in a dict: functions are values too.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 6 of 18 · [All lessons](../README.md) · [This lesson's code](../code/06-functions-are-objects.py)*

---

## The big idea

A function in Python is an **object**, like a number or a list. You can give it more names, keep it in a dict, pass it to another function and return it. That single fact makes `key=`, strategies, callbacks and decorators possible.

---

## Functions are values

![A def statement and the function object it creates, with attributes __name__, __doc__, __defaults__ and __code__, labelled by two names.](images/object.png)

In Python, functions are **first-class objects**: they can do everything other values can. `def` builds a function object and ties a name to it, exactly as `=` would.

- `hello = greet` does not call anything. It adds a second name to the same function, like the list labels in Lesson 5.
- The function carries its own facts: its name, its docstring, its default values, and its compiled code. Calling it with `()` runs its `__call__`.

```python
def greet(name, punct="!"):
    """Say hello."""
    return f"Hello {name}{punct}"

hello = greet
print(hello("Ana"), type(greet).__name__)
print(greet.__name__, greet.__doc__, greet.__defaults__)
tools = {"greet": greet, "shout": str.upper}
print(tools["shout"](tools["greet"]("Bo")))
```

What it prints:

```text
Hello Ana! function
greet Say hello. ('!',)
HELLO BO!
```

The last two lines put functions in a dict and look them up by name. That small idea is the start of every plug-in system, including the capstone.

![Four words go through len to get keys 4, 3, 6, 5, then come out sorted by those keys: fig, kiwi, apple, banana.](images/key.png)

A function that takes another function as an argument is a **higher-order function**. `sorted`, `max`, `min`, `map` and `filter` all are.

```python
words = ["kiwi", "fig", "banana", "apple"]
print(sorted(words, key=len))
print(sorted(words, key=lambda w: w[-1]))      # by last letter
print(max(words, key=len))
```

What it prints:

```text
['fig', 'kiwi', 'apple', 'banana']
['banana', 'apple', 'fig', 'kiwi']
banana
```

`lambda w: w[-1]` is a small function without a name, written inline. Use `lambda` only for short, one-expression functions like this. Anything longer deserves a `def` and a name.

---

## Working with functions

![Four rows pairing map, filter and reduce calls with the equivalent list comprehension or built-in.](images/mapfilter.png)

Older functional languages build everything from `map`, `filter` and `reduce`. Python has them, but a comprehension usually says the same thing more plainly.

```python
from functools import reduce
from operator import add

xs = [3, 8, 1, 6]
print(list(map(lambda x: x * 10, xs)), [x * 10 for x in xs])
print(list(filter(lambda x: x > 2, xs)), [x for x in xs if x > 2])
print(reduce(add, xs, 0), sum(xs))
print(list(map(str.strip, ["  a ", " b"])))
```

What it prints:

```text
[30, 80, 10, 60] [30, 80, 10, 60]
[3, 8, 6] [3, 8, 6]
18 18
['a', 'b']
```

![power(base, exp) passed through partial with exp=2 becomes square(base), and square(7) gives 49.](images/partial.png)

Sometimes you have a function with too many arguments for the place you want to use it. `partial` fixes some of them now and leaves the rest for later.

```python
from functools import partial

def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
print(square(7), [square(n) for n in range(5)])
print(square.func.__name__, square.keywords)
```

What it prints:

```text
49 [0, 1, 4, 9, 16]
power {'exp': 2}
```

---

## Strategies

![Three shipping functions with the same shape feed into checkout, which calls whichever one it is given.](images/strategy.png)

A **strategy** is one interchangeable way of doing a job. In languages without first-class functions, each strategy needs its own class. In Python, a function is enough.

```python
from dataclasses import dataclass

@dataclass
class Order:
    total: float
    weight_kg: float

def flat_rate(order):
    return 5.00

def by_weight(order):
    return round(1.20 * order.weight_kg, 2)

def free_over_50(order):
    return 0.0 if order.total >= 50 else 7.50

def checkout(order, rule):
    return order.total + rule(order)

order = Order(total=42.0, weight_kg=3.5)
for rule in (flat_rate, by_weight, free_over_50):
    print(f"{rule.__name__:13} {checkout(order, rule):6.2f}")
cheapest = min((flat_rate, by_weight, free_over_50), key=lambda r: r(order))
print("cheapest:", cheapest.__name__)
```

What it prints:

```text
flat_rate      47.00
by_weight      46.20
free_over_50   49.50
cheapest: by_weight
```

The last line treats the strategies as data: it puts them in a tuple and picks the cheapest with `min`.

![Three kinds of callable: functions, classes, and instances whose class defines __call__.](images/callable.png)

Python does not care what kind of object you call, only that it has `__call__`. Strategies can therefore be functions or objects, whichever fits.

```python
class PerKg:
    def __init__(self, rate):
        self.rate = rate
    def __call__(self, order):
        return round(self.rate * order.weight_kg, 2)

express = PerKg(2.5)
print(express(Order(10.0, 2.0)), callable(express), callable(42))
```

What it prints:

```text
5.0 True False
```

---

## New words in this lesson

- **first-class object**: A value you can store, pass and return. In Python, functions are first-class.
- **higher-order function**: A function that takes or returns another function, like `sorted` with `key=`.
- **lambda**: A short function without a name, written as one expression: `lambda x: x * 2`.
- **comprehension**: `[f(x) for x in xs if ok(x)]`: builds a list in one readable line.
- **partial**: `functools.partial` makes a new function with some arguments already filled in.
- **strategy**: One interchangeable way of doing a job, chosen at runtime. In Python, often just a function.
- **callable**: Anything you can call with `( )`: functions, classes, and objects with `__call__`.

## Summary

- `def` makes a function object and gives it a name. Functions have attributes and can be stored and passed.
- Higher-order functions like `sorted(key=...)` take a function and call it for you.
- Prefer comprehensions to `map` and `filter` unless you already have a named function.
- `partial` pre-fills arguments. Strategies can be plain functions with the same shape.
- Anything with `__call__` is callable, so an object can stand in for a function when it needs state.

---

**Previous:** [Lesson 5: Names, references and mutability](../05-names-and-mutability/README.md) · **Next:** [Lesson 7: Closures and decorators](../07-closures-and-decorators/README.md) · [All lessons](../README.md)
