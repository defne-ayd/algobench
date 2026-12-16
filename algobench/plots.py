"""Plots and the summary table of fitted growth rates."""
from __future__ import annotations
import csv
import os
from collections import defaultdict
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .analysis import growth_per_step, loglog_slope


def _group(rows: List[Dict]):
    g = defaultdict(lambda: defaultdict(list))
    for r in rows:
        g[(r["experiment"], r["input_kind"])][r["algorithm"]].append((r["size"], r["seconds"]))
    return g


def timing_plots_and_summary(rows: List[Dict], outdir: str) -> List[Dict]:
    os.makedirs(outdir, exist_ok=True)
    summary: List[Dict] = []
    for (exp, kind), algos in _group(rows).items():
        fig, ax = plt.subplots(figsize=(6.4, 4.4))
        for name, pts in algos.items():
            pts.sort()
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if exp == "primality":
                factor = growth_per_step(xs, ys)
                label = f"{name} (x{factor:.2f} per digit)"
                summary.append(dict(experiment=exp, input_kind=kind, algorithm=name,
                                    loglog_slope="", growth_per_digit=round(factor, 2)))
            else:
                slope = loglog_slope(xs, ys)
                label = f"{name} (slope {slope:.2f})"
                summary.append(dict(experiment=exp, input_kind=kind, algorithm=name,
                                    loglog_slope=round(slope, 2), growth_per_digit=""))
            ax.plot(xs, ys, marker="o", ms=3, label=label)
        ax.set_yscale("log")
        if exp == "primality":
            ax.set_xlabel("number of digits of the input")
        else:
            ax.set_xscale("log")
            ax.set_xlabel("input size n")
        ax.set_ylabel("median time (seconds)")
        ax.set_title(f"{exp}: {kind}")
        ax.grid(True, which="both", alpha=0.3)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fname = f"{exp}__{kind}".replace(" ", "_").replace("=", "").replace("(", "").replace(")", "")
        fig.savefig(os.path.join(outdir, fname + ".png"), dpi=130)
        plt.close(fig)
    return summary


def accuracy_plot(rows: List[Dict], outdir: str) -> None:
    os.makedirs(outdir, exist_ok=True)
    by_cls = defaultdict(list)
    for r in rows:
        by_cls[r["input_kind"]].append((r["size"], r["exact_fraction"]))
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for cls, pts in by_cls.items():
        pts.sort()
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=cls)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("number of nodes n")
    ax.set_ylabel("fraction of graphs where the double sweep is exact")
    ax.set_title("Double-sweep diameter: accuracy")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "sweep_accuracy.png"), dpi=130)
    plt.close(fig)


def write_csv(rows: List[Dict], path: str) -> None:
    if not rows:
        return
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fields = list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
