"""First stage of the Widom-only model on the test set: ratio of the predicted to the simulated N_max and error of the predicted U_sat. Writes tables/c_sat_models_test.csv."""
import sys, csv
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
SP = R.sat_predictions(); idx = {m: i for i, m in enumerate(SP["ids"])}; rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; it = np.array([idx[m] for m in test])
    ratio = np.exp(SP["NH"][g][it]) / np.array([b["Nmax"][m] for m in test]); us = np.array([b["us"][m] for m in test]); uw = np.array([b["uw"][m] for m in test]); ok = np.isfinite(us)
    rows.append(dict(gas=g, n=len(test), ratio_median=np.median(ratio), ratio_p10=np.quantile(ratio, .1), ratio_p90=np.quantile(ratio, .9), within_20pct=100 * np.mean(np.abs(ratio - 1) <= 0.2), n_usat=int(ok.sum()),
                     usat_abs_err_median_K=np.median(np.abs(SP["UH"][g][it][ok] - us[ok])), usat_minus_uw_abs_median_K=np.median(np.abs(us[ok] - uw[ok])))); print(rows[-1])
with open(R.TAB / "c_sat_models_test.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
