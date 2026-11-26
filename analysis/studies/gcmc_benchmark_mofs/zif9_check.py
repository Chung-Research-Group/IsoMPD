"""Effect of the corrected GCMC isotherm of N2 in ZIF-9 at 298 K (framework charges on) on the comparison of the reference MPD with GCMC. Reads only; writes nothing outside this directory."""
import json, csv, sys, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts"); import routes as R
comp = json.load(open("/home/claude/repo_data/data/gcmc_validation/validation_comparisons.json")); fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
new = {round(float(r["pressure_Pa"]) / 1e5, 9): (float(r["absolute_uptake_mol_kg"]), float(r["reported_uncertainty_mol_kg"])) for r in csv.DictReader(open(sys.argv[1]))}
b = R.build("N2"); cid = "2015[Co][sod]3[ASR]1"; l, e, v = b["ref"][cid]; f = fac[("ZIF9", "N2")]
c = curves[("ZIF9", "N2", 298)]; P = np.array(c["pressure_bar"]); q_old = np.array(c["GCMC_mmolg"]); q_new = np.array([new[round(p, 9)][0] for p in P]); dq = np.array([new[round(p, 9)][1] for p in P])
q1 = R.loading(l, e, 298.0, P) * f; w = P >= 0.05
r = lambda q: 100 * np.sqrt(np.mean(((q1[w] - q[w]) / q[w]) ** 2))
print("pressures", len(P), "used", int(w.sum()), "| RMSRE of the reference MPD against GCMC: old %.2f%%, corrected %.2f%%" % (r(q_old), r(q_new)))
print("corrected GCMC / old GCMC at 0.1, 1, 10, 100 bar:", [round(float(q_new[i] / q_old[i]), 3) for i in (np.argmin(abs(P - x)) for x in (0.1, 1, 10, 100))], "| MPD / corrected GCMC:", [round(float(q1[i] / q_new[i]), 3) for i in (np.argmin(abs(P - x)) for x in (0.1, 1, 10, 100))])
print("mean relative uncertainty of the corrected loadings at or above 0.05 bar: %.1f%%" % (100 * np.mean(dq[w] / q_new[w])))
B = [r_ for r_ in csv.DictReader(open("/home/claude/x/v14/c/tables/c_benchmark_gcmc.csv")) if r_["gas"] == "N2"]; fo = {(r_["MOF"], int(r_["T"])): float(r_["first_order"]) for r_ in B}
print("N2, first order, twelve cases now:", {k: round(x, 1) for k, x in fo.items()}); old_med = np.median(list(fo.values())); fo[("ZIF9", 298)] = r(q_new); print("median of the twelve cases: %.2f -> %.2f" % (old_med, np.median(list(fo.values()))))
np.savetxt("zif9_n2_298_corrected.csv", np.c_[P, q_old, q_new, dq, q1], delimiter=",", header="pressure_bar,gcmc_old_mmolg,gcmc_corrected_mmolg,uncertainty_mmolg,reference_mpd_mmolg", comments="")
