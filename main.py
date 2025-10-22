import bisect
import random
import statistics as stats
from time import perf_counter
import matplotlib.pyplot as plt  

Ns = [1_000, 10_000, 50_000, 100_000]  
NQ = 1000                               
RANDOM_SEED = 42
RUNS = 7                                
WARMUP = 1                              

random.seed(RANDOM_SEED)

def measure(func, runs: int = RUNS, warmup: int = WARMUP) -> float:
    for _ in range(warmup):
        func()
    times = []
    for _ in range(runs):
        t0 = perf_counter()
        func()
        times.append(perf_counter() - t0)
    return stats.median(times)

INSERTION_SORT_THRESHOLD = 16

def insertion_sort(a, lo, hi):
    for i in range(lo + 1, hi + 1):
        key = a[i]
        j = i - 1
        while j >= lo and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key

def quicksort(arr):
    a = arr[:] 
    n = len(a)
    if n <= 1:
        return a
    stack = [(0, n - 1)]
    while stack:
        lo, hi = stack.pop()
        while lo < hi:
            if hi - lo + 1 <= INSERTION_SORT_THRESHOLD:
                insertion_sort(a, lo, hi)
                break

            mid = (lo + hi) // 2
            pivot = a[mid]

            i, j = lo, hi
            while True:
                while a[i] < pivot:
                    i += 1
                while a[j] > pivot:
                    j -= 1
                if i <= j:
                    a[i], a[j] = a[j], a[i]
                    i += 1
                    j -= 1
                if i > j:
                    break

            if (j - lo) < (hi - i):
                if i < hi:
                    stack.append((i, hi))
                hi = j
            else:
                if lo < j:
                    stack.append((lo, j))
                lo = i
    return a

def binary_search(sx, val) -> int:
    lo, hi = 0, len(sx) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sx[mid] == val:
            return mid
        if sx[mid] < val:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

def batch_binary_search(sx, queries):
    out = [False] * len(queries)
    for i, q in enumerate(queries):
        out[i] = (binary_search(sx, q) != -1)
    return out

def batch_bisect_membership(sx, queries):
    n = len(sx)
    out = [False] * len(queries)
    for i, q in enumerate(queries):
        j = bisect.bisect_left(sx, q)
        out[i] = (j < n and sx[j] == q)
    return out

def main():
    T_qs, T_sorted, T_bsearch, T_bisect = [], [], [], []

    for n in Ns:
        x = [random.gauss(0.0, 1.0) for _ in range(n)]

        t_qs = measure(lambda: quicksort(x))
        t_sorted = measure(lambda: sorted(x))

        sx = sorted(x)

        hits = [sx[random.randrange(n)] for _ in range(NQ // 2)]
        misses = [sx[-1] + 1.0 + random.random() for _ in range(NQ - len(hits))]
        queries = hits + misses
        random.shuffle(queries)

        t_bsearch = measure(lambda: batch_binary_search(sx, queries))
        t_bisect = measure(lambda: batch_bisect_membership(sx, queries))

        T_qs.append(t_qs)
        T_sorted.append(t_sorted)
        T_bsearch.append(t_bsearch)
        T_bisect.append(t_bisect)

    plt.figure()
    plt.plot(Ns, T_qs, "-o", label="Vlastní QuickSort")
    plt.plot(Ns, T_sorted, "-s", label="Python sorted()")
    plt.xlabel("Počet prvků n")
    plt.ylabel("Čas [s]")
    plt.title("Řazení: vlastní QuickSort vs. Python sorted()")
    plt.grid(True)
    plt.xscale("log")
    plt.legend()
    plt.tight_layout()
    plt.savefig("sorting_python.png", dpi=160)

    plt.figure()
    plt.plot(Ns, T_bsearch, "-o", label=f"Vlastní Binary Search ({NQ} dotazů)")
    plt.plot(Ns, T_bisect, "-s", label=f"bisect ({NQ} dotazů)")
    plt.xlabel("Počet prvků n")
    plt.ylabel("Čas [s]")
    plt.title("Vyhledávání: vlastní Binary Search vs. bisect")
    plt.grid(True)
    plt.xscale("log")
    plt.legend()
    plt.tight_layout()
    plt.savefig("search_python.png", dpi=160)

if __name__ == "__main__":
    main()