"""Run the experiments, then write CSVs, plots and a summary table into results/.

    python run_benchmarks.py            # full run (about 20 to 40 seconds)
    python run_benchmarks.py --quick    # small sizes (about 5 seconds)
    python run_benchmarks.py --only sorting primality
"""
import argparse
import os
import time

from algobench import experiments, plots


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--quick", action="store_true", help="smaller sizes and fewer repeats")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="results")
    ap.add_argument("--only", nargs="*", choices=list(experiments.ALL), help="run only these experiments")
    args = ap.parse_args()

    cfg = experiments.Config(seed=args.seed, quick=args.quick)
    chosen = args.only or list(experiments.ALL)
    timing_rows, summary = [], []
    for name in chosen:
        t0 = time.perf_counter()
        rows = experiments.ALL[name](cfg)
        print(f"{name:16s} {len(rows):4d} rows  {time.perf_counter() - t0:6.1f}s")
        plots.write_csv(rows, os.path.join(args.out, f"{name}.csv"))
        if name == "sweep_accuracy":
            plots.accuracy_plot(rows, os.path.join(args.out, "plots"))
        else:
            timing_rows += rows
    if timing_rows:
        summary = plots.timing_plots_and_summary(timing_rows, os.path.join(args.out, "plots"))
        plots.write_csv(summary, os.path.join(args.out, "summary.csv"))
    print(f"Done. Results are in {args.out}/")


if __name__ == "__main__":
    main()
