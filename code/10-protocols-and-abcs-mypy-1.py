from typing import Protocol

class Readable(Protocol):
    def read(self) -> str: ...

def count_words(src: Readable) -> int:
    return len(src.read().split())

class FakeFeed:
    def read(self) -> str:
        return "one two"

class Broken:
    def read(self) -> bytes:
        return b"one two"

count_words(FakeFeed())
count_words(Broken())
count_words(42)
