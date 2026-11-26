"""List, for every paragraph of the main text, its first and last sentence (floats, equations, and author notes removed)."""
import re, sys
T = "/home/claude/x/v55/tex/"; s = "".join(open(T + f).read() for f in ("b1_intro.tex", "b4_methods.tex", "b2_results_a.tex", "b3_results_b.tex"))
s = s[s.index(r"\section{Introduction}"):]
def strip_notes(s):
    out, i = [], 0
    while True:
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        i = k
    return "".join(out)
s = strip_notes(s)
for name in ("figure", "table"): s = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (name, name), "\n\n", s, flags=re.S)
s = re.sub(r"\\begin\{(equation|align)\*?\}.*?\\end\{(equation|align)\*?\}", " [eq] ", s, flags=re.S)
s = re.sub(r"\\cite\{[^}]*\}", "", s); s = re.sub(r"\\ce\{([^}]*)\}", r"\1", s); s = re.sub(r"\\(SIref|ref)\{[^}]*\}", "#", s); s = s.replace("~", " ").replace(r"\%", "%")
n = 0
for block in re.split(r"\n\s*\n", s):
    b = " ".join(block.split())
    if not b: continue
    m = re.match(r"\\(section|subsection|paragraph)\{([^}]*)\}\s*(.*)", b)
    if m:
        print(("\n## " if m.group(1) == "section" else "\n# " if m.group(1) == "subsection" else "  [para head] ") + m.group(2)); b = m.group(3)
        if not b: continue
    sent = re.split(r"(?<=[.])\s+(?=[A-Z$\\\[])", b); n += 1
    w = lambda x, k: " ".join(x.split()[:k]) + (" …" if len(x.split()) > k else "")
    print(f"P{n} ({len(b.split())}w) FIRST: {w(sent[0], 30)}"); print(f"      LAST: {w(sent[-1], 30)}")
