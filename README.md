# Counting point arrangements with all distances different (OEIS A351699, rows 14 to 16)

Amos Ductan, 2026-12-28. Code and logs: MIT (`LICENSE`). Text: CC BY 4.0. OEIS data: CC BY-SA 4.0. Details: `LICENSE-TEXT.md`.

Archived copy (Zenodo): https://doi.org/10.5281/zenodo.25778341

The programs here were written by AI systems (Anthropic's Claude, and OpenAI Codex for the independent check) working at my direction.
OpenAI's ChatGPT suggested the problem. I chose to pursue it and decide what to claim.

## Question
Put as many points as possible on an n x k grid so that every pair is a different distance apart. In how many ways can that be done, if the points must
touch all four sides, and rotations and reflections count once? [A351699](https://oeis.org/A351699) lists the answers up to n = 13. This adds n = 14, 15 and 16.

## Result
| k | 14 x k | 15 x k | 16 x k |
|---:|---:|---:|---:|
| 1 | 14 | 21 | 38 |
| 2 | 4 | 52 | 222 |
| 3 | 2,563 | 17 | 208 |
| 4 | 1,075 | 2 | 27 |
| 5 | 2 | 90 | 2,066 |
| 6 | 539 | 6,544 | 6 |
| 7 | 20,971 | 26 | 978 |
| 8 | 179 | 4,072 | 60,615 |
| 9 | 3,255 | 64,382 | 164 |
| 10 | 58,763 | 175 | 7,982 |
| 11 | 44 | 3,228 | 2 |
| 12 | 904 | 1 | 56 |
| 13 | 9,924 | 8 | 1,288 |
| 14 | 50,459 | 125 | 17,991 |
| 15 |  | 996 | 2 |
| 16 |  |  | 12 |

`b351699.txt` holds rows 1 to 16 in OEIS b-file form. Terms 1 to 91 are the published ones, from Hugo Pfoertner. Terms 92 to 136 are from here.

The 15 x 12 grid has just one arrangement of its 12 points (`check_15x12.py` checks it):
```
(0,0) (0,9) (0,10) (2,0) (3,1) (6,4) (6,11) (9,4) (13,2) (14,0) (14,6) (14,11)
```

## Checks
- **Two programs agree on all 45 counts.** OpenAI Codex wrote the second one from the OEIS entries alone, with a different method, and wasn't given the first
  program or its counts (`codex-check/`).
- **Published rows.** `count.c` gives the published counts for rows 3 to 13, except 3 x 1. There the two points lie on a line and map to themselves, which its
  symmetry rule doesn't cover; no other grid in rows 3 to 16 is affected. Codex's program gives all of rows 1 to 12.
- **Published totals for squares.** [A335232](https://oeis.org/A335232), by Ehit Dinesh Agarwal, counts the largest such sets anywhere on an n x n grid, in every position and
  orientation. That must equal a weighted sum of these counts, and it does for every n from 3 to 16. For 14 to 16, the published totals are 587,640, 10,192 and 128,
  from Fausto A. C. Cariboni. This tests sums over the larger grids, not each count.
- **A pilot by ChatGPT 6.3 Astra** had counted 14 x 1 to 14 x 10. All ten match. Its log isn't included here. ChatGPT and Codex are both OpenAI models, so those two aren't independent of
  each other.

## Limits
- This is a computer count, not a formal proof.
- The most points that fit on each grid comes from [A351700](https://oeis.org/A351700) (rows 1 to 16 supplied by Cariboni). It isn't recomputed here.

## Earlier work
A351699 is by Rainer Rosenthal and Hugo Pfoertner, and Pfoertner's table there has rows 1 to 13. Cariboni's tables for the related A351700 and [A351701](https://oeis.org/A351701) reach row 16, so he may already have these counts.

**The three counts for k = 1 were already available.** Points on an n x 1 grid with all distances different are a Golomb ruler of length n - 1, and
[A325677](https://oeis.org/A325677), by Gus Wiseman (2019), counts those: 28, 42 and 76 rulers with 5 marks at lengths 13, 14 and 15. Counting mirror images once halves
them to 14, 21 and 38.

For the other 42 counts I found no earlier public source in the OEIS, or in web, Google Scholar, arXiv, GitHub or Zenodo searches on 28 and 29 December 2026.
If you know of one, please open an issue and I'll credit it.

## Reproduce
Linux, gcc and Python 3.11. `count n k M` counts arrangements of M points on n x k.
```
bash small.sh                             # builds ~/gc/count, then rows 3 to 11 in seconds
bash rows12_14.sh                         # rows 12 and 13, and 14 x 1 to 14 x 10; rewrites rows12_14.log
bash big.sh my14.log 4 24 "14 11 11" "14 12 11" "14 13 11" "14 14 11"
bash rows15_16.sh                         # resumes rows15_16.log, so move that file away first; hours
python3 total.py row14.log rows15_16.log  # add up the pieces, and say if any is missing
python3 published.py                      # compare with the published rows and the pilot
python3 identity.py rows3_11.log rows12_14.log row14.log rows15_16.log
python3 codex-check/compare.py            # the two programs side by side
cd codex-check && python3 count.py 14 14  # Codex's program; needs numpy and numba
```
Large grids were counted in 24 pieces each. Some pieces of `rows15_16.log` were lost to a file-writing fault and run again; `total.py` confirms that all are there.

## OEIS
Not yet submitted (28 Dec 2026). A351699 ended at row 13 when this was written.
