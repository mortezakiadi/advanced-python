# A Pythonic object

Build one class carefully, a 2-D vector, so it behaves like the built-ins.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 9 of 18 · [All lessons](../README.md) · [This lesson's code](../code/09-a-pythonic-object.py)*

---

## The big idea

Lesson 1 showed that syntax calls special methods. This lesson uses that to build one small class properly: it prints well, unpacks, compares, hashes, formats and stays read-only. Along the way you meet properties, classmethods and `__slots__`.

---

## A class that feels built in

![Five rows: __repr__, __iter__, __eq__ and __hash__, __abs__ and __bool__, __format__, each with the behaviour it enables.](images/checklist.png)

A **Pythonic object** behaves like the built-in types, so people can use it without reading its docs. Lesson 1 showed the mechanism. This lesson builds one class carefully, a 2-D vector.

```python
import math

class Vector:
    def __init__(self, x, y):
        self._x = float(x)
        self._y = float(y)

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def __iter__(self):
        yield self._x
        yield self._y

    def __repr__(self):
        return f"{type(self).__name__}({self._x!r}, {self._y!r})"

    def __eq__(self, other):
        if not isinstance(other, Vector):
            return NotImplemented
        return tuple(self) == tuple(other)

    def __hash__(self):
        return hash((self._x, self._y))

    def __abs__(self):
        return math.hypot(self._x, self._y)

    def __bool__(self):
        return bool(abs(self))

    def __format__(self, spec=""):
        return "(" + ", ".join(format(c, spec) for c in self) + ")"

v = Vector(3, 4)
x, y = v
print(v, x, y, abs(v), bool(Vector(0, 0)))
print(v == Vector(3, 4), {v: "here"}[Vector(3, 4)])
print(f"{v:.1f}  {v:.3e}")
```

What it prints:

```text
Vector(3.0, 4.0) 3.0 4.0 5.0 False
True here
(3.0, 4.0)  (3.000e+00, 4.000e+00)
```

`__iter__` is written as a generator here (two `yield` lines). Lesson 12 explains how that works. For now: it makes unpacking and `tuple(v)` possible.

---

## Equality, hashing and constructors

![a == b must imply hash(a) == hash(b); the easy way is to hash the same fields that __eq__ compares and keep them read-only.](images/hashrule.png)

Defining `__eq__` switches off the default `__hash__`, so an object with only `__eq__` cannot be a dict key. When you add `__hash__` back, it has to follow one rule.

```python
class OnlyEq:
    def __eq__(self, other):
        return True

print(OnlyEq.__hash__)
v.x = 10                # raises
```

What it prints:

```text
None
Traceback (most recent call last):
  ...
AttributeError: property 'x' of 'Vector' object has no setter
```

The **property** with no setter makes `v.x = 10` fail, so the hash can never go stale. `@property` turns a method into something you read like an attribute; Lesson 16 shows how it works inside.

![A table comparing ordinary methods (self), classmethods (cls) and staticmethods (no automatic argument).](images/methods.png)

A class often needs more than one way to be built: from coordinates, from an angle, from a string. A **classmethod** receives the class itself, so it works for subclasses too.

```python
class Vector2(Vector):
    @classmethod
    def from_polar(cls, r, angle):
        return cls(r * math.cos(angle), r * math.sin(angle))

    @classmethod
    def parse(cls, text):
        x, y = text.strip("()").split(",")
        return cls(x, y)

print(Vector2.from_polar(2, 0), Vector2.parse("(1.5, -2)"))
```

What it prints:

```text
Vector2(2.0, 0.0) Vector2(1.5, -2.0)
```

Because they call `cls(...)` rather than `Vector(...)`, both build a `Vector2`. That is the reason to prefer `@classmethod` over `@staticmethod` for constructors.

---

## Memory and privacy

![Bar chart: 100,000 normal objects use 12.0 MB, with __slots__ 8.8 MB.](images/slots.png)

Every normal instance carries a `__dict__` for its attributes. `__slots__` replaces it with a fixed list of named places. The numbers in the picture were measured while building this page.

```python
class Pixel:
    __slots__ = ("x", "y")
    def __init__(self, x, y):
        self.x, self.y = x, y

p = Pixel(1, 2)
print(hasattr(p, "__dict__"), Pixel.x)
p.color = "red"            # raises
```

What it prints:

```text
False <member 'x' of 'Pixel' objects>
Traceback (most recent call last):
  ...
AttributeError: 'Pixel' object has no attribute 'color'
```

The cost: you can no longer add attributes that are not listed. Use slots for classes with very many instances, not by default. `@dataclass(slots=True)` from Lesson 4 writes them for you.

![Two cards: _x is internal by convention; __x is renamed by Python to _ClassName__x to avoid subclass clashes.](images/private.png)

Python trusts its users. A leading underscore is a message to other programmers, not a lock.

```python
class Account:
    def __init__(self):
        self._note = "internal"
        self.__pin = 1234

a = Account()
print(a._note, a._Account__pin)
print([n for n in vars(a)])
```

What it prints:

```text
internal 1234
['_note', '_Account__pin']
```

---

## New words in this lesson

- **Pythonic object**: An object that supports the usual syntax (printing, unpacking, ==, formatting) through special methods.
- **property**: A method you read like an attribute. With no setter, it makes the attribute read-only.
- **hash rule**: Objects that compare equal must have the same hash.
- **classmethod**: A method that receives the class as its first argument; ideal for other constructors.
- **staticmethod**: A plain function stored in a class; it receives no automatic argument.
- **__slots__**: A fixed list of attribute names that replaces the per-instance `__dict__` and saves memory.
- **name mangling**: Python renaming `__x` inside a class to `_ClassName__x`.

## Summary

- A handful of special methods makes a class behave like a built-in type.
- If `a == b`, then `hash(a) == hash(b)`. Hash the same fields `__eq__` uses and keep them read-only.
- Use `@classmethod` for other constructors so subclasses get the right type.
- `__slots__` saves memory for many instances, at the cost of adding attributes freely.
- `_x` means internal by agreement; `__x` is renamed to avoid subclass clashes.

---

**Previous:** [Lesson 8: Type hints that catch bugs](../08-type-hints/README.md) · **Next:** [Lesson 10: Interfaces: protocols and ABCs](../10-protocols-and-abcs/README.md) · [All lessons](../README.md)
