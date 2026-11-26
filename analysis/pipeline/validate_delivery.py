"""Validation of Thong's follow-up delivery (2026-11-20): Widom K_H for three gases, energy fluctuations, full-dataset timings."""
import csv, json, sys, collections
from pathlib import Path
import numpy as np
NEW = Path("/home/claude/thong_1120/x/followup_data_delivery"); OLDRAW = Path("/home/claude/thong_1118/x/professor_first_delivery")
D = Path("/home/claude/repo_v14b/data"); BENCH = Path("/home/claude/repo_data/data/gcmc_validation")
GASES = ("CO2", "CH4", "N2"); P0 = 1.0e4
BEN = {"UiO66": "2014[Zr][fcu]3[ASR]3", "ZIF9": "2015[Co][sod]3[ASR]1", "ZIF20": "2007[Zn][lta]3[ASR]1", "MFU5": "2010[Cu][nan]3[ASR]17"}
out = []; pr = lambda s="": (out.append(s), print(s))
meta = {r["coreid"]: r for r in csv.DictReader((D / "metadata/MOF_metadata.txt").open(), delimiter="\t")}
Mc = lambda m: float(meta[m]["unit_cell_molar_mass_g_mol"]) * int(meta[m]["uc_x"]) * int(meta[m]["uc_y"]) * int(meta[m]["uc_z"]) / 1000.0
ids = {g: [r["mof_id"] for r in csv.DictReader(open(D / f"ml_package/data/{g}/mof_ids.csv"))] for g in GASES}
# ---------- A1 Widom
pr("## A1 Widom")
W = {}
for g in GASES:
    rows = list(csv.DictReader(open(NEW / f"A1_widom_results/widom_KH_298K_{g}.csv")))
    assert list(rows[0].keys()) == ["coreid", "gas", "K_H_mol_kg_Pa", "error_mol_kg_Pa", "cycles", "cpu_seconds", "widom_energy_K"]
    W[g] = {r["coreid"]: dict(KH=float(r["K_H_mol_kg_Pa"]), err=float(r["error_mol_kg_Pa"]), cyc=int(r["cycles"]), cpu=float(r["cpu_seconds"]), U=float(r["widom_energy_K"])) for r in rows}
    assert len(W[g]) == len(rows) and all(r["gas"] == g for r in rows)
    kh = np.array([W[g][m]["KH"] for m in ids[g]]); er = np.array([W[g][m]["err"] for m in ids[g]]); rel = er / kh
    U = np.array([W[g][m]["U"] for m in ids[g]])
    pr(f"{g}: rows {len(rows)}; ids match dataset {set(W[g]) == set(ids[g])}; finite {np.all(np.isfinite(kh)) and np.all(np.isfinite(U))}; K_H>0 {np.all(kh > 0)}; cycles {sorted(set(w['cyc'] for w in W[g].values()))}; "
       f"rel. error median {np.median(rel):.4f}, p90 {np.quantile(rel,.9):.3f}, n>10% {int((rel>.1).sum())}, n>30% {int((rel>.3).sum())}; cpu mean {np.mean([w['cpu'] for w in W[g].values()])/3600:.2f} core-h; "
       f"energy median {np.median(U):.0f} K, n positive {int((U>0).sum())}")
old = {r["coreid"]: float(r["K_H_mol_kg_Pa"]) for r in csv.DictReader(open(OLDRAW / "data/widom_KH_298K_CO2.csv"))}
dif = np.array([abs(W["CO2"][m]["KH"] / old[m] - 1) for m in ids["CO2"]]); pr(f"CO2 K_H vs delivery of 18 Nov: max relative difference {dif.max():.2e}")
pr(f"CH4 and N2 cpu_seconds identical (combined job): {all(W['CH4'][m]['cpu'] == W['N2'][m]['cpu'] for m in ids['CH4'])}")
# ---------- TMMC consistency of K(0)
pr("\n## Widom K(0) against the TMMC transition probabilities (first sampled macrostate k: K(k-1) = k a_ins(k-1)/a_del(k))")
def sampled(g):
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(OLDRAW / f"data/{g}_sampled_macrostates.csv")):
        if int(r["N"]) > 0 and float(r["P_down"]) == 0: continue
        d[r["coreid"]].append((int(r["N"]), float(r["P_up"]), float(r["P_down"]), float(r["mean_energy_K"])))
    return {k: np.array(sorted(v)) for k, v in d.items()}
S = {g: sampled(g) for g in GASES}
for g in GASES:
    d_hold, d_ext, d_n1, rels, firstk = [], [], [], [], []
    for m in ids[g]:
        a = S[g][m]; N = a[:, 0]; pu = a[:, 1]; pd = a[:, 2]; pos = N > 0
        if pos.sum() < 2 or pd[pos][0] <= 0 or pu[pos][0] <= 0: continue
        k1, k2 = N[pos][0], N[pos][1]; lk0 = np.log(W[g][m]["KH"] * P0 * Mc(m))
        lg1 = np.log((k1 + 1) * 2 * pu[pos][0]); lg2 = np.log((k2 + 1) * 2 * pu[pos][1])
        lgm = lg1 + (lg2 - lg1) * ((k1 - 1) - k1) / (k2 - k1)            # g extrapolated to k1 - 1
        lk_hold = lg1 - np.log(2 * pd[pos][0]); lk_ext = lgm - np.log(2 * pd[pos][0])
        d_hold.append(lk0 - lk_hold); d_ext.append(lk0 - lk_ext); rels.append(W[g][m]["err"] / W[g][m]["KH"]); firstk.append(k1)
        if k1 == 1: d_n1.append(lk0 - (np.log(2 * 2 * pu[pos][0]) - np.log(2 * pd[pos][0])))
    d_hold, d_ext, rels, firstk = map(np.array, (d_hold, d_ext, rels, firstk))
    good = rels < 0.05
    pr(f"{g}: n {len(d_ext)} (first sampled k: {dict(collections.Counter(firstk.astype(int)))}); ln K0_Widom - ln K(k-1)_TMMC: g held median {np.median(d_hold):+.3f}; g extrapolated median {np.median(d_ext):+.3f}, IQR [{np.quantile(d_ext,.25):+.3f}, {np.quantile(d_ext,.75):+.3f}], p5-p95 [{np.quantile(d_ext,.05):+.3f}, {np.quantile(d_ext,.95):+.3f}]; "
       f"Widom error < 5% only (n {int(good.sum())}): median {np.median(d_ext[good]):+.3f}; |diff| > 1: {int((np.abs(d_ext) > 1).sum())}")
# ---------- benchmarks: Widom K0 vs GCMC Henry regime
pr("\n## Widom K(0) of the benchmark structures against the Henry regime of GCMC (298 K)")
comp = json.load(open(BENCH / "validation_comparisons.json"))
fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
for mof, cid in BEN.items():
    for g in GASES:
        c = curves[(mof, g, 298)]; f = fac[(mof, g)]
        P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"]); e = np.array(c["GCMC_reported_error_mmolg"]); ncell = q / f
        sel = (ncell < 0.1) & (q > 0) & (e > 0) & (e / np.maximum(q, 1e-30) < 0.35)
        lk0w = np.log(W[g][cid]["KH"] * P0 * Mc(cid)); s = f"{mof:6s} {g:4s} K0_Widom {np.exp(lk0w):9.4g} (rel err {W[g][cid]['err']/W[g][cid]['KH']:.3f}); cell-mass factor match {abs(1/Mc(cid) - f) < 1e-6*f}"
        if sel.sum():
            sl = q[sel] / P[sel]; ws = (P[sel] / e[sel]) ** 2; slope = np.sum(ws * sl) / np.sum(ws); lk0g = np.log(slope * 0.1 / f)
            s += f"; K0_GCMC {np.exp(lk0g):9.4g} ({int(sel.sum())} points, rel err {1/np.sqrt(np.sum(ws))/slope:.3f}); ln ratio {lk0w - lk0g:+.3f}"
        else: s += "; no GCMC point in the Henry regime (N < 0.1 per cell)"
        pr(s)
# ---------- A5 energies
pr("\n## A5 energy fluctuations")
E = {}
for g in GASES:
    rows = list(csv.DictReader(open(NEW / f"A5_database_energy_fluctuations/{g}_energy_fluctuations.csv")))
    assert list(rows[0].keys()) == ["coreid", "gas", "N", "n_samples", "mean_energy_K", "energy_variance_K2"]
    E[g] = {(r["coreid"], int(r["N"])): (float(r["mean_energy_K"]), float(r["energy_variance_K2"]), int(r["n_samples"])) for r in rows}
    oldr = {(r["coreid"], int(r["N"])): float(r["mean_energy_K"]) for r in csv.DictReader(open(OLDRAW / f"data/{g}_sampled_macrostates.csv"))}
    dmax = max(abs(E[g][k][0] - oldr[k]) for k in oldr); var = np.array([v[1] for v in E[g].values()]); N = np.array([k[1] for k in E[g]])
    per = var[N > 0] / N[N > 0]
    pr(f"{g}: rows {len(rows)}; keys equal to the 18 Nov table {set(E[g]) == set(oldr)}; max |mean difference| {dmax:.2e} K; n_samples {sorted(set(v[2] for v in E[g].values()))}; variance >= 0 {np.all(var >= 0)}; "
       f"N=0 variance max {var[N == 0].max():.3g}; zero variance at N>0: {int((var[N > 0] == 0).sum())}; sqrt(var/N) median {np.sqrt(np.median(per)):.0f} K (p5 {np.sqrt(np.quantile(per,.05)):.0f}, p95 {np.sqrt(np.quantile(per,.95)):.0f})")
# widom energy vs TMMC energy difference at the first sampled macrostate
pr("\n## Widom infinite-dilution energy against (<U>_k - <U>_0)/k at the first sampled macrostate k")
for g in GASES:
    d = []; k1s = []
    for m in ids[g]:
        a = S[g][m]; N = a[:, 0].astype(int); pos = N > 0
        if pos.sum() == 0 or (m, 0) not in E[g]: continue
        k1 = N[pos][0]; u = (E[g][(m, k1)][0] - E[g][(m, 0)][0]) / k1
        if W[g][m]["err"] / W[g][m]["KH"] < 0.05: d.append((W[g][m]["U"], u)); k1s.append(k1)
    d = np.array(d); k1s = np.array(k1s); r = np.corrcoef(d[:, 0], d[:, 1])[0, 1]
    s1 = k1s == 1
    pr(f"{g}: n {len(d)}; correlation {r:.3f}; median (TMMC - Widom) {np.median(d[:,1]-d[:,0]):+.0f} K; ratio TMMC/Widom median {np.median(d[:,1]/d[:,0]):.3f}" + (f"; first k = 1 only (n {int(s1.sum())}): median difference {np.median(d[s1,1]-d[s1,0]):+.0f} K" if s1.sum() > 5 else ""))
# thermodynamic consistency: d ln K_H / d beta = -U_widom ... check sign/magnitude against isosteric heat range
# ---------- A4 timings
pr("\n## A4 timings")
T = collections.defaultdict(dict)
rows = list(csv.DictReader(open(NEW / "A4_timings/A4_cpu_hours.csv")))
for r in rows: T[(r["gas"], r["stage"])][r["coreid"]] = float(r["core_hours"])
pr(f"rows {len(rows)}; keys {sorted(T)}")
prev = collections.defaultdict(dict)
for r in csv.DictReader(open("/home/claude/thong_1119/a4/A4_cpu_hours.csv")): prev[(r["gas"], r["stage"])][r["coreid"]] = float(r["core_hours"])
tot = collections.Counter()
for g in GASES:
    for s, ps in (("TMMC", "TMMC_current_selected"), ("saturation_GCMC", "saturation_GCMC_archived")):
        d = T[(g, s)]; v = np.array([d[m] for m in ids[g]]); p = prev[(g, ps)]; com = [m for m in p if m in d]
        rd = np.array([d[m] / p[m] - 1 for m in com]); tot[s] += v.mean()
        pr(f"{g} {s}: n {len(d)}; ids match {set(d) == set(ids[g])}; all positive {np.all(v > 0)}; mean {v.mean():.3f}, median {np.median(v):.3f}, max {v.max():.1f} core-h; vs 19 Nov sample ({len(com)} common MOFs): max |rel diff| {np.abs(rd).max():.2e}, n differing > 1% {int((np.abs(rd) > .01).sum())}")
pr(f"three-gas means: TMMC {tot['TMMC']:.1f}, saturation GCMC {tot['saturation_GCMC']:.2f} core-h per MOF")
pr(f"Widom (100,000 cycles) per MOF: CO2 {np.mean([w['cpu'] for w in W['CO2'].values()])/3600:.2f}, CH4+N2 combined {np.mean([w['cpu'] for w in W['CH4'].values()])/3600:.2f} core-h; three gases {np.mean([W['CO2'][m]['cpu'] + W['CH4'][m]['cpu'] for m in ids['CO2']])/3600:.2f}")
open("validate_delivery.txt", "w").write("\n".join(out))
