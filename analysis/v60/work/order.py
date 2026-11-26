"""For each figure and table of a LaTeX source: is it placed directly after the paragraph that cites it first?
usage: order.py file.tex [file2.tex ...]   (the files are read in the given order as one text)"""
import re, sys
src = "\n\n".join(open(f).read() for f in sys.argv[1:])
src = __import__("re").sub(r"\\floatref\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", lambda m: m.group(1) + "\\ref{" + m.group(2) + "}" + m.group(3), src)   # linked references back to the plain form
if r"\begin{document}" in src: src = src[src.index(r"\begin{document}"):]
# blocks: float environments and paragraphs (separated by blank lines)
blocks, i = [], 0
pat = re.compile(r"\\begin\{(figure|table|longtable)\*?\}.*?\\end\{\1\*?\}", re.S)
for m in pat.finditer(src):
    for para in re.split(r"\n\s*\n", src[i:m.start()]):
        if para.strip(): blocks.append(("text", para.strip()))
    blocks.append(("float", m.group(0))); i = m.end()
for para in re.split(r"\n\s*\n", src[i:]):
    if para.strip(): blocks.append(("text", para.strip()))
def strip_notes(s):
    out, k = [], 0
    while True:
        j = s.find(r"\fillin[", k)
        if j < 0: out.append(s[k:]); break
        out.append(s[k:j]); q = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[q], 0); q += 1
        k = q
    return "".join(out)
floats = []
for bi, (kind, b) in enumerate(blocks):
    if kind == "float":
        lab = re.search(r"\\label\{([^}]+)\}", b); opt = re.match(r"\\begin\{\w+\*?\}(\[[^\]]*\])?", b).group(1) or ""
        floats.append((bi, lab.group(1) if lab else "?", opt, "figure" if b.startswith(r"\begin{figure") else "table"))
ok = True
for bi, lab, opt, kind in floats:
    cite = next((k for k, (kd, b) in enumerate(blocks) if kd == "text" and re.search(r"\\ref\{%s\}" % re.escape(lab), strip_notes(b))), None)
    if cite is None: print(f"{kind:6s} {lab:22s} {opt:6s} NOT CITED in the text"); ok = False; continue
    between = [k for k in range(min(cite, bi) + 1, max(cite, bi)) if blocks[k][0] == "text" and not blocks[k][1].startswith((r"\section", r"\subsection", r"\paragraph")) or (blocks[k][0] == "text" and k != cite and False)]
    heads = [k for k in range(min(cite, bi) + 1, max(cite, bi)) if blocks[k][0] == "text" and blocks[k][1].startswith((r"\section", r"\subsection"))]
    state = "ok" if bi > cite and not between and not heads else ("float BEFORE its first citation" if bi < cite else f"{len(between)} paragraph(s)" + (f" and {len(heads)} heading(s)" if heads else "") + " between")
    if state != "ok": ok = False
    first = " ".join(strip_notes(blocks[cite][1]).split())[:70]
    print(f"{kind:6s} {lab:22s} {opt:6s} {state:38s} | first cited in: {first}")
print("all floats follow the paragraph of their first citation:", ok)
