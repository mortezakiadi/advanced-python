"""Illustrated Advanced Python, lesson 2: Sequences, dicts and sets.

Run it with: python 02-sequences-dicts-and-sets.py
"""

# ---- Two kinds of sequences ----
import sys
from array import array

nums = list(range(100_000))
packed = array("i", nums)
# getsizeof counts the list's own slots; the int objects cost extra on top of that
list_bytes = sys.getsizeof(nums) + sum(sys.getsizeof(n) for n in nums)
print(f"list + its ints: {list_bytes:>9,} bytes")
print(f"array('i'):      {sys.getsizeof(packed):>9,} bytes")

# ---- Slicing and unpacking ----
s = "PYTHONIC"
print(s[2:5], s[:3], s[-3:], s[::2], s[::-1])
print(s[:3] + s[3:] == s)
cut = slice(2, 5)            # name a slice once, reuse it
print(s[cut], [10, 20, 30, 40, 50, 60][cut])

# ---- Slicing and unpacking ----
first, second, *middle, last = [10, 20, 30, 40, 50]
print(first, second, middle, last)

a, b = 1, 2
a, b = b, a                  # swap without a temporary variable
print(a, b)

for name, (lat, lon) in [("Oslo", (59.9, 10.7)), ("Lima", (-12.0, -77.0))]:
    print(f"{name:5} {lat:6.1f} {lon:6.1f}")

# ---- Dicts and hashing ----
stock = {"apple": 5, "kiwi": 2, "fig": 9}
print(stock["kiwi"], "fig" in stock, stock.get("plum", 0))
print(hash("kiwi") == hash("kiwi"), hash(42), hash((1, 2)) == hash((1, 2)))

# ---- Dicts and hashing ----
try:
    seen = {(1, 2): "point"}            # a tuple is fine
    print(seen[(1, 2)])
    bad = {[1, 2]: "point"}             # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- Sets and dict tools ----
devs = {"ana", "bo", "cy", "di"}
writers = {"cy", "di", "eve"}
print(sorted(devs & writers), sorted(devs | writers))
print(sorted(devs - writers), sorted(devs ^ writers))
print(sorted(set("mississippi")))        # duplicates vanish

# ---- Sets and dict tools ----
from collections import Counter, defaultdict

print(Counter("banana").most_common(2))

by_letter = defaultdict(list)
for word in ["apple", "avocado", "banana", "blueberry", "cherry"]:
    by_letter[word[0]].append(word)
print(dict(by_letter))

defaults = {"color": "blue", "size": "M"}
print(defaults | {"size": "L"})
