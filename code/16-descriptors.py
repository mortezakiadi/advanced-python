"""Illustrated Advanced Python, lesson 16: Descriptors: how attributes really work.

Run it with: python 16-descriptors.py
"""

# ---- How attribute lookup works ----
try:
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
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Descriptors you already use ----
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

# ---- Descriptors you already use ----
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

# ---- Dynamic attributes ----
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
