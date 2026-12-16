"""Fitting growth rates. Both fits use only the largest sizes, because small inputs
are dominated by fixed overhead (function calls, interpreter noise)."""
from __future__ import annotations
from typing import Sequence
import numpy as np


def _tail(xs, ys, tail):
    pts = [(x, y) for x, y in zip(xs, ys) if y > 0]
    k = max(3, int(round(len(pts) * tail)))
    pts = pts[-k:]
    return np.array([p[0] for p in pts], float), np.array([p[1] for p in pts], float)


def loglog_slope(xs: Sequence[float], ys: Sequence[float], tail: float = 0.6) -> float:
    """Slope of log(time) against log(size): the exponent k in time ~ size^k."""
    x, y = _tail(xs, ys, tail)
    return float(np.polyfit(np.log(x), np.log(y), 1)[0])


def growth_per_step(xs: Sequence[float], ys: Sequence[float], tail: float = 0.6) -> float:
    """Factor by which time grows per +1 in x (for exponential growth): 10 ** slope of log10(time) vs x."""
    x, y = _tail(xs, ys, tail)
    return float(10 ** np.polyfit(x, np.log10(y), 1)[0])
