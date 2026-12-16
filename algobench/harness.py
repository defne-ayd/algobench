"""Timing harness: run a function several times on the same input and keep the median. The garbage collector is paused while timing."""
from __future__ import annotations
import gc
import statistics
import time
from typing import Callable, Sequence


def median_time(fn: Callable, args: Sequence, repeats: int) -> float:
    times = []
    gc_was_enabled = gc.isenabled()
    gc.disable()  # like timeit: keep garbage-collector pauses out of the measurement
    try:
        for _ in range(repeats):
            t0 = time.perf_counter()
            fn(*args)
            times.append(time.perf_counter() - t0)
    finally:
        if gc_was_enabled:
            gc.enable()
    return statistics.median(times)
