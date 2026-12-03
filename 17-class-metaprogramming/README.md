# Class metaprogramming

Classes are objects too, so code can build and change them.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 17 of 18 · [All lessons](../README.md) · [This lesson's code](../code/17-class-metaprogramming.py)*

---

## The big idea

A class is an object made by `type`, the way a list is an object made by `list`. That means code can create classes, inspect them and change them. Python offers three tools for this, from gentle to strong: **class decorators**, **`__init_subclass__`** and **metaclasses**.

---

## Classes are objects

![An instance points to its class Point, Point points to type, and type points to itself. Below, type() builds a class in one call.](images/type.png)

The `class` statement is a convenient way to call `type`. `type(name, bases, namespace)` builds a class at runtime, just like `Point(1, 2)` builds a point. A class that makes classes is a **metaclass**, and `type` is the default one.

```python
class Point:
    x = 0
    def show(self):
        return f"x={self.x}"

Point2 = type("Point2", (), {"x": 0, "show": lambda self: f"x={self.x}"})
print(Point().show(), Point2().show())
print(type(Point()), type(Point), type(type))
```

What it prints:

```text
x=0 x=0
<class '__main__.Point'> <class 'type'> <class 'type'>
```

**Metaprogramming** is writing code that creates or changes code, here classes. Python offers three tools for it, from gentle to strong. The rest of the lesson goes through them.

---

## Gentle class hooks

![A Reader base whose __init_subclass__ records each subclass by its fmt keyword in a registry dict.](images/initsubclass.png)

The gentlest class hook. A base class defines `__init_subclass__`, and Python calls it every time someone subclasses it. Keyword arguments in the class line are passed to it.

```python
class Reader:
    registry = {}
    def __init_subclass__(cls, fmt, **kw):
        super().__init_subclass__(**kw)
        Reader.registry[fmt] = cls
    @classmethod
    def for_format(cls, fmt):
        return cls.registry[fmt]()

class CsvReader(Reader, fmt="csv"):
    def read(self, text): return [line.split(",") for line in text.splitlines()]

class JsonReader(Reader, fmt="json"):
    def read(self, text):
        import json
        return json.loads(text)

print(Reader.registry)
print(Reader.for_format("csv").read("a,b\n1,2"))
print(Reader.for_format("json").read('{"a": 1}'))
```

What it prints:

```text
{'csv': <class '__main__.CsvReader'>, 'json': <class '__main__.JsonReader'>}
[['a', 'b'], ['1', '2']]
{'a': 1}
```

The capstone uses exactly this to let anyone add a new processing step without touching the framework.

![A class goes through an auto_repr decorator that reads its annotations and adds a __repr__.](images/classdeco.png)

A **class decorator** is the same idea as the function decorators of Lesson 7, applied to a class after its body has run.

```python
def auto_repr(cls):
    fields = list(cls.__annotations__)
    def __repr__(self):
        args = ", ".join(f"{f}={getattr(self, f)!r}" for f in fields)
        return f"{cls.__name__}({args})"
    cls.__repr__ = __repr__
    return cls

@auto_repr
class Point:
    x: int
    y: int
    def __init__(self, x, y):
        self.x, self.y = x, y

print(Point(1, 2))
```

What it prints:

```text
Point(x=1, y=2)
```

---

## Metaclasses

![Seven numbered steps when a class statement runs: __prepare__, the body, __new__, __set_name__, __init_subclass__, the metaclass __init__, then class decorators.](images/order.png)

A **metaclass** is a subclass of `type`. It controls how classes are built, so it can hook into the earliest steps. The program below prints the order for real.

```python
class Meta(type):
    @classmethod
    def __prepare__(mcs, name, bases):
        print("1 Meta.__prepare__")
        return {}
    def __new__(mcs, name, bases, ns):
        print("3 Meta.__new__")
        return super().__new__(mcs, name, bases, ns)
    def __init__(cls, name, bases, ns):
        print("6 Meta.__init__")
        super().__init__(name, bases, ns)

class Field:
    def __set_name__(self, owner, name):
        print("4 Field.__set_name__ for", name)

class Base(metaclass=Meta):
    def __init_subclass__(cls):
        print("5 Base.__init_subclass__ for", cls.__name__)

def deco(cls):
    print("7 class decorator")
    return cls

print("--- defining Child")
@deco
class Child(Base):
    print("2 the class body runs")
    f = Field()
```

What it prints:

```text
1 Meta.__prepare__
3 Meta.__new__
6 Meta.__init__
--- defining Child
1 Meta.__prepare__
2 the class body runs
3 Meta.__new__
4 Field.__set_name__ for f
5 Base.__init_subclass__ for Child
6 Meta.__init__
7 class decorator
```

The first three lines come from defining `Base`, which also goes through the metaclass. After the marker, defining `Child` runs every hook, in the numbered order.

![A numbered list from gentle to strong: decorators, __init_subclass__, descriptors, metaclasses.](images/ladder.png)

Metaclasses are powerful but hard to combine: a class can have only one, and mixing two libraries' metaclasses fails. Most needs are met lower down this list.

```python
from enum import Enum

class Color(Enum):
    RED = 1

print(type(Color).__name__, type(Color.RED).__name__)     # Enum is built with a metaclass
```

What it prints:

```text
EnumType Color
```

---

## New words in this lesson

- **metaprogramming**: Writing code that creates or changes code, such as classes, while the program runs.
- **type**: The built-in metaclass: `type(name, bases, namespace)` builds a class.
- **metaclass**: A class whose instances are classes; it controls how classes are built.
- **__init_subclass__**: A class method on a base class that runs whenever a subclass is defined.
- **class decorator**: A function that receives a finished class and returns it, possibly changed.
- **__prepare__**: A metaclass hook that makes the namespace the class body runs in.
- **registry**: A dict of classes or functions filled in automatically as they are defined.

## Summary

- A class is an object built by `type`, the default metaclass.
- `__init_subclass__` runs for every subclass: perfect for plug-in registries.
- Class decorators change a finished class; `@dataclass` is one.
- A metaclass hooks into class creation itself, in a fixed order of steps.
- Use the gentlest tool that works; metaclasses are a last resort.

---

**Previous:** [Lesson 16: Descriptors: how attributes really work](../16-descriptors/README.md) · **Next:** [Lesson 18: Capstone: build an extensible data pipeline](../18-capstone-minipipe/README.md) · [All lessons](../README.md)
