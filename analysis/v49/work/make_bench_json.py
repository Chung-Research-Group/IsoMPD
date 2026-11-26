"""Benchmark comparison data of version 49: copy of validation_comparisons.json in which the GCMC loadings of N2 in ZIF-9 at 298 K are those of the corrected runs of 22 Nov 2026
(framework charges read from the CIF; table of the student, checked against the 22 output files with parse_raspa.py). The other entries are unchanged.
The list "metrics" of the original file is kept, but its entries for this case no longer apply; no script of the analysis reads them."""
import json, csv
src = "/home/claude/repo_data/data/gcmc_validation/validation_comparisons.json"; dst = "/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"
tab = "/home/claude/x/v49/up_zip/M4_SI1_SI3_SI5/SI1_ZIF9_GCMC/ZIF9_N2_298K_GCMC_corrected.csv"
new = {round(float(r["pressure_Pa"]) / 1e5, 9): (float(r["absolute_uptake_mol_kg"]), float(r["reported_uncertainty_mol_kg"])) for r in csv.DictReader(open(tab))}; assert len(new) == 22
J = json.load(open(src)); n = 0
for c in J["curves"]:
    if (c["MOF"], c["gas"], c["temperature_K"]) == ("ZIF9", "N2", 298):
        P = [round(float(p), 9) for p in c["pressure_bar"]]; assert sorted(P) == sorted(new), "pressures differ"
        old = list(c["GCMC_mmolg"]); c["GCMC_mmolg_before_correction"] = old; c["GCMC_mmolg"] = [new[p][0] for p in P]; c["GCMC_reported_error_mmolg"] = [new[p][1] for p in P]; n += 1
assert n == 2
J["notes"] = list(J["notes"]) + ["Version 49: GCMC loadings of N2 in ZIF-9 at 298 K replaced by the runs with framework charges from the CIF (22 Nov 2026); the entries of 'metrics' for this case refer to the earlier loadings."]
json.dump(J, open(dst, "w")); print("written", dst, "| curves changed", n)
