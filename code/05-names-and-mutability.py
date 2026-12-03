"""Illustrated Advanced Python, lesson 5: Names, references and mutability.

Run it with: python 05-names-and-mutability.py
"""

# ---- Names and objects ----
a = [1, 2, 3]
b = a
b.append(4)
print(a, b, a is b)

# ---- Names and objects ----
x = [1, 2]
y = [1, 2]
print(x == y, x is y, id(x) == id(y))
value = None
print(value is None)          # the right way to test for None

# ---- Copies and defaults ----
import copy

team = [["ana", "bo"], ["cy"]]
copy1 = team.copy()            # shallow
deep = copy.deepcopy(team)     # copies all the way down
copy1[1].append("di")
print(team)
print(copy1 is team, copy1[1] is team[1])
print(deep)

# ---- Copies and defaults ----
def add(item, bag=[]):
    bag.append(item)
    return bag

print(add("pen"), add("cup"))
print(add.__defaults__)        # the shared list lives on the function

def add_fixed(item, bag=None):
    if bag is None:
        bag = []
    bag.append(item)
    return bag

print(add_fixed("pen"), add_fixed("cup"))

# ---- Functions and lifetime ----
def grow(xs):
    xs.append(9)

def replace(xs):
    xs = [9]

nums = [1, 2, 3]
grow(nums)
replace(nums)
print(nums)

t = (1, [2, 3])     # a tuple can't change, but the list inside it can
t[1].append(4)
print(t)

# ---- Functions and lifetime ----
import weakref

class Thing:
    pass

a = Thing()
b = a
weakref.finalize(a, print, "Thing freed")    # print when the object really goes
del a
print("deleted a, b still points at it")
del b
print("done")
