import random
import time
from algorithms import binary_search


# AI-assisted (Gemini), checked by me
def run_benchmark():
    """Compare lookup times for list scan, binary_search, and set across sizes."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    print(f"{'n':>10} | {'x in list (s)':>15} | {'binary_search (s)':>17} | {'x in set (s)':>14}")
    print("-" * 65)

    for n in sizes:
        sorted_list = list(range(n))
        item_set = set(sorted_list)
        targets = [random.randint(0, n - 1) for _ in range(500)]

        t0 = time.perf_counter()
        for t in targets:
            _ = t in sorted_list
        list_time = time.perf_counter() - t0

        t0 = time.perf_counter()
        for t in targets:
            _ = binary_search(sorted_list, t)
        bsearch_time = time.perf_counter() - t0

        t0 = time.perf_counter()
        for t in targets:
            _ = t in item_set
        set_time = time.perf_counter() - t0

        print(f"{n:>10,} | {list_time:>15.6f} | {bsearch_time:>17.6f} | {set_time:>14.6f}")


if __name__ == "__main__":
    run_benchmark()
