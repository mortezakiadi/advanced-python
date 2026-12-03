"""Illustrated Advanced Python, lesson 9: A Pythonic object.

Run it with: python 09-a-pythonic-object.py
"""

# ---- A class that feels built in ----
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

# ---- Equality, hashing and constructors ----
try:
    class OnlyEq:
        def __eq__(self, other):
            return True
    
    print(OnlyEq.__hash__)
    v.x = 10                # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Equality, hashing and constructors ----
class Vector2(Vector):
    @classmethod
    def from_polar(cls, r, angle):
        return cls(r * math.cos(angle), r * math.sin(angle))

    @classmethod
    def parse(cls, text):
        x, y = text.strip("()").split(",")
        return cls(x, y)

print(Vector2.from_polar(2, 0), Vector2.parse("(1.5, -2)"))

# ---- Memory and privacy ----
try:
    class Pixel:
        __slots__ = ("x", "y")
        def __init__(self, x, y):
            self.x, self.y = x, y
    
    p = Pixel(1, 2)
    print(hasattr(p, "__dict__"), Pixel.x)
    p.color = "red"            # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Memory and privacy ----
class Account:
    def __init__(self):
        self._note = "internal"
        self.__pin = 1234

a = Account()
print(a._note, a._Account__pin)
print([n for n in vars(a)])
