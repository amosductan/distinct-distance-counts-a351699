"""Resume rows 14..16. Only the parent writes results."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import os
import re
import time

from count import ROOT, line, points, prepare, quotient, search
import numpy as np


def cost(cell):
    n, k = cell
    lengths = len({x*x + y*y for x in range(n) for y in range(k)})
    # Rough log-work proxy. More sites and more distances increase branching.
    # Larger targets prune short tails. Squares have twice the symmetry.
    return n*k + 0.6*lengths - 4*points(n, k) - 8*(n == k)


def completed(file):
    file.seek(0)
    done = set()
    while True:
        pos = file.tell()
        record = file.readline()
        if not record:
            break
        if not record.endswith(b"\n"):
            # The newline commits the record. Even a valid-looking digit
            # string could be a prefix left by an interrupted write.
            file.truncate(pos)
            break
        match = re.fullmatch(rb"n=(\d+) k=(\d+) points=(\d+) count=(\d+)\r?\n", record)
        if not match:
            raise ValueError(f"invalid results record at byte {pos}")
        n, k, m, _ = map(int, match.groups())
        if m != points(n, k) or (n, k) in done:
            raise ValueError(f"wrong size or duplicate at byte {pos}")
        done.add((n, k))
    return done


def parallel_count(n, k, pool, procs):
    m, d, rows = prepare(n, k)
    if pool is None or n*k < 90:
        return quotient(n, k, m, search(m, d, rows, 1, 0))
    futures = []
    # Opposite corners alone can leave a very large search tree.
    few = rows[rows[:, 1] <= 2]
    if len(few):
        for i in range(procs):
            futures.append(pool.submit(search, m, d, few, procs, i))
    other = rows[rows[:, 1] > 2]
    # Send the shallower roots first, spread evenly across batches.
    other = other[np.argsort(other[:, 1], kind="stable")]
    for group in (other[other[:, 1] == 3], other[other[:, 1] > 3]):
        batches = min(len(group), procs * 8)
        for i in range(batches):
            block = np.ascontiguousarray(group[i::batches])
            futures.append(pool.submit(search, m, d, block, 1, 0))
    return quotient(n, k, m, sum(job.result() for job in futures))


def run(procs):
    cells = [(n, k) for n in range(14, 17) for k in range(1, n+1)]
    with (ROOT / "results.txt").open("a+b") as file:
        done = completed(file)
        pool = None
        try:
            for n, k in sorted(cells, key=cost):
                if (n, k) in done:
                    continue
                start = time.perf_counter()
                print(f"starting {n}x{k}", flush=True)
                if procs > 1 and pool is None and n*k >= 90:
                    pool = ProcessPoolExecutor(max_workers=procs)
                result = parallel_count(n, k, pool, procs)
                record = line(n, k, result)
                file.write((record+"\n").encode("ascii"))
                file.flush()
                os.fsync(file.fileno())
                print(f"{record}  {time.perf_counter()-start:.3f}s", flush=True)
        finally:
            if pool is not None:
                pool.shutdown(cancel_futures=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--procs", type=int, default=3, help="worker processes (1..8)")
    args = parser.parse_args()
    if not 1 <= args.procs <= 8:
        parser.error("choose 1..8 workers to stay within the memory budget")
    run(args.procs)
