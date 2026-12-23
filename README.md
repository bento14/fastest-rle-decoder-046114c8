# Fastest Run-Length Decoder

![make.fun](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/bento14/fastest-rle-decoder-046114c8/rank.svg)
![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/bento14/fastest-rle-decoder-046114c8/reward.svg)

Entry for the make.fun bounty
[Fastest Run-Length Decoder in Python 3.13](https://make.fun/c/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8):
decode one run-length encoded line (lowercase letter / decimal count
pairs) exactly, with as little CPU time as possible.

`main.py` makes a single pass over the input bytes: digits accumulate
the count, a letter flushes the previous run. Runs of up to 64 copies
come from a prebuilt table shared by reference, so the common case
allocates nothing per pair; longer runs use one bytes multiplication.
Short lines skip the table. The runs are joined once and written with
one `os.write`. Only `os` is imported. See `CANDIDATES.md` for the
benchmarked alternatives and the reasoning.
