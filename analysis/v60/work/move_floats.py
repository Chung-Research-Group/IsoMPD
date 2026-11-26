"""Place every figure and table directly after the paragraph that cites it first.
usage: move_floats.py [--apply] file1.tex file2.tex ...   (files in reading order; a float is moved only within its own file)"""
import re, sys
apply = "--apply" in sys.argv; files = [a for a in sys.argv[1:] if a != "--apply"]
FL = re.compile(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", re.S)
def blocks_of(src):
    out, i = [], 0
    for m in FL.finditer(src):
        out += [["text", p.strip("\n")] for p in re.split(r"\n[ \t]*\n+", src[i:m.start()]) if p.strip()]; out.append(["float", m.group(0)]); i = m.end()
    out += [["text", p.strip("\n")] for p in re.split(r"\n[ \t]*\n+", src[i:]) if p.strip()]; return out
def strip_notes(s):
    out, k = [], 0
    while True:
        j = s.find(r"\fillin[", k)
        if j < 0: out.append(s[k:]); break
        out.append(s[k:j]); q = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[q], 0); q += 1
        k = q
    return "".join(out)
label = lambda b: (re.search(r"\\label\{([^}]+)\}", b) or [None, "?"])[1]
B = {f: blocks_of(open(f).read()) for f in files}
first = {}                                     # label -> (file, block index, position in the paragraph) of the first citation
for f in files:
    for k, (kind, b) in enumerate(B[f]):
        if kind == "text":
            t = strip_notes(b)
            for m in re.finditer(r"\\ref\{([^}]+)\}", t): first.setdefault(m.group(1), (f, k, m.start()))
moved = 0
for f in files:
    bl = B[f]; fl = [(k, b) for k, (kind, b) in enumerate(bl) if kind == "float"]
    plan, stay = {}, set()
    for k, b in fl:
        lab = label(b); c = first.get(lab)
        if c is None or c[0] != f: print(f"  {f.split('/')[-1]}: {lab} is first cited {'nowhere' if c is None else 'in ' + c[0].split('/')[-1]}; not moved"); stay.add(k); continue
        plan.setdefault(c[1], []).append((c[2], k, b))
    new, depth = [], 0; pending = []
    for k, (kind, b) in enumerate(bl):
        if kind == "float":
            if k in stay: new.append(b)
            continue
        new.append(b); depth += len(re.findall(r"\\begin\{(?:enumerate|itemize)\}", b)) - len(re.findall(r"\\end\{(?:enumerate|itemize)\}", b))
        pending += sorted(plan.get(k, []))
        if depth <= 0 and pending:
            nxt = next((bb for kk, (kd, bb) in enumerate(bl) if kk > k and kd == "text"), "")
            for pos, kf, fb in pending:
                was = [j for j in range(k + 1, kf) if bl[j][0] == "text"] if kf > k else None
                if was is None or was: moved += 1; print(f"  {f.split('/')[-1]}: {label(fb):20s} -> after '{' '.join(strip_notes(b).split())[:48]}…' | paragraph ends '{' '.join(b.split())[-22:]}' | next '{' '.join(nxt.split())[:36]}'")
                new.append(fb)
            pending = []
    assert not pending and sum(1 for x in new if FL.match(x)) == len(fl), f
    if apply: open(f, "w").write("\n\n".join(new) + "\n")
print("floats moved:", moved, "| applied:", apply)
