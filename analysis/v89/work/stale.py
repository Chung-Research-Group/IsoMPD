"""Version 89: finds numbers in the main text that still equal a value of version 88 which has changed.
Triples of the three gases (keys of numbers.tex that differ only in the gas) and literal triples of the report scripts are compared in their old and new state."""
import json, re, sys, glob
J = json.load(open("/home/claude/x/v89/work/numbers_old_new.json")); O, V = J["old"], J["new"]
clean = lambda v: v.replace(r"\ensuremath{-}", "-").replace("$-$", "-").replace("+", "").replace(",", "")
old3, new3 = {}, set()
for k in O:
    if ".CO2" in k or k.startswith("CO2"):
        ks = [k.replace("CO2", g) for g in ("CO2", "CH4", "N2")]
        if all(x in O for x in ks):
            t = tuple(clean(O[x]) for x in ks)
            if all(x in V for x in ks):
                n = tuple(clean(V[x]) for x in ks)
                if n != t: old3.setdefault(t, []).append((k, n))
for k in V:
    if ".CO2" in k:
        ks = [k.replace("CO2", g) for g in ("CO2", "CH4", "N2")]
        if all(x in V for x in ks): new3.add(tuple(clean(V[x]) for x in ks))
num = r"[-+]?\d+(?:\.\d+)?"
for f in sorted(glob.glob(sys.argv[1] + "/*.tex")):
    s = open(f).read(); t = re.sub(r"\\%|\$|~|\\ce\{[^}]*\}|\(|\)", "", s); t = t.replace("−", "-")
    for m in re.finditer(rf"({num}), ({num}),? and ({num})", t):
        tr = tuple(x.lstrip("+") for x in m.groups())
        if tr in old3 and tr not in new3:
            ctx = t[max(0, m.start() - 110):m.end() + 20].replace("\n", " ")
            print(f"STALE? {f.split('/')[-1]}: {tr} -> candidates {sorted(set(n for _, n in old3[tr]))[:3]} (keys {[k for k, _ in old3[tr]][:3]})\n      ...{ctx}")
