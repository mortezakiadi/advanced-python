# Descriptors: how attributes really work

The mechanism behind property, methods, self, and validated fields.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 16 of 18 · [All lessons](../README.md) · [This lesson's code](../code/16-descriptors.py)*

---

## The big idea

A **descriptor** is an object on a class that decides what reading or writing an attribute on an instance does. Properties, methods, `classmethod` and `staticmethod` are all descriptors. Writing your own lets one small class validate fields everywhere.

---

## How attribute lookup works

![Five checks for reading obj.attr: data descriptor on the class, instance dict, non-data descriptor or class attribute, __getattr__, then AttributeError.](images/lookup.png)

Reading an attribute looks simple, but Python follows a fixed order. Knowing it explains properties, methods and many framework tricks.

- A **descriptor** is an object stored on a *class* that controls what happens when the attribute is read on an *instance*. It does this with `__get__`, and optionally `__set__`.
- **1.** A descriptor with `__set__` is a *data descriptor*. It wins even over the instance's own `__dict__`, so it can guard every read and write.
- **3.** A descriptor with only `__get__` loses to the instance dict. Functions are this kind, as the last section shows.

![A Positive descriptor lives once on the Product class; each instance stores its own price in its __dict__, and assigning -3 is rejected by __set__.](images/validated.png)

A descriptor lets you write a validation rule once and reuse it for any number of fields and classes.

- The descriptor object is created once, in the class body, and shared by all instances.
- `__set_name__` is called when the class is created and tells the descriptor its own attribute name, here `'price'`.
- Each instance keeps its own value in its own `__dict__`. The descriptor reads and writes it there.

```python
class Positive:
    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, owner=None):
        if obj is None:                    # read on the class itself: Product.price
            return self
        return obj.__dict__[self.name]

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name} must be positive, got {value}")
        obj.__dict__[self.name] = value

class Product:
    price = Positive()
    stock = Positive()

    def __init__(self, name, price, stock):
        self.name, self.price, self.stock = name, price, stock

p1 = Product("pen", 9.5, 100)
print(p1.price, vars(p1), type(Product.price).__name__)
p1.price = -3                              # raises
```

What it prints:

```text
9.5 {'name': 'pen', 'price': 9.5, 'stock': 100} Positive
Traceback (most recent call last):
  ...
ValueError: price must be positive, got -3
```

---

## Descriptors you already use

![Four rows mapping @property syntax to the property object and its __get__ and __set__ calls.](images/property.png)

Lesson 9 used `@property` for read-only attributes. Underneath, `property` is just a descriptor class with `__get__` and `__set__`.

```python
class Square:
    def __init__(self, side):
        self.side = side

    @property
    def area(self):
        return self.side ** 2

    @area.setter
    def area(self, value):
        self.side = value ** 0.5

sq = Square(3)
print(type(Square.__dict__["area"]).__name__, sq.area)
sq.area = 16
print(sq.side)
```

What it prints:

```text
property 9
4.0
```

![Reading a function through an instance calls its __get__, producing a bound method that remembers self.](images/methods.png)

Where does `self` come from? Functions are non-data descriptors. When you read one through an instance, its `__get__` returns a **bound method** with the instance already filled in.

```python
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def length(self):
        return (self.x ** 2 + self.y ** 2) ** 0.5

v = Vector(3, 4)
f = Vector.__dict__["length"]
print(type(f).__name__, type(v.length).__name__)
print(v.length(), f.__get__(v, Vector)(), Vector.length(v))
print(v.length.__self__ is v)
```

What it prints:

```text
function method
5.0 5.0 5.0
True
```

---

## Dynamic attributes

![Two cards: __getattr__ runs only for missing attributes and is common; __getattribute__ runs for every read and is rarely needed.](images/getattr.png)

Sometimes the attributes are not known when you write the class, for example fields of a JSON document. `__getattr__` builds them on demand.

```python
class Record:
    def __init__(self, data):
        self._data = data

    def __getattr__(self, name):
        try:
            value = self._data[name]
        except KeyError:
            raise AttributeError(name) from None
        return Record(value) if isinstance(value, dict) else value

event = Record({"user": {"name": "ana", "city": "Oslo"}, "kind": "login"})
print(event.kind, event.user.name, event.user.city)
print(hasattr(event, "missing"))
```

What it prints:

```text
login ana Oslo
False
```

Raising `AttributeError`, not `KeyError`, matters: `hasattr`, `getattr` with a default, and copy all rely on it.

---

## New words in this lesson

- **descriptor**: An object on a class with `__get__` (and maybe `__set__`) that controls attribute access on instances.
- **data descriptor**: A descriptor with `__set__` or `__delete__`; it takes priority over the instance `__dict__`.
- **non-data descriptor**: A descriptor with only `__get__`, like a function; the instance `__dict__` wins over it.
- **__set_name__**: Called when a class is created, telling a descriptor the name it was assigned to.
- **property**: A built-in data descriptor built from getter and setter functions.
- **bound method**: A function with its instance already attached as `self`.
- **__getattr__**: Called only when normal attribute lookup fails.

## Summary

- Reading `obj.attr` checks data descriptors, then the instance dict, then other class attributes, then `__getattr__`.
- A descriptor written once can validate a field on many classes.
- `@property` is a data descriptor; functions are non-data descriptors.
- `self` comes from a function's `__get__`, which returns a bound method.
- Use `__getattr__` for dynamic attributes, and raise `AttributeError` when one is missing.

---

**Previous:** [Lesson 15: async and await](../15-async-and-await/README.md) · **Next:** [Lesson 17: Class metaprogramming](../17-class-metaprogramming/README.md) · [All lessons](../README.md)
