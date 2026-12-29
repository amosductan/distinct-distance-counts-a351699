"""Count exact bounding boxes of maximum distinct-distance sets."""
from pathlib import Path
import argparse
import itertools
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"
import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parent


def read_sizes():
    sizes = {}
    for line in (ROOT / "sources/b351700.txt").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            i, value = map(int, line.split())
            if i in sizes:
                raise ValueError(f"duplicate index {i}")
            sizes[i] = value
    return sizes


SIZES = read_sizes()


def points(n, k):
    if not 1 <= k <= n <= 16:
        raise ValueError("need 1 <= k <= n <= 16")
    return SIZES[n * (n - 1) // 2 + k]


def geometry(n, k):
    """Number the sites row by row. Pack squared distances into at most 119 bits."""
    p = np.arange(n*k, dtype=np.int32)
    x, y = p % n, p // n
    dsq = (x[:, None] - x)**2 + (y[:, None] - y)**2
    lengths, index = np.unique(dsq, return_inverse=True)
    if len(lengths) > 129:
        raise ValueError("distance mask overflow")
    d = (index.reshape(dsq.shape) - 1).astype(np.uint8)
    np.fill_diagonal(d, 0)  # never queried
    return d, x, y


def frames(n, k, m, d, x, y):
    """Yield a boundary representative, possible extras, and orbit size."""
    last = n*k-1
    if k == 1:
        yield sorted({0, last}), list(range(1, last)), 1
        return
    corners = [0, n-1, last-n+1, last]
    sides = [list(range(1, n-1)), list(range(last-n+2, last)),
             list(range(n, last-n+1, n)), list(range(2*n-1, last, n))]
    ends = [(0, 1), (2, 3), (0, 2), (1, 3)]
    interior = [i for i in range(n*k) if i % n not in (0, n-1)
                and 0 < i // n < k-1]
    # A side already touched by a corner imposes no other condition.
    # Otherwise choose ALL sites at its first occupied depth from either end.
    choices = []
    for side in sides:
        options = []
        for i in range((len(side)+1)//2):
            pair = sorted({side[i], side[-1-i]})
            rest = side[i+1:len(side)-i-1]
            for size in range(1, len(pair)+1):
                for group in itertools.combinations(pair, size):
                    options.append((list(group), rest))
        choices.append(options)

    transforms = []
    for a, b in [(x, y)] + ([(y, x)] if n == k else []):
        for u in (a, n-1-a):
            for v in (b, k-1-b):
                transforms.append((u+n*v).tolist())
    bits = [[1 << i for i in t] for t in transforms]
    dist = [[1 << j for j in row] for row in d.tolist()]

    def extend(level, selected, rest, used):
        if level == 4:
            key = sum(bits[0][i] for i in selected)
            images = set()
            for table in bits:
                image = sum(table[i] for i in selected)
                if image < key:
                    return
                images.add(image)
            yield selected, rest + interior, len(images)
            return
        a, b = ends[level]
        if mask & ((1 << a) | (1 << b)):
            yield from extend(level+1, selected, rest+sides[level], used)
            return
        for group, tail in choices[level]:
            if len(selected)+len(group) > m:
                continue
            more = add(selected, group, used)
            if more is not None:
                yield from extend(level+1, selected+group, rest+tail, more)

    def add(selected, group, used):
        for i, v in enumerate(group):
            for u in selected+group[:i]:
                bit = dist[v][u]
                if used & bit:
                    return None
                used |= bit
        return used

    for mask in range(16):
        chosen = [c for j, c in enumerate(corners) if mask >> j & 1]
        used = add([], chosen, 0)
        if used is not None and len(chosen) <= m:
            yield from extend(0, chosen, [], used)


def prepare(n, k):
    m = points(n, k)
    d, x, y = geometry(n, k)
    rows = []
    for chosen, rest, weight in frames(n, k, m, d, x, y):
        if len(chosen)+len(rest) >= m:
            rows.append([weight, len(chosen), len(rest)] + chosen + rest +
                        [0]*(n*k-len(chosen)-len(rest)))
    return m, d, np.asarray(rows, dtype=np.int16).reshape(-1, 3+n*k)


@njit(cache=True, nogil=True)
def _subtotals(m, d, rows, stride, offset):
    """Iterative DFS. Each level owns a compact list of viable extensions."""
    size = d.shape[0]
    sites = np.empty((m+1, size), dtype=np.uint32)
    near0 = np.empty((m+1, size), dtype=np.uint64)
    near1 = np.empty((m+1, size), dtype=np.uint64)
    used0 = np.empty(m+1, dtype=np.uint64)
    used1 = np.empty(m+1, dtype=np.uint64)
    ends = np.empty(m+1, dtype=np.int32)
    one = np.uint64(1)
    zero = np.uint64(0)
    pairs = np.zeros((size, size, 2), np.uint64)
    for i in range(size):
        for j in range(size):
            if i != j:
                r = d[i, j]
                pairs[i, j, r >> 6] = one << (r & 63)
    counts = np.zeros(len(rows), dtype=np.int64)
    for idx, row in enumerate(rows):
        root, length = row[1], row[2]
        if root == m:
            if offset == 0:
                counts[idx] = 1
            continue
        lo, hi = zero, zero
        for i in range(root):
            for j in range(i):
                u, v = row[3+i], row[3+j]
                lo |= pairs[u, v, 0]
                hi |= pairs[u, v, 1]
        used0[root], used1[root] = lo, hi
        end = 0
        for i in range(length):
            p = row[3+root+i]
            a, b = zero, zero
            for j in range(root):
                v = row[3+j]
                f, g = pairs[p, v, 0], pairs[p, v, 1]
                if ((a | lo) & f) | ((b | hi) & g):
                    break
                a |= f
                b |= g
            else:
                sites[root, end] = p
                near0[root, end], near1[root, end] = a, b
                end += 1
        ends[root] = end
        if root == m-1:
            if offset == 0:
                counts[idx] = end
            continue
        # Partition the first choice by descending position for parallel jobs.
        ends[root] -= offset
        h = root
        subtotal = np.int64(0)
        while h >= root:
            # Take the last site or discard it. Stop when too few remain.
            if ends[h] < m-h:
                h -= 1
                continue
            end = ends[h] - 1
            ends[h] = end if h != root else end + 1 - stride
            p = sites[h, end]
            a, b = near0[h, end], near1[h, end]
            lo, hi = used0[h] | a, used1[h] | b
            out = 0
            for j in range(end):
                c, e = near0[h, j], near1[h, j]
                q = sites[h, j]
                f, g = pairs[p, q, 0], pairs[p, q, 1]
                clash = (a & c) | (b & e) | ((lo | c) & f) | ((hi | e) & g)
                sites[h+1, out] = q
                near0[h+1, out], near1[h+1, out] = c | f, e | g
                # A rejected write is overwritten by the next candidate.
                out += clash == 0
            if h == m-2:
                subtotal += out
            elif out >= m-h-1:
                h += 1
                ends[h] = out
                used0[h], used1[h] = lo, hi
        counts[idx] = subtotal
    return counts


def search(m, d, rows, stride=1, offset=0):
    # A frame with >= 2 sites has at most C(254,11) completions.
    # Use unbounded integers for orbit weights and sums across frames.
    counts = _subtotals(m, d, rows, stride, offset)
    return sum(int(w)*int(c) for w, c in zip(rows[:, 0], counts))


def quotient(n, k, m, total):
    if m <= 2:
        # Full span forces the singleton or an opposite pair.
        assert total == (2 if k > 1 else 1)
        return 1
    # Distinct edge labels force every symmetry to fix each point.
    if n == k:
        assert m > points(n, 1)  # excludes sets on a diagonal
    order = 2 if k == 1 else 8 if n == k else 4
    assert total % order == 0
    return total // order


def count(n, k):
    m, d, rows = prepare(n, k)
    return quotient(n, k, m, search(m, d, rows, 1, 0))


def line(n, k, result):
    return f"n={n} k={k} points={points(n, k)} count={result}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int)
    parser.add_argument("k", type=int)
    args = parser.parse_args()
    try:
        print(line(args.n, args.k, count(args.n, args.k)))
    except ValueError as exc:
        parser.error(str(exc))
