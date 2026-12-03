from typing import TypeVar

T = TypeVar("T")

def first(items: list[T]) -> T:
    return items[0]

n = first([3, 1, 2])
s = first(["a", "b"])
reveal_type(n)
reveal_type(s)
s + 1
