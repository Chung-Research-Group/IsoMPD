"""D2 (nested), D3 (no chain), D4 (noise floor: stored variant retrained with the rows of the training set permuted).
Usage: python3 d234_variants.py A   -> nested (inner seeds 11, 12, 13) and nochain            -> d234_A.csv, d234_A.pkl
       python3 d234_variants.py B   -> stored variant, permutations with seeds 1 to 5         -> d234_B.csv, d234_B.pkl   (seeds 1 to 3: the three retrainings of D4)
       python3 d234_variants.py C   -> stored variant with other design-neutral changes       -> d234_C.csv, d234_C.pkl   (additional; fp1 to fp3: algebraically identical
                                       arithmetic with another order of the floating-point operations; outer8 to outer10: other seed of the five outer folds of the first stage)
Each row: one variant and gas, test set (201 MOFs, 172 parent groups), 298 K."""
import sys, time, pickle, numpy as np
import dlib as L
part = sys.argv[1]; t0 = time.time(); ST = pickle.load(open("stage_stored.pkl", "rb")); SP0 = ST["SP"]; PM0 = ST["PM"]
CFG = {"A": [("nested", None, 11), ("nested", None, 12), ("nested", None, 13), ("nochain", None, None)],
       "B": [("stored", s, None) for s in range(1, 6)], "C": [("stored", None, None, dict(fp=1)), ("stored", None, None, dict(fp=2)), ("stored", None, None, dict(fp=3)), ("stored", None, None, dict(outer_seed=8)), ("stored", None, None, dict(outer_seed=9)), ("stored", None, None, dict(outer_seed=10))]}[part]
rows = []; keep = {}
def usat_paired(g, SP):
    """Median over the parent groups of the group mean of |U_sat error of the variant| - |U_sat error of the stored model| (K), test MOFs with a defined U_sat."""
    rf = L.reference(g); idx = {m: i for i, m in enumerate(SP["ids"])}; rr = []
    for m in rf["test"]:
        us = rf["ref"][m]["us"]
        if np.isfinite(us): rr.append(dict(group=rf["ref"][m]["group"], d=abs(SP["UH"][g][idx[m]] - us) - abs(SP0["UH"][g][idx[m]] - us)))
    d = L.gagg(rr, "d"); lo, hi = L.boot(d); return float(np.median(d)), lo, hi
def train_diag(g, SP):
    """Training rows (1,470): median |ln N_max error| of the nhat column on which mU of the whole training set was trained (NTR), of the in-sample nhat (NIS), and of the
    out-of-fold nhat that the second stage receives (NH); median |U_sat error| of the out-of-fold U_sat that the second stage receives (K)."""
    itr = np.sort(SP["itr"]); lnN = SP["lnN"][g]; us = SP["us"][g][itr]; ok = np.isfinite(us)
    return dict(train_absln_nhat_seen_by_mU=float(np.median(np.abs(SP["NTR"][g][itr] - lnN[itr]))), train_absln_nhat_in_sample=float(np.median(np.abs(SP["NIS"][g][itr] - lnN[itr]))),
                train_absln_nhat_out_of_fold=float(np.median(np.abs(SP["NH"][g][itr] - lnN[itr]))), train_usat_abs_err_oof_median_K=float(np.median(np.abs(SP["UH"][g][itr][ok] - us[ok]))))
def one(variant, perm_seed, inner_seed, SP, label, fp=0):
    for g in L.GASES:
        pred, Zw = L.second_stage(g, SP, itr=None if perm_seed is None else SP["itr"], fp=fp); rws, rel = L.per_mof(g, pred); s = L.summary(rws); p = L.paired(rws, PM0[g]["rows"]); lo_, hi_ = L.pressure_split(rel)
        e = L.first_stage_errors(g, SP); ud = usat_paired(g, SP); keep[(label, g)] = dict(rows=rws, rel=rel)
        r = dict(variant=label, first_stage=variant, perm_seed=perm_seed, inner_seed=inner_seed, gas=g, **s, paired_diff_to_stored=p["diff"], paired_lo=p["lo"], paired_hi=p["hi"], variant_better_pct=p["first_better_pct"],
                 nmax_abs_rel_err_median_pct=e["nmax_abs_rel_err_median_pct"], nmax_abs_ln_ratio_median=e["nmax_abs_ln_ratio_median"], usat_abs_err_median_K=e["usat_abs_err_median_K"], n_usat=e["n_usat"],
                 usat_abs_err_paired_diff_K=ud[0], usat_abs_err_paired_lo_K=ud[1], usat_abs_err_paired_hi_K=ud[2], abs_err_pct_below_1bar=lo_, abs_err_pct_from_10bar=hi_,
                 max_abs_dNH_all=float(np.abs(SP["NH"][g] - SP0["NH"][g]).max()), max_abs_dUH_all_K=float(np.abs(SP["UH"][g] - SP0["UH"][g]).max()), **train_diag(g, SP), n_fits_first_stage=SP["nfit"])
        rows.append(r); print("%-16s %-3s median %.3f [%.2f, %.2f] p90 %.2f | paired to stored %+.3f [%+.3f, %+.3f] | N_max %.2f%% U_sat %.1f K (paired %+.1f [%+.1f, %+.1f]) | <1 bar %.2f, >=10 bar %.2f | %.0f s" % (
            label, g, s["rmsre_median"], s["rmsre_lo"], s["rmsre_hi"], s["rmsre_p90"], p["diff"], p["lo"], p["hi"], e["nmax_abs_rel_err_median_pct"], e["usat_abs_err_median_K"], *ud, lo_, hi_, time.time() - t0)); sys.stdout.flush()
if part == "A":   # the stored variant from the reproduced first stage, as the reference row
    SPs = dict(SP0); SPs["nfit"] = 36; one("stored", None, None, SPs, "stored")
if part == "C":   # the default path of the library must still be the stored model
    SPc = L.first_stage("stored"); assert all(np.array_equal(SPc[k][h], SP0[k][h]) for k in ("NH", "UH") for h in L.GASES); print("default path: NH and UH identical to the stored first stage")
for cfg in CFG:
    variant, perm_seed, inner_seed = cfg[:3]; kw = cfg[3] if len(cfg) > 3 else {}
    label = variant + ("" if perm_seed is None else "_perm%d" % perm_seed) + ("" if inner_seed in (None, 11) else "_inner%d" % inner_seed) + ("_fp%d" % kw["fp"] if "fp" in kw else "") + ("_outer%d" % kw["outer_seed"] if "outer_seed" in kw else "")
    SP = L.first_stage(variant, perm_seed=perm_seed, **({} if inner_seed is None else dict(inner_seed=inner_seed)), **kw)
    if perm_seed is not None: assert sorted(SP["itr"].tolist()) == sorted(SP0["itr"].tolist()) and all(SP["fold"][i] == SP0["fold"][i] for i in SP["itr"].tolist()), "folds changed"
    one(variant, perm_seed, inner_seed, SP, label, fp=kw.get("fp", 0))
L.dump("d234_%s.csv" % part, rows); pickle.dump(keep, open("d234_%s.pkl" % part, "wb")); print("total %.0f s" % (time.time() - t0))
