"""K(x) and extended K(x) models with the Widom inputs (K(0), U_W) of all MOFs from insertions of 10,000 cycles, against the same models with the inputs of 100,000 cycles.
The reference MPDs are unchanged (their first step uses the Henry coefficient of 100,000 cycles). Target of the regressors: ln K(x_j) of the reference minus ln K(0) of the input.
(1) Five-fold cross-validation over the clusters (2,064 MOFs, seed 2025); (2) test set (training on 1,470 MOFs, 201 test MOFs). Errors at 298 K, 0.05 to 100 bar, median over cluster means.
Also the Langmuir model. One gas per call. Writes retrain10k_<gas>.csv."""
import os, sys, csv, time, numpy as np
sys.path.insert(0, "/home/claude/x/v48/calc_B"); sys.path.insert(0, "/home/claude/x/v14/c")
import blib as B
from blib import R
import kcurve_model as km
g, npz, out = sys.argv[1:4]; t0 = time.time(); W = np.load(npz)
D = {h: B.load(h) for h in R.GASES}; b = R.build(g); SP = R.sat_predictions(); ids = D["CO2"]["ids"]; assert list(W["ids"]) == ids and SP["ids"] == ids
d = D[g]; tr, te = d["tr"], d["te"]; lnM = d["lnM"]; grp = d["grp"]; n = d["n"]; Y = d["Y"]; geo = SP["geo"]; lnN = {h: D[h]["lnN"] for h in R.GASES}; us = {h: D[h]["us"] for h in R.GASES}
KU = {"long": ({h: D[h]["k0"] for h in R.GASES}, {h: D[h]["uw"] for h in R.GASES}), "short": ({h: W[f"lnK0_{h}"] for h in R.GASES}, {h: W[f"uw_{h}"] for h in R.GASES})}
def z_kx(K, U): return np.c_[K[g] - lnM, lnN[g] - lnM, K[g] - lnN[g], U[g], us[g]]
def z_ext(K, U):
    o = [h for h in R.GASES if h != g]; return np.c_[z_kx(K, U), geo, np.column_stack([K[h] - lnM for h in o] + [U[h] for h in o] + [lnN[h] - lnM for h in o] + [us[h] for h in o])]
G = np.unique(grp); perm = np.random.default_rng(2025).permutation(len(G)); fold_of = {x: k for k, part in enumerate(np.array_split(G[perm], 5)) for x in part}; fold = np.array([fold_of[x] for x in grp])
def predict(Z, K, trn, idx):
    M = [R.fit(Z[trn], Y[trn, j] - K[g][trn]) for j in range(1, 14)]; Kp = np.c_[K[g][idx], np.column_stack([m.predict(Z[idx]) for m in M]) + K[g][idx][:, None]]
    return [R.norm(np.asarray(km.lnpi_from_nodes(Kp[k], int(n[i])), float)) for k, i in enumerate(idx)]
res, rows = {}, []
def add(ev, model, inp, rr):
    s = B.summary(rr); r = dict(gas=g, evaluation=ev, model=model, inputs=inp, n_mof=s["n_mof"], n_clusters=s["n_group"], median=s["rmsre_median"], lo=s["rmsre_lo"], hi=s["rmsre_hi"], p90=s["rmsre_p90"], diff="", diff_lo="", diff_hi="")
    base = res.get((ev, model, "long"))
    if base is not None: p = B.paired(rr, base); r.update(diff=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"])
    res[(ev, model, inp)] = rr; rows.append(r)
    print(f"  {g} {ev:5s} {model:9s} {inp:13s}: {r['median']:6.2f} [{r['lo']:.2f}, {r['hi']:.2f}] p90 {r['p90']:6.2f}" + (f" | minus long {r['diff']:+.3f} [{r['diff_lo']:+.3f}, {r['diff_hi']:+.3f}]" if base is not None else "") + f"  [{time.time() - t0:.0f} s]", flush=True)
allidx = np.arange(len(ids))
for model, zf in (("kx", z_kx), ("ext", z_ext)):
    for inp in ("long", "short"):
        K, U = KU[inp]; Z = zf(K, U); rr = []
        for k in range(5):
            idx = np.where(fold == k)[0]; rr += B.rows298(d, b, predict(Z, K, fold != k, idx), idx, model)
        add("cv", model, inp, rr); add("test", model, inp, B.rows298(d, b, predict(Z, K, tr, te), te, model))
    Kl, Ul = KU["long"]; Ks, Us_ = KU["short"]; Zl = zf(Kl, Ul); Zs = zf(Ks, Us_)                      # regressors of the long inputs, short inputs at the test MOFs (the earlier check of Item 3)
    M = [R.fit(Zl[tr], Y[tr, j] - Kl[g][tr]) for j in range(1, 14)]; Kp = np.c_[Ks[g][te], np.column_stack([m.predict(Zs[te]) for m in M]) + Ks[g][te][:, None]]
    add("test", model, "long-trained", B.rows298(d, b, [R.norm(np.asarray(km.lnpi_from_nodes(Kp[k], int(n[i])), float)) for k, i in enumerate(te)], te, model))
for inp in ("long", "short"):
    K = KU[inp][0]
    for ev, idx in (("cv", allidx), ("test", te)):
        add(ev, "langmuir", inp, B.rows298(d, b, [R.norm(np.asarray(R.lnpi_langmuir(K[g][i], (int(n[i]) - 1) / 1.1, int(n[i])), float)) for i in idx], idx, "langmuir"))
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("written", out, "after %.0f s" % (time.time() - t0))
