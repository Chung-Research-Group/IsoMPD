"""Load the proposed edits of the four reviewers, check each against the invariants, and apply the accepted ones.
usage: apply.py list <agent>            print the edits of one reviewer in compact form
       apply.py apply <agent> [skip ids] apply the edits of one reviewer except the listed indices"""
import json, re, sys, collections, os
R = "/home/claude/x/v58/review/"; MAP = {"/home/claude/x/v57/tex/": "/home/claude/x/v58/tex/"}
def target(f):
    for a, b in MAP.items():
        if f.startswith(a): return b + f[len(a):]
    return f
def nums(s):
    s = re.sub(r"\\(cite|ref|SIref|label|eqref|citenum|V)\{[^}]*\}", " ", s); s = re.sub(r"\\ce\{[^}]*\}", " ", s)
    return collections.Counter(x.rstrip(",") for x in re.findall(r"(?<![A-Za-z_\\{])\d[\d,]*(?:\.\d+)?", s))
def keys(s): return collections.Counter(re.findall(r"\\(?:cite|ref|SIref|citenum|V|label|eqref)\{[^}]*\}", s))
def problems(e):
    o, n = e["old"], e["new"]; p = []
    if nums(o) != nums(n): p.append("numbers differ: -%s +%s" % (sorted((nums(o) - nums(n)).elements()), sorted((nums(n) - nums(o)).elements())))
    if keys(o) != keys(n): p.append("commands differ: -%s +%s" % (sorted((keys(o) - keys(n)).elements()), sorted((keys(n) - keys(o)).elements())))
    if o.count(r"\fillin[") != n.count(r"\fillin["): p.append("note count differs")
    if "—" in n or "---" in n: p.append("em dash")
    if re.search(r"\bshould\b", n) and not re.search(r"\bshould\b", o): p.append("should")
    if n.count("{") - n.count("}") != o.count("{") - o.count("}"): p.append("brace balance differs")
    if n.count("$") % 2 != o.count("$") % 2: p.append("dollar parity differs")
    return p
def load(agent):
    E = json.load(open(R + agent + "/edits.json")); assert isinstance(E, list); return E
if __name__ == "__main__":
    mode, agent = sys.argv[1], sys.argv[2]; E = load(agent)
    if mode == "list":
        lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0; hi = int(sys.argv[4]) if len(sys.argv) > 4 else len(E); W = int(sys.argv[5]) if len(sys.argv) > 5 else 330
        for i, e in enumerate(E[lo:hi], lo):
            f = target(e["file"]); c = open(f).read().count(e["old"]) if os.path.exists(f) else -1; p = problems(e)
            print(f"[{i}] {os.path.basename(e['file'])} | {e.get('category')} p{e.get('priority')} | matches {c}" + (" | CHECK: " + "; ".join(p) if p else ""))
            print("   why: " + e.get("reason", "")[:230]); print("   OLD: " + " ".join(e["old"].split())[:W]); print("   NEW: " + " ".join(e["new"].split())[:W])
    else:
        skip = {int(x) for x in sys.argv[3:]}; done = []; fail = []
        for i, e in enumerate(E):
            if i in skip: continue
            f = target(e["file"]); s = open(f).read()
            if s.count(e["old"]) != 1: fail.append((i, "matches %d" % s.count(e["old"]))); continue
            open(f, "w").write(s.replace(e["old"], e["new"])); done.append(i)
        print(agent, "applied", len(done), done); print("not applied", fail)
