"""Item 3: the models with the Henry coefficient and the Widom energy from short insertions (10,000 cycles, three gases in one run) for the 201 test MOFs.
The regressors are those of the manuscript (trained on the 1,470 training MOFs with the inputs from 100,000 cycles); only the inputs of the test MOFs change.
Errors at 298 K against the reference MPDs (0.05 to 100 bar), statistics as in the manuscript (median over cluster means, bootstrap over clusters, paired differences).
Models: Langmuir, K(x), extended K(x), Widom-only. For the K(x) model also 250 and 350 K with the predicted energies. Writes short_widom.csv and short_widom_by_mof.csv."""
import os, sys, csv, time, pickle, numpy as np
os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "/home/claude/x/v48/calc_B"); sys.path.insert(0, "/home/claude/x/v14/c")
import blib as B
from blib import R
import kcurve_model as km
src, out = sys.argv[1:3]; t0 = time.time(); P0 = 1.0e4
SH = {g: {r["coreid"]: r for r in csv.DictReader(open(f"{src}/widom_298K_10000_{g}.csv"))} for g in R.GASES}
D = {g: B.load(g) for g in R.GASES}; BB = {g: R.build(g) for g in R.GASES}; SP = R.sat_predictions(); ids = D["CO2"]["ids"]; assert all(D[g]["ids"] == ids for g in R.GASES) and SP["ids"] == ids
te = D["CO2"]["te"]; tr = D["CO2"]["tr"]; assert all((D[g]["te"] == te).all() for g in R.GASES); lnM = D["CO2"]["lnM"]; assert np.allclose(lnM, SP["lnMc"])
print("test MOFs in the short-insertion tables:", sum(ids[i] in SH["CO2"] for i in te), "of", len(te))
k0 = {g: D[g]["k0"].copy() for g in R.GASES}; uw = {g: D[g]["uw"].copy() for g in R.GASES}; k0s = {g: k0[g].copy() for g in R.GASES}; uws = {g: uw[g].copy() for g in R.GASES}; rel = {}
for g in R.GASES:
    for i in te:
        r = SH[g][ids[i]]; k0s[g][i] = np.log(float(r["K_H_mol_kg_Pa"]) * P0 * np.exp(lnM[i])); uws[g][i] = float(r["widom_adsorption_energy_K"])
    rel[g] = np.array([float(SH[g][ids[i]]["K_H_error_mol_kg_Pa"]) / float(SH[g][ids[i]]["K_H_mol_kg_Pa"]) for i in te]); dk = k0s[g][te] - k0[g][te]; du = uws[g][te] - uw[g][te]
    print(f"{g}: ln K(0) short minus long: median {np.median(dk):+.4f}, median |d| {np.median(np.abs(dk)):.4f}, 90th pct |d| {np.quantile(np.abs(dk), .9):.3f}, max |d| {np.abs(dk).max():.3f} | reported rel. unc. of K_H: median {100 * np.median(rel[g]):.1f}%, above 10%: {(rel[g] > 0.10).sum()} | U_W short minus long: median |d| {np.median(np.abs(du)):.1f} K, 90th pct {np.quantile(np.abs(du), .9):.1f} K", flush=True)
lnN = {g: D[g]["lnN"] for g in R.GASES}; us = {g: D[g]["us"] for g in R.GASES}; geo = SP["geo"]
def z_kx(g, K, U): return np.c_[K[g] - lnM, lnN[g] - lnM, K[g] - lnN[g], U[g], us[g]]
def z_ext(g, K, U):
    o = [h for h in R.GASES if h != g]; return np.c_[z_kx(g, K, U), geo, np.column_stack([K[h] - lnM for h in o] + [U[h] for h in o] + [lnN[h] - lnM for h in o] + [us[h] for h in o])]
def stage1(K, U):                                     # Widom-only model, first stage with the stored regressors of the whole training set
    F2 = np.c_[geo, SP["lnVg"], np.column_stack([K[h] - lnM for h in R.GASES] + [U[h] for h in R.GASES])]; NH, UH = {}, {}
    for h in R.GASES:
        mN, mU = SP["models"][h]; nh = mN.predict(F2) + SP["lnVp"]; NH[h] = nh; UH[h] = mU.predict(np.c_[F2, nh - SP["lnVp"]]) + U[h]
    return NH, UH
NHs, UHs = stage1(k0s, uws); NHl, UHl = stage1(k0, uw)
for h in R.GASES: assert np.allclose(NHl[h][te], SP["NH"][h][te]) and np.allclose(UHl[h][te], SP["UH"][h][te]), "first stage is not reproduced"
NHs = {h: np.where(np.isin(np.arange(len(ids)), te), NHs[h], SP["NH"][h]) for h in R.GASES}; UHs = {h: np.where(np.isin(np.arange(len(ids)), te), UHs[h], SP["UH"][h]) for h in R.GASES}
rows, per = [], []
def rows_of(d, b, lnpis, name): return B.rows298(d, b, lnpis, te, name)
def add(g, model, inp, rr, base=None, T=298):
    s = B.summary(rr); r = dict(gas=g, model=model, inputs=inp, T=T, n_mof=s["n_mof"], n_clusters=s["n_group"], median=s["rmsre_median"], lo=s["rmsre_lo"], hi=s["rmsre_hi"], p90=s["rmsre_p90"], diff="", diff_lo="", diff_hi="")
    if base is not None: p = B.paired(rr, base); r.update(diff=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"])
    rows.append(r); print(f"  {g} {model:12s} {inp:6s} {T}: {r['median']:6.2f} [{r['lo']:.2f}, {r['hi']:.2f}] p90 {r['p90']:6.2f}" + (f" | short minus long {r['diff']:+.2f} [{r['diff_lo']:+.2f}, {r['diff_hi']:+.2f}]" if base is not None else ""), flush=True); return rr
for g in R.GASES:
    d, b = D[g], BB[g]; Y, n = d["Y"], d["n"]; res = {}
    for model, zf in (("kx", z_kx), ("ext", z_ext)):
        Zl = zf(g, k0, uw); M = [R.fit(Zl[tr], Y[tr, j] - k0[g][tr]) for j in range(1, 14)]
        for inp, K, U in (("long", k0, uw), ("short", k0s, uws)):
            Z = zf(g, K, U); Kp = np.c_[K[g][te], np.column_stack([m.predict(Z[te]) for m in M]) + K[g][te][:, None]]; lp = [R.norm(np.asarray(km.lnpi_from_nodes(Kp[k], int(n[i])), float)) for k, i in enumerate(te)]
            res[(model, inp)] = add(g, model, inp, rows_of(d, b, lp, model), res.get((model, "long")))
            if model == "kx":                             # 250 and 350 K with the predicted energies (regressors of u - U_W)
                if inp == "long": MU = [R.fit(Zl[tr], d["U"][tr, j] - uw[g][tr]) for j in range(14)]
                Up = np.column_stack([m.predict(Z[te]) for m in MU]) + U[g][te][:, None]; ep = [R.eps_from_nodes(Up[k], int(n[i])) for k, i in enumerate(te)]
                for T in (250.0, 350.0):
                    e = B.errT(d, b, lp, ep, te, T); rr = [dict(gas=g, mof=f"{k}|{j}", group=k, route=model, rmsre=x, mae=0.0, step=0) for k in sorted(e) for j, x in enumerate(e[k])]; res[(model, inp, T)] = add(g, model, inp, rr, None, T)
    # Widom-only model: second stage trained as in routes.build (out-of-fold first-stage values for the training MOFs)
    Zw = R.design_widom(g, k0, uw, SP["NH"], SP["UH"], geo, lnM, SP["lnVp"]); M = [R.fit(Zw[tr], Y[tr, j] - k0[g][tr]) for j in range(1, 14)]
    for inp, K, U, NH, UH in (("long", k0, uw, SP["NH"], SP["UH"]), ("short", k0s, uws, NHs, UHs)):
        Z = R.design_widom(g, K, U, NH, UH, geo, lnM, SP["lnVp"]); Kp = np.c_[K[g][te], np.column_stack([m.predict(Z[te]) for m in M]) + K[g][te][:, None]]; Nw = np.exp(NH[g])
        lp = [R.norm(np.asarray(km.lnpi_from_nodes(Kp[k], max(3, int(round(Nw[i])) + 1)), float)) for k, i in enumerate(te)]; res[("wonly", inp)] = add(g, "wonly", inp, rows_of(d, b, lp, "wonly"), res.get(("wonly", "long")))
    for inp, K in (("long", k0), ("short", k0s)):
        lp = [R.norm(np.asarray(R.lnpi_langmuir(K[g][i], (int(n[i]) - 1) / 1.1, int(n[i])), float)) for i in te]; res[("langmuir", inp)] = add(g, "langmuir", inp, rows_of(d, b, lp, "langmuir"), res.get(("langmuir", "long")))
    for (model, inp), rr in [(k, v) for k, v in res.items() if len(k) == 2]: per += [dict(x, model=model, inputs=inp, relunc_KH=float(rel[g][list(te).index(ids.index(x["mof"]))])) for x in rr]
    print(g, "done after %.0f s" % (time.time() - t0), flush=True)
for name, data in (("short_widom.csv", rows), ("short_widom_by_mof.csv", per)):
    with open(f"{out}/{name}", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)
print("written; total %.0f s" % (time.time() - t0))
