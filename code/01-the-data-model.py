"""Illustrated Advanced Python, lesson 1: The data model: how Python talks to your objects.

Run it with: python 01-the-data-model.py
"""

# ---- The deal between you and Python ----
words = ["red", "green", "blue"]
print(len(words), words.__len__())
print(words[1], words.__getitem__(1))
print("blue" in words, words.__contains__("blue"))
print(3 + 4, (3).__add__(4))

# ---- Getting a lot from a little ----
import random

class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)

    def __len__(self):
        return len(self._songs)

    def __getitem__(self, i):
        return self._songs[i]

p = Playlist(["Hey", "Yesterday", "Help", "Something"])
print(len(p), p[0], p[-1], p[1:3])
print([s.upper() for s in p])
print("Help" in p, list(reversed(p)))
random.seed(1)
print(random.choice(p))

# ---- Operators ----
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __add__(self, other):
        if isinstance(other, Money):
            return Money(self.cents + other.cents)
        if isinstance(other, int):
            return Money(self.cents + other)
        return NotImplemented          # let the other object try

    def __radd__(self, other):         # called for  int + Money
        return self.__add__(other)

    def __repr__(self):
        return f"Money({self.cents})"

print(Money(150) + Money(250))
print(Money(150) + 50)
print(50 + Money(150))                 # int.__add__ says NotImplemented, so Money.__radd__ runs
print(sum([Money(1), Money(2), Money(3)]))   # sum starts at 0, so it needs __radd__

# ---- Text and truth ----
class Money:
    def __init__(self, cents):
        self.cents = cents

    def __repr__(self):
        return f"Money({self.cents!r})"

    def __str__(self):
        return f"${self.cents / 100:.2f}"

m = Money(150)
print(m)            # __str__
print(repr(m))      # __repr__
print([m, m])       # containers show their items with __repr__
print(f"{m} and {m!r}")

# ---- Text and truth ----
class Playlist:
    def __init__(self, songs):
        self._songs = list(songs)
    def __len__(self):
        return len(self._songs)

print(bool(Playlist([])), bool(Playlist(["Help"])))
print(bool(object()), bool(0), bool(""), bool(None), bool([0]))
