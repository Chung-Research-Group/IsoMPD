"""Data root of version 48: /home/claude/repo_v48/data mirrors /home/claude/repo_v14c/data with symbolic links, except the files with the split and the groups.
Groups: clusters (parent group or criterion G, single linkage; /home/claude/x/v47/calc_A/cluster_assignment.csv). Split: test structures unchanged;
training and validation structures in a cluster with a test structure are labeled unused."""
import csv, os, collections
from pathlib import Path
SRC = Path("/home/claude/repo_v14c/data"); DST = Path("/home/claude/repo_v48/data"); assert not DST.exists()
CA = {r["mof"]: r for r in csv.DictReader(open("/home/claude/x/v47/calc_A/cluster_assignment.csv"))}; assert len(CA) == 2064
old = {m: {"validation": "val"}.get(r["split"], r["split"]) for m, r in CA.items()}; cl = {m: r["cluster"] for m, r in CA.items()}; pg = {m: r["group"] for m, r in CA.items()}
tc = {cl[m] for m in CA if old[m] == "test"}
new = {m: ("test" if old[m] == "test" else "unused" if cl[m] in tc else old[m]) for m in CA}
print("old", collections.Counter(old.values()), "new", collections.Counter(new.values()), "clusters", len(set(cl.values())), "test clusters", len(tc))
for c in set(cl.values()):
    s = {new[m] for m in CA if cl[m] == c}; assert not ("test" in s and ("train" in s or "val" in s)), c
REWRITE = {"metadata/split_assignment.csv": ("coreid", "group_id"), "ml_package/data/parent_groups_and_splits.csv": ("mof_id", "parent_group_id"), "ml_package/data/mof_manifest.csv": ("mof_id", "parent_group_id"),
           "ml_package/data/CO2/mof_ids.csv": ("mof_id", None), "ml_package/data/CH4/mof_ids.csv": ("mof_id", None), "ml_package/data/N2/mof_ids.csv": ("mof_id", None)}
n_link = 0
for root, dirs, files in os.walk(SRC):
    rel = Path(root).relative_to(SRC); (DST / rel).mkdir(parents=True, exist_ok=True)
    for f in files:
        key = str(rel / f) if str(rel) != "." else f
        if key in REWRITE: continue
        os.symlink(Path(root) / f, DST / rel / f); n_link += 1
for key, (idc, gc) in REWRITE.items():
    rows = list(csv.DictReader(open(SRC / key))); fields = list(rows[0].keys()); val = "validation" if any(r["split"] == "validation" for r in rows) else "val"
    assert [r[idc] for r in rows] and all(r[idc] in CA for r in rows) and len(rows) == 2064, key
    for r in rows:
        m = r[idc]; assert {"validation": "val"}.get(r["split"], r["split"]) == old[m], (key, m)
        if gc: assert r[gc] == pg[m], (key, m, r[gc], pg[m])
        r["split"] = {"val": val}.get(new[m], new[m])
        if gc: r["parent_group_v47"] = r[gc]; r[gc] = "c" + cl[m]
    out = fields + (["parent_group_v47"] if gc else [])
    w = csv.DictWriter(open(DST / key, "w", newline=""), fieldnames=out); w.writeheader(); w.writerows(rows)
    print("rewritten", key, "validation label:", val)
print("links", n_link)
