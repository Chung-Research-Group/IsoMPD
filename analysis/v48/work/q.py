"""Lookup: python3 q.py <value> ... lists the keys that had this value in version 47 and their value now."""
import json, sys
d = json.load(open("/home/claude/x/v48/work/numbers_old_new.json")); old, new = d["old"], d["new"]
for v in sys.argv[1:]:
    ks = [k for k in old if old[k] == v]; print(v, "->", "; ".join(f"{k}={new.get(k, 'REMOVED')}" for k in ks[:40]) or "no key")
