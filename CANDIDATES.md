# Candidates, analysis and review

Skills: python-pro (performance optimization, profile-and-tune,
stdlib-first) + eval-frameworks (representative sliced dataset,
exact-match grader, aggregate plus per-category metrics, regression
check per change). Both SKILL.md files were read in full before
building; methodology only, no bundled scripts run.

Why these skills: this bounty is an exact-output gate followed by a
lowest-CPU-time race, so the work is measured micro-optimization of a
Python program against a sliced benchmark, not feature building.

## Criteria read first (kit RULES.txt, full)

- Not stdin/stdout: each run reads the one file in the input directory
  (`MAKEFUN_INPUT_DIR`, else `/input`) and writes the same id with
  `.out` in the output directory (`MAKEFUN_OUTPUT_DIR`, else
  `/output`). A stdin/stdout program scores 0.
- Run as `python3 -P -s /bot/main.py`, Python 3.13, stdlib only, repo
  at most 1 MiB, `main.py` at the root, LICENSE required.
- Input: one line, 1..100,000 pairs, letter a-z then a count of 1 or
  more (no sign, no leading zero), one LF, nothing else; decodes to
  at most 1,000,000 letters. Neighbouring pairs may share a letter.
  Every test is valid.
- Answer: decoded string plus exactly one LF, compared byte for byte.
- Scoring: pass every hidden test, then least total CPU time over
  repeated runs, net of a do-nothing control; 1.3 s wall cap per test.
  Import and file I/O costs count, so what a program loads matters.
- Hidden shape (from the rules): 10 tests, 868,001 pairs; nine large
  lines of 80,000-100,000 pairs decoding to about 497,000-1,000,000
  letters across nine count distributions (mostly ones, one digit,
  two digits, long tail, repeated letters, few letters, zeros,
  stretches, both caps), plus one 1-pair line.
- Entry free (kit fee null; `makefun fee show` answers 404
  `no_entry_fee`), at most 5 submissions per entrant per UTC day.
- No ctypes/cffi/compiled code; source as committed.

## 3x analysis

1. Criteria / judge scoring: correctness is a hard gate, then total
   CPU net of null. Startup is charged per test, so heavy imports
   (re) can cost more than the decode; the rules' own figures put a
   regex reference at 0.60 s beyond null over the hidden tests vs
   0.137-0.152 s for the best plain methods.
2. Winning pattern / differentiation: benchmarked ten approaches on
   the public examples plus synthetic lines in the nine hidden
   distributions, sliced per distribution (local Python 3.12, best
   of repeated runs; grader is 3.13, so only relative order is used).
   On the full-size public line (100,000 pairs, 1,000,000 letters):
   regex split 20.1 ms, str loop 15.7, translate+split+map 15.3,
   both-split 14.5, translate+split listcomp 12.6, plain bytes loop
   12.1, bytearray-extend 11.9, bytes loop with a prebuilt run table
   9.4, and the final digit-first bytes loop with run table 64,
   try/IndexError fallback, newline appended before one join:
   8.2 ms. Table sizes 32/64/128/256 were compared including
   construction cost (0.03/0.06/0.13/0.24 ms); 64 won in total.
   writev in 1,000-buffer chunks (2.63 ms) lost to join+one write
   (1.63 ms); os.open/os.read beat open().read; importing os was
   free (preloaded), importing re added about 3.5 ms of wall time
   locally even before decoding.
3. Build weaknesses / edges: trailing LF (sliced off, so digit test
   is one comparison), count 64 vs 65 (table boundary, tested),
   count 1,000,000 in one pair (multiplication fallback, tested),
   same letter in neighbouring pairs (no merging assumed, tested),
   zeros inside counts (101/110/1000, tested), output exactly
   1,000,001 bytes, short lines (table construction skipped below
   8 KiB), partial write (looped), oversized input read (looped,
   though the bounds make it unreachable), no extra LF/CR/space.

Correctness: all 6 public examples byte-exact; 66 further cases
(hand edges plus seeded random lines up to 20,000 pairs, counts
spanning 1..5000 and the 64/65 boundary) byte-exact against an
independent reference decoder. End-to-end subprocess medians locally:
brief example 16.9 ms wall, practice 37.8 ms, full-size 42.7 ms
(interpreter start included; cap is 1.3 s per test).

## 3x file review

1. Compliance vs criteria/rules: file-in/file-out via the env dirs,
   main.py at root, stdlib os only, no banned names, repo far under
   1 MiB, exactly one trailing LF, valid-input assumptions only as
   the rules promise.
2. Entry file contents: hand-written in the builder session, then a
   genuine second editing pass (short-line path without the table,
   partial-write loop) with the full test suite re-run after it.
3. Package: README with the competition's three live badges and a
   make.fun link, MIT LICENSE, this file. Fresh-clone byte check and
   the kit's pre-submit check are run before submitting; the result
   is recorded in the builder's run note.
