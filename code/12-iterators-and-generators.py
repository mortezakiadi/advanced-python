"""Illustrated Advanced Python, lesson 12: Iterators, generators and coroutines.

Run it with: python 12-iterators-and-generators.py
"""

# ---- The iterator protocol ----
try:
    items = ["a", "b", "c"]
    it = iter(items)
    print(next(it), next(it), next(it))
    next(it)          # raises
except Exception as e:
    print(type(e).__name__ + ':', e)

# ---- The iterator protocol ----
it = iter([1, 2, 3])
print(list(it), list(it))     # the second pass is empty: the iterator is used up

# ---- Generators ----
def countdown(n):
    print("  starting")
    while n > 0:
        yield n
        n -= 1
    print("  done")

g = countdown(3)
print("made g")
for x in g:
    print("got", x)

# ---- Generators ----
from itertools import islice

with open("app.log", "w", encoding="utf-8") as f:
    for i in range(1, 10_001):
        level = "ERROR" if i % 1000 == 0 else "INFO"
        f.write(f"{i} {level} event {i}\n")

def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")

def parse(lines):
    for line in lines:
        n, level, *msg = line.split()
        yield {"n": int(n), "level": level, "msg": " ".join(msg)}

def only_errors(rows):
    return (r for r in rows if r["level"] == "ERROR")    # a generator expression

for row in islice(only_errors(parse(read_lines("app.log"))), 3):
    print(row)

# ---- Iterator tools and coroutines ----
from itertools import chain, islice, count, accumulate, groupby, pairwise, batched

print(list(chain("ab", "cd")), list(islice(count(), 2, 5)), list(accumulate([1, 2, 3, 4])))
print([(k, len(list(g))) for k, g in groupby("aabbb")])
print(list(pairwise([1, 2, 3])), list(batched("abcde", 2)))

def flatten(nested):
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)     # hand over to a sub-generator
        else:
            yield item
print(list(flatten([1, [2, [3, 4]], 5])))

# ---- Iterator tools and coroutines ----
def averager():
    total = count = 0
    average = None
    while True:
        value = yield average
        total += value
        count += 1
        average = total / count

avg = averager()
next(avg)                       # "prime" it: run to the first yield
print(avg.send(10), avg.send(20), avg.send(60))
