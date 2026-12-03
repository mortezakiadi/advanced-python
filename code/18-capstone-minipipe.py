"""Illustrated Advanced Python, lesson 18: Capstone: build an extensible data pipeline.

Run it with: python 18-capstone-minipipe.py
"""

# ---- Steps that set themselves up ----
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

# ---- Steps that set themselves up ----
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

# ---- Building and running pipelines ----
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

# ---- Building and running pipelines ----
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

# ---- Extending it ----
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
