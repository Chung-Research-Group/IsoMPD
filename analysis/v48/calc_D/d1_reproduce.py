"""D1: reproduction of routes.sat_predictions() and of the stored route kn3_geow with the copied code (dlib.first_stage, dlib.second_stage).
Writes d1_reproduction.csv and stage_stored.pkl (the reproduced first stage and the per-MOF errors, used by the other scripts)."""
import time, pickle, csv, numpy as np
import dlib as L
R = L.R; t0 = time.time(); rows = []
SPs = R.sat_predictions()                                    # stored first stage (read only)
SP = L.first_stage("stored"); print("first stage: %d fits, %.0f s" % (SP["nfit"], time.time() - t0)); assert SP["ids"] == SPs["ids"]
for k in ("geo", "lnMc", "lnVp", "lnVg", "SAc"):
    d = float(np.abs(SP[k] - SPs[k]).max()); rows.append(dict(check="first stage, array " + k, gas="all", value=d, reference=0.0, unit="max abs difference")); print(k, d)
for h in L.GASES:
    for k, unit in (("NH", "ln N_max"), ("UH", "K")):
        d = float(np.abs(SP[k][h] - SPs[k][h]).max()); rows.append(dict(check="first stage, " + k + " (all 2,064 structures)", gas=h, value=d, reference=0.0, unit="max abs difference, " + unit)); print(h, k, "max abs difference", d)
S = {(r["gas"], r["route"]): r for r in csv.DictReader(open(R.TAB / "c_summary.csv"))}; PM = {}
for g in L.GASES:
    t1 = time.time(); pred, Zw = L.second_stage(g, SP); rf = L.reference(g); st = rf["routes"]["kn3_geow"]
    dl = max(float(np.abs(pred[m] - st[m]).max()) if len(pred[m]) == len(st[m]) else np.inf for m in rf["test"])
    rws, rel = L.per_mof(g, pred); s = L.summary(rws); rs, rels = L.per_mof(g, st); ss = L.summary(rs); PM[g] = dict(rows=rws, rel=rel, pred=pred)
    rows.append(dict(check="second stage, ln Pi of the 201 test MOFs against routes_%s.pkl" % g, gas=g, value=dl, reference=0.0, unit="max abs difference"))
    for key in ("rmsre_median", "rmsre_lo", "rmsre_hi", "rmsre_p90"):
        rows.append(dict(check="kn3_geow " + key + ", recomputed from the retrained models", gas=g, value=s[key], reference=float(S[(g, "kn3_geow")][key]), unit="%"))
        rows.append(dict(check="kn3_geow " + key + ", recomputed from the stored ln Pi", gas=g, value=ss[key], reference=float(S[(g, "kn3_geow")][key]), unit="%"))
    print(g, "retrained median %.4f [%.2f, %.2f] p90 %.2f | stored ln Pi %.4f | c_summary %.4f | max abs diff ln Pi %.3g | %.0f s" % (s["rmsre_median"], s["rmsre_lo"], s["rmsre_hi"], s["rmsre_p90"], ss["rmsre_median"], float(S[(g, "kn3_geow")]["rmsre_median"]), dl, time.time() - t1))
    assert abs(s["rmsre_median"] - float(S[(g, "kn3_geow")]["rmsre_median"])) < 0.01, "median of the stored route not reproduced"
# first stage on the test set against tables/c_sat_models_test.csv
T = {r["gas"]: r for r in csv.DictReader(open(R.TAB / "c_sat_models_test.csv"))}
for g in L.GASES:
    e = L.first_stage_errors(g, SP); rows.append(dict(check="first stage, median |U_sat error| on the test set (c_sat_models_test.csv)", gas=g, value=e["usat_abs_err_median_K"], reference=float(T[g]["usat_abs_err_median_K"]), unit="K"))
    rows.append(dict(check="first stage, median ratio of predicted to simulated N_max on the test set (c_sat_models_test.csv)", gas=g, value=e["nmax_ratio_median"], reference=float(T[g]["ratio_median"]), unit="-"))
for r in rows: r["abs_difference"] = abs(r["value"] - r["reference"])
L.dump("d1_reproduction.csv", rows)
keep = {k: SP[k] for k in ("ids", "NH", "UH", "NIS", "NTR", "geo", "lnMc", "lnVp", "lnVg", "split", "grp", "itr", "lnN", "us", "uw", "fold")}
pickle.dump(dict(SP=keep, PM=PM), open("stage_stored.pkl", "wb")); print("total %.0f s" % (time.time() - t0))
