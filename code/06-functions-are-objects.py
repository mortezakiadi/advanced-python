"""Illustrated Advanced Python, lesson 6: Functions are objects.

Run it with: python 06-functions-are-objects.py
"""

# ---- Functions are values ----
def greet(name, punct="!"):
    """Say hello."""
    return f"Hello {name}{punct}"

hello = greet
print(hello("Ana"), type(greet).__name__)
print(greet.__name__, greet.__doc__, greet.__defaults__)
tools = {"greet": greet, "shout": str.upper}
print(tools["shout"](tools["greet"]("Bo")))

# ---- Functions are values ----
words = ["kiwi", "fig", "banana", "apple"]
print(sorted(words, key=len))
print(sorted(words, key=lambda w: w[-1]))      # by last letter
print(max(words, key=len))

# ---- Working with functions ----
from functools import reduce
from operator import add

xs = [3, 8, 1, 6]
print(list(map(lambda x: x * 10, xs)), [x * 10 for x in xs])
print(list(filter(lambda x: x > 2, xs)), [x for x in xs if x > 2])
print(reduce(add, xs, 0), sum(xs))
print(list(map(str.strip, ["  a ", " b"])))

# ---- Working with functions ----
from functools import partial

def power(base, exp):
    return base ** exp

square = partial(power, exp=2)
print(square(7), [square(n) for n in range(5)])
print(square.func.__name__, square.keywords)

# ---- Strategies ----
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

# ---- Strategies ----
class PerKg:
    def __init__(self, rate):
        self.rate = rate
    def __call__(self, order):
        return round(self.rate * order.weight_kg, 2)

express = PerKg(2.5)
print(express(Order(10.0, 2.0)), callable(express), callable(42))
