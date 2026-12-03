# Capstone: build an extensible data pipeline

Every idea from the course in one small framework that others can extend.

![Cover](images/cover.png)

*Illustrated Advanced Python · Lesson 18 of 18 · [All lessons](../README.md) · [This lesson's code](../code/18-capstone-minipipe.py)*

---

## The big idea

The capstone builds **minipipe**, a small framework that reads data files, runs them through steps described by plain data, and lets anyone add new steps without touching its code. Each piece reuses something from the course: descriptors, class hooks, generators, `match`, context managers and thread pools.

---

## The plan

![A JSON-like spec of three steps is turned into a Pipeline of Filter, Convert and Top steps that rows from a CSV generator flow through.](images/overview.png)

The capstone puts the course together in one small program: **minipipe**, a framework for processing rows of data. It reads CSV files, runs them through a chain of steps described by plain data, and lets other people add new kinds of steps.

- **Rows** are plain dicts, like `{'city': 'Oslo', 'amount': '120'}`.
- A **step** takes an iterable of rows and yields rows. Steps are small classes, configured by settings.
- A **spec** is a list of dicts naming steps and their settings. It could come from a JSON file written by someone who never reads the Python code.
- A **pipeline** holds the steps and chains them. Nothing runs until someone asks for rows.

The code on this page is the whole framework. Every block runs in order, and the output is real.

![A table linking each piece of minipipe to the course idea and lesson it uses.](images/map.png)

Read this table as a review. If a row feels unclear, the lesson number says where to look again.



---

## Steps that set themselves up

![A Top step class with two Settings: __init_subclass__ registers it, __set_name__ names its settings, __set__ validates values.](images/step.png)

First the building blocks: a `Setting` descriptor that checks its value, and a `Step` base class that registers every subclass and builds its `__init__` from its settings.

```python
import csv
import heapq
import time
from collections.abc import Iterable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

Row = dict[str, Any]
REQUIRED = object()                      # a marker: "this setting has no default"


class Setting:
    """A step setting that checks its type and an optional rule when it is set (Lesson 16)."""
    def __init__(self, kind, check=None, default=REQUIRED):
        self.kind, self.check, self.default = kind, check, default

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, obj, owner=None):
        return self if obj is None else obj.__dict__[self.name]

    def __set__(self, obj, value):
        if not isinstance(value, self.kind):
            raise TypeError(f"{self.name} must be {self.kind.__name__}, got {value!r}")
        if self.check and not self.check(value):
            raise ValueError(f"{self.name}={value!r} is not allowed")
        obj.__dict__[self.name] = value


class Step:
    """Base class for steps. A subclass names itself in the class line and is registered (Lesson 17)."""
    registry: dict[str, type["Step"]] = {}

    def __init_subclass__(cls, name, **kw):
        super().__init_subclass__(**kw)
        cls.step_name = name
        cls.settings = {k: v for k, v in vars(cls).items() if isinstance(v, Setting)}
        Step.registry[name] = cls

    def __init__(self, **values):
        unknown = values.keys() - self.settings.keys()
        if unknown:
            raise TypeError(f"{self.step_name}: unknown settings {sorted(unknown)}")
        for name, setting in self.settings.items():
            value = values.get(name, setting.default)
            if value is REQUIRED:
                raise TypeError(f"{self.step_name}: missing setting {name!r}")
            setattr(self, name, value)            # goes through Setting.__set__

    def __call__(self, rows: Iterable[Row]) -> Iterator[Row]:
        raise NotImplementedError

    def __repr__(self):
        args = ", ".join(f"{k}={getattr(self, k)!r}" for k in self.settings)
        return f"{type(self).__name__}({args})"
```

`Step.__init__` is written once and works for every step, because each subclass's settings were collected when the subclass was defined.

![Four step boxes: filter, convert, select and top, with their settings.](images/builtins.png)

With the base class in place, each built-in step is a few lines. Each `__call__` is a generator, so steps chain lazily (Lesson 12).

```python
class Filter(Step, name="filter"):
    field = Setting(str)
    equals = Setting(object)
    def __call__(self, rows):
        return (r for r in rows if r.get(self.field) == self.equals)

class Convert(Step, name="convert"):
    field = Setting(str)
    to = Setting(str, check=lambda v: v in {"int", "float"})
    def __call__(self, rows):
        cast = {"int": int, "float": float}[self.to]
        for r in rows:
            yield {**r, self.field: cast(r[self.field])}

class Select(Step, name="select"):
    fields = Setting(list)
    def __call__(self, rows):
        for r in rows:
            yield {k: r[k] for k in self.fields}

class Top(Step, name="top"):
    n = Setting(int, check=lambda v: v > 0)
    by = Setting(str)
    def __call__(self, rows):
        yield from heapq.nlargest(self.n, rows, key=lambda r: r[self.by])

print(sorted(Step.registry))
print(Top(n=2, by="amount"))
try:
    Top(n=-1, by="amount")
except ValueError as e:
    print("ValueError:", e)
try:
    Convert(field="amount", to="decimal")
except ValueError as e:
    print("ValueError:", e)
```

What it prints:

```text
['convert', 'filter', 'select', 'top']
Top(n=2, by='amount')
ValueError: n=-1 is not allowed
ValueError: to='decimal' is not allowed
```

---

## Building and running pipelines

![Three match cases turn a spec item into a step: a dict with settings, a plain name, or an error; then the registry and the class build the step.](images/spec.png)

The `Pipeline` is a dataclass that **holds** its steps (composition, Lesson 11). Its `from_spec` classmethod (Lesson 9) uses `match` (Lesson 13) to read each spec item by its shape.

```python
@dataclass
class Pipeline:
    steps: list[Step]

    @classmethod
    def from_spec(cls, spec: list) -> "Pipeline":
        steps = []
        for item in spec:
            match item:
                case {"step": str(name), **settings}:
                    pass
                case str(name):
                    settings = {}
                case _:
                    raise ValueError(f"cannot read spec item {item!r}")
            if name not in Step.registry:
                raise ValueError(f"unknown step {name!r}; known: {sorted(Step.registry)}")
            steps.append(Step.registry[name](**settings))
        return cls(steps)

    def run(self, rows: Iterable[Row]) -> Iterator[Row]:
        for step in self.steps:
            rows = step(rows)          # just chains generators; nothing runs yet
        return iter(rows)

spec = [{"step": "filter", "field": "country", "equals": "NO"},
        {"step": "convert", "field": "amount", "to": "float"},
        {"step": "top", "n": 2, "by": "amount"}]
pipe = Pipeline.from_spec(spec)
print(pipe)
try:
    Pipeline.from_spec(["sort"])
except ValueError as e:
    print("ValueError:", e)
```

What it prints:

```text
Pipeline(steps=[Filter(field='country', equals='NO'), Convert(field='amount', to='float'), Top(n=2, by='amount')])
ValueError: unknown step 'sort'; known: ['convert', 'filter', 'select', 'top']
```

![Four boxes: read_csv generator, pipe.run chaining steps, a timed context manager, and a thread pool for several files.](images/run.png)

Now some data and a way to run it. The sample files are made up here, so the example has no outside dependencies.

```python
import random

random.seed(7)
cities = {"NO": ["Oslo", "Bergen"], "SE": ["Malmo", "Lund"], "DK": ["Aarhus"]}
for region in ["north", "south", "east"]:
    with open(f"sales-{region}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["city", "country", "product", "amount"])
        for _ in range(2000):
            country = random.choice(list(cities))
            w.writerow([random.choice(cities[country]), country,
                        random.choice(["pen", "cup", "lamp"]), round(random.uniform(1, 500), 2)])

def read_csv(path: str) -> Iterator[Row]:
    with open(path, newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)

@contextmanager
def timed(label):
    start = time.perf_counter()
    stats = {"rows": 0}
    yield stats
    print(f"{label:18} {stats['rows']} rows out in {(time.perf_counter() - start) * 1000:.0f} ms")

def run_file(path: str) -> list[Row]:
    with timed(path) as stats:
        out = list(pipe.run(read_csv(path)))
        stats["rows"] = len(out)
    return out

for row in run_file("sales-north.csv"):
    print("  ", row)

with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(run_file, ["sales-north.csv", "sales-south.csv", "sales-east.csv"]))
best = max((r for rs in results for r in rs), key=lambda r: r["amount"])
print("best Norwegian sale overall:", best)
```

What it prints:

```text
sales-north.csv    2 rows out in 3 ms
   {'city': 'Oslo', 'country': 'NO', 'product': 'pen', 'amount': 498.07}
   {'city': 'Oslo', 'country': 'NO', 'product': 'cup', 'amount': 497.67}
sales-south.csv    2 rows out in 8 ms
sales-north.csv    2 rows out in 8 ms
sales-east.csv     2 rows out in 6 ms
best Norwegian sale overall: {'city': 'Bergen', 'country': 'NO', 'product': 'cup', 'amount': 498.61}
```

The timer lines can appear in any order, because three threads run the files at the same time. The final answer does not depend on that order.

---

## Extending it

![Inside an unchanged minipipe box are the built-in steps and the registry; a Tag step defined in another file joins the registry on its own.](images/extend.png)

The real test of a framework is whether other people can add to it. A new step lives in *their* code. Defining the class registers it, and specs can use it at once.

```python
class Tag(Step, name="tag"):
    field = Setting(str)
    value = Setting(str)
    def __call__(self, rows):
        for r in rows:
            yield {**r, self.field: self.value}

pipe2 = Pipeline.from_spec([
    {"step": "filter", "field": "product", "equals": "lamp"},
    {"step": "convert", "field": "amount", "to": "float"},
    {"step": "top", "n": 3, "by": "amount"},
    {"step": "select", "fields": ["city", "amount"]},
    {"step": "tag", "field": "source", "value": "east"},
])
for row in pipe2.run(read_csv("sales-east.csv")):
    print(row)
print(sorted(Step.registry))
```

What it prints:

```text
{'city': 'Aarhus', 'amount': 499.2, 'source': 'east'}
{'city': 'Aarhus', 'amount': 499.03, 'source': 'east'}
{'city': 'Lund', 'amount': 498.67, 'source': 'east'}
['convert', 'filter', 'select', 'tag', 'top']
```

This design follows the **open-closed principle**: code should be open for extension and closed for modification. Adding behaviour should mean adding code, not changing code that already works.

![Five numbered exercises for extending minipipe: dedupe, a JSON spec, a Sink protocol with mypy, an async source, and a @step decorator.](images/exercises.png)

The framework is small on purpose. These exercises grow it, and each points back at the lessons it practises. The code for this lesson is in the code folder, ready to change.



---

## New words in this lesson

- **framework**: Code that calls your code: you supply the parts (steps), it supplies the structure (pipelines).
- **spec**: A plain-data description of what to run, kept separate from the code that runs it.
- **plug-in**: A piece of code that adds a feature to a framework without changing the framework.
- **registry**: The dict that maps step names to step classes, filled by `__init_subclass__`.
- **composition**: The pipeline holds a list of steps instead of inheriting from them.
- **open-closed principle**: Open for extension, closed for modification: add features by adding code.

## Summary

- Steps are small callable classes; settings are descriptors that validate themselves.
- `__init_subclass__` registers each step by name, so specs can refer to it.
- `match` reads each spec item by shape; the pipeline holds and chains the steps.
- Generators keep memory flat; a context manager times runs; a thread pool runs files together.
- New steps plug in from outside the framework: the open-closed principle.

---

**Previous:** [Lesson 17: Class metaprogramming](../17-class-metaprogramming/README.md) · [All lessons](../README.md)
