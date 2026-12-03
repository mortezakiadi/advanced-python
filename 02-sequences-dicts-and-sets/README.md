# Sequences, dicts and sets

What is really inside a list, a dict and a set, and why that decides how fast they are.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 2 of 18 · [All lessons](../README.md) · [This lesson's code](../code/02-sequences-dicts-and-sets.py)*

---

## The big idea

A list is a row of arrows to objects. A dict and a set are **hash tables**: they compute where a key lives instead of searching for it. Once you can picture those two layouts, the rules about slicing, hashable keys and speed stop being rules to memorise.

---

## Two kinds of sequences

![A list of five slots with arrows to five separate int objects, and an array with the five numbers packed inside it.](images/memory.png)

Python sequences come in two kinds. Knowing which kind you have explains their memory use and speed.

- **1. Container sequences** (`list`, `tuple`, `collections.deque`) hold *references*: arrows to objects that live somewhere else. One list can hold an int, a string and another list.
- **2. Flat sequences** (`str`, `bytes`, `array.array`) hold the raw values themselves, packed next to each other. They are smaller, but every item must be the same simple type.

```python
import sys
from array import array

nums = list(range(100_000))
packed = array("i", nums)
# getsizeof counts the list's own slots; the int objects cost extra on top of that
list_bytes = sys.getsizeof(nums) + sum(sys.getsizeof(n) for n in nums)
print(f"list + its ints: {list_bytes:>9,} bytes")
print(f"array('i'):      {sys.getsizeof(packed):>9,} bytes")
```

What it prints:

```text
list + its ints: 3,600,056 bytes
array('i'):        400,080 bytes
```

For millions of numbers, NumPy arrays use the same flat idea and add fast math on top.

---

## Slicing and unpacking

![The word PYTHONIC four times, with s[2:5], s[:3], s[-3:] and s[::2] highlighted.](images/slicing.png)

A slice copies out a run of items. The rule "stop is not included" sounds odd, but it makes the arithmetic clean.

- `s[2:5]` has `5 - 2 = 3` items. The length of a slice is always `stop - start`.
- `s[:3]` and `s[3:]` split the sequence into two parts with no overlap and nothing missing.
- A slice is really an object: `s[2:5]` calls `s.__getitem__(slice(2, 5, None))`. That is how the Playlist in Lesson 1 got slicing for free.

```python
s = "PYTHONIC"
print(s[2:5], s[:3], s[-3:], s[::2], s[::-1])
print(s[:3] + s[3:] == s)
cut = slice(2, 5)            # name a slice once, reuse it
print(s[cut], [10, 20, 30, 40, 50, 60][cut])
```

What it prints:

```text
THO PYT NIC PTOI CINOHTYP
True
THO [30, 40, 50]
```

![Five numbers with names under them: first takes 10, second 20, *middle takes 30 and 40, last takes 50.](images/unpack.png)

Unpacking assigns each item of a sequence to its own name, in order. One name may carry a star to soak up the rest.

```python
first, second, *middle, last = [10, 20, 30, 40, 50]
print(first, second, middle, last)

a, b = 1, 2
a, b = b, a                  # swap without a temporary variable
print(a, b)

for name, (lat, lon) in [("Oslo", (59.9, 10.7)), ("Lima", (-12.0, -77.0))]:
    print(f"{name:5} {lat:6.1f} {lon:6.1f}")
```

What it prints:

```text
10 20 [30, 40] 50
2 1
Oslo    59.9   10.7
Lima   -12.0  -77.0
```

The last example unpacks a nested tuple right inside the `for` line. The same pattern-shaped thinking returns in Lesson 13 with `match`.

---

## Dicts and hashing

![Three keys go through hash() to slot numbers in an 8-slot table, where each key and its value are stored.](images/hash.png)

Looking up a key in a dict takes about the same time whether the dict has 10 items or 10 million. The trick is that Python never searches. It computes where the key must be.

- `hash(key)` turns the key into a big integer. Python uses part of it to choose a slot in an internal table.
- **1.** To read `d['kiwi']`, Python hashes `'kiwi'` again, goes to the same slot, and compares the key stored there with `==`.
- When two keys land on the same slot (a **collision**), Python tries other slots in a fixed order. Python also grows the table before it gets full, so collisions stay rare.

```python
stock = {"apple": 5, "kiwi": 2, "fig": 9}
print(stock["kiwi"], "fig" in stock, stock.get("plum", 0))
print(hash("kiwi") == hash("kiwi"), hash(42), hash((1, 2)) == hash((1, 2)))
```

What it prints:

```text
2 True 0
True 42 True
```

Since Python 3.7 a dict also remembers the order you inserted keys in. That is a guarantee of the language, not an accident.

![Two cards: hashable types such as str, int and tuple, and unhashable types such as list, dict and set.](images/hashable.png)

If a key could change after it was stored, its hash would change, and the dict would look in the wrong slot. So Python refuses mutable keys up front.

```python
seen = {(1, 2): "point"}            # a tuple is fine
print(seen[(1, 2)])
bad = {[1, 2]: "point"}             # raises
```

What it prints:

```text
point
Traceback (most recent call last):
  ...
TypeError: unhashable type: 'list'
```

---

## Sets and dict tools

![Two overlapping circles of names, with the results of a & b, a | b, a - b and a ^ b listed beside them.](images/sets.png)

A set is a dict with only keys. That gives you two things: duplicates disappear, and `x in s` is fast.

```python
devs = {"ana", "bo", "cy", "di"}
writers = {"cy", "di", "eve"}
print(sorted(devs & writers), sorted(devs | writers))
print(sorted(devs - writers), sorted(devs ^ writers))
print(sorted(set("mississippi")))        # duplicates vanish
```

What it prints:

```text
['cy', 'di'] ['ana', 'bo', 'cy', 'di', 'eve']
['ana', 'bo'] ['ana', 'bo', 'eve']
['i', 'm', 'p', 's']
```

Turning a list into a set before many `in` checks is one of the cheapest speed-ups in Python: one pass to build it, then each check is instant.

![Four rows: Counter, defaultdict, setdefault and the | merge operator, each with what it does.](images/helpers.png)

Most dict code is counting, grouping, or merging. Each of those has a ready-made tool.

```python
from collections import Counter, defaultdict

print(Counter("banana").most_common(2))

by_letter = defaultdict(list)
for word in ["apple", "avocado", "banana", "blueberry", "cherry"]:
    by_letter[word[0]].append(word)
print(dict(by_letter))

defaults = {"color": "blue", "size": "M"}
print(defaults | {"size": "L"})
```

What it prints:

```text
[('a', 3), ('n', 2)]
{'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry'], 'c': ['cherry']}
{'color': 'blue', 'size': 'L'}
```

---

## New words in this lesson

- **container sequence**: A sequence that holds references to other objects, like `list` or `tuple`.
- **flat sequence**: A sequence that stores raw values packed together, like `str`, `bytes` or `array.array`.
- **slice**: A run of items picked by `[start:stop:step]`. Start is included, stop is not.
- **unpacking**: Assigning the items of a sequence to several names at once: `a, b = pair`.
- **hash**: An integer computed from a value. Equal values must have equal hashes.
- **hashable**: An object whose hash never changes, so it can be a dict key or a set member.
- **hash table**: The structure under dicts and sets: a table of slots chosen by hash, so lookups skip searching.

## Summary

- Lists and tuples hold references to objects. `str`, `bytes` and `array` hold packed values.
- A slice `[start:stop:step]` includes start and stops before stop, so its length is `stop - start`.
- Unpacking, with an optional `*rest`, gives names to parts of a sequence in one line.
- Dicts and sets are hash tables, so lookups and `in` checks are fast at any size. Keys must be hashable.
- `Counter`, `defaultdict`, `setdefault` and `|` cover most counting, grouping and merging.

---

**Previous:** [Lesson 1: The data model: how Python talks to your objects](../01-the-data-model/README.md) · **Next:** [Lesson 3: Text versus bytes](../03-text-and-bytes/README.md) · [All lessons](../README.md)
