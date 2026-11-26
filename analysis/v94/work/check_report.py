"""Check a flow-review report. Usage: python3 -I check_report.py REPORT.md
Parses the @@ EDIT blocks and prints one line per problem. A report is ready when the last line says "problems: 0"
(or when every remaining problem is a JUSTIFY line that the WHY text of the edit explains)."""
import collections, pathlib, re, sys
T = pathlib.Path("/home/claude/x/v94/tex")
txt = pathlib.Path(sys.argv[1]).read_text()
blocks = re.findall(r"^@@ EDIT (\S+) \| file: (\S+) \|[^\n]*\n@@ OLD\n(.*?)\n@@ NEW\n(.*?)\n@@ WHY\n(.*?)\n@@ END", txt, flags=re.S | re.M)
notes = re.findall(r"^@@ NOTE (\S+) \|", txt, flags=re.M)
NUM = re.compile(r"(?<![A-Za-z{_^])\d[\d,]*(?:\.\d+)?")
def bag(rx, s): return collections.Counter(re.findall(rx, s))
def cites(s):
    out = collections.Counter()
    for m in re.findall(r"\\cite\{([^}]*)\}", s):
        out.update(k.strip() for k in m.split(","))
    return out
BAD = [(r"---|\u2014", "em dash"), (r"\bshould\b", "should"), (r"\babout \d", "about + number (use approximately)"),
       (r"\b(very|clearly|importantly|notably|interestingly|crucially|remarkably|significantly)\b", "opinion or filler word"),
       (r"\b(In this section|As discussed above|As mentioned|As noted above|It is worth noting|Note that)\b", "signposting"),
       (r"(?<!omputational )\bcosts?\b", "bare 'cost' (use 'computational cost' or a verb such as 'need')"),
       (r"(?:^|[.!?] )\d", "sentence starts with a numeral")]
spans = collections.defaultdict(list); p = 0
for eid, f, old, new, why in blocks:
    path = T / f
    if not path.exists():
        print(f"{eid}: FILE not found: {f}"); p += 1; continue
    src = path.read_text(); c = src.count(old)
    if c != 1:
        print(f"{eid}: OLD occurs {c} times in {f} (must be exactly 1; copy the text verbatim from the file, one line = one paragraph)"); p += 1
    else:
        a = src.index(old); spans[f].append((a, a + len(old), eid))
    if old == new:
        print(f"{eid}: NEW equals OLD"); p += 1
    for name, rx in (("numbers", NUM), ("\\ref/\\SIref labels", r"\\(?:ref|SIref|eqref)\{[^}]*\}"), ("inline math", r"\$[^$]*\$"), ("\\ce formulas", r"\\ce\{[^}]*\}")):
        b0, b1 = bag(rx, old), bag(rx, new)
        if b0 != b1:
            print(f"{eid}: JUSTIFY {name} differ: only in OLD {dict(b0 - b1)}; only in NEW {dict(b1 - b0)}"); p += 1
    if cites(old) != cites(new):
        print(f"{eid}: JUSTIFY citation keys differ: only in OLD {dict(cites(old) - cites(new))}; only in NEW {dict(cites(new) - cites(old))}"); p += 1
    for rx, label in BAD:
        if re.search(rx, new) and not re.search(rx, old):
            print(f"{eid}: STYLE {label} introduced in NEW"); p += 1
    long = [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", re.sub(r"\\cite\{[^}]*\}", "", new)) if len(s.split()) > 45]
    if long:
        print(f"{eid}: STYLE sentence longer than 45 words in NEW ({long})"); p += 1
    if not why.strip():
        print(f"{eid}: WHY is empty"); p += 1
for f, L in spans.items():
    L.sort()
    for (a0, a1, e0), (b0, b1, e1) in zip(L, L[1:]):
        if b0 < a1:
            print(f"{e0} and {e1}: OLD passages overlap in {f} (combine them into one edit)"); p += 1
print(f"edits: {len(blocks)} | notes: {len(notes)} | problems: {p}")
