"""Reassemble all 6,285 MPDs with the Widom K(0) for the three gases (recipe of ../reassemble.py), and store the
run-averaged energies and the energy variances interpolated linearly in N. Output: a copy of the released data tree."""
import csv, json, shutil, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import load_c as lc
from reassemble import assemble, energies
SRC = Path("/home/claude/repo_data/data"); OUT = Path("/home/claude/repo_v14c/data")
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT, symlinks=True)
meta = lc.meta(SRC); log = {}
for g in lc.GASES:
    S = lc.sampled(g); W = lc.widom(g); base = OUT / "ml_package/data"
    V = dict(np.load(base / g / "mpd_values.npz")); mk = np.load(base / g / "mpd_masks.npz")["valid_mask"]
    ids = [r["mof_id"] for r in csv.DictReader(open(base / g / "mof_ids.csv"))]
    E = dict(np.load(base / f"reweighting_energy_{g}.npz", allow_pickle=True)); assert [str(x) for x in E["mof_ids"]] == ids
    lnpi = V["lnpi"].copy(); en = E["energy_K"].copy(); var = np.zeros_like(en); k0w = np.zeros(len(ids)); uw = np.zeros(len(ids)); bad = []; short = []
    for i, m in enumerate(ids):
        n = int(mk[i].sum()); s = S[m]; k0w[i] = np.log(W[m]["KH"] * lc.P0_PA * lc.cell_mass(meta[m])); uw[i] = W[m]["U"]
        ln, lnK = assemble(s["N"], s["pu"], s["pd"], n, k0w[i])
        if not np.all(np.isfinite(ln)): bad.append(m); continue
        lnpi[i, :n] = ln; en[i, :n] = energies(s["N"], s["e"], n); var[i, :n] = energies(s["N"], s["var"], n)
        if s["N"][s["N"] < n].max() < n - 1 - 4: short.append((m, int(s["N"].max()), n - 1))
    V["lnpi"] = lnpi; E["energy_K"] = en
    np.savez(base / g / "mpd_values.npz", **V); np.savez(base / f"reweighting_energy_{g}.npz", **E)
    np.savez(base / f"reweighting_variance_{g}.npz", variance_K2=var, mof_ids=np.array(ids))
    np.savez(base / f"widom_{g}.npz", lnK0=k0w, energy_K=uw, rel_err=np.array([W[m]["err"] / W[m]["KH"] for m in ids]), cpu_h=np.array([W[m]["cpu"] / 3600 for m in ids]), mof_ids=np.array(ids))
    log[g] = dict(n=len(ids), nonfinite_kept_released=bad, last_sampled_far_below_nmax=short)
    print(g, len(ids), "MOFs reassembled;", len(bad), "non-finite;", len(short), "with the last sampled macrostate more than 4 below N_max")
log["dropped_rows"] = lc.DROPPED; print("dropped rows:", lc.DROPPED)
json.dump(log, open(OUT / "REASSEMBLY_LOG.json", "w"), indent=1)
