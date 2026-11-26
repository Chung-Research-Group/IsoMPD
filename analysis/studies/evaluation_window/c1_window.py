"""C1: RMSRE of the isotherms of the test MOFs on (a) the full evaluation window, (b) the pressures at which the reweighted reference MPD holds less than
1% of its probability in its largest macrostate, (c) the pressures at which this holds for the reference and for the predicted MPD.
Writes c1_window.csv, c1_fixed_set.csv, c1_by_mof.csv, c1_sensitivity.csv, c1_affected.csv in calc_C. Usage: OMP_NUM_THREADS=1 python3 -B c1_window.py"""
import csv, numpy as np
from lib_c import *
TS = (250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0); NP = int(EV.sum()); assert NP == 47
old = {(r["gas"], float(r["T"])): r for r in csv.DictReader(open(R.TAB / "c_temp_range.csv"))}
rows, fixed, bymof, sens, affected = [], [], [], [], []; worst = 0.0
for g in R.GASES:
    d = load(g); grp = np.array(d["grp"]); nm = len(grp); assert nm == 201 and len(set(grp)) == 165
    I = {T: isotherms(g, T) for T in TS}                                              # qref, edge_ref, q[route], edge[route] on the 100 pressures
    REL = {T: {r: relerr(I[T][2][r], I[T][0])[:, EV] for r in ROUTES} for T in TS}    # relative errors on the 47 pressures
    MB = {T: I[T][1][:, EV] < EDGE for T in TS}                                       # filter (b): reference
    for T in TS: assert all(np.all(np.diff(x.astype(int)) <= 0) for x in MB[T])       # the kept pressures form one range that starts at the lowest pressure
    full = np.ones((nm, NP), bool)
    def stats(T, r, mask, name, extra=None):
        """Row of c1_window.csv for one filter: mask over (MOF, pressure); MOFs with fewer than MINP pressures are dropped."""
        cnt = mask.sum(axis=1); keep = cnt >= MINP; v = rms(REL[T][r], mask); a = rms(REL[T][r], full)
        med, lo, hi, ng = summary(v[keep], grp[keep]); ma, la, ha, _ = summary(a[keep], grp[keep]); dv = gmeans((v - a)[keep], grp[keep]); dl, dh = boot(dv)
        pmax = np.array([PW[mask[k]].max() for k in np.where(keep)[0]])
        row = dict(gas=g, T_K=T, route=r, filter=name, n_mof=int(keep.sum()), n_group=ng, n_mof_all47=int((cnt == NP).sum()), frac_points_pass=float(mask.mean()), frac_points_used=float(mask[keep].sum() / mask.size),
                   pmax_kept_median_bar=float(np.median(pmax)), pmax_kept_p10_bar=float(np.quantile(pmax, 0.1)), rmsre_median=med, rmsre_lo=lo, rmsre_hi=hi,
                   rmsre_fullwindow_same_mofs_median=ma, rmsre_fullwindow_same_mofs_lo=la, rmsre_fullwindow_same_mofs_hi=ha, paired_diff_median=float(np.median(dv)), paired_diff_lo=dl, paired_diff_hi=dh)
        if extra: row.update(extra)
        return row, v, keep
    # fixed sets: (1) MOFs that keep all 47 pressures at 250 K; (2) per MOF the pressures that pass (b) at all nine temperatures
    S250 = MB[250.0].sum(axis=1) == NP; MALL = np.all([MB[T] for T in TS], axis=0); nested = all(np.all(MB[T2] >= MB[T1]) for T1, T2 in zip(TS[:-1], TS[1:]))
    print(g, "MOFs with all 47 pressures at 250 K:", int(S250.sum()), "in", len(set(grp[S250])), "groups; kept pressures nested in temperature:", nested,
          "| points that pass at 250 K but not at a higher temperature:", int((MB[250.0] & ~MALL).sum()))
    for T in TS:
        for r in ROUTES:
            MC = MB[T] & (I[T][3][r][:, EV] < EDGE)
            ra, va, _ = stats(T, r, full, "a"); rb, vb, kb = stats(T, r, MB[T], "b"); rc, vc, kc = stats(T, r, MC, "c"); rows += [ra, rb, rc]
            worst = max(worst, abs(ra["rmsre_median"] - float(old[(g, T)][r + "_median"])))
            for k, m in enumerate(d["test"]):
                bymof.append(dict(gas=g, T_K=T, route=r, mof=m, group=grp[k], n_pass_b=int(MB[T][k].sum()), n_pass_c=int(MC[k].sum()), rmsre_a=va[k], rmsre_b=vb[k] if kb[k] else "", rmsre_c=vc[k] if kc[k] else "",
                                  edge_ref_100bar=float(I[T][1][k, -1]), edge_pred_100bar=float(I[T][3][r][k, -1])))
            # MOFs that lose at least one pressure by filter (b) and keep at least MINP: full window, kept pressures, and dropped pressures
            cb = MB[T].sum(axis=1); aff = kb & (cb < NP)
            if aff.sum() >= 5:
                vd = rms(REL[T][r], ~MB[T]); m1, l1, h1, ng = summary(va[aff], grp[aff]); m2, l2, h2, _ = summary(vb[aff], grp[aff]); m3, l3, h3, _ = summary(vd[aff], grp[aff]); dv = gmeans((vb - va)[aff], grp[aff]); dl, dh = boot(dv)
                rv = gmeans((vb / va)[aff], grp[aff]); rl, rh = boot(rv)
                affected.append(dict(gas=g, T_K=T, route=r, n_mof_affected=int(aff.sum()), n_group_affected=ng, dropped_pressures_median=float(np.median(NP - cb[aff])), rmsre_a_median=m1, rmsre_a_lo=l1, rmsre_a_hi=h1,
                                     rmsre_b_median=m2, rmsre_b_lo=l2, rmsre_b_hi=h2, rmsre_dropped_pressures_median=m3, rmsre_dropped_pressures_lo=l3, rmsre_dropped_pressures_hi=h3,
                                     diff_b_minus_a_median=float(np.median(dv)), diff_lo=dl, diff_hi=dh, ratio_b_over_a_median=float(np.median(rv)), ratio_lo=rl, ratio_hi=rh,
                                     bound_ratio_median=float(np.median(gmeans(np.sqrt(NP / cb[aff]), grp[aff])))))
            # fixed set of MOFs: all 47 pressures kept at 250 K
            for name, sel in (("all47_at_250K", S250), ("not_all47_at_250K", ~S250)):
                mk = MB[T] & sel[:, None]; cnt = mk.sum(axis=1); keep = cnt >= MINP; v = rms(REL[T][r], mk); med, lo, hi, ng = summary(v[keep], grp[keep])
                a = rms(REL[T][r], full); ma, la, ha, nga = summary(a[sel], grp[sel])
                fixed.append(dict(gas=g, T_K=T, route=r, set=name, n_mof_set=int(sel.sum()), n_group_set=nga, n_mof_b=int(keep.sum()), n_group_b=ng, frac_points_pass_b=float(MB[T][sel].mean()),
                                  rmsre_b_median=med, rmsre_b_lo=lo, rmsre_b_hi=hi, rmsre_a_median=ma, rmsre_a_lo=la, rmsre_a_hi=ha))
            # fixed set of MOF-pressure points: pass (b) at all nine temperatures
            cnt = MALL.sum(axis=1); keep = cnt >= MINP; v = rms(REL[T][r], MALL); med, lo, hi, ng = summary(v[keep], grp[keep]); a = rms(REL[T][r], full); ma, la, ha, nga = summary(a[keep], grp[keep])
            fixed.append(dict(gas=g, T_K=T, route=r, set="fixed_points_all_T", n_mof_set=int(keep.sum()), n_group_set=nga, n_mof_b=int(keep.sum()), n_group_b=ng, frac_points_pass_b=float(MALL[keep].sum() / MALL.size),
                              rmsre_b_median=med, rmsre_b_lo=lo, rmsre_b_hi=hi, rmsre_a_median=ma, rmsre_a_lo=la, rmsre_a_hi=ha))
            # sensitivity: thresholds of 0.1% and 10% and a minimum of 20 pressures (filter b)
            for thr, minp in ((0.001, 10), (0.1, 10), (0.01, 20), (0.01, 1)):
                mk = I[T][1][:, EV] < thr; keep = mk.sum(axis=1) >= minp; v = rms(REL[T][r], mk); med, lo, hi, ng = summary(v[keep], grp[keep])
                sens.append(dict(gas=g, T_K=T, route=r, threshold=thr, min_pressures=minp, n_mof=int(keep.sum()), n_group=ng, frac_points_pass=float(mk.mean()), rmsre_b_median=med, rmsre_b_lo=lo, rmsre_b_hi=hi))
        print(g, T, " | ".join("%s a %.2f b %.2f c %.2f" % (r, *[x["rmsre_median"] for x in rows if x["gas"] == g and x["T_K"] == T and x["route"] == r]) for r in ROUTES),
              "| b: %d MOFs, %.1f%% of points" % (rows[-2]["n_mof"], 100 * rows[-2]["frac_points_pass"]), flush=True)
print("largest |difference| of the medians of (a) to tables/c_temp_range.csv: %.3g" % worst); assert worst < 1e-9
dump("c1_window.csv", rows); dump("c1_fixed_set.csv", fixed); dump("c1_by_mof.csv", bymof); dump("c1_sensitivity.csv", sens); dump("c1_affected.csv", affected)
