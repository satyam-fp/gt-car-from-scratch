"""python3 splice.py <file> <start marker> <end marker> <block file>
Replaces the lines from the one containing <start marker> up to (not including)
the one containing <end marker> with the block file's text. If the end marker
is "EOF" replaces to the end of the file."""
import sys
path, a, b, block = sys.argv[1:5]
lines = open(path).read().split("\n")
i = next(k for k, l in enumerate(lines) if a in l)
j = len(lines) if b == "EOF" else next(k for k, l in enumerate(lines) if b in l and k > i)
new = open(block).read().rstrip("\n").split("\n")
open(path, "w").write("\n".join(lines[:i] + new + [""] + lines[j:]))
print(f"spliced {len(new)} lines over {j - i} at line {i + 1}")
