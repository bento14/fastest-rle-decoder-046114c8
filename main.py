# Fastest run-length decoder: one line of letter/count pairs in, the
# decoded string plus a single LF out. The grader mounts one test file
# in the input directory and reads the answer from the output directory
# under the same id, so the program discovers that one file name.
#
# Method (chosen by local benchmark, see CANDIDATES.md): a single pass
# over the input bytes. Digits accumulate the count; a letter flushes
# the previous run. Runs of up to 64 copies come from a prebuilt table
# shared by reference, so the common case allocates nothing per pair;
# a longer run falls back to one bytes multiplication. The runs are
# joined once and written with one write call. Only os is imported
# (already loaded by the interpreter); re alone cost more locally
# than the whole decode of a short line.
import os

SINGLES = (b'a', b'b', b'c', b'd', b'e', b'f', b'g', b'h', b'i', b'j',
           b'k', b'l', b'm', b'n', b'o', b'p', b'q', b'r', b's', b't',
           b'u', b'v', b'w', b'x', b'y', b'z')

in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
name = os.listdir(in_dir)[0]
fd = os.open(in_dir + '/' + name, os.O_RDONLY)
data = os.read(fd, 1048576)
while len(data) == 1048576:  # unreachable under the stated bounds
    more = os.read(fd, 1048576)
    if not more:
        break
    data += more

out = []
append = out.append
n = 0
# The final byte is the line's LF; slicing it off lets the loop treat
# every byte below '9'+1 as a digit and everything else as a letter.
if len(data) < 8192:
    # Short line: building the run table would cost more than the
    # decode, so multiply each run directly.
    cur = b'a'  # dummy; its count is 0, so it appends b''
    for ch in data[:-1]:
        if ch < 58:  # '0'..'9'
            n = n * 10 + ch - 48
        else:  # 'a'..'z': flush the previous run, start the next
            append(cur * n)
            cur = SINGLES[ch - 97]
            n = 0
    append(cur * n)
else:
    # runs[letter][count] for count 0..64, indexed by the letter's
    # byte value so no subtraction is needed in the loop. Building
    # it costs about 0.06 ms locally, repaid within a few thousand
    # pairs; longer runs fall back to one multiplication.
    runs = [None] * 97 + [[s * c for c in range(65)] for s in SINGLES]
    cur = runs[97]  # dummy run; its count is 0, so it appends b''
    for ch in data[:-1]:
        if ch < 58:
            n = n * 10 + ch - 48
        else:
            try:
                append(cur[n])
            except IndexError:  # count above 64
                append(cur[1] * n)
            cur = runs[ch]
            n = 0
    try:
        append(cur[n])
    except IndexError:
        append(cur[1] * n)
append(b'\n')
payload = b''.join(out)

ofd = os.open(out_dir + '/' + name[:-3] + '.out',
              os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
written = os.write(ofd, payload)
while written < len(payload):  # a regular file normally takes it all
    written += os.write(ofd, memoryview(payload)[written:])
