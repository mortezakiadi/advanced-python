# Type hints that catch bugs

Hints Python ignores and mypy reads, and the bugs they catch before your code runs.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 8 of 18 · [All lessons](../README.md) · [This lesson's code](../code/08-type-hints.py)*

---

## The big idea

A **type hint** is a promise about what a value will be. Python stores the promise and moves on. A **type checker** like mypy reads every promise and every call, and tells you, before the code runs, where they disagree.

---

## What hints are for

![One annotated function going two ways: Python runs it and ignores the hints, mypy reads it and checks the hints.](images/readers.png)

A **type hint** says what kind of value a name should hold. Python itself does not enforce it. Separate tools, called **type checkers**, read your code and point out mismatches. mypy is the original one; pyright is another.

```python
def total(prices: list[float]) -> float:
    return sum(prices)

print(total([1.5, 2.5]))
print(total.__annotations__)
print(total({1: "a", 2: "b"}))      # a dict, not a list: Python does not complain
```

What it prints:

```text
4.0
{'prices': list[float], 'return': <class 'float'>}
3
```

This is called **gradual typing**: you can add hints to one function at a time, and code without hints keeps working.

![Code where find_user returns str | None and greet calls .upper() without checking; mypy reports the None case.](images/none.png)

The most common runtime crash in Python is calling a method on `None`. A hint like `str | None` makes the possibility visible, and mypy makes sure every caller handles it.

- **1.** `name` might be `None`, and `None` has no `.upper()`. The program would crash only for an unknown user, maybe weeks later in production. mypy reports it now.

*Checked by mypy, not run:*

```python
USERS: dict[int, str] = {1: "ana"}

def find_user(uid: int) -> str | None:
    return USERS.get(uid)

def greet(uid: int) -> str:
    name = find_user(uid)
    return "Hi " + name.upper()
```

What mypy says:

```text
example.py:8: error: Item "None" of "str | None" has no attribute "upper"  [union-attr]
```

The fix is a check that mypy understands. After `if name is None: return 'Hi stranger'`, mypy knows `name` is a `str` on the next line. This is called **narrowing**.

*Checked by mypy, not run:*

```python
USERS: dict[int, str] = {1: "ana"}

def find_user(uid: int) -> str | None:
    return USERS.get(uid)

def greet(uid: int) -> str:
    name = find_user(uid)
    if name is None:
        return "Hi stranger"
    return "Hi " + name.upper()
```

What mypy says:

```text
Success: no issues found
```

---

## Writing hints

![A table of common type hints: built-in types, containers, tuples, X | None, Literal, Callable, Final and Any.](images/vocab.png)

A small set of hints covers most code. The ones from `typing` (`Literal`, `Callable`, `Final`, `Any`) need an import.

*Checked by mypy, not run:*

```python
from typing import Callable, Final, Literal

MAX_RETRIES: Final = 3

def open_log(path: str, mode: Literal["r", "w"]) -> None: ...

def apply(fn: Callable[[int], str], x: int) -> str:
    return fn(x)

open_log("app.log", "a")
apply(len, 3)
MAX_RETRIES = 4
```

What mypy says:

```text
example.py:10: error: Argument 2 to "open_log" has incompatible type "Literal['a']"; expected "Literal['r', 'w']"  [arg-type]
example.py:11: error: Argument 1 to "apply" has incompatible type "Callable[[Sized], int]"; expected "Callable[[int], str]"  [arg-type]
example.py:12: error: Cannot assign to final name "MAX_RETRIES"  [misc]
```

Three lines, three mistakes, each caught: a mode that is not allowed, a function of the wrong shape, and a reassigned constant.

![Three calls to first: list[int] gives int, list[str] gives str, list[Order] gives Order.](images/generic.png)

Some functions work on any type but keep it: whatever goes in comes out. A **type variable** `T` says exactly that, so mypy still knows the result type at each call.

*Checked by mypy, not run:*

```python
from typing import TypeVar

T = TypeVar("T")

def first(items: list[T]) -> T:
    return items[0]

n = first([3, 1, 2])
s = first(["a", "b"])
reveal_type(n)
reveal_type(s)
s + 1
```

What mypy says:

```text
example.py:10: note: Revealed type is "builtins.int"
example.py:11: note: Revealed type is "builtins.str"
example.py:12: error: Unsupported operand types for + ("str" and "int")  [operator]
```

`reveal_type` is a helper only mypy understands: it asks mypy to print what it thinks a type is. Python 3.12 added a shorter spelling, `def first[T](items: list[T]) -> T`, that needs no `TypeVar` line; this page uses the older form because every type checker supports it.

---

## Hints that prevent mix-ups

![UserId and OrderId are both ints; passing a UserId to cancel(order: OrderId) runs in Python but mypy reports it.](images/newtype.png)

Many bugs come from passing the right kind of value with the wrong meaning: a user id where an order id belongs. `NewType` gives each meaning its own name at zero runtime cost.

*Checked by mypy, not run:*

```python
from typing import NewType

UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)

def cancel(order: OrderId) -> None: ...

uid = UserId(42)
cancel(uid)
cancel(OrderId(7))
```

What mypy says:

```text
example.py:9: error: Argument 1 to "cancel" has incompatible type "UserId"; expected "OrderId"  [arg-type]
```

This idea, making wrong code look wrong to the checker, comes up again with Enums (Lesson 4) and Protocols (Lesson 10).

![Two cards: mypy checks your own code without running it; pydantic checks outside data at runtime using the same hints.](images/runtime.png)

mypy cannot know what a user will type or what an API will send. For that boundary you need a check that runs. pydantic's `validate_call` reads ordinary hints and enforces them on every call.

```python
from pydantic import validate_call, ValidationError

@validate_call
def set_volume(level: int) -> str:
    return f"volume {level}"

print(set_volume("7"))          # converted to int
try:
    set_volume("loud")
except ValidationError as e:
    print(e.error_count(), "error:", e.errors()[0]["type"])
```

What it prints:

```text
volume 7
1 error: int_parsing
```

---

## New words in this lesson

- **type hint**: A note saying what type a name should hold, like `x: int`. Not enforced by Python.
- **type checker**: A tool such as mypy or pyright that reads hints and reports mismatches without running the code.
- **gradual typing**: Adding hints bit by bit; unhinted code still works.
- **narrowing**: A check like `if x is None:` that lets the checker treat `x` as a more specific type afterwards.
- **Literal**: A hint allowing only certain exact values.
- **generic**: A function or class that works for any type and keeps track of which one, using a type variable.
- **type variable**: A placeholder type such as `T`, filled in at each use.
- **NewType**: A distinct type name for an existing type, used to stop values with different meanings being mixed.

## Summary

- Python stores type hints but does not check them. mypy and pyright do, without running the code.
- `X | None` makes missing values visible, and narrowing with `is None` handles them.
- A dozen hints (`list[int]`, `Literal`, `Callable`, `Final` ...) cover most code.
- Generics with a type variable keep the output type tied to the input type.
- `NewType` stops mix-ups at no runtime cost. Use pydantic where data enters from outside.

---

**Previous:** [Lesson 7: Closures and decorators](../07-closures-and-decorators/README.md) · **Next:** [Lesson 9: A Pythonic object](../09-a-pythonic-object/README.md) · [All lessons](../README.md)
