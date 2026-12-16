"""Input generators. Every generator takes an explicit random.Random so runs are reproducible."""
from __future__ import annotations
import random
from typing import List

SORT_KINDS = ["random", "sorted", "reversed", "many_duplicates", "nearly_sorted"]


def sorting_input(kind: str, n: int, rng: random.Random) -> List[int]:
    if kind == "random":
        return [rng.randrange(10 * n) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reversed":
        return list(range(n, 0, -1))
    if kind == "many_duplicates":
        return [rng.randrange(10) for _ in range(n)]
    if kind == "nearly_sorted":
        a = list(range(n))
        for _ in range(max(1, n // 100)):  # swap about 1% of the positions
            i, j = rng.randrange(n), rng.randrange(n)
            a[i], a[j] = a[j], a[i]
        return a
    raise ValueError(f"unknown input kind: {kind}")
