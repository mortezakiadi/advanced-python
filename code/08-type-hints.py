"""Illustrated Advanced Python, lesson 8: Type hints that catch bugs.

Run it with: python 08-type-hints.py

More examples from this lesson, in their own files:
  08-type-hints-mypy-1.py (check it with: mypy --strict)
  08-type-hints-mypy-2.py (check it with: mypy --strict)
  08-type-hints-mypy-3.py (check it with: mypy --strict)
  08-type-hints-mypy-4.py (check it with: mypy --strict)
  08-type-hints-mypy-5.py (check it with: mypy --strict)
"""

# ---- What hints are for ----
def total(prices: list[float]) -> float:
    return sum(prices)

print(total([1.5, 2.5]))
print(total.__annotations__)
print(total({1: "a", 2: "b"}))      # a dict, not a list: Python does not complain

# ---- Hints that prevent mix-ups ----
from pydantic import validate_call, ValidationError

@validate_call
def set_volume(level: int) -> str:
    return f"volume {level}"

print(set_volume("7"))          # converted to int
try:
    set_volume("loud")
except ValidationError as e:
    print(e.error_count(), "error:", e.errors()[0]["type"])
