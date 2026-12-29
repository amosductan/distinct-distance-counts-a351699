# Task: an independent counting program for OEIS A351699

You are an independent implementer. Your work is only useful if it comes from the primary sources alone.

## Isolation rules
- Read nothing on this machine outside the current folder. Don't list, search or open any other folder. Don't use the web.
- Sources: `sources/A351699.seq` (definition, conventions, published rows 1 to 12), `sources/A351700.seq` and `sources/b351700.txt` (point counts, rows 1 to 16;
  the b-file is index and value, row by row, 1 <= k <= n).

## Build
1. `count.py` (Python 3.11, `python count.py n k`): prints one line, `n=<n> k=<k> points=<m> count=<T(n,k)>`, using the point count from b351700.txt.
2. `selftest.py`: checks every published term it can in about 3 minutes, exits non-zero on any mismatch; output in `selftest.log`.
3. `rows.py`: computes rows 14, 15 and 16 in order of expected cost, cheapest first, appending each finished line to `results.txt` at once, skipping what's
   already there, so an outside runner can stop and restart it. Option `--procs N` (default 3).
4. `NOTE.md`: your reading of the definition, the algorithm, why it counts each arrangement exactly once, and measured times.

## Limits
numpy, numba and psutil are installed. Compiled executables are blocked on this machine; numba works. Memory under 4 GiB in total, always. Keep your own test runs
to about 10 minutes; the outside runner does the long run. Use no shortcut you can't justify from the definition. Make it as fast as you can after it's correct
(bitmasks and early pruning), since some cases are large.

Finish with a short summary: files, self-test result, which cells of rows 14 to 16 you computed.
