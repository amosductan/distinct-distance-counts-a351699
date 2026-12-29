# Independent counts by OpenAI Codex (28 Dec 2026)
- Codex CLI 0.180.0, model gpt-6.3-astra, high effort, web search off, working in an empty folder.
- It was given `PROMPT.md` and the files in `sources/`: the OEIS entries A351699 and A351700 and the A351700 b-file. It wasn't given our code, our
  counts or the A335232 totals. A scan of its session logs found no file access outside its folder.
- Its method differs from `count.c`: it starts from the points on the border and carries the set of distances for each candidate.
- Codex computed 40 of the 45 cells itself. Its unchanged `rows.py` was then run from outside for the last five (3 processes, stopped once by a time limit and resumed).
- `compare.py` compares the two sets of counts.
- `NOTE.md` is Codex's own, written before the last five cells were run.
