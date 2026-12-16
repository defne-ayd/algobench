"""The experiments. Each returns a list of rows: dicts with experiment, algorithm,
input_kind, size and seconds (median over `repeats` runs)."""
from __future__ import annotations
import random
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List

from . import graphs, inputs, primality, sorting
from .harness import median_time

Row = Dict[str, object]


@dataclass
class Config:
    seed: int = 2026
    quick: bool = False

    @property
    def repeats(self) -> int:
        return 3 if self.quick else 5


def _rng(cfg: Config, *parts) -> random.Random:
    return random.Random("-".join(str(p) for p in (cfg.seed, *parts)))


def run_sorting(cfg: Config) -> List[Row]:
    fast_max, slow_max = (12800, 800) if cfg.quick else (102400, 3200)
    rows: List[Row] = []
    for kind in inputs.SORT_KINDS:
        for name, fn in sorting.ALGORITHMS.items():
            top = slow_max if name in sorting.QUADRATIC else fast_max
            n = 100
            while n <= top:
                data = inputs.sorting_input(kind, n, _rng(cfg, "sort", kind, n))
                rows.append(dict(experiment="sorting", algorithm=name, input_kind=kind,
                                 size=n, seconds=median_time(fn, (data,), cfg.repeats)))
                n *= 2
    return rows


def run_primality(cfg: Config) -> List[Row]:
    cap = 9 if cfg.quick else 99
    # prime = worst case for trial division (it must test every divisor);
    # semiprime = product of two primes of about half the length.
    makers = {"prime": primality.random_prime,
              "semiprime": primality.random_semiprime}
    rows: List[Row] = []
    for kind, make in makers.items():
        for name, fn in primality.ALGORITHMS.items():
            first = 3 if kind == "semiprime" else 2
            for d in range(first, min(primality.MAX_DIGITS[name], cap) + 1):
                n = make(d, _rng(cfg, "prime", kind, d))
                rows.append(dict(experiment="primality", algorithm=name, input_kind=kind,
                                 size=d, seconds=median_time(fn, (n,), cfg.repeats)))
    return rows


def run_graph_traversal(cfg: Config) -> List[Row]:
    """BFS and Dijkstra on sparse random graphs with m = 3n."""
    top = 1600 if cfg.quick else 51200
    rows: List[Row] = []
    n = 100
    while n <= top:
        g = graphs.random_connected_graph(n, 3 * n, _rng(cfg, "trav", n))
        for name, fn in (("BFS", graphs.bfs_distances), ("Dijkstra", graphs.dijkstra)):
            rows.append(dict(experiment="graph_traversal", algorithm=name,
                             input_kind="sparse m=3n", size=n,
                             seconds=median_time(fn, (g, 0), 3 * cfg.repeats)))
        n *= 2
    return rows


def run_graph_diameter(cfg: Config) -> List[Row]:
    """Exact diameter (BFS from every node) versus the double-sweep heuristic."""
    top = 400 if cfg.quick else 800
    rows: List[Row] = []
    n = 50
    while n <= top:
        g = graphs.random_connected_graph(n, 3 * n, _rng(cfg, "diam", n))
        for name, fn in (("exact (BFS from every node)", graphs.diameter_exact),
                         ("double sweep (2 BFS)", graphs.diameter_double_sweep)):
            rows.append(dict(experiment="graph_diameter", algorithm=name,
                             input_kind="sparse m=3n", size=n,
                             seconds=median_time(fn, (g,), max(2, cfg.repeats - 2))))
        n *= 2
    return rows


def run_sweep_accuracy(cfg: Config) -> List[Row]:
    """How often does the double sweep find the true diameter, and by how much does it miss?

    Besides the exact fraction and the mean gap, each row stores how many of the
    graphs had each true diameter and each double-sweep estimate ("diameter:count")."""
    trials = 40 if cfg.quick else 200
    rows: List[Row] = []
    for cls in ("random tree", "sparse m=3n", "denser m=8n"):
        for n in (50, 100, 200):
            exact = gap = 0
            true_counts: Counter = Counter()
            est_counts: Counter = Counter()
            for t in range(trials):
                rng = _rng(cfg, "acc", cls, n, t)
                if cls == "random tree":
                    g = graphs.random_tree(n, rng)
                else:
                    g = graphs.random_connected_graph(n, (3 if "3n" in cls else 8) * n, rng)
                true_d, est = graphs.diameter_exact(g), graphs.diameter_double_sweep(g)
                exact += est == true_d
                gap += true_d - est
                true_counts[true_d] += 1
                est_counts[est] += 1
            rows.append(dict(experiment="sweep_accuracy", algorithm="double sweep",
                             input_kind=cls, size=n,
                             exact_fraction=exact / trials, mean_gap=gap / trials, trials=trials,
                             true_diameters=_fmt(true_counts), sweep_estimates=_fmt(est_counts)))
    return rows


def _fmt(counts: Counter) -> str:
    return ";".join(f"{d}:{c}" for d, c in sorted(counts.items()))


ALL = {"sorting": run_sorting, "primality": run_primality,
       "graph_traversal": run_graph_traversal, "graph_diameter": run_graph_diameter,
       "sweep_accuracy": run_sweep_accuracy}
