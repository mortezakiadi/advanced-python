"""Illustrated Advanced Python, lesson 10: Interfaces: protocols and ABCs.

Run it with: python 10-protocols-and-abcs.py

More examples from this lesson, in their own files:
  10-protocols-and-abcs-mypy-1.py (check it with: mypy --strict)
"""

# ---- Duck typing and protocols ----
import io

def count_words(src):
    return len(src.read().split())

class FakeFeed:
    def read(self):
        return "one two three"

print(count_words(io.StringIO("a b c d")), count_words(FakeFeed()))

# ---- Abstract base classes ----
try:
    from abc import ABC, abstractmethod
    
    class Exporter(ABC):
        @abstractmethod
        def write(self, rows): ...
    
        def run(self, rows):
            print("exporting", len(rows))
            self.write(rows)
    
    class CsvExporter(Exporter):
        def write(self, rows):
            print("\n".join(",".join(map(str, r)) for r in rows))
    
    class JsonExporter(Exporter):
        pass
    
    CsvExporter().run([(1, "a"), (2, "b")])
    JsonExporter()                         # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Standard interfaces ----
from collections.abc import Sequence

class Countdown(Sequence):
    def __init__(self, start):
        self.start = start
    def __getitem__(self, i):
        if not 0 <= i < self.start:
            raise IndexError(i)
        return self.start - i
    def __len__(self):
        return self.start

c = Countdown(5)
print(list(c), 3 in c, c.index(2), list(reversed(c)), isinstance(c, Sequence))

# ---- Standard interfaces ----
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closable(Protocol):
    def close(self) -> None: ...

with open("notes.txt", encoding="utf-8") as f:
    print(isinstance(f, Closable), isinstance(42, Closable))
