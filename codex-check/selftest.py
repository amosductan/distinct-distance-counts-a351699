"""Cross-check the local tables, the enumerator and the worker partition."""
from itertools import combinations, product
from io import BytesIO
from time import perf_counter

from count import ROOT, SIZES, count, line, points, prepare, search
from rows import completed


def published(name):
    values = []
    for row in (ROOT / "sources" / (name+".seq")).read_text().splitlines():
        if row[:2] in ("%S", "%T", "%U"):
            data = row.split(maxsplit=2)[2]
            values.extend(int(s) for s in data.split(",") if s.strip())
    return values


def brute(n, k):
    """Independent small-grid check using literal sets of transformed tuples."""
    orbits = set()
    m = points(n, k)
    for subset in combinations(product(range(n), range(k)), m):
        xs, ys = zip(*subset)
        if min(xs) or min(ys) or max(xs) != n-1 or max(ys) != k-1:
            continue
        distances = {(x-u)**2 + (y-v)**2 for (x, y), (u, v) in combinations(subset, 2)}
        if len(distances) != m*(m-1)//2:
            continue
        images = []
        for flip_x, flip_y in product((False, True), repeat=2):
            image = [(n-1-x if flip_x else x, k-1-y if flip_y else y) for x, y in subset]
            images.append(tuple(sorted(image)))
            if n == k:
                images.append(tuple(sorted((y, x) for x, y in image)))
        orbits.add(min(images))
    return len(orbits)


def main():
    start = perf_counter()
    with (ROOT / "selftest.log").open("w", encoding="ascii") as log:
        def report(message):
            print(message, file=log, flush=True)
            print(message, flush=True)

        errors = 0

        def check(ok, message):
            nonlocal errors
            if not ok:
                errors += 1
                report("FAIL " + message)

        sizes = published("A351700")
        expected = published("A351699")
        check(len(expected) == 78, "expected 78 published counts")
        check(len(sizes) == 91, "expected 91 published sizes")
        check(set(SIZES) == set(range(1, 137)), "b-file index range")
        for index, size in enumerate(sizes, 1):
            check(SIZES.get(index) == size, f"size at index {index} differs")
        report(f"Compared {len(sizes)} sizes with the b-file ({len(SIZES)} indices)")
        # A non-grid rotation between lattice copies needs a common
        # denominator >= 5 dividing every squared length (see NOTE.md).
        for n in range(1, 17):
            for k in range(1, n+1):
                lengths = {i*i+j*j for i in range(n) for j in range(k)} - {0}
                m = points(n, k)
                for q in range(5, max(lengths, default=0)+1):
                    check(sum(r % q == 0 for r in lengths) < m*(m-1)//2,
                          f"possible denominator {q} at {n}x{k}")
        report("Checked the rotation denominator bound for all 136 grids")
        index = 0
        for n in range(1, 13):
            for k in range(1, n+1):
                t = perf_counter()
                actual = count(n, k)
                duration = perf_counter() - t
                check(actual == expected[index], f"{n}x{k} expected {expected[index]}, got {actual}")
                report(f"{line(n, k, actual)} expected={expected[index]} time={duration:.4f}s")
                index += 1
        for n, k in [(n, k) for n in range(1, 6) for k in range(1, n+1)] + [(6, 3), (16, 1)]:
            check(count(n, k) == brute(n, k), f"brute-force comparison {n}x{k}")
        report("Compared 17 cells with direct combination and symmetry enumeration")
        for n, k in [(2, 2), (6, 3), (10, 10), (14, 7), (16, 8)]:
            m, d, rows = prepare(n, k)
            full = search(m, d, rows, 1, 0)
            split = sum(search(m, d, rows, 3, i) for i in range(3))
            check(full == split, f"partition {n}x{k}")
        report("Compared serial and three-way first-choice partitions on 5 grids")
        saved = (line(14, 1, count(14, 1)) + "\r\n").encode("ascii")
        file = BytesIO(saved + b"n=14 k=2 points=7 count=1")
        check(completed(file) == {(14, 1)} and file.getvalue() == saved, "resume")
        for bad in (saved+saved, b"bad\n", b"n=14 k=1 points=6 count=1\n"):
            try:
                completed(BytesIO(bad))
            except ValueError:
                continue
            check(False, f"accepted corrupt record {bad!r}")
        report("Checked restart after a torn write and rejection of corrupt records")
        status = "FAIL" if errors else "PASS"
        report(f"{status} published counts={index} failures={errors} total={perf_counter()-start:.3f}s")
        return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
