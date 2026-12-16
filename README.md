# algobench: empirical analysis of classic algorithms

![tests](https://github.com/defne-ayd/algobench/actions/workflows/ci.yml/badge.svg)

How does an algorithm's running time actually grow with the size of its input, and does
that match the textbook bound? This project measures sorting, primality testing and graph
algorithms in Python, fits growth rates, and compares them with theory.

## What is measured

| Experiment | Algorithms | Inputs | Textbook bound |
|---|---|---|---|
| `sorting` | insertion sort, merge sort, randomised quicksort (3-way), Python's built-in sort | random, sorted, reversed, many duplicates, nearly sorted | insertion O(n^2) (O(n) if sorted); merge and quicksort O(n log n) |
| `primality` | naive trial division (2..n-1), trial division up to sqrt(n), Miller-Rabin | d-digit primes and semiprimes | O(10^d), O(10^(d/2)), polynomial in d |
| `graph_traversal` | BFS, Dijkstra (binary heap) | random connected graphs, m = 3n | O(n + m), O(m log n) |
| `graph_diameter` | exact (BFS from every node), double-sweep heuristic | random connected graphs, m = 3n | O(n(n + m)), O(n + m) |
| `sweep_accuracy` | double sweep versus exact | random trees, sparse and denser random graphs | exact on trees; a lower bound in general |

## Method

- Every input is generated from a fixed seed (`--seed`, default 2026), so runs are reproducible.
- Each point is the **median** of several runs (`time.perf_counter`), with the garbage collector paused, as `timeit` does.
- The growth rate is the slope of log(time) against log(n), fitted on the **largest 60% of sizes** only, because small inputs are dominated by fixed overhead.
- For primality the input size is the number of **digits** d, so an O(10^d) algorithm appears as a constant growth factor per extra digit. The fit reports that factor (10 for the naive test, about 3.16 for sqrt trial division).
- Miller-Rabin uses 12 fixed bases, which is a proof of primality for n < 3.3e24 (24 digits). Above that it is still extremely reliable but no longer a proof; the benchmark goes up to 30 digits.
- Quicksort here is not in place (it builds new lists), which costs memory but keeps the code short.

## Run it

```bash
python3 -m venv venv && source venv/bin/activate     # on Windows: venv\Scripts\activate
pip install -r requirements.txt
pytest                                  # correctness tests (about a second)
python run_benchmarks.py --quick        # small sizes (about 5 seconds)
python run_benchmarks.py                # full run (about 20 to 40 seconds)
```

Output goes to `results/`: one CSV per experiment, `summary.csv` with the fitted slopes, and PNG plots in `results/plots/`.
`--only sorting primality` runs a subset. Timings depend on the machine, so absolute numbers will differ from yours.

## Tests

`pytest` checks every algorithm against an independent reference:
sorting against `sorted()` (including empty and duplicate inputs, and that the input is not modified);
all primality tests against a sieve up to 3000, plus Carmichael numbers, a strong pseudoprime and Mersenne-prime products for Miller-Rabin;
Dijkstra against Bellman-Ford, exact diameter against Floyd-Warshall, and the double sweep against exact on trees.

## Results

Full run, seed 2026. Machine: MacBook Air, Apple M4, macOS Sequoia, Python 3.14.0. All numbers are medians of 5 runs; slopes are fitted on the largest 60% of sizes. Selected plots are in `docs/plots/`; a full run writes all of them to `results/plots/`.

### Sorting: fitted slope of log(time) vs log(n)

| Input | insertion | merge | quicksort | built-in (Timsort) |
|---|---|---|---|---|
| random | 2.00 | 1.09 | 1.08 | 1.22 |
| sorted | 1.03 | 1.06 | 1.08 | 1.04 |
| reversed | 2.03 | 1.06 | 1.07 | 1.08 |
| many duplicates | 2.04 | 1.07 | 0.97 | 1.10 |
| nearly sorted (1% swaps) | 2.02 | 1.10 | 1.08 | 1.07 |

Insertion sort ran up to n = 3,200; the others up to n = 102,400.

### Primality: growth factor in running time per extra digit

| Input | naive (2..n-1) | trial division (sqrt n) | Miller-Rabin |
|---|---|---|---|
| d-digit prime | x9.83 | x3.23 | x1.08 |
| d-digit semiprime | x2.36 | x3.06 | x1.07 |

Naive trial division was run up to 7 digits, sqrt trial division up to 14 and Miller-Rabin up to 30.
For a 14-digit prime, sqrt trial division took about 45 ms and Miller-Rabin about 0.04 ms.

### Graphs (sparse random connected graphs, m = 3n)

| Algorithm | Fitted slope | Notes |
|---|---|---|
| BFS | 1.40 | n from 100 to 51,200; 31 ms at n = 51,200 |
| Dijkstra | 1.28 | same graphs; 74 ms at n = 51,200 |
| exact diameter (BFS from every node) | 2.20 | n from 50 to 800; 123 ms at n = 800 |
| double-sweep diameter | 1.18 | n from 50 to 800; 0.3 ms at n = 800 |

### Double-sweep accuracy: fraction of graphs where it equals the exact diameter (200 graphs per cell)

| Graph class | n = 50 | n = 100 | n = 200 |
|---|---|---|---|
| random tree | 1.00 | 1.00 | 1.00 |
| sparse random, m = 3n | 0.59 | 0.47 | 0.36 |
| denser random, m = 8n | 0.19 | 0.98 | 0.82 |

### Selected plots

![Sorting, random input](docs/plots/sorting__random.png)
![Primality, prime inputs](docs/plots/primality__prime.png)
![BFS and Dijkstra](docs/plots/graph_traversal__sparse_m3n.png)
![Double-sweep accuracy](docs/plots/sweep_accuracy.png)

## Findings

**Sorting.** The measured slopes agree with the textbook bounds. Insertion sort is quadratic (slope 2.00 to 2.04) on random, reversed and duplicate-heavy input, and linear (1.03) only on fully sorted input. Swapping just 1% of the positions of a sorted list was enough to make it quadratic again (2.02), because each displaced element has to travel a long way. It is still the fastest of my three sorts on that input up to about n = 3,000, where it meets merge sort and quicksort at roughly 2 ms. Merge sort and quicksort have slopes of 0.97 to 1.10, which is what n log n looks like on a log-log plot over this range. Quicksort with 3-way partitioning handles many duplicates especially well: it was about 9 times faster than merge sort on that input at n = 102,400 and only about 2 times slower than the built-in sort. Python's built-in sort is about 12 times faster than my merge sort and quicksort on random input, since it is implemented in C. On sorted and reversed input it is more than 150 times faster, because Timsort detects runs that are already ordered; its measured slope on random input (1.22) is the highest of the four.

**Primality.** The growth factors per digit match the theory. Testing every divisor up to n costs about 10 times more per extra digit (x9.83 measured), and trial division up to the square root costs about 10^(1/2) = 3.16 times more (x3.23). Miller-Rabin grows only x1.08 per digit, which is polynomial growth in the number of digits. Extrapolating the sqrt-trial-division factor from 45 ms at 14 digits, a 30-digit prime would take about 6 million seconds, roughly two to three months, while Miller-Rabin handled 30 digits in about 0.13 ms. The naive test on semiprimes grows slower (x2.36) because it stops at the smallest factor, so the work depends on that factor and not on n itself; with only 3 to 7 digits and microsecond timings, fixed overhead also flattens the fit, so I would not read much into this number.

Miller-Rabin's curve is not perfectly smooth: for primes it steps up between 9 and 10 digits (8.6 to 29 microseconds), between 18 and 19 digits (52 to 73) and between 27 and 28 digits (93 to 118). These are the digit counts at which numbers first exceed 2^30, 2^60 and 2^90 (about 1.07e9, 1.15e18 and 1.24e27). CPython stores integers in 30-bit limbs, so a number with one more limb makes every modular multiplication more expensive. As a separate check, run in a Linux cloud sandbox (Intel Xeon 2.3 GHz, 2 vCPUs, Python 3.13, via Claude), a single `pow(2, n-2, n)` for n just below and just above each of those powers of two: it was 1.5 to 1.7 times slower right above each boundary, against 0.65 to 1.09 for control steps that stay inside one limb count (2^40 to 2^41, 2^50 to 2^51, 2^70 to 2^71). The step at 10 digits in the benchmark (3.4 times) is larger than the 1.7 times of a single `pow`, so something else also changes there, which I did not investigate.

**Diameter.** Computing the exact diameter with a BFS from every node has a slope of 2.20, close to the quadratic bound for sparse graphs, while the double sweep (two BFS runs) grows almost linearly (1.18); at n = 800 it was about 400 times faster. The price is accuracy. On trees the double sweep was exact in all 600 trials, as the theory says it should be. On general random graphs it only gives a lower bound and was exact in 19% to 98% of the cases, depending on the graph. When it misses, it is almost always off by a single hop: the average gap among the misses is exactly 1.00 in the denser class and 1.02 to 1.12 in the sparse class (mostly 1, occasionally 2).

Its accuracy on the denser class does not change smoothly with n (0.19, 0.98, 0.82). I guessed that the true diameter of these graphs is concentrated on only two or three values, and `sweep_accuracy.csv` (columns `true_diameters` and `sweep_estimates`) confirms the concentration: at n = 50 the diameter is 3 in 191 of 200 graphs and 2 in 9; at n = 100 it is 3 in all 200; at n = 200 it is 3 in 163 and 4 in 37. Concentration alone does not explain the misses, though. At n = 50 almost every graph has diameter 3, yet the double sweep reports 2 in 171 of the 200; at n = 100 it reports 3 in 196. My explanation, which I have not measured, is that at n = 50 the maximum distance is reached by only a few pairs of vertices, which two BFS runs rarely find, while at n = 100 almost every far pair is at the maximum distance. Computing the eccentricity of every vertex would test this.

**BFS and Dijkstra.** The textbook bounds are O(n + m) and O(m log n), so I expected slopes close to 1. The fitted slopes are 1.40 and 1.28, but the raw timings show why this number is misleading. For BFS, each doubling of n costs about 2.1 to 2.2 times as much (close to linear) everywhere except between n = 12,800 and n = 25,600, where the time jumps by a factor of 5.3; after that the doubling cost returns to about 2.15. Dijkstra shows a smaller jump at the same place (3.1 times). A smooth power-law fit puts a single straight line through what is really a step, which pushes the slope above 1. A likely explanation is that the graph stops fitting in one level of the CPU cache at that size. As a secondary check, As a secondary check, I also had the same benchmark run in that sandbox. There the big jump came at n = 51,200 (3.7 to 5.3 times, in two runs) and not between 12,800 and 25,600 as on the M4. A step that moves when the machine changes fits the cache explanation, but the VM's timings also vary from run to run (one run showed a second jump at n = 3,200), so this is suggestive and not a proof. A cleaner test would keep n fixed and change the memory layout of the graph. This is also a limitation of fitting one slope to data that is not a clean power law.

**Limitations.** Each point is a single random input per size and seed, the main timings come from one machine, and Python's overhead hides some effects a compiled language would show. Slopes from a log-log fit over about a decade of sizes are approximate: they identify the order of growth, not exact constants.

## Layout

```
algobench/        sorting.py  primality.py  graphs.py  inputs.py  harness.py  analysis.py  experiments.py  plots.py
tests/            test_sorting.py  test_primality.py  test_graphs.py
docs/plots/       plots shown in this README
.github/          CI workflow (runs pytest on every push)
run_benchmarks.py command-line runner
```

## Possible extensions

Heap sort and radix sort; a Fermat test to show how Carmichael numbers fool it; A* or Bellman-Ford; graph classes such as grids and paths; comparing against a compiled language.

## Acknowledgements

I wrote this project with Claude's assistance, including code and README feedback and the secondary Linux sandbox run noted above. I ran the main benchmarks and tests on my own machine and verified all results.

## License

MIT, see `LICENSE`.
