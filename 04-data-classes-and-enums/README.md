# Data classes, records and enums

Let Python write the boring methods, and make bad values impossible to build.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 4 of 18 · [All lessons](../README.md) · [This lesson's code](../code/04-data-classes-and-enums.py)*

---

## The big idea

Most classes you write just hold data. `@dataclass` writes their `__init__`, `__repr__` and `__eq__` from a list of typed fields, `__post_init__` refuses invalid values, and an `Enum` replaces magic strings with names that cannot be misspelled.

---

## Data classes

![A short dataclass with three fields, and the __init__, __repr__ and __eq__ methods it generates.](images/generate.png)

Classes that mostly hold data need the same three methods again and again. `@dataclass` reads the annotated fields and writes them for you.

```python
from dataclasses import dataclass

@dataclass
class Order:
    item: str
    qty: int
    price: float = 0.0

a = Order("pen", 2, 1.5)
print(a)
print(a == Order("pen", 2, 1.5), a.qty * a.price)
print(Order("pen", "two"))          # no error: the hint is not checked
```

What it prints:

```text
Order(item='pen', qty=2, price=1.5)
True 3.0
Order(item='pen', qty='two', price=0.0)
```

The last line shows the catch: `qty` was annotated `int` but accepted a string. Type hints are checked by tools like mypy (Lesson 8), not by Python when the code runs.

![A table of dataclass options: frozen, order, slots, kw_only and default_factory.](images/options.png)

The decorator takes switches. These five cover most real code.

```python
from dataclasses import dataclass, field, FrozenInstanceError

@dataclass(frozen=True, order=True)
class Version:
    major: int
    minor: int

print(sorted([Version(1, 10), Version(1, 2), Version(0, 9)]))
print({Version(1, 0): "first release"})

@dataclass
class Cart:
    items: list[str] = field(default_factory=list)   # a new list per cart

c1, c2 = Cart(), Cart()
c1.items.append("pen")
print(c1, c2)
Version(1, 0).major = 2                              # raises
```

What it prints:

```text
[Version(major=0, minor=9), Version(major=1, minor=2), Version(major=1, minor=10)]
{Version(major=1, minor=0): 'first release'}
Cart(items=['pen']) Cart(items=[])
Traceback (most recent call last):
  ...
FrozenInstanceError: cannot assign to field 'major'
```

Writing `items: list = []` directly is refused by `@dataclass`, because every instance would share one list. Lesson 5 shows why that shared list is a trap.

---

## Records that keep their promises

![A frozen Percent dataclass whose __post_init__ raises ValueError if the value is outside 0 to 100.](images/postinit.png)

A rule that must always hold for an object, such as "a percent is between 0 and 100", is called an **invariant**. Check it once, when the object is made, and freeze the object so nobody can break it later.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Percent:
    value: float

    def __post_init__(self):
        if not 0 <= self.value <= 100:
            raise ValueError(f"{self.value} is not 0-100")

print(Percent(42))
Percent(140)            # raises
```

What it prints:

```text
Percent(value=42)
Traceback (most recent call last):
  ...
ValueError: 140 is not 0-100
```

Together, `frozen=True` and `__post_init__` let the type itself carry a promise. A function that takes a `Percent` knows the value is valid without checking.

![A table comparing tuple, NamedTuple, TypedDict, dataclass and pydantic BaseModel.](images/builders.png)

Python has several ways to give names to a bundle of values. They differ in whether you can change them and how much they check.

- `NamedTuple` is still a tuple: you can unpack it and index it, and it is immutable.
- `TypedDict` is only a type hint for a plain dict. Nothing changes at runtime.
- **pydantic** is a popular third-party library (`pip install pydantic`). Unlike a dataclass, it checks and converts values when the object is built, which is what you want for data arriving from users, files or APIs.

```python
from typing import NamedTuple
from pydantic import BaseModel, ValidationError

class Point(NamedTuple):
    x: float
    y: float

p = Point(1.0, 2.0)
x, y = p
print(p, p[0], x + y)

class OrderIn(BaseModel):
    item: str
    qty: int

print(OrderIn(item="pen", qty="2"))          # "2" is converted to 2
try:
    OrderIn(item="pen", qty="two")
except ValidationError as e:
    print(e.errors()[0]["msg"])
```

What it prints:

```text
Point(x=1.0, y=2.0) 1.0 3.0
item='pen' qty=2
Input should be a valid integer, unable to parse string as an integer
```

---

## Enums

![Left: a misspelled status string silently fails a comparison. Right: a misspelled Enum member raises an error at once.](images/enum.png)

When a value can only be one of a fixed few, a plain string invites typos. An **Enum** names each allowed value once.

```python
from enum import Enum, auto

class Status(Enum):
    PENDING = "pending"
    SHIPPED = "shipped"
    DELIVERED = "delivered"

print(Status.SHIPPED, Status.SHIPPED.value, Status("shipped") is Status.SHIPPED)
print([s.name for s in Status])

class Size(Enum):
    S = auto()
    M = auto()
    L = auto()
print(list(Size))
Status.SHIPED                                  # raises
```

What it prints:

```text
Status.SHIPPED shipped True
['PENDING', 'SHIPPED', 'DELIVERED']
[<Size.S: 1>, <Size.M: 2>, <Size.L: 3>]
Traceback (most recent call last):
  ...
AttributeError: type object 'Status' has no attribute 'SHIPED'
```

`Status('shipped')` looks a member up by value, which is how you turn text from a database or form back into an Enum.

![Three Flag members READ, WRITE and EXECUTE with values 1, 2 and 4, and READ | WRITE combined into 3.](images/flag.png)

Some choices are not one-of-a-few but any-mix-of-a-few, like file permissions. `Flag` handles that.

```python
from enum import Flag, auto

class Perm(Flag):
    READ = auto()
    WRITE = auto()
    EXECUTE = auto()

perm = Perm.READ | Perm.WRITE
print(perm, perm.value)
print(Perm.WRITE in perm, Perm.EXECUTE in perm)
```

What it prints:

```text
Perm.READ|WRITE 3
True False
```

---

## New words in this lesson

- **@dataclass**: A decorator that generates `__init__`, `__repr__` and `__eq__` from a class's annotated fields.
- **frozen**: A dataclass whose fields cannot be reassigned after it is made. It is also hashable.
- **default_factory**: A function a dataclass calls to make a fresh default value for each instance.
- **invariant**: A rule that must always be true for an object, such as a percent being between 0 and 100.
- **__post_init__**: A method a dataclass runs right after its generated `__init__`; the natural place to check invariants.
- **NamedTuple**: A tuple with field names and types.
- **pydantic**: A third-party library whose models check and convert data at runtime.
- **Enum**: A class whose members are a fixed set of named values.
- **Flag**: An Enum whose members can be combined with `|`.

## Summary

- `@dataclass` turns annotated fields into `__init__`, `__repr__` and `__eq__`.
- `frozen=True` makes records immutable and hashable. Use `field(default_factory=list)` for mutable defaults.
- Check invariants in `__post_init__` so every object that exists is valid.
- Use `NamedTuple` for light records, dataclasses for most records, and pydantic for outside data.
- Use `Enum` instead of magic strings, and `Flag` when values combine.

---

**Previous:** [Lesson 3: Text versus bytes](../03-text-and-bytes/README.md) · **Next:** [Lesson 5: Names, references and mutability](../05-names-and-mutability/README.md) · [All lessons](../README.md)
