"""Illustrated Advanced Python, lesson 17: Class metaprogramming.

Run it with: python 17-class-metaprogramming.py
"""

# ---- Classes are objects ----
class Point:
    x = 0
    def show(self):
        return f"x={self.x}"

Point2 = type("Point2", (), {"x": 0, "show": lambda self: f"x={self.x}"})
print(Point().show(), Point2().show())
print(type(Point()), type(Point), type(type))

# ---- Gentle class hooks ----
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

# ---- Gentle class hooks ----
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

# ---- Metaclasses ----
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

# ---- Metaclasses ----
from enum import Enum

class Color(Enum):
    RED = 1

print(type(Color).__name__, type(Color.RED).__name__)     # Enum is built with a metaclass
