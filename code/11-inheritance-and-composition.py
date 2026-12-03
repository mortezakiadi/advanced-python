"""Illustrated Advanced Python, lesson 11: Inheritance, for better or worse.

Run it with: python 11-inheritance-and-composition.py
"""

# ---- Method resolution ----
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

# ---- When inheritance hurts ----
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

# ---- When inheritance hurts ----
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

# ---- Alternatives ----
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

# ---- Alternatives ----
import json

class JsonMixin:
    def to_json(self):
        return json.dumps(vars(self))

class User(JsonMixin):
    def __init__(self, name):
        self.name = name

print(User("ana").to_json())
