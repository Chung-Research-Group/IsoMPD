"""K(0) for structures with a noisy Widom value: compare the Widom K(0) with the TMMC estimate from the first sampled macrostate."""
import json, csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/x/v14"); import routes as R, load_c as lc
from reassemble import assemble, energies
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))
fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
g = "CO2"; b = R.build(g); S = lc.sampled(g); cid = "2010[Cu][nan]3[ASR]17"; s = S[cid]; n = b["n"][cid]
def tmmc_k0(s, extrap=True):
    N, pu, pd = s["N"], s["pu"], s["pd"]; pos = N > 0; k1, k2 = N[pos][0], N[pos][1]
    lg1 = np.log((k1 + 1) * 2 * pu[pos][0]); lg2 = np.log((k2 + 1) * 2 * pu[pos][1]); lgm = lg1 + (lg2 - lg1) * (-1.0) / (k2 - k1)
    return (lgm if extrap else lg1) - np.log(2 * pd[pos][0])
print("MFU-5 CO2: ln K0 Widom %.3f (K0 %.1f, rel err %.3f); TMMC first-node estimate held %.3f, g extrapolated %.3f" % (b["k0"][cid], np.exp(b["k0"][cid]), b["rel"][cid], tmmc_k0(s, False), tmmc_k0(s, True)))
rows = list(csv.DictReader(open("/home/claude/repo_data/data/gcmc_validation/reconstructed_MPDS/MFU5/CO2/full_dN1/MPD_and_energy.csv")))
pu = np.array([float(r["P_up"]) for r in rows]); pd = np.array([float(r["P_down"]) for r in rows])
print("   fully sampled benchmark run: ln K(1..4) =", np.round([np.log((m + 1) * pu[m] / pd[m + 1]) for m in range(1, 5)], 3))
e = energies(s["N"], s["e"], n); e = e - e[0]
for lab, k0 in (("Widom K(0)", b["k0"][cid]), ("TMMC K(0), held", None), ("TMMC K(0), g extrapolated", tmmc_k0(s, True))):
    l, _ = assemble(s["N"], s["pu"], s["pd"], n, k0); out = []
    for T in (278, 298, 318):
        c = curves[("MFU5", g, T)]; P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"]); w = (P >= 0.05) & (q > 0)
        x = R.loading(l, e, float(T), P) * fac[("MFU5", g)]; out.append(100 * np.sqrt(np.mean(((x[w] - q[w]) / q[w]) ** 2)))
    print(f"   {lab:28s} RMSRE vs GCMC at 278/298/318 K: " + " / ".join(f"{v:.1f}" for v in out))
# database-wide: Widom minus TMMC estimate as a function of the Widom error
for g in R.GASES:
    b = R.build(g); S = lc.sampled(g); d = []; rel = []
    for m in b["ids"]:
        s = S[m]
        if (s["N"] > 0).sum() < 2: continue
        t = tmmc_k0(s, True)
        if np.isfinite(t): d.append(b["k0"][m] - t); rel.append(b["rel"][m])
    d = np.array(d); rel = np.array(rel)
    for lo, hi in ((0, .02), (.02, .05), (.05, .10), (.10, .30), (.30, 9)):
        w = (rel >= lo) & (rel < hi)
        if w.sum(): print(f"{g} Widom rel. error {lo:.2f}-{hi:.2f}: n {int(w.sum()):4d}; ln K0_W - ln K0_TMMC median {np.median(d[w]):+.3f}, robust sd {1.4826*np.median(np.abs(d[w]-np.median(d[w]))):.3f}, p5-p95 [{np.quantile(d[w],.05):+.2f}, {np.quantile(d[w],.95):+.2f}]")
