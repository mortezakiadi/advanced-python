# Illustrated Advanced Python

Go past the basics of Python and see how it works underneath: the data model, functions and decorators, type hints, protocols, generators, concurrency and metaprogramming, ending with a small framework you build yourself. Every lesson is mostly pictures, every new word is explained in plain language, and every piece of code was run to make the page.

**Read it as a website:** https://mortezakiadi.github.io/advanced-python/

**More of my work:** [About me](https://mortezakiadi.github.io/aboutme/)

**What you need:** Python 3.12 or newer, and comfort with basic Python (functions, lists, dicts, classes). Lesson 8 also uses mypy (`pip install mypy`). Every lesson's code is in the [code](code/) folder and runs on a laptop in seconds.

## How Python sees your data

Special methods, collections, text, data classes, and what a variable really is.

| Lesson | Topic | What it covers |
|---|---|---|
| [1](01-the-data-model/README.md) | **The data model: how Python talks to your objects** | Special methods, dunder methods, the data model, __len__, __getitem__, free iteration, __add__, __radd__, NotImplemented, __repr__, __str__, __bool__, truthiness |
| [2](02-sequences-dicts-and-sets/README.md) | **Sequences, dicts and sets** | Container and flat sequences, array, memory size, slicing, slice objects, unpacking with *, hash tables, hash(), collisions, hashable keys, sets and set algebra, Counter, defaultdict, setdefault, dict merge |
| [3](03-text-and-bytes/README.md) | **Text versus bytes** | str, bytes, code points, ord, UTF-8 widths, encode, decode, the Unicode sandwich, open with encoding, mojibake, error handlers, normalization, NFC, casefold |
| [4](04-data-classes-and-enums/README.md) | **Data classes, records and enums** | @dataclass, generated methods, frozen, order, slots, default_factory, __post_init__, invariants, NamedTuple, TypedDict, pydantic, Enum, auto, Flag |
| [5](05-names-and-mutability/README.md) | **Names, references and mutability** | References, aliasing, ==, is, id, shallow copy, deep copy, mutable default arguments, call by sharing, tuples holding lists, del, reference counting, weakref |

## Functions and types

Functions as values, closures and decorators, and type hints that catch bugs early.

| Lesson | Topic | What it covers |
|---|---|---|
| [6](06-functions-are-objects/README.md) | **Functions are objects** | First-class functions, function attributes, higher-order functions, key=, lambda, map, filter, reduce, comprehensions, functools.partial, the strategy pattern, __call__, callable |
| [7](07-closures-and-decorators/README.md) | **Closures and decorators** | LEGB scopes, global, nonlocal, closures, cells, __closure__, decorators, wrapper functions, *args and **kwargs, functools.wraps, decorator factories, registration decorators, functools.cache |
| [8](08-type-hints/README.md) | **Type hints that catch bugs** | Type hints, mypy, gradual typing, __annotations__, X | None, narrowing, list[int], Literal, Callable, Final, Any, generics, type variables, reveal_type, NewType, validate_call |

## Classes, protocols and generators

Objects that feel built in, interfaces, inheritance, lazy iteration, and with, match and else.

| Lesson | Topic | What it covers |
|---|---|---|
| [9](09-a-pythonic-object/README.md) | **A Pythonic object** | __repr__, __iter__, __eq__, __hash__, the hash rule, __abs__, __bool__, __format__, properties, read-only attributes, classmethod, staticmethod, __slots__, memory, _private, name mangling |
| [10](10-protocols-and-abcs/README.md) | **Interfaces: protocols and ABCs** | Duck typing, interfaces, typing.Protocol, structural typing, mypy checks, ABC, abstractmethod, nominal typing, collections.abc, Sequence mixin methods, runtime_checkable |
| [11](11-inheritance-and-composition/README.md) | **Inheritance, for better or worse** | Inheritance, multiple inheritance, MRO, __mro__, super(), subclassing dict, UserDict, Liskov substitution principle, composition over inheritance, mixins |
| [12](12-iterators-and-generators/README.md) | **Iterators, generators and coroutines** | Iterables, iterators, iter, next, StopIteration, generator functions, yield, lazy evaluation, generator expressions, pipelines, itertools, yield from, send, classic coroutines |
| [13](13-with-match-and-else/README.md) | **with, match and else** | with, __enter__, __exit__, context managers, contextlib.contextmanager, suppress, match, case, patterns, captures, guards, mapping and class patterns, for-else, while-else, try-else, finally |

## Concurrency and metaprogramming

Threads, processes, async, descriptors, and code that writes classes.

| Lesson | Topic | What it covers |
|---|---|---|
| [14](14-threads-and-processes/README.md) | **Threads, processes and the GIL** | Concurrency, parallelism, threads, processes, the GIL, free-threaded Python, I/O-bound and CPU-bound work, concurrent.futures, ThreadPoolExecutor, ProcessPoolExecutor, Futures, race conditions, Lock |
| [15](15-async-and-await/README.md) | **async and await** | asyncio, event loop, async def, coroutines, await, asyncio.run, gather, measured overlap, blocking calls, asyncio.to_thread, TaskGroup, asyncio.timeout, except*, async generators, async for |
| [16](16-descriptors/README.md) | **Descriptors: how attributes really work** | Attribute lookup order, descriptors, __get__, __set__, __set_name__, data and non-data descriptors, validated fields, property, bound methods, where self comes from, __getattr__, __getattribute__ |
| [17](17-class-metaprogramming/README.md) | **Class metaprogramming** | Classes as objects, type(), metaclasses, __init_subclass__, plug-in registries, class decorators, __prepare__, __new__, __set_name__, the order of class creation, when to use a metaclass |

## Capstone

Everything together: a small data-processing framework that others can extend.

| Lesson | Topic | What it covers |
|---|---|---|
| [18](18-capstone-minipipe/README.md) | **Capstone: build an extensible data pipeline** | Framework design, descriptor-based settings, __init_subclass__ registries, callable steps, generators, match on specs, composition, context managers, ThreadPoolExecutor, the open-closed principle, exercises |

All diagrams are original and live in each lesson's `images/` folder, with editable SVG versions in `images/src/`.
