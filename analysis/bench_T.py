"""Benchmark structures: database MPDs (every fourth macrostate, Widom K(0)) against GCMC at 278, 298 and 318 K,
with first-order and second-order temperature extrapolation. RMSRE over the GCMC pressures at or above 0.05 bar."""
import json, csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
BEN = {"UiO66": "2014[Zr][fcu]3[ASR]3", "ZIF9": "2015[Co][sod]3[ASR]1", "ZIF20": "2007[Zn][lta]3[ASR]1", "MFU5": "2010[Cu][nan]3[ASR]17"}
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))
fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
old = "/home/claude/repo_data/data/ml_package/data"
rows = []
for g in R.GASES:
    b = R.build(g)
    lo = np.load(f"{old}/{g}/mpd_values.npz")["lnpi"]; mo = np.load(f"{old}/{g}/mpd_masks.npz")["valid_mask"]; eo = np.load(f"{old}/reweighting_energy_{g}.npz")["energy_K"]
    oid = {r["mof_id"]: i for i, r in enumerate(csv.DictReader(open(f"{old}/{g}/mof_ids.csv")))}
    for mof, cid in BEN.items():
        l, e, v = b["ref"][cid]; i = oid[cid]; no = int(mo[i].sum()); lrel = R.norm(lo[i, :no]); erel = eo[i, :no]
        for T in (278, 298, 318):
            c = curves[(mof, g, T)]; P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"]); w = (P >= 0.05) & (q > 0); f = fac[(mof, g)]
            r = lambda x: 100 * np.sqrt(np.mean(((x[w] - q[w]) / q[w]) ** 2))
            q1 = R.loading(l, e, float(T), P) * f; q2 = R.loading(l, e, float(T), P, v) * f; qr = R.loading(lrel, erel, float(T), P) * f
            qfull = np.array(c["MPD_mmolg"])
            rows.append(dict(MOF=mof, gas=g, T=T, n_points=int(w.sum()), released=r(qr), first_order=r(q1), second_order=r(q2), full_dN1_released_assembly=r(qfull),
                             split=b["split"][b["ids"].index(cid)], widom_rel_err=b["rel"][cid]))
with open(R.TAB / "c_benchmark_gcmc.csv", "w", newline="") as fh: w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("MOF gas T | released database MPD | reassembled 1st order | reassembled 2nd order | (fully sampled, released assembly)")
for r in rows: print(f"{r['MOF']:6s} {r['gas']:4s} {r['T']} | {r['released']:7.1f} | {r['first_order']:6.1f} | {r['second_order']:6.1f} | {r['full_dN1_released_assembly']:6.1f}   [{r['split']}, Widom rel err {r['widom_rel_err']:.3f}]")
for g in R.GASES:
    for T in (278, 298, 318):
        s = [r for r in rows if r["gas"] == g and r["T"] == T]
        print(f"{g} {T} K: median over 4 MOFs: released {np.median([r['released'] for r in s]):.1f}, 1st {np.median([r['first_order'] for r in s]):.1f}, 2nd {np.median([r['second_order'] for r in s]):.1f}")
