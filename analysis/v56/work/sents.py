import re, sys
P = "/home/claude/x/v14/c/si/parts/"
f, key, nw = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 15
s = open(P + f).read(); i = s.index(key); a = s.rfind("\n\n", 0, i) + 2; b = s.find("\n\n", i); p = s[a:b]
q = " ".join(p.split()); sent = re.split(r"(?<=[.])\s+(?=[A-Z$\\\[])", q)
print(f"[{f}] paragraph of {len(q.split())} words, {len(sent)} sentences")
for k, x in enumerate(sent): print(f"  s{k}: " + " ".join(x.split()[:nw]) + (" …" if len(x.split()) > nw else ""))
