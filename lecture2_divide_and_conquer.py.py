import heapq, math, os, random, sys, tempfile, time
from functools import partial
from multiprocessing import Pool


def insertion_sort(a):
    for i in range(1, len(a)):
        k, j = a[i], i - 1
        while j >= 0 and a[j] > k:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = k
    return a


def merge(l, r, c=None):
    out, i, j = [], 0, 0
    while i < len(l) and j < len(r):
        if c:
            c[0] += 1
        if l[i] <= r[j]:
            out.append(l[i]); i += 1
        else:
            out.append(r[j]); j += 1
    return out + l[i:] + r[j:]


def merge_sort(a, c=None):
    if len(a) <= 1:
        return a[:]
    m = len(a) // 2
    return merge(merge_sort(a[:m], c), merge_sort(a[m:], c), c)


def quick_sort(a, c=None):
    a, st = a[:], [(0, len(a) - 1)]
    while st:
        lo, hi = st.pop()
        if lo >= hi:
            continue
        p = random.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]
        i = lo
        for j in range(lo, hi):
            if c:
                c[0] += 1
            if a[j] < a[hi]:
                a[i], a[j] = a[j], a[i]; i += 1
        a[i], a[hi] = a[hi], a[i]
        st += [(lo, i - 1), (i + 1, hi)]
    return a


def hybrid_sort(a, k):
    if len(a) <= k:
        return insertion_sort(a[:])
    m = len(a) // 2
    return merge(hybrid_sort(a[:m], k), hybrid_sort(a[m:], k))


def timeit(f, *a, n=1):
    best = math.inf
    for _ in range(n):
        s = time.perf_counter()
        f(*a)
        best = min(best, time.perf_counter() - s)
    return best


def benchmark(sizes=(1000, 10000, 100000)):
    algos = {"Insertion": lambda a: insertion_sort(a[:]), "Merge": merge_sort,
             "Quick": quick_sort, "sorted()": sorted}
    for kind in ("random", "sorted", "reversed"):
        for n in sizes:
            a = random.sample(range(n * 10), n)
            if kind != "random":
                a.sort(reverse=kind == "reversed")
            print(f"\n{kind}, n={n}")
            for name, f in algos.items():
                if name == "Insertion" and n > 10000:
                    continue
                print(f"  {name}: {timeit(f, a):.5f}s")


def hybrid_cutoff(n=50000):
    a = random.sample(range(n * 10), n)
    res = {}
    for k in (1, 4, 8, 16, 32, 64, 128, 256):
        res[k] = timeit(hybrid_sort, a, k, n=3)
        print(f"k={k}: {res[k]:.4f}s")
    print("Best k:", min(res, key=res.get))


def mss_dc(a, lo, hi):
    if lo == hi:
        return a[lo], lo, lo
    mid = (lo + hi) // 2
    l, r = mss_dc(a, lo, mid), mss_dc(a, mid + 1, hi)
    s, ls, li = 0, -math.inf, mid
    for i in range(mid, lo - 1, -1):
        s += a[i]
        if s > ls:
            ls, li = s, i
    s, rs, ri = 0, -math.inf, mid + 1
    for i in range(mid + 1, hi + 1):
        s += a[i]
        if s > rs:
            rs, ri = s, i
    return max(l, r, (ls + rs, li, ri), key=lambda t: t[0])


def mss_linear(a):
    best = cur = a[0]
    bl = br = cl = 0
    for i in range(1, len(a)):
        if cur < 0:
            cur, cl = a[i], i
        else:
            cur += a[i]
        if cur > best:
            best, bl, br = cur, cl, i
    return best, bl, br


def max_profit(p):
    if len(p) < 2:
        return 0, 0, 0
    d = [p[i + 1] - p[i] for i in range(len(p) - 1)]
    s, b, e = mss_dc(d, 0, len(d) - 1)
    return (s, b, e + 1) if s > 0 else (0, 0, 0)


def profit_demo():
    p = [100, 113, 110, 85, 105, 102, 86, 63, 81, 101, 94, 106, 101, 79, 94, 90, 97]
    pr, b, s = max_profit(p)
    print(f"Buy day {b} at {p[b]}, sell day {s} at {p[s]}, profit {pr}")
    a = [random.randint(-50, 50) for _ in range(200000)]
    print(f"D&C: {timeit(mss_dc, a, 0, len(a) - 1):.4f}s")
    print(f"Linear: {timeit(mss_linear, a):.4f}s")


def counters_demo():
    a = random.sample(range(10000), 1000)
    m, q = [0], [0]
    merge_sort(a, m)
    quick_sort(a, q)
    print("Merge comparisons:", m[0])
    print("Quick comparisons:", q[0])


def external_sort(src, dst, chunk=10000):
    runs = []
    with open(src) as f:
        while True:
            part = sorted(int(x) for _, x in zip(range(chunk), f))
            if not part:
                break
            t = tempfile.NamedTemporaryFile("w", delete=False)
            t.write("\n".join(map(str, part)) + "\n")
            t.close()
            runs.append(t.name)
    fs = [open(n) for n in runs]
    try:
        with open(dst, "w") as out:
            for x in heapq.merge(*[(int(l) for l in f) for f in fs]):
                out.write(f"{x}\n")
    finally:
        for f in fs:
            f.close()
        for n in runs:
            os.remove(n)
    return len(runs)


def external_demo():
    nums = [random.randint(0, 10**9) for _ in range(100000)]
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "in.txt"), os.path.join(d, "out.txt")
        with open(src, "w") as f:
            f.write("\n".join(map(str, nums)))
        runs = external_sort(src, dst)
        with open(dst) as f:
            ok = [int(x) for x in f] == sorted(nums)
    print(f"Numbers: {len(nums)}, runs: {runs}, correct: {ok}")


def parallel_sort(a, w):
    if w == 1:
        return merge_sort(a)
    s = math.ceil(len(a) / w)
    with Pool(w) as p:
        parts = p.map(merge_sort, [a[i:i + s] for i in range(0, len(a), s)])
    while len(parts) > 1:
        parts = [merge(parts[i], parts[i + 1]) if i + 1 < len(parts) else parts[i]
                 for i in range(0, len(parts), 2)]
    return parts[0]


def parallel_demo(n=400000):
    a = [random.random() for _ in range(n)]
    ref, base = sorted(a), None
    for w in (1, 2, 4):
        s = time.perf_counter()
        r = parallel_sort(a, w)
        t = time.perf_counter() - s
        base = base or t
        print(f"Workers {w}: {t:.3f}s, speedup {base / t:.2f}, correct: {r == ref}")


def school(x, y):
    a, b = [int(d) for d in str(x)[::-1]], [int(d) for d in str(y)[::-1]]
    r = [0] * (len(a) + len(b))
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            r[i + j] += u * v
    c = 0
    for i in range(len(r)):
        c, r[i] = divmod(r[i] + c, 10)
    return int("".join(map(str, r[::-1])))


def karatsuba(x, y, cut=1):
    if min(len(str(x)), len(str(y))) <= cut:
        return school(x, y)
    m = max(len(str(x)), len(str(y))) // 2
    p = 10 ** m
    a, b = divmod(x, p)
    c, d = divmod(y, p)
    ac, bd = karatsuba(a, c, cut), karatsuba(b, d, cut)
    return ac * p * p + (karatsuba(a + b, c + d, cut) - ac - bd) * p + bd


def karatsuba_demo():
    cross = None
    for n in (8, 16, 32, 64, 128, 256, 512, 1024):
        x, y = (random.randint(10 ** (n - 1), 10**n - 1) for _ in range(2))
        assert school(x, y) == karatsuba(x, y) == x * y
        t1, t2 = timeit(school, x, y, n=2), timeit(karatsuba, x, y, n=2)
        cross = cross or (n if t2 < t1 else None)
        print(f"{n} digits: school {t1:.5f}s, karatsuba {t2:.5f}s")
    print("Crossover at about", cross, "digits")


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def brute(pts):
    return min(((dist(p, q), p, q) for i, p in enumerate(pts) for q in pts[i + 1:]),
               key=lambda t: t[0])


def closest_pair(pts):
    def solve(px, py):
        n = len(px)
        if n <= 3:
            return brute(px)
        m, left = n // 2, set(px[:n // 2])
        best = min(solve(px[:m], [p for p in py if p in left]),
                   solve(px[m:], [p for p in py if p not in left]), key=lambda t: t[0])
        s = [p for p in py if abs(p[0] - px[m][0]) < best[0]]
        for i in range(len(s)):
            for j in range(i + 1, min(i + 8, len(s))):
                d = dist(s[i], s[j])
                if d < best[0]:
                    best = (d, s[i], s[j])
        return best
    return solve(sorted(pts), sorted(pts, key=lambda p: p[1]))


def closest_demo():
    pts = list({(random.uniform(0, 1000), random.uniform(0, 1000)) for _ in range(2000)})
    s = time.perf_counter(); r1 = closest_pair(pts); t1 = time.perf_counter() - s
    s = time.perf_counter(); r2 = brute(pts); t2 = time.perf_counter() - s
    assert abs(r1[0] - r2[0]) < 1e-9
    print(f"Min distance: {r1[0]:.5f}\nD&C: {t1:.4f}s\nBrute: {t2:.4f}s")


DEMOS = [benchmark, hybrid_cutoff, profit_demo, counters_demo,
         external_demo, parallel_demo, karatsuba_demo, closest_demo]

if __name__ == "__main__":
    random.seed(7)
    for i in [int(x) for x in sys.argv[1:]] or range(1, 9):
        print(f"\n== Demo {i}: {DEMOS[i - 1].__name__} ==")
        DEMOS[i - 1]()
