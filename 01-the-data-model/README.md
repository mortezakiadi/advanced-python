# The data model: how Python talks to your objects

Why len(x), x[0] and a + b work on lists, strings and your own classes alike.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 1 of 18 · [All lessons](../README.md) · [This lesson's code](../code/01-the-data-model.py)*

---

## The big idea

Python does not have one set of rules for built-in types and another for yours. Every piece of syntax is a call to a **special method**, like `__len__` or `__add__`. Write those methods on your class, and the syntax works on it exactly as it does on a list.

---

## The deal between you and Python

![Eight pieces of everyday syntax on the left, each with an arrow to the special method Python calls on the right.](images/syntax.png)

Python has a short list of method names with two underscores on each side, like `__len__`. People call them **special methods** or **dunder methods** ("double underscore"). When you write `len(x)`, Python does not look inside `x` itself. It calls `x.__len__()` and uses the answer.

- Each row of the picture is one deal between you and Python: write the method on the right, and the syntax on the left starts working on your object.
- You almost never call these methods yourself. You write them, and Python calls them for you when someone uses the syntax.
- This set of rules is called the **Python data model**. It is the reason a list, a file, a NumPy array and your own class can all be used with the same `len`, `[ ]`, `for` and `+`.

```python
words = ["red", "green", "blue"]
print(len(words), words.__len__())
print(words[1], words.__getitem__(1))
print("blue" in words, words.__contains__("blue"))
print(3 + 4, (3).__add__(4))
```

What it prints:

```text
3 3
green green
True True
7 7
```

---

## Getting a lot from a little

![A Playlist class with only __len__ and __getitem__, and a list of seven things that work on it.](images/freebies.png)

You do not need to write a method for every feature. Python builds a lot on top of a few methods, so a tiny class can feel like a real collection.

- **1. `__len__`** answers `len(p)`, and also lets `reversed` and `random.choice` know how many items there are.
- **2. `__getitem__`** answers `p[i]`. Because it passes the index straight to a list, slices like `p[1:3]` and negative indexes like `p[-1]` work too.
- A `for` loop needs `__iter__`. When a class has no `__iter__`, Python falls back to calling `__getitem__` with 0, 1, 2 and so on until it gets an `IndexError`. The `in` operator then works through that loop.

```python
import random

class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)

    def __len__(self):
        return len(self._songs)

    def __getitem__(self, i):
        return self._songs[i]

p = Playlist(["Hey", "Yesterday", "Help", "Something"])
print(len(p), p[0], p[-1], p[1:3])
print([s.upper() for s in p])
print("Help" in p, list(reversed(p)))
random.seed(1)
print(random.choice(p))
```

What it prints:

```text
4 Hey Something ['Yesterday', 'Help']
['HEY', 'YESTERDAY', 'HELP', 'SOMETHING']
True ['Something', 'Help', 'Yesterday', 'Hey']
Yesterday
```

This is the main idea of the lesson: you plug into Python by writing the methods it expects, not by inheriting from a special base class.

---

## Operators

![A flowchart: a + b first calls a.__add__(b); if that returns NotImplemented, Python calls b.__radd__(a); if that also returns NotImplemented, it raises TypeError.](images/add.png)

An operator involves two objects, and either one may know how to do it. Python has a fixed order for asking.

- **1.** Python calls `a.__add__(b)`. If the left object can handle the right one, it returns the answer.
- **2.** If it cannot, it must return the special value `NotImplemented` (not raise an error). Python then asks the right object with the *reflected* method `b.__radd__(a)`.
- **3.** If both say `NotImplemented`, Python raises `TypeError`. This is the error you see for `1 + 'a'`.

```python
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        if isinstance(other, Money):
            return Money(self.cents + other.cents)
        if isinstance(other, int):
            return Money(self.cents + other)
        return NotImplemented          # let the other object try

    def __radd__(self, other):         # called for  int + Money
        return self.__add__(other)

    def __repr__(self):
        return f"Money({self.cents})"

print(Money(150) + Money(250))
print(Money(150) + 50)
print(50 + Money(150))                 # int.__add__ says NotImplemented, so Money.__radd__ runs
print(sum([Money(1), Money(2), Money(3)]))   # sum starts at 0, so it needs __radd__
```

What it prints:

```text
Money(400)
Money(200)
Money(200)
Money(6)
```

The last line shows why `__radd__` matters in practice. `sum` starts from `0`, so its very first step is `0 + Money(1)`.

---

## Text and truth

![Two cards: __repr__ is for developers and debugging, __str__ is for end users.](images/repr.png)

The default text for an object is something like `<Money object at 0x10c3...>`, which tells you nothing. Two special methods fix that, and they serve different readers.

```python
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __repr__(self):
        return f"Money({self.cents!r})"

    def __str__(self):
        return f"${self.cents / 100:.2f}"

m = Money(150)
print(m)            # __str__
print(repr(m))      # __repr__
print([m, m])       # containers show their items with __repr__
print(f"{m} and {m!r}")
```

What it prints:

```text
$1.50
Money(150)
[Money(150), Money(150)]
$1.50 and Money(150)
```

![Three steps for deciding truth: try __bool__, then __len__, otherwise true.](images/truth.png)

Writing `if playlist:` is shorter than `if len(playlist) > 0:`. It works because of a three-step rule.

```python
class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)
    def __len__(self):
        return len(self._songs)

print(bool(Playlist([])), bool(Playlist(["Help"])))
print(bool(object()), bool(0), bool(""), bool(None), bool([0]))
```

What it prints:

```text
False True
True False False False True
```

`bool([0])` is `True`: the list has one item, and it does not matter that the item itself is false.

---

## New words in this lesson

- **special method**: A method whose name starts and ends with two underscores, like `__len__`. Python calls it for you when you use the matching syntax.
- **dunder**: Short for "double underscore". `__len__` is read "dunder len".
- **data model**: The full list of special methods and the rules for when Python calls each one.
- **NotImplemented**: A special value an operator method returns to say "I can't do this, ask the other object". It is not the same as the `NotImplementedError` exception.
- **reflected method**: The right-hand version of an operator, like `__radd__`, used when the left object gives up.
- **__repr__ and __str__**: The developer text and the user text for an object.
- **truthiness**: Whether an object counts as true in an `if`. Decided by `__bool__`, then `__len__`, else true.

## Summary

- Syntax like `len(x)`, `x[i]`, `a + b` and `print(x)` is Python calling a special method on the object.
- Write `__len__` and `__getitem__`, and a class gets `for`, `in`, slicing, `reversed` and `random.choice` for free.
- Operator methods return `NotImplemented` to let the other object try its reflected method, such as `__radd__`.
- `__repr__` is for developers, `__str__` is for users. Always write `__repr__`.
- Truth is `__bool__`, then `__len__`, otherwise true.

---

**Next:** [Lesson 2: Sequences, dicts and sets](../02-sequences-dicts-and-sets/README.md) · [All lessons](../README.md)
