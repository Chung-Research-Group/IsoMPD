"""Version 89: sliding window of three consecutive numbers within a sentence; flags a window that equals a triple of version 88 (three gases) whose value has changed."""
import json, re, sys, glob
J = json.load(open("/home/claude/x/v89/work/numbers_old_new.json")); O, V = J["old"], J["new"]
clean = lambda v: v.replace(r"\ensuremath{-}", "-").replace("$-$", "-").replace("+", "").replace(",", "")
old3, new3 = {}, set()
for k in O:
    if "CO2" in k:
        ks = [k.replace("CO2", g) for g in ("CO2", "CH4", "N2")]
        if all(x in O for x in ks) and all(x in V for x in ks):
            t = tuple(clean(O[x]) for x in ks); n = tuple(clean(V[x]) for x in ks)
            if n != t: old3.setdefault(t, []).append((k, n))
for k in V:
    if "CO2" in k:
        ks = [k.replace("CO2", g) for g in ("CO2", "CH4", "N2")]
        if all(x in V for x in ks): new3.add(tuple(clean(V[x]) for x in ks))
for f in sorted(glob.glob(sys.argv[1] + "/*.tex")):
    s = open(f).read(); s = re.sub(r"\\V\{[^}]*\}", "V", s); s = re.sub(r"\\ce\{[^}]*\}|\\(SI|M)?ref\{[^}]*\}|\\cite\{[^}]*\}|\\label\{[^}]*\}", "", s); s = s.replace("$-$", "-").replace("$+$", "").replace("$", "")
    for sent in re.split(r"(?<=[.;])\s+", s):
        nums = [x.lstrip("+") for x in re.findall(r"(?<![A-Za-z\d.])[-+]?\d+\.\d+|(?<![A-Za-z\d.,])[-+]?\d+(?![\d.]*\d)", sent)]
        for i in range(len(nums) - 2):
            tr = tuple(nums[i:i + 3])
            if tr in old3 and tr not in new3 and len(set(tr)) > 1 and any("." in x for x in tr):
                print(f"{f.split('/')[-1]}: {tr} -> {sorted(set(n for _, n in old3[tr]))[:2]} [{old3[tr][0][0]}]\n      {sent[:230]}")
