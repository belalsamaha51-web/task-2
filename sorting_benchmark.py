"""Sorting Benchmark Lab (CS314 - Divide and Conquer mini project).

Compares insertion sort, merge sort, quick sort and Python's built-in sorted()
on sorted, reversed and random inputs for n = 10^3 ... 10^5.

Usage:
    python sorting_benchmark.py            # full run (n up to 10^5)
    python sorting_benchmark.py --quick    # fast run for testing
"""

import argparse
import csv
import random
import statistics
import time

# ----------------------------------------------------------------------------
# Sorting algorithms (all return a NEW sorted list, input is not modified)
# ----------------------------------------------------------------------------


def insertion_sort(arr):
    a = list(arr)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr):
    if len(arr) <= 1:
        return list(arr)
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)


def _merge(left, right):
    out = []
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


def quick_sort(arr):
    """In-place quicksort on a copy, random pivot, Hoare-style 3-way partition
    handling. Recurses on the smaller side so depth stays O(log n)."""
    a = list(arr)
    _quick(a, 0, len(a) - 1)
    return a


def _quick(a, lo, hi):
    while lo < hi:
        pivot = a[random.randint(lo, hi)]
        # 3-way partition (Dutch national flag) -> safe with duplicates
        lt, i, gt = lo, lo, hi
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        # recurse on smaller part, loop on larger part
        if lt - lo < hi - gt:
            _quick(a, lo, lt - 1)
            lo = gt + 1
        else:
            _quick(a, gt + 1, hi)
            hi = lt - 1


def python_sorted(arr):
    return sorted(arr)


ALGORITHMS = {
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
    "sorted()": python_sorted,
}

# Insertion sort is O(n^2): skip it above this size so the run finishes.
INSERTION_MAX_N = 10_000

# ----------------------------------------------------------------------------
# Input generators
# ----------------------------------------------------------------------------


def make_input(kind, n, rng):
    if kind == "sorted":
        return list(range(n))
    if kind == "reversed":
        return list(range(n, 0, -1))
    if kind == "random":
        return [rng.randint(0, n) for _ in range(n)]
    raise ValueError(kind)


INPUT_KINDS = ["sorted", "reversed", "random"]

# ----------------------------------------------------------------------------
# Benchmark
# ----------------------------------------------------------------------------


def time_once(fn, data):
    start = time.perf_counter()
    result = fn(data)
    elapsed = time.perf_counter() - start
    return elapsed, result


def run_benchmark(sizes, repeats, seed=314):
    rng = random.Random(seed)
    random.seed(seed)
    rows = []
    for kind in INPUT_KINDS:
        for n in sizes:
            data = make_input(kind, n, rng)
            expected = sorted(data)
            for name, fn in ALGORITHMS.items():
                if name == "insertion" and n > INSERTION_MAX_N:
                    continue
                times = []
                # fewer repeats for slow runs
                reps = repeats if n <= 10_000 else max(1, repeats // 2)
                for _ in range(reps):
                    t, result = time_once(fn, data)
                    times.append(t)
                assert result == expected, f"{name} gave a wrong result!"
                best = min(times)
                mean = statistics.mean(times)
                rows.append(
                    {"input": kind, "n": n, "algorithm": name,
                     "best_s": best, "mean_s": mean}
                )
                print(f"{kind:9s} n={n:<7d} {name:10s} best={best:.6f}s")
    return rows


def save_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["input", "n", "algorithm", "best_s", "mean_s"])
        w.writeheader()
        w.writerows(rows)


def plot(rows, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), sharey=True)
    for ax, kind in zip(axes, INPUT_KINDS):
        for name in ALGORITHMS:
            pts = sorted((r["n"], r["best_s"]) for r in rows
                         if r["input"] == kind and r["algorithm"] == name)
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts],
                        marker="o", label=name)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(f"{kind} input")
        ax.set_xlabel("n")
        ax.grid(True, which="both", alpha=0.3)
    axes[0].set_ylabel("time (seconds)")
    axes[0].legend()
    fig.suptitle("Sorting Benchmark Lab (log-log)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    print(f"Saved plot -> {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="small, fast run")
    args = parser.parse_args()

    if args.quick:
        sizes, repeats = [10**2, 10**3], 2
    else:
        sizes, repeats = [10**3, 10**4, 10**5], 3

    rows = run_benchmark(sizes, repeats)
    save_csv(rows, "results.csv")
    print("Saved results -> results.csv")
    try:
        plot(rows, "benchmark.png")
    except ImportError:
        print("matplotlib not installed: skipped plot (pip install matplotlib)")


if __name__ == "__main__":
    main()
