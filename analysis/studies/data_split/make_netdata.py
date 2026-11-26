"""Data directories for the retraining of the network baselines (students' code): the structures of the new training, validation, and test sets only (the unused structures are left out,
because the code needs every structure in one of the three sets). Written to /home/claude/repo_v48/netdata/<gas>."""
import csv, json, numpy as np
from pathlib import Path
SRC = Path("/home/claude/repo_v14c/data/ml_package/data"); NEW = Path("/home/claude/repo_v48/data/ml_package/data"); DST = Path("/home/claude/repo_v48/netdata")
for g in ("CO2", "CH4", "N2"):
    rows = list(csv.DictReader(open(NEW / g / "mof_ids.csv"))); keep = np.array([r["split"] != "unused" for r in rows]); out = DST / g; out.mkdir(parents=True, exist_ok=True)
    F = np.load(SRC / g / "feature_values.npz", allow_pickle=True); np.savez(out / "feature_values.npz", features=F["features"][keep], feature_names=F["feature_names"])
    V = np.load(SRC / g / "mpd_values.npz"); np.savez(out / "mpd_values.npz", lnpi=V["lnpi"][keep], n_axis=V["n_axis"])
    M = np.load(SRC / g / "mpd_masks.npz"); np.savez(out / "mpd_masks.npz", valid_mask=M["valid_mask"][keep])
    kept = [r for r, k in zip(rows, keep) if k]
    w = csv.DictWriter(open(out / "mof_ids.csv", "w", newline=""), fieldnames=list(rows[0])); w.writeheader(); w.writerows(kept)
    J = json.load(open(SRC / g / "splits.json")); first = J["train"][0]; ids = [r["mof_id"] for r in kept]
    if isinstance(first, int):
        old_ids = [r["mof_id"] for r in rows]; assert all(rows[i]["split"] in ("train", "unused") for i in J["train"]), "indices refer to rows"
        Jn = {s: [i for i, r in enumerate(kept) if r["split"] == s] for s in ("train", "val", "test")}
    else:
        Jn = {s: [r["mof_id"] for r in kept if r["split"] == s] for s in ("train", "val", "test")}
    json.dump(Jn, open(out / "splits.json", "w"))
    print(g, "kept", int(keep.sum()), {s: len(v) for s, v in Jn.items()}, "entries are", type(first).__name__)
