"""Pilot, step 1: the extra inputs of pilot_extra_input.py tested (a) against GCMC for the 20 test MOFs and (b) in a five-fold cross-validation over the clusters of the 2,064 MOFs."""
import sys, csv, collections, warnings
import numpy as np
warnings.filterwarnings("ignore")
exec(open("/home/claude/x/v75/work/pilot_extra_input.py").read().split("VAR = {")[0])
VAR = {"inputs of the three gases (baseline)": lambda g: Z3, "+ loading at 1 bar of the three gases": lambda g: np.column_stack([Z3] + [X["q1"][h] for h in R.GASES]), "+ ln K at half loading of the three gases": lambda g: np.column_stack([Z3] + [X["k05"][h] for h in R.GASES])}
G = collections.defaultdict(list)
for r in csv.DictReader(open("/home/claude/x/v64/item1_zip/item1_GCMC_results.csv")): G[(r["coreid"], r["gas"], float(r["temperature_K"]))].append((float(r["pressure_bar"]), float(r["mean_loading_mol_kg"])))
mofs = sorted({k[0] for k in G}); pos = {m: i for i, m in enumerate(ids)}; TS = (250.0, 298.0, 350.0); rms = lambda x: 100 * np.sqrt(np.mean(np.square(x)))
print("(a) against GCMC, 20 test MOFs, median RMSRE: 298 K | pooled over 250, 298, 350 K (energies of the K(x) model)")
for name, zf in VAR.items():
    a298, a3 = [], []
    for g in R.GASES:
        d, b = D[g], Bd[g]; Z = zf(g); models = B.fit_gbt_K(d, d["tr"], Z); idx = np.array([pos[m] for m in mofs]); lnpis = B.mpds(d, B.predict_K(models, d, Z, idx), idx); e298, e3 = [], []
        for m, l in zip(mofs, lnpis):
            Mc = b["Mc"][m]; en = np.asarray(b["routes"]["kn3"][m][1], float); rel = {}
            for T in TS: Dm = np.array(sorted(G[(m, g, T)])); rel[T] = (R.loading(l, en, T, Dm[:, 0]) / Mc - Dm[:, 1]) / np.maximum(Dm[:, 1], 1e-12)
            e298.append(rms(rel[298.0])); e3.append(rms(np.concatenate([rel[T] for T in TS])))
        a298.append(np.median(e298)); a3.append(np.median(e3))
    print(f"   {name:44s} " + " / ".join(f"{x:.1f}" for x in a298) + "   |   " + " / ".join(f"{x:.1f}" for x in a3), flush=True)
print("(b) five-fold cross-validation over the clusters, 2,064 MOFs, against the reference MPDs, median RMSRE (90th percentile)")
grp = D["CO2"]["grp"]; ug = np.array(sorted(set(grp))); perm = np.random.default_rng(2025).permutation(len(ug)); fold_of = {u: k % 5 for k, u in enumerate(ug[perm])}; fold = np.array([fold_of[x] for x in grp])
for name, zf in VAR.items():
    med, p90 = [], []
    for g in R.GASES:
        d, b = D[g], Bd[g]; Z = zf(g); Kp = np.zeros((len(ids), 14))
        for k in range(5):
            te = np.where(fold == k)[0]; tr = np.where(fold != k)[0]; Kp[te] = B.predict_K(B.fit_gbt_K(d, tr, Z), d, Z, te)
        allidx = np.arange(len(ids)); s = B.summary(B.rows298(d, b, B.mpds(d, Kp, allidx), allidx, "pilot")); med.append(s["rmsre_median"]); p90.append(s["rmsre_p90"])
    print(f"   {name:44s} " + " / ".join(f"{x:.1f}" for x in med) + "   (" + " / ".join(f"{x:.1f}" for x in p90) + ")", flush=True)
