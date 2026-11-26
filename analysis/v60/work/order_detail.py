"""Details for the floats that do not follow the paragraph of their first citation (same block logic as order.py)."""
import re, sys
want = set(sys.argv[2].split(",")); src = __import__("re").sub(r"\\floatref\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", lambda m: m.group(1) + "\\ref{" + m.group(2) + "}" + m.group(3), open(sys.argv[1]).read()); src = src[src.index(r"\begin{document}"):]
blocks, i = [], 0
for m in re.finditer(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", src, re.S):
    blocks += [("text", p.strip()) for p in re.split(r"\n\s*\n", src[i:m.start()]) if p.strip()]; blocks.append(("float", m.group(0))); i = m.end()
blocks += [("text", p.strip()) for p in re.split(r"\n\s*\n", src[i:]) if p.strip()]
lab_of = lambda b: (re.search(r"\\label\{([^}]+)\}", b) or [None, "?"])[1]
for bi, (kind, b) in enumerate(blocks):
    if kind != "float" or lab_of(b) not in want: continue
    lab = lab_of(b); cites = [k for k, (kd, t) in enumerate(blocks) if kd == "text" and re.search(r"\\ref\{%s\}" % re.escape(lab), t)]
    print(f"=== {lab}: float block {bi}; cited in blocks {cites}")
    for k in cites[:3]:
        t = " ".join(blocks[k][1].split()); j = t.find(r"\ref{%s}" % lab); print(f"   [{k}] …{t[max(0, j - 260):j + 200]}…")
    for k in range(cites[0] + 1, bi):
        t = " ".join(blocks[k][1].split()); print(f"      between [{k}] {blocks[k][0]}: {(lab_of(blocks[k][1]) if blocks[k][0] == 'float' else t[:110])}")
