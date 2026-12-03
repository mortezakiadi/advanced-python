# Interfaces: protocols and ABCs

Three ways to say what an object must be able to do.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 10 of 18 · [All lessons](../README.md) · [This lesson's code](../code/10-protocols-and-abcs.py)*

---

## The big idea

Python code mostly asks "can this object do X?" rather than "is it class Y?". That is **duck typing**. A **Protocol** writes the expected shape down for the type checker. An **abstract base class** goes further: subclasses must inherit from it, and it can share code with them.

---

## Duck typing and protocols

![A real file, a StringIO and a custom FakeFeed class all go into count_words, which only calls .read().](images/duck.png)

Python code usually cares what an object *can do*, not what class it belongs to. That is **duck typing**. It is why the special methods from Lesson 1 work: `len` does not check for a list, it just calls `__len__`.

```python
import io

def count_words(src):
    return len(src.read().split())

class FakeFeed:
    def read(self):
        return "one two three"

print(count_words(io.StringIO("a b c d")), count_words(FakeFeed()))
```

What it prints:

```text
4 3
```

![A Readable Protocol with one read method; FakeFeed matches it without inheriting, and passing 42 is a mypy error.](images/protocol.png)

Duck typing is flexible but invisible: nothing says what `src` needs. A `typing.Protocol` names the required methods so mypy can check every call, while classes still don't have to inherit anything.

*Checked by mypy, not run:*

```python
from typing import Protocol

class Readable(Protocol):
    def read(self) -> str: ...

def count_words(src: Readable) -> int:
    return len(src.read().split())

class FakeFeed:
    def read(self) -> str:
        return "one two"

class Broken:
    def read(self) -> bytes:
        return b"one two"

count_words(FakeFeed())
count_words(Broken())
count_words(42)
```

What mypy says:

```text
example.py:18: error: Argument 1 to "count_words" has incompatible type "Broken"; expected "Readable"  [arg-type]
example.py:18: note: Following member(s) of "Broken" have conflicts:
example.py:18: note:     Expected:
example.py:18: note:         def read(self) -> str
example.py:18: note:     Got:
example.py:18: note:         def read(self) -> bytes
example.py:19: error: Argument 1 to "count_words" has incompatible type "int"; expected "Readable"  [arg-type]
```

`Broken` has a `read` method, but it returns `bytes`, so it does not fit the protocol. mypy reports the exact mismatch.

---

## Abstract base classes

![An Exporter ABC with an abstract write method; a subclass that defines write works, one that forgets it raises TypeError.](images/abc.png)

An **abstract base class** (ABC) is a base class that is not meant to be used directly. It lists methods every subclass must write, and it can share working code with them.

```python
from abc import ABC, abstractmethod

class Exporter(ABC):
    @abstractmethod
    def write(self, rows): ...

    def run(self, rows):
        print("exporting", len(rows))
        self.write(rows)

class CsvExporter(Exporter):
    def write(self, rows):
        print("\n".join(",".join(map(str, r)) for r in rows))

class JsonExporter(Exporter):
    pass

CsvExporter().run([(1, "a"), (2, "b")])
JsonExporter()                         # raises
```

What it prints:

```text
exporting 2
1,a
2,b
Traceback (most recent call last):
  ...
TypeError: Can't instantiate abstract class JsonExporter without an implementation for abstract method 'write'
```

![A table comparing duck typing, Protocols and ABCs on inheritance, documentation, checking and code sharing.](images/compare.png)

Each style answers a different need. A useful default: accept a Protocol in function arguments, and use an ABC when you write a family of classes that share code.



---

## Standard interfaces

![Writing __getitem__ and __len__ on a Sequence subclass adds __contains__, __iter__, __reversed__, index and count.](images/mixins.png)

The `collections.abc` module defines ABCs for the standard interfaces: `Iterable`, `Sequence`, `Mapping`, `MutableSet` and more. Their abstract methods are the minimum; the rest come built in, written in terms of that minimum.

```python
from collections.abc import Sequence

class Countdown(Sequence):
    def __init__(self, start):
        self.start = start
    def __getitem__(self, i):
        if not 0 <= i < self.start:
            raise IndexError(i)
        return self.start - i
    def __len__(self):
        return self.start

c = Countdown(5)
print(list(c), 3 in c, c.index(2), list(reversed(c)), isinstance(c, Sequence))
```

What it prints:

```text
[5, 4, 3, 2, 1] True 3 [1, 2, 3, 4, 5] True
```

Compare this with the Playlist in Lesson 1, which got iteration by luck of the fallback rule. Here the contract is explicit, and `index` and `count` come along too.

![A runtime_checkable Closable protocol: isinstance is True for an open file and False for 42.](images/runtime.png)

Protocols are mainly for mypy, but sometimes you need to check at runtime. `@runtime_checkable` allows `isinstance`, with one limit: it only looks for the method names.

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closable(Protocol):
    def close(self) -> None: ...

with open("notes.txt", encoding="utf-8") as f:
    print(isinstance(f, Closable), isinstance(42, Closable))
```

What it prints:

```text
True False
```

---

## New words in this lesson

- **duck typing**: Using an object for what it can do, without checking its class.
- **interface**: The set of methods and attributes that code expects an object to have.
- **Protocol**: A `typing` class that describes an interface by shape; any class with those methods fits, no inheritance needed.
- **structural typing**: Fitting a type by having the right shape. Protocols use it.
- **nominal typing**: Fitting a type by inheriting from it by name. ABCs use it.
- **ABC**: Abstract base class: a base that lists required methods and can share code with subclasses.
- **@abstractmethod**: Marks a method every subclass must write before it can be built.
- **collections.abc**: Standard ABCs like `Sequence` and `Mapping` that fill in extra methods for you.

## Summary

- Python code usually relies on what an object can do: duck typing.
- A `Protocol` writes that expectation down so mypy can check it, without inheritance.
- An ABC forces subclasses to write certain methods and can share code with them.
- Accept Protocols in arguments; use ABCs for families of your own classes.
- `collections.abc` turns a few methods into a full standard interface.

---

**Previous:** [Lesson 9: A Pythonic object](../09-a-pythonic-object/README.md) · **Next:** [Lesson 11: Inheritance, for better or worse](../11-inheritance-and-composition/README.md) · [All lessons](../README.md)
