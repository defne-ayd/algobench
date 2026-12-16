"""Four sorting algorithms. All are pure functions: they return a new list and
never modify their input, so the benchmark can reuse one input for many runs."""
from __future__ import annotations
import random
from typing import List, Optional


def insertion_sort(a: List[int]) -> List[int]:
    """O(n^2) worst/average, O(n) on already sorted input."""
    a = list(a)
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        while j >= 0 and a[j] > x:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a


def merge_sort(a: List[int]) -> List[int]:
    """O(n log n) in every case."""
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out: List[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def quicksort(a: List[int], rng: Optional[random.Random] = None) -> List[int]:
    """Randomised quicksort with 3-way partitioning.

    Expected O(n log n). The 3-way split (less / equal / greater) keeps inputs
    with many duplicates from degrading to O(n^2). It is not in place, so it
    uses O(n) extra memory per level; that is a deliberate simplification.

    Pivots come from `rng`; by default a fresh Random(0) is created per call, so
    results and timings do not depend on any global random state."""
    return _quicksort(a, rng if rng is not None else random.Random(0))


def _quicksort(a: List[int], rng: random.Random) -> List[int]:
    if len(a) <= 1:
        return list(a)
    pivot = a[rng.randrange(len(a))]
    less = [x for x in a if x < pivot]
    equal = [x for x in a if x == pivot]
    greater = [x for x in a if x > pivot]
    return _quicksort(less, rng) + equal + _quicksort(greater, rng)


def builtin_sort(a: List[int]) -> List[int]:
    """Python's built-in sort (Timsort), used as a reference."""
    return sorted(a)


ALGORITHMS = {
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quicksort": quicksort,
    "builtin (timsort)": builtin_sort,
}
# Insertion sort is quadratic, so it gets a smaller size range in the benchmark.
QUADRATIC = {"insertion"}
