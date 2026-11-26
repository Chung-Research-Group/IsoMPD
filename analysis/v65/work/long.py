import re, sys
sys.path.insert(0, "/home/claude/x/v65/work"); import importlib.util
spec = importlib.util.spec_from_file_location("ss", "/home/claude/x/v65/work/style_stats.py")
src = open("/home/claude/x/v65/work/style_stats.py").read().split("tot = dict")[0]; exec(src)
lim = int(sys.argv[1])
for f in sys.argv[2:]:
    s = clean(open(f).read()); paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", s) if len(p.split()) > 8]
    for p in paras:
        if len(p.split()) > 185: print(f"[{f}] PARAGRAPH {len(p.split())} words: {p[:90]}")
        for x in re.split(r"(?<=[.?!])\s+(?=[A-Z0-9(])", p):
            if len(x.split()) > lim: print(f"[{f}] {len(x.split())}: {x[:230]}")
    t = " ".join(paras)
    for pat in (r"\babout \d", r"\bover \d", r"\bvery\b", r"\bclearly\b", r"\bimportantly\b", r"---", r"\bnot only\b", r"In this section", r"As discussed"):
        for m in re.finditer(pat, t): print(f"[{f}] WORD {pat}: ...{t[max(0, m.start() - 40):m.end() + 30]}")
