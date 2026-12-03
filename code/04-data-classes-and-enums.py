"""Illustrated Advanced Python, lesson 4: Data classes, records and enums.

Run it with: python 04-data-classes-and-enums.py
"""

# ---- Data classes ----
from dataclasses import dataclass

@dataclass
class Order:
    item: str
    qty: int
    price: float = 0.0

a = Order("pen", 2, 1.5)
print(a)
print(a == Order("pen", 2, 1.5), a.qty * a.price)
print(Order("pen", "two"))          # no error: the hint is not checked

# ---- Data classes ----
try:
    from dataclasses import dataclass, field, FrozenInstanceError
    
    @dataclass(frozen=True, order=True)
    class Version:
        major: int
        minor: int
    
    print(sorted([Version(1, 10), Version(1, 2), Version(0, 9)]))
    print({Version(1, 0): "first release"})
    
    @dataclass
    class Cart:
        items: list[str] = field(default_factory=list)   # a new list per cart
    
    c1, c2 = Cart(), Cart()
    c1.items.append("pen")
    print(c1, c2)
    Version(1, 0).major = 2                              # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Records that keep their promises ----
try:
    from dataclasses import dataclass
    
    @dataclass(frozen=True)
    class Percent:
        value: float
    
        def __post_init__(self):
            if not 0 <= self.value <= 100:
                raise ValueError(f"{self.value} is not 0-100")
    
    print(Percent(42))
    Percent(140)            # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Records that keep their promises ----
from typing import NamedTuple
from pydantic import BaseModel, ValidationError

class Point(NamedTuple):
    x: float
    y: float

p = Point(1.0, 2.0)
x, y = p
print(p, p[0], x + y)

class OrderIn(BaseModel):
    item: str
    qty: int

print(OrderIn(item="pen", qty="2"))          # "2" is converted to 2
try:
    OrderIn(item="pen", qty="two")
except ValidationError as e:
    print(e.errors()[0]["msg"])

# ---- Enums ----
try:
    from enum import Enum, auto
    
    class Status(Enum):
        PENDING = "pending"
        SHIPPED = "shipped"
        DELIVERED = "delivered"
    
    print(Status.SHIPPED, Status.SHIPPED.value, Status("shipped") is Status.SHIPPED)
    print([s.name for s in Status])
    
    class Size(Enum):
        S = auto()
        M = auto()
        L = auto()
    print(list(Size))
    Status.SHIPED                                  # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Enums ----
from enum import Flag, auto

class Perm(Flag):
    READ = auto()
    WRITE = auto()
    EXECUTE = auto()

perm = Perm.READ | Perm.WRITE
print(perm, perm.value)
print(Perm.WRITE in perm, Perm.EXECUTE in perm)
