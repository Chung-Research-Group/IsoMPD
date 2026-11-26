"""Version 89 (rebasing): the Widom inputs of the data root become those of the insertions with 10,000 cycles. The three files ml_package/data/widom_<gas>.npz, which were symbolic links
to repo_v14c, are replaced by files with lnK0, energy_K, and rel_err from the short insertions; cpu_h keeps the CPU time of the insertions with 100,000 cycles (cost tables), and the
long values are kept in the same file as lnK0_100k and energy_K_100k. Also writes the CSV of the Henry coefficients for kcurve_model.py (--widom)."""
import csv, os, numpy as np
D = "/home/claude/repo_v48/data/ml_package/data"; S = np.load("/home/claude/x/v87/work/widom10k.npz", allow_pickle=True); SRC = "/home/claude/x/v87/widom_in"; rows = []
for g in ("CO2", "CH4", "N2"):
    f = f"{D}/widom_{g}.npz"; assert os.path.islink(f), f; W = np.load(f, allow_pickle=True); ids = [str(m) for m in W["mof_ids"]]; assert ids == [str(m) for m in S["ids"]]
    new = dict(lnK0=S[f"lnK0_{g}"].astype(float), energy_K=S[f"uw_{g}"].astype(float), rel_err=S[f"rel_{g}"].astype(float), cpu_h=W["cpu_h"], mof_ids=W["mof_ids"], lnK0_100k=W["lnK0"], energy_K_100k=W["energy_K"], rel_err_100k=W["rel_err"])
    d = new["lnK0"] - W["lnK0"]; print(g, "median |d ln K(0)|", round(float(np.median(abs(d))), 4), "| median |d U_W|", round(float(np.median(abs(new["energy_K"] - W["energy_K"]))), 2), "K")
    os.remove(f); np.savez(f, **new)
    for r in csv.DictReader(open(f"{SRC}/widom_298K_10000_{g}.csv")): rows.append((r["coreid"], g, r["K_H_mol_kg_Pa"]))
with open("/home/claude/x/v88/work/widom_KH_10000.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["coreid", "gas", "K_H_mol_kg_Pa"]); w.writerows(rows)
print("replaced; CSV rows", len(rows))
