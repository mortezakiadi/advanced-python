# Names, references and mutability

Why changing b also changed a, and four other surprises with the same cause.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 5 of 18 · [All lessons](../README.md) · [This lesson's code](../code/05-names-and-mutability.py)*

---

## The big idea

In Python a variable is a **label on an object**, not a box holding a copy. Assignment, function calls and default arguments all add labels to existing objects. Once you picture the labels, aliasing, shallow copies and the mutable-default bug all have one explanation.

---

## Names and objects

![Two name tags, a and b, both with arrows to one list object holding 1, 2, 3, 4.](images/labels.png)

Many people picture a variable as a box that holds a value. In Python it is closer to a sticky label that you put on an object.

- **1.** `a = [1, 2, 3]` builds a list and puts the label `a` on it.
- **2.** `b = a` does not copy anything. It puts a second label on the *same* list. After `b.append(4)`, printing `a` shows the 4 too.

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a, b, a is b)
```

What it prints:

```text
[1, 2, 3, 4] [1, 2, 3, 4] True
```

This is called **aliasing**: two names for one object. It is fine and useful, as long as you know it is happening.

![Two separate list objects with the same contents: x == y is True but x is y is False.](images/is.png)

Every object has an identity, a number you can see with `id()`, that never changes while it lives. `is` compares identities. `==` calls `__eq__` and compares values.

```python
x = [1, 2]
y = [1, 2]
print(x == y, x is y, id(x) == id(y))
value = None
print(value is None)          # the right way to test for None
```

What it prints:

```text
True False False
True
```

---

## Copies and defaults

![A list of two lists and its shallow copy: two different outer lists whose slots point at the same two inner lists.](images/shallow.png)

Copying a list of lists has a surprise. The copy is a new outer list, but its slots point at the very same inner lists.

```python
import copy

team = [["ana", "bo"], ["cy"]]
copy1 = team.copy()            # shallow
deep = copy.deepcopy(team)     # copies all the way down
copy1[1].append("di")
print(team)
print(copy1 is team, copy1[1] is team[1])
print(deep)
```

What it prints:

```text
[['ana', 'bo'], ['cy', 'di']]
False True
[['ana', 'bo'], ['cy']]
```

Adding `'di'` through `copy1` shows up in `team`, because they share the inner list. The deep copy is untouched.

![A function with bag=[] as a default: the same list collects items across calls. The fix uses None and makes a new list inside.](images/default.png)

This is one of the most common Python bugs. A default value is evaluated once, when the `def` statement runs. If it is a list, every call that uses the default shares that one list.

```python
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
```

What it prints:

```text
['pen', 'cup'] ['pen', 'cup']
(['pen', 'cup'],)
['pen'] ['cup']
```

The rule: never use a mutable object (list, dict, set) as a default. Use `None` and create the object inside.

---

## Functions and lifetime

![The caller's name nums and the parameter xs both point at one list; append changes it, rebinding xs does not.](images/sharing.png)

Python does not copy arguments, and it does not hand the function your variable either. The parameter becomes one more label on the same object.

```python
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
```

What it prints:

```text
[1, 2, 3, 9]
(1, [2, 3, 4])
```

The tuple example shows that "immutable" is shallow too. The tuple always holds the same two objects, but one of them is a list, and the list can change.

![Four steps: an object with three references, del removes one, the count reaches zero, and the object is freed.](images/refcount.png)

`del x` does not delete an object. It deletes the name `x`. The object goes away when nothing refers to it any more.

```python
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
```

What it prints:

```text
deleted a, b still points at it
Thing freed
done
```

`weakref` lets you watch an object without keeping it alive. The message appears only after the last strong reference, `b`, is gone.

---

## New words in this lesson

- **reference**: An arrow from a name, or a slot in a container, to an object.
- **aliasing**: Having two or more names for the same object.
- **identity**: What makes an object itself, shown by `id()`. `is` compares identities.
- **shallow copy**: A new outer container whose slots point at the same inner objects.
- **deep copy**: A copy that also copies every object inside, all the way down.
- **mutable default**: A list, dict or set used as a default argument; it is shared across calls.
- **call by sharing**: How Python passes arguments: the parameter is a new name for the caller's object.
- **reference count**: The number of references to an object. At zero, CPython frees it.

## Summary

- A variable is a label on an object. `b = a` adds a label; it never copies.
- `==` compares values with `__eq__`; `is` compares identity. Use `is` for `None`.
- `copy()` is shallow and shares inner objects. Use `copy.deepcopy` when that matters.
- Never use a list, dict or set as a default argument. Use `None` and build it inside.
- Functions share the caller's objects: mutating is visible, rebinding is not. `del` removes a name, not an object.

---

**Previous:** [Lesson 4: Data classes, records and enums](../04-data-classes-and-enums/README.md) · **Next:** [Lesson 6: Functions are objects](../06-functions-are-objects/README.md) · [All lessons](../README.md)
