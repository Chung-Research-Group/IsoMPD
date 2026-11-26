"""For each float: its page and the page (and section) of its first citation in the running text."""
import re, subprocess, sys
aux, pdf, tex, pre = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]          # pre: "" for the main text, "S" for the SI
lab = {}
for m in re.finditer(r"\\newlabel\{((?:fig|tab):[^}]*)\}\{\{([^}]*)\}\{([^}]*)\}", open(aux).read()): lab[m.group(1)] = (m.group(2), int(m.group(3)) if m.group(3).isdigit() else m.group(3))
npages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
pages = [subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout for p in range(1, npages + 1)]
src = __import__("re").sub(r"\\floatref\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", lambda m: m.group(1) + "\\ref{" + m.group(2) + "}" + m.group(3), open(tex).read()); body = src[src.index(r"\begin{document}"):]
# order of first citation in the source, outside captions and floats
txt = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", "", body, flags=re.S); first = {}
for m in re.finditer(r"\\ref\{((?:fig|tab):[^}]*)\}", txt): first.setdefault(m.group(1), m.start())
secs = [(m.start(), m.group(2)) for m in re.finditer(r"\\(section|subsection)\*?\{((?:[^{}]|\{[^}]*\})*)\}", txt)]
def sec_at(pos): 
    s = [n for p, n in secs if p <= pos]; return s[-1][:38] if s else "-"
rows = []
for k, (num, pg) in lab.items():
    kind = "Figure" if k.startswith("fig") else "Table"; pat = re.compile(r"%s\s+%s(?![\d.])" % (kind + "s?", re.escape(num)))
    cite_pg = next((i + 1 for i, t in enumerate(pages) if any(pat.search(l) and not re.match(r"\s*%s %s[.:]" % (kind, re.escape(num)), l) for l in t.split("\n"))), None)
    rows.append((kind, num, k, pg, cite_pg, sec_at(first[k]) if k in first else "NOT CITED", first.get(k, 10**9)))
order = sorted([r for r in rows if r[6] < 10**9], key=lambda r: r[6])
for kind in ("Figure", "Table"):
    seq = [r[1] for r in order if r[0] == kind]; nums = [int(re.sub(r"\D", "", x)) for x in seq]; print(kind, "numbers in the order of first citation:", " ".join(seq), "| in sequence:", nums == sorted(nums))
print("float | page | first cited on page | distance | section of the first citation")
for r in sorted(rows, key=lambda r: (r[0], int(re.sub(r"\D", "", r[1])))):
    d = (r[3] - r[4]) if isinstance(r[3], int) and r[4] else "?"; flag = "  <--" if isinstance(d, int) and (d < 0 or d > 2) else ""
    print(f"{r[0]} {r[1]:4s} {r[2]:22s} | {r[3]} | {r[4]} | {d} | {r[5]}{flag}")
