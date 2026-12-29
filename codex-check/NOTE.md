# Counting A351699

All inputs are the three files in `sources`. For example, run
`python count.py 6 3`, `python selftest.py`, or `python rows.py --procs 3`.
The supported range is 1 <= k <= n <= 16. The target m is entry
n(n-1)/2 + k in b351700.txt. Its maximality is an input to the problem.
Only the test reads the published A351699 answers.

## What is counted

Use x from 0 through n-1 and y from 0 through k-1. Every unordered
pair must have a different squared Euclidean distance. A set fits its
box tightly precisely when it reaches both extrema on both axes.
This fixes translation. Count point sets modulo rotation and reflection.
In particular the last two 6 by 3 examples in A351699 have equal lists
of distances and are separate figures.

The box has four symmetries for n > k > 1 and eight for a square of
side at least two. A line has just identity and reversal. Even allowing
arbitrary rigid motions gives no further identifications here. To see
this, compose a reflection with an axis reflection if necessary to
obtain a rotation. If an integer difference vector v maps to another
integer vector w, the cosine and sine are the dot product and signed
area of v,w divided by |v|^2. Thus their least common denominator q
divides **every** squared distance. A non-axis rotation requires q >= 5,
since a^2+b^2=q^2 has only axial solutions for q = 1,2,3,4.
For every supplied box with m >= 2, fewer than m(m-1)/2 different
positive squared lengths in the box are multiples of any one q >= 5.
`selftest.py` verifies this finite inequality up to the largest possible
length squared. Larger q cannot divide even one. A singleton is immediate.

## Boundary, search and multiplicity

1. Record exactly the occupied corners. On each side with no such corner,
   record all occupied sites minimizing distance along the side to the
   nearer end. There can be one site or a tied pair. Enumerate all these
   choices, dropping repeated lengths. On that side only strictly deeper
   sites may be added. On sides with a corner all noncorner sites may be
   added. The interior stays available. A line starts with its endpoints.
   Every tight set determines exactly one such starting set, called a
   frame in the code. Recovering the corner and side choices from a frame
   is unambiguous.
2. This rule commutes with every box symmetry. Keep the smallest
   row-major site bitmask in each orbit of frames. Count all its
   completions and weight by the number of distinct images of the frame.
   Each image has the same number of completions by a bijection.
   This recovers the count of all placements, including for frames
   with their own symmetries.
3. Compress the positive squared lengths to bit positions. There are at
   most 119, so two 64-bit words suffice. For selected set S, keep its
   used lengths U. Each remaining candidate p independently extends S
   legally and carries the mask A(p) of lengths from p to S. To add p,
   retain an earlier candidate q exactly when A(p) and A(q) are disjoint
   and the length pq is absent from U, A(p) and A(q). These checks exhaust
   the new possible collisions. Add A(p) to U and pq to A(q). An invalid
   extension stays invalid after further additions.
4. Always choose in descending order in the current list. Filtering
   preserves relative order, so each completion has one path. Cut a node
   if too few candidates remain. When only one more site is needed, the
   list length gives the number of completions. The Numba loop writes
   each tested candidate into the next free slot and advances the slot
   only on success. Storage is reused at each depth.
5. For m >= 3 each symmetry preserving a completed set fixes every pair
   setwise by its unique length, hence every point by intersecting two
   pairs. No nonidentity box symmetry can fix a tight set pointwise,
   except potentially a square diagonal. A diagonal would give a
   one-dimensional solution with all squared lengths scaled by two,
   impossible since m(n,n) > m(n,1) for these squares. Thus divide the
   placement count by the full group order. For m <= 2 a tight set is the
   singleton or opposite endpoints or corners, giving one orbit.

A single frame with at least two sites needs at most 11 more out of
at most 254, giving at most C(254,11) = 5,710,206,179,516,374,900
completions. This fits a signed 64-bit subtotal. The singleton is
trivial. Orbit weighting and summation use Python integers.

## Running and resuming

Use one instance of `python rows.py`. The default is three workers.
`--procs 1` runs serially. The limit of eight workers and single-threaded
BLAS keep memory modest. The largest pair-mask table is 1 MiB per
worker. A job holds a batch of frames and depth-indexed arrays, with
no storage proportional to the number of completed figures.

The estimated cost ordering uses area plus 0.6 times the number of
available squared lengths including zero, minus 4m and a square discount
of 8. This is a scheduling heuristic, with occasional inversions in
actual time. It has no effect on the count. Small cells run in the parent.
Larger cells split the frames across batches. For the expensive two-site
frames, workers partition the first additional choice by its descending
position modulo the worker count, retaining the full earlier prefix
for each choice. These branches are disjoint and exhaustive.

The parent appends one ASCII record per cell to `results.txt` and
flushes and syncs it immediately. Stop and rerun the same command.
A newline commits a record. An unterminated tail is removed on restart,
and malformed complete records, inconsistent sizes or duplicates raise
errors. Valid completed counts are trusted. An interrupted cell starts
over. Keep the three input files unchanged across runs.

## Local measurements

Python 3.11.9, NumPy 2.4.6 and Numba 0.66.0 on Windows. Wall times
vary with JIT cache state and other load. The full `python selftest.py`
run in `selftest.log` took 18.289 s including initial compilation.
All 78 counts through row 12 agreed, as did the 91 overlapping point
counts. The test also exercises direct enumeration, the angle bound,
partitioning and restart handling. The supplied A351699 text links
to an extended table but supplies no individual counts past row 12.

A timed three-worker trial saved 39 cells in 201.1 s. The sum of the
parent and worker peak working sets sampled at cell boundaries reached
541 MiB. Representative times including preparation and saving follow.

| Grid | Seconds | Count |
| --- | ---: | ---: |
| 14 by 8 | 0.267 | 179 |
| 16 by 10 | 7.268 | 7,982 |
| 14 by 14 | 22.532 | 50,459 |
| 15 by 13 | 38.767 | 8 |
| 16 by 12 | 46.635 | 56 |

After this trial, I moved weighting and cross-frame summation from
64-bit integers to Python integers as a precaution. All terms of
each sum are nonnegative and even the largest observed weighted
total is small. The final self-test uses the revised accumulator.
Two-worker checks reproduced 10 by 9, 10 by 10, 11 by 11, 14 by 7
and 16 by 8.

A restart using the revised accumulator skipped those 39 cells and
saved 15 by 14 (125 figures) in 93.420 s with three workers.
The local trial stopped at 40 of 45 cells. Row 14 is complete,
row 15 covers k = 1..14 and row 16 covers k = 1..12.
The next run starts at 16 by 13. The five remaining counts and their
runtimes are unknown.

## Local handoff, 2026-12-28

Independent read-only review gave SHIP with no fixes requested.
Reviewed SHA-256 prefixes were `6F32A6A02FC9` for count.py,
`77C53CF7B9B8` for rows.py, `D9146E22CCA2` for selftest.py,
`A72C40553B76` for selftest.log, `AC372D31F04F` for results.txt
and `9260908DFA33` for this note before this handoff.
The reviewer reran the published checks and recomputed 22 saved
cells, including independent enumeration for k = 1, 2. The other
18 saved cells were not rerun in review. Memory over the remaining
long run has not been measured. Files are local only, with no commit,
push or deployment. Resume with `python rows.py`.
