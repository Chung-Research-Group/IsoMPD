"""Benchmark comparison data of version 63: validation_comparisons.json with the GCMC loadings of N2 at 298 K in ZIF-9 (runs of 22 Nov 2026) and in UiO-66 (runs sent on 23 Nov 2026)
replaced by the runs with framework charges from the CIF. Both tables were checked against their 22 output files. The other entries are unchanged.
The list "metrics" of the original file is kept, but its entries for these two cases no longer apply; no script of the analysis reads them."""
import json, csv
src = "/home/claude/repo_data/data/gcmc_validation/validation_comparisons.json"; dst = "/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"
TAB = {"ZIF9": "/home/claude/x/v49/up_zip/M4_SI1_SI3_SI5/SI1_ZIF9_GCMC/ZIF9_N2_298K_GCMC_corrected.csv", "UiO66": "/home/claude/x/v63/uio66_zip/UiO66_N2_298K_GCMC_corrected.csv"}
J = json.load(open(src)); n = 0
for mof, tab in TAB.items():
    new = {round(float(r["pressure_Pa"]) / 1e5, 9): (float(r["absolute_uptake_mol_kg"]), float(r["reported_uncertainty_mol_kg"])) for r in csv.DictReader(open(tab))}; assert len(new) == 22
    for c in J["curves"]:
        if (c["MOF"], c["gas"], c["temperature_K"]) == (mof, "N2", 298):
            P = [round(float(p), 9) for p in c["pressure_bar"]]; assert sorted(P) == sorted(new), "pressures differ"
            c["GCMC_mmolg_before_correction"] = list(c["GCMC_mmolg"]); c["GCMC_mmolg"] = [new[p][0] for p in P]; c["GCMC_reported_error_mmolg"] = [new[p][1] for p in P]; n += 1
assert n == 4, n
J["notes"] = list(J["notes"]) + ["Version 63: GCMC loadings of N2 at 298 K in ZIF-9 and in UiO-66 replaced by the runs with framework charges from the CIF; the entries of 'metrics' for these cases refer to the earlier loadings."]
json.dump(J, open(dst, "w")); print("written", dst, "| curves changed", n)
