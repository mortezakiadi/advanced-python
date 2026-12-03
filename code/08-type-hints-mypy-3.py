from typing import Callable, Final, Literal

MAX_RETRIES: Final = 3

def open_log(path: str, mode: Literal["r", "w"]) -> None: ...

def apply(fn: Callable[[int], str], x: int) -> str:
    return fn(x)

open_log("app.log", "a")
apply(len, 3)
MAX_RETRIES = 4
