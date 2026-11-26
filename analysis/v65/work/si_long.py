"""Print the raw LaTeX of the SI sentences above a word limit (floats, equations, and notes skipped), with file and a running index."""
import re, sys
lim = int(sys.argv[1]); n = 0
for f in sys.argv[2:]:
    s = open(f).read()
    s2 = re.sub(r"\\begin\{(figure|table|longtable)\}.*?\\end\{\1\}", lambda m: "\n\n", s, flags=re.S)
    for p in re.split(r"\n\s*\n", s2):
        if p.lstrip().startswith("%"): continue
        for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\\$(0-9])", " ".join(p.split())):
            y = re.sub(r"\\fillin\[[^\]]*\]\{.*", "", x); w = len(re.sub(r"\$[^$]*\$", "X", re.sub(r"\\cite\{[^}]*\}", "", y)).split())
            if w > lim and r"\begin{equation}" not in x and r"\fillin" not in x: n += 1; print(f"#{n} [{f}] {w}w: {x}\n")
