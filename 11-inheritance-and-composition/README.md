# Inheritance, for better or worse

How Python finds a method, and when holding an object beats inheriting from it.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 11 of 18 · [All lessons](../README.md) · [This lesson's code](../code/11-inheritance-and-composition.py)*

---

## The big idea

Inheritance is easy to start and hard to undo. Learn how Python orders multiple bases (the **MRO**) and what `super()` really calls. Then learn the two big traps, subclassing built-ins and broken promises, and the usual cure, **composition**.

---

## Method resolution

![A diamond of classes: B and C inherit from A, D inherits from B and C. The search order is D, B, C, A.](images/mro.png)

When a class has more than one parent, Python needs a single order to look up methods in. It computes one for every class, called the **MRO**, and stores it in `__mro__`.

- Each class comes before its parents, and parents keep the left-to-right order you wrote: `B` before `C`.
- `A` appears only once, after both `B` and `C`, even though both inherit from it.

```python
class A:
    def hello(self): return "A"
class B(A):
    def hello(self): return "B then " + super().hello()
class C(A):
    def hello(self): return "C then " + super().hello()
class D(B, C):
    def hello(self): return "D then " + super().hello()

print([k.__name__ for k in D.__mro__])
print(D().hello())
```

What it prints:

```text
['D', 'B', 'C', 'A', 'object']
D then B then C then A
```

Look at the output: `super()` inside `B` called `C`, not `A`. `super()` means "the next class in the MRO of the object", which is not always the parent you see in the class line.

---

## When inheritance hurts

![A dict subclass whose __setitem__ is used by d['a'] = 1 but skipped by the constructor and update; UserDict fixes it.](images/builtin.png)

Inheriting from `dict`, `list` or `str` is tempting but has a trap. Their methods are written in C and do not call your overrides.

```python
from collections import UserDict

class Upper(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key.upper(), value)

d = Upper(b=2)
d["a"] = 1
d.update(c=3)
print(d)

class Upper2(UserDict):
    def __setitem__(self, key, value):
        super().__setitem__(key.upper(), value)

d2 = Upper2(b=2)
d2["a"] = 1
d2.update(c=3)
print(d2)
```

What it prints:

```text
{'b': 2, 'A': 1, 'c': 3}
{'B': 2, 'A': 1, 'C': 3}
```

![A stretch function written for Rectangle breaks when given a Square, because Square changes height in set_width.](images/lsp.png)

Inheritance says "a Square *is a* Rectangle". Code written for rectangles will believe that and rely on how rectangles behave. If the subclass changes that behaviour, it breaks code it has never seen.

```python
class Rectangle:
    def __init__(self, w, h):
        self.width, self.height = w, h
    def set_width(self, w):
        self.width = w
    def area(self):
        return self.width * self.height

class Square(Rectangle):
    def __init__(self, side):
        super().__init__(side, side)
    def set_width(self, w):
        self.width = self.height = w

def stretch(r):
    h = r.height
    r.set_width(10)            # a rectangle keeps its height
    return r.area() == 10 * h

print(stretch(Rectangle(2, 3)), stretch(Square(3)))
```

What it prints:

```text
True False
```

`stretch` expects "width becomes 10, height stays the same". The square's area became 100 instead of 30, because `set_width` quietly changed the height too. The rule that says when a subclass is safe to use in place of its parent is the **Liskov substitution principle**.

---

## Alternatives

![Two cards: inheritance for is-a relationships, composition for has-a; composition is usually the better default.](images/compose.png)

A common rule of thumb: prefer **composition** to inheritance. Instead of becoming a more specialised class, an object *holds* other objects and asks them to do parts of the job.

```python
class EmailSender:
    def send(self, text): return f"emailed: {text}"

class SlackSender:
    def send(self, text): return f"posted: {text}"

class Report:
    def __init__(self, sender):
        self.sender = sender          # has-a sender
    def publish(self, numbers):
        return self.sender.send(f"total={sum(numbers)}")

print(Report(EmailSender()).publish([1, 2, 3]))
print(Report(SlackSender()).publish([4, 5]))
```

What it prints:

```text
emailed: total=6
posted: total=9
```

Adding a third sender means writing one small class. With inheritance, every kind of report would need a subclass per sender.

![A JsonMixin with to_json is combined into both User and Order.](images/mixin.png)

Multiple inheritance is safest in one narrow form: a **mixin**, a tiny class that adds one method set and expects to be combined with a real base class.

```python
import json

class JsonMixin:
    def to_json(self):
        return json.dumps(vars(self))

class User(JsonMixin):
    def __init__(self, name):
        self.name = name

print(User("ana").to_json())
```

What it prints:

```text
{"name": "ana"}
```

---

## New words in this lesson

- **inheritance**: Making a class a specialised version of another, getting all its methods.
- **MRO**: Method resolution order: the single order in which Python searches a class and its bases, in `__mro__`.
- **super()**: Calls the next class in the MRO of the current object, not necessarily the visible parent.
- **UserDict**: A Python-written dict base class whose methods route through your overrides.
- **Liskov substitution principle**: A subclass must work anywhere its base class is expected, keeping its promises.
- **composition**: Building an object out of other objects it holds and calls (has-a).
- **mixin**: A small class that adds one ability and is meant to be combined with other bases.

## Summary

- Python searches methods in the MRO. `super()` follows the MRO, so it can reach a sibling class.
- Subclassing `dict` or `list` can skip your overrides. Use `UserDict` or `UserList`.
- A subclass that weakens the parent's promises breaks the Liskov substitution principle.
- Prefer composition: hold a part and call it, rather than inherit from it.
- If you use multiple inheritance, keep it to small mixins.

---

**Previous:** [Lesson 10: Interfaces: protocols and ABCs](../10-protocols-and-abcs/README.md) · **Next:** [Lesson 12: Iterators, generators and coroutines](../12-iterators-and-generators/README.md) · [All lessons](../README.md)
