"""Extra analyses for the v14 Supporting Information. Reads the v14 data tree, the raw deliveries and the benchmark files;
writes si_*.csv into tables/. No file of the main analysis is changed."""
import csv, json, sys, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/x/v14"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, load_c as lc, kcurve_model as km, mpdlib as ml
from reassemble import assemble
from metrics_c_const import EXCL
TAB = R.TAB; GASES = R.GASES
BEN = {"UiO66": "2014[Zr][fcu]3[ASR]3", "ZIF9": "2015[Co][sod]3[ASR]1", "ZIF20": "2007[Zn][lta]3[ASR]1", "MFU5": "2010[Cu][nan]3[ASR]17"}
GDIR = {"CO2": "CO2", "CH4": "methane", "N2": "N2"}
BENCH = Path("/home/claude/repo_data/data/gcmc_validation"); OLD = Path("/home/claude/repo_data/data/ml_package/data")
P = np.geomspace(1e-5, 100, 100); EV = P >= 0.05 * (1 - 1e-9)
def dump(name, rows):
    with open(TAB / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("wrote", name, len(rows))
q = np.quantile
B = {g: R.build(g) for g in GASES}; S = {g: lc.sampled(g) for g in GASES}; W = {g: lc.widom(g) for g in GASES}
# Version 89: the inputs K(0) and U_W of the models come from the Widom insertions of 10,000 cycles (routes.build). The analyses of this file concern the reference MPDs, whose first step
# uses the insertions of 100,000 cycles. k0, uw, and rel are therefore set to the values of the long insertions here; the values of the short insertions are kept as k0_short, uw_short, rel_short.
for g in GASES:
    Wz = np.load(f"/home/claude/repo_v48/data/ml_package/data/widom_{g}.npz", allow_pickle=True); zid = [str(x) for x in Wz["mof_ids"]]
    for key, src in (("k0", "lnK0"), ("uw", "energy_K"), ("rel", "rel_err")):
        B[g][key + "_short"] = B[g][key]; B[g][key] = dict(zip(zid, (float(x) for x in Wz[src + "_100k"]))); assert set(B[g][key]) >= set(B[g]["ids"]) and set(B[g][key + "_short"]) >= set(B[g]["ids"])
WS = {r["coreid"]: float(r["core_hours"]) for r in csv.DictReader(open("/home/claude/x/v87/widom_in/run_core_hours.csv"))}      # short insertions: one simulation for the three gases
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))   # version 49: corrected GCMC of N2 in ZIF-9 at 298 K
fac = {(p["MOF"], p["gas"]): p["factor_mmolg_per_N"] for p in comp["provenance"] if p["method"] == "full_dN1"}
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
def full_run(mof, g):
    rows = list(csv.DictReader(open(BENCH / f"reconstructed_MPDS/{mof}/{GDIR[g]}/full_dN1/MPD_and_energy.csv")))
    return np.array([int(r["N"]) for r in rows]), np.array([float(r["P_up"]) for r in rows]), np.array([float(r["P_down"]) for r in rows])
rmsre = lambda x, ref: 100 * np.sqrt(np.mean(((x - ref) / np.maximum(ref, max(1e-8, 1e-6 * ref.max()))) ** 2))

# ---------------------------------------------------------------- A. Widom statistics
rows = []
for g in GASES:
    b = B[g]; ids = b["ids"]; rel = np.array([W[g][m]["err"] / W[g][m]["KH"] for m in ids]); U = np.array([W[g][m]["U"] for m in ids]); cpu = np.array([W[g][m]["cpu"] for m in ids]) / 3600
    k0 = np.array([b["k0"][m] for m in ids]); assert np.allclose(k0, [np.log(W[g][m]["KH"] * lc.P0_PA * b["Mc"][m]) for m in ids])
    rows.append(dict(gas=g, n=len(ids), cycles=sorted(set(W[g][m]["cycles"] for m in ids))[0], n_cycle_values=len(set(W[g][m]["cycles"] for m in ids)), rel_median_pct=100 * np.median(rel), rel_p90_pct=100 * q(rel, .9),
                     rel_max_pct=100 * rel.max(), n_gt5=int((rel > .05).sum()), n_gt10=int((rel > .1).sum()), n_gt30=int((rel > .3).sum()), cpu_mean_h=cpu.mean(), cpu_median_h=np.median(cpu), U_median=np.median(U), U_p5=q(U, .05), U_p95=q(U, .95),
                     n_pos_U=int((U > 0).sum()), lnK0_median=np.median(k0), lnK0_p5=q(k0, .05), lnK0_p95=q(k0, .95)))
dump("si_widom_stats.csv", rows)
rows = []
for g in GASES:
    b = B[g]; ids = b["ids"]; rel = np.array([b["rel_short"][m] for m in ids]); U = np.array([b["uw_short"][m] for m in ids]); cpu = np.array([WS[m] for m in ids]); k0 = np.array([b["k0_short"][m] for m in ids]); kl = np.array([b["k0"][m] for m in ids])
    ul = np.array([b["uw"][m] for m in ids]); d = np.abs(k0 - kl)
    rows.append(dict(gas=g, n=len(ids), cycles=10000, rel_median_pct=100 * np.median(rel), rel_p90_pct=100 * q(rel, .9), rel_max_pct=100 * rel.max(), n_gt5=int((rel > .05).sum()), n_gt10=int((rel > .1).sum()), n_gt30=int((rel > .3).sum()),
                     cpu_mean_h=cpu.mean(), cpu_median_h=np.median(cpu), cpu_p90_h=q(cpu, .9), cpu_max_h=cpu.max(), cpu_total_h=cpu.sum(), U_median=np.median(U), n_pos_U=int((U > 0).sum()), lnK0_median=np.median(k0),
                     dlnK0_median_abs=np.median(d), dlnK0_p90_abs=q(d, .9), dlnK0_max_abs=d.max(), n_dlnK0_gt01=int((d > 0.1).sum()), n_dlnK0_gt05=int((d > 0.5).sum()), dU_median_abs=np.median(np.abs(U - ul))))
dump("si_widom_stats_short.csv", rows)

# ---------------------------------------------------------------- B. Widom K(0) and energy against the first TMMC node
rows = []; bymof = []
for g in GASES:
    b = B[g]; dh, de, rel, fk, du = [], [], [], [], []
    for m in b["ids"]:
        s = S[g][m]; N, pu, pd = s["N"], s["pu"], s["pd"]; pos = N > 0
        if pos.sum() < 2 or pd[pos][0] <= 0 or pu[pos][0] <= 0: continue
        k1, k2 = N[pos][0], N[pos][1]; lg1 = np.log((k1 + 1) * 2 * pu[pos][0]); lg2 = np.log((k2 + 1) * 2 * pu[pos][1]); lgm = lg1 - (lg2 - lg1) / (k2 - k1)
        dh.append(b["k0"][m] - (lg1 - np.log(2 * pd[pos][0]))); de.append(b["k0"][m] - (lgm - np.log(2 * pd[pos][0]))); rel.append(b["rel"][m]); fk.append(k1)
        u = (s["e"][pos][0] - s["e"][0]) / k1 if N[0] == 0 else np.nan; du.append((b["uw"][m], u))
        bymof.append(dict(gas=g, mof=m, first_k=int(k1), widom_rel=b["rel"][m], d_held=dh[-1], d_ext=de[-1], U_widom=b["uw"][m], U_tmmc=u))
    dh, de, rel, fk, du = map(np.array, (dh, de, rel, fk, du)); good = rel < 0.05; ok = good & np.isfinite(du[:, 1])
    rows.append(dict(gas=g, n=len(de), n_first1=int((fk == 1).sum()), n_first4=int((fk == 4).sum()), held_median=np.median(dh), ext_median=np.median(de), ext_q25=q(de, .25), ext_q75=q(de, .75), ext_p5=q(de, .05), ext_p95=q(de, .95),
                     good_n=int(good.sum()), good_median=np.median(de[good]), n_absgt1=int((np.abs(de) > 1).sum()), n_abs_gt_0p2=int((np.abs(de) > 0.2).sum()),
                     U_n=int(ok.sum()), U_corr=np.corrcoef(du[ok, 0], du[ok, 1])[0, 1], U_diff_median=np.median(du[ok, 1] - du[ok, 0]), U_ratio_median=np.median(du[ok, 1] / du[ok, 0])))
dump("si_k0_tmmc.csv", rows); dump("si_k0_tmmc_by_mof.csv", bymof)

# ---------------------------------------------------------------- C. benchmark structures: K(0) from Widom, from the Henry regime of GCMC, and from the fully sampled runs
rows = []
for mof, cid in BEN.items():
    for g in GASES:
        c = curves[(mof, g, 298)]; f = fac[(mof, g)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); eg = np.array(c["GCMC_reported_error_mmolg"]); ncell = qg / f
        sel = (ncell < 0.1) & (qg > 0) & (eg > 0) & (eg / np.maximum(qg, 1e-30) < 0.35); b = B[g]
        N, pu, pd = full_run(mof, g); k0t = pu[0] / (2 * pd[1])
        r = dict(MOF=mof, gas=g, Nmax=b["n"][cid] - 1, Nmax_full=int(N.max()), K0_widom=np.exp(b["k0"][cid]), widom_rel_pct=100 * b["rel"][cid], K0_tmmc_full=k0t, ln_tmmc_over_widom=np.log(k0t) - b["k0"][cid],
                 K0_gcmc="", gcmc_points=int(sel.sum()), gcmc_rel_pct="", ln_widom_over_gcmc="", U_widom=b["uw"][cid])
        if sel.sum():
            sl = qg[sel] / Pg[sel]; ws = (Pg[sel] / eg[sel]) ** 2; slope = np.sum(ws * sl) / np.sum(ws); k0g = slope * 0.1 / f
            r.update(K0_gcmc=k0g, gcmc_rel_pct=100 / np.sqrt(np.sum(ws)) / slope, ln_widom_over_gcmc=b["k0"][cid] - np.log(k0g))
        rows.append(r)
dump("si_k0_bench.csv", rows)

# ---------------------------------------------------------------- D. released database against the reassembled MPDs (all 2,095 structures per gas)
rows = []
for g in GASES:
    b = B[g]; lo = np.load(OLD / g / "mpd_values.npz")["lnpi"]; mo = np.load(OLD / g / "mpd_masks.npz")["valid_mask"]; eo = np.load(OLD / f"reweighting_energy_{g}.npz")["energy_K"]
    oid = [r["mof_id"] for r in csv.DictReader(open(OLD / g / "mof_ids.csv"))]; oi = {m: k for k, m in enumerate(oid)}; assert set(b["ids"]) <= set(oid)   # the released arrays still hold the structures with Br
    step, formula, r01, win, e318, e278, fstep4 = [], [], [], [], [], [], []
    for m in b["ids"]:
        i = oi[m]; n = b["n"][m]; assert int(mo[i].sum()) == n; l0, e0, _ = b["ref"][m]; lr = R.norm(lo[i, :n].astype(float)); er = eo[i, :n] - eo[i, 0]
        step.append((lr[1] - lr[0]) - b["k0"][m]); s = S[g][m]; pos = s["N"] > 0
        if s["N"][0] == 0 and pos.sum() and s["N"][pos][0] == 4 and s["pd"][pos][0] > 0 and s["pu"][0] > 0:
            formula.append((lr[1] - lr[0]) - np.log(8 * s["pu"][0] / s["pd"][pos][0])); fstep4.append((lr[1] - lr[0]) - b["k0"][m])
        qn = R.loading(l0, e0, 298.0, P); qr = R.loading(lr, er, 298.0, P); fl = max(1e-8, 1e-6 * qn.max())
        win.append(100 * np.sqrt(np.mean((((qr - qn) / np.maximum(qn, fl))[EV]) ** 2))); j = int(np.argmin(np.abs(P - 0.1))); r01.append(R.loading(lr, er, 298.0, [0.1])[0] / R.loading(l0, e0, 298.0, [0.1])[0])
        for T, acc in ((318.0, e318), (278.0, e278)):
            qa = R.loading(l0, e0, T, P); qb = R.loading(l0, er, T, P); acc.append(100 * np.sqrt(np.mean((((qb - qa) / np.maximum(qa, fl))[EV]) ** 2)))
    step, formula, r01, win, e318, e278 = map(np.array, (step, formula, r01, win, e318, e278))
    rows.append(dict(gas=g, n=len(step), step_ratio_median=np.exp(np.median(step)), step_ratio_q25=np.exp(q(step, .25)), step_ratio_q75=np.exp(q(step, .75)), n_formula=len(formula), formula_max_abs=np.abs(formula).max(),
                     formula_frac_within_1e3=np.mean(np.abs(formula) < 1e-3), q01_ratio_median=np.median(r01), q01_ratio_q25=q(r01, .25), q01_ratio_q75=q(r01, .75), window_median=np.median(win), window_p90=q(win, .9),
                     energy318_median=np.median(e318), energy318_p90=q(e318, .9), energy278_median=np.median(e278), energy278_p90=q(e278, .9)))
dump("si_released.csv", rows)
dump("si_dropped.csv", [dict(gas=a, coreid=m, N=n, energy_variance_K2=v) for a, m, n, v in lc.DROPPED][:2])
NR = list(csv.DictReader(open("/home/claude/x/v14/for_thong/released_lnPi_not_reproduced.csv")))
dump("si_notrebuilt.csv", [dict(gas=g, n=sum(r["gas"] == g for r in NR), n_beyond=sum(r["gas"] == g and int(r["last_delivered_N"]) > int(r["released_Nmax"]) for r in NR),
                                n_diff_gt1=sum(r["gas"] == g and float(r["max_abs_diff_lnPi"]) > 1 for r in NR), n_diff_lt1e3=sum(r["gas"] == g and float(r["max_abs_diff_lnPi"]) < 1e-3 for r in NR),
                                min_first_from_end=min(int(r["released_Nmax"]) - int(r["first_step_that_differs"].split(" to ")[1]) for r in NR if r["gas"] == g),
                                max_first_from_end=max(int(r["released_Nmax"]) - int(r["first_step_that_differs"].split(" to ")[1]) for r in NR if r["gas"] == g)) for g in GASES])

# ---------------------------------------------------------------- E. data set and split
rows = []
for g in GASES:
    b = B[g]; n = np.array([b["n"][m] for m in b["ids"]]); Nm = n - 1; ns = np.array([len(S[g][m]["N"]) for m in b["ids"]]); sp = np.array([str(x) for x in b["split"]])
    rows.append(dict(gas=g, n_mof=len(n), macrostates_all=int(n.sum()), sampled_states=int(ns.sum()) + sum(1 for d in lc.DROPPED[:2] if d[0] == g), planned_every4=int((Nm // 4 + 1).sum()), Nmax_median=np.median(Nm), Nmax_min=int(Nm.min()), Nmax_max=int(Nm.max()),
                     n_Nmax4=int((Nm == 4).sum()), n_full_low=int(sum(1 for m in b["ids"] if len(S[g][m]["N"]) > 1 and S[g][m]["N"][1] == 1)), n_train=int((sp == "train").sum()), n_val=int((sp == "validation").sum()), n_test=int((sp == "test").sum()),
                     g_train=len(set(b["grp"][m] for m, s in zip(b["ids"], sp) if s == "train")), g_val=len(set(b["grp"][m] for m, s in zip(b["ids"], sp) if s == "validation")), g_test=len(set(b["grp"][m] for m, s in zip(b["ids"], sp) if s == "test")),
                     g_all=len(set(b["grp"].values())), n_test_used=len([m for m in b["test"] if m not in EXCL]), g_test_used=len(set(b["grp"][m] for m in b["test"] if m not in EXCL)),
                     n_single_groups_test=sum(1 for v in collections.Counter(b["grp"][m] for m in b["test"] if m not in EXCL).values() if v == 1)))
dump("si_dataset.csv", rows)

# ---------------------------------------------------------------- F. sensitivity of the test-set errors to the pressure window
WIN = {"0.05-100": EV, "0.01-100": P >= 0.01 * (1 - 1e-9), "0.1-10": (P >= 0.1 * (1 - 1e-9)) & (P <= 10 * (1 + 1e-9)), "1e-5-100": np.ones(len(P), bool)}
rows = []; KZ = np.load(TAB / "kcurve_nodes.npz", allow_pickle=True)
for g in GASES:
    b = B[g]; test = [m for m in b["test"] if m not in EXCL]; kid = {str(m): j for j, m in enumerate(KZ[f"{g}|ids"])}
    preds = dict(b["routes"]); preds["representation"] = {m: (km.lnpi_from_nodes(KZ[f"{g}|true"][kid[m]], b["n"][m]), b["ref"][m][1]) for m in test}
    for name, d in preds.items():
        acc = {k: collections.defaultdict(list) for k in WIN}
        for m in test:
            l0, e0, _ = b["ref"][m]; q0 = R.loading(l0, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max()); l, e = d[m]; qq = R.loading(R.norm(np.asarray(l, float)), e, 298.0, P)
            for k, w in WIN.items(): acc[k][b["grp"][m]].append(100 * np.sqrt(np.mean((((qq - q0) / np.maximum(q0, fl))[w]) ** 2)))
        rows.append(dict(gas=g, route=name, **{k: np.median([np.mean(v) for v in acc[k].values()]) for k in WIN}, **{"n_" + k: int(w.sum()) for k, w in WIN.items()}))
dump("si_window.csv", rows)

# ---------------------------------------------------------------- G. sampling interval, tested on the fully sampled benchmark runs (298 K, Widom K(0))
rows = []; tv = lambda a, b_: 0.5 * np.abs(np.exp(a) - np.exp(b_)).sum()
for mof, cid in BEN.items():
    for g in GASES:
        N, pu, pd = full_run(mof, g); n = len(N); k0 = B[g]["k0"][cid]; e = np.zeros(n); lf, lnKf = assemble(N, pu, pd, n, k0); qf = R.loading(lf, e, 298.0, P)
        c = curves[(mof, g, 298)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); w = (Pg >= 0.05) & (qg > 0); f = fac[(mof, g)]
        for k in (1, 2, 4, 6, 8):
            s = N % k == 0; l, _ = assemble(N[s], pu[s], pd[s], n, k0); qq = R.loading(l, e, 298.0, P)
            rows.append(dict(MOF=mof, gas=g, Nmax=n - 1, interval=k, n_runs=int(s.sum()), tv=tv(l, lf), rmsre_vs_full=rmsre(qq[EV], qf[EV]) if k > 1 else 0.0,
                             rmsre_vs_gcmc=100 * np.sqrt(np.mean(((R.loading(l, e, 298.0, Pg)[w] * f - qg[w]) / qg[w]) ** 2)), n_gcmc=int(w.sum())))
dump("si_interval.csv", rows)
tot = {k: sum(int((np.array([B[g]["n"][m] for m in B[g]["ids"]]) - 1) // k + 1).sum() if False else int((((np.array([B[g]["n"][m] for m in B[g]["ids"]]) - 1) // k) + 1).sum()) for g in GASES) for k in (1, 2, 4, 6, 8)}
dump("si_interval_counts.csv", [dict(interval=k, simulations=v, reduction_pct=100 * (1 - v / tot[1])) for k, v in tot.items()])

# ---------------------------------------------------------------- H. MFU-5 / CO2
g = "CO2"; cid = BEN["MFU5"]; b = B[g]; s = S[g][cid]; n = b["n"][cid]; e = b["ref"][cid][1]
def tmmc_k0(s, extrap=True):
    N, pu, pd = s["N"], s["pu"], s["pd"]; pos = N > 0; k1, k2 = N[pos][0], N[pos][1]
    lg1 = np.log((k1 + 1) * 2 * pu[pos][0]); lg2 = np.log((k2 + 1) * 2 * pu[pos][1]); return (lg1 - (lg2 - lg1) / (k2 - k1) if extrap else lg1) - np.log(2 * pd[pos][0])
Nf, puf, pdf = full_run("MFU5", g); lnKfull = [np.log((m + 1) * puf[m] / pdf[m + 1]) for m in range(1, 9)]
rows = []
for lab, k0 in (("Widom", b["k0"][cid]), ("TMMC, g held", None), ("TMMC, g extrapolated", tmmc_k0(s, True))):
    l, _ = assemble(s["N"], s["pu"], s["pd"], n, k0); r = dict(K0_choice=lab, lnK0=k0 if k0 is not None else tmmc_k0(s, False))
    for T in (278, 298, 318):
        c = curves[("MFU5", g, T)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); w = (Pg >= 0.05) & (qg > 0)
        r[f"rmsre_{T}"] = 100 * np.sqrt(np.mean(((R.loading(l, e, float(T), Pg)[w] * fac[("MFU5", g)] - qg[w]) / qg[w]) ** 2))
    rows.append(r)
dump("si_mfu5.csv", rows)
dump("si_mfu5_lnK.csv", [dict(N=m, lnK_full=lnKfull[m - 1]) for m in range(1, 9)] + [dict(N=0, lnK_full=np.log(puf[0] / (2 * pdf[1])))])

# ---------------------------------------------------------------- I. worked example: CH4 in UiO-66
g = "CH4"; mof = "UiO66"; cid = BEN[mof]; N, pu, pd = full_run(mof, g); n = len(N); f = fac[(mof, g)]; k0w = B[g]["k0"][cid]
ai = 2 * pu; ai[0] = pu[0]; ad = 2 * pd; K = (N[:-1] + 1) * ai[:-1] / ad[1:]; k4 = N[N % 4 == 0]; kk = k4[k4 > 0]
lg = np.interp(N, kk, np.log((kk + 1) * ai[kk])); Kn = np.exp(lg[kk - 1] - np.log(ad[kk]))
lnKw = np.interp(N[:-1], np.r_[0, kk - 1], np.r_[k0w, np.log(Kn)]); lnKc = np.interp(N[:-1], kk - 1, np.log(Kn))
ail = np.interp(N, k4, ai[k4]); adl = np.interp(N, k4, ad[k4]); Kl = (N[:-1] + 1) * ail[:-1] / adl[1:]
lnpi = lambda lnK: (lambda l: l - np.logaddexp.reduce(l))(np.r_[0.0, np.cumsum(lnK - np.log(N[1:]))])
lnKfw = np.r_[k0w, np.log(K[1:])]
mp = {"full": lnpi(lnKfw), "full_tmmc0": lnpi(np.log(K)), "interp": lnpi(lnKw), "nok0": lnpi(lnKc), "linear": lnpi(np.log(Kl)), "released": ml.lnpi_released(pu, pd, k4)}
dump("si_worked.csv", [dict(N=i, sampled=int(i % 4 == 0), a_ins=ai[i], a_del=ad[i], g=(i + 1) * ai[i], K_full=K[i], K_interp=np.exp(lnKw[i]), K_nok0=np.exp(lnKc[i]), a_ins_lin=ail[i], a_del_lin=adl[i], K_lin=Kl[i]) for i in range(13)])
c = curves[(mof, g, 298)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); e0 = np.zeros(n); rows = []
for k, l in mp.items():
    qq = R.loading(l, e0, 298.0, [0.1, 1.0, 10.0]); rows.append(dict(mpd=k, N_01=qq[0], N_1=qq[1], N_10=qq[2], q_01=qq[0] * f, q_1=qq[1] * f, q_10=qq[2] * f, rmsre_window_vs_full=rmsre(R.loading(l, e0, 298.0, P)[EV], R.loading(mp["full"], e0, 298.0, P)[EV])))
rows.append(dict(mpd="gcmc", N_01=qg[list(np.round(Pg, 6)).index(0.1)] / f, N_1=qg[list(np.round(Pg, 6)).index(1.0)] / f, N_10=qg[list(np.round(Pg, 6)).index(10.0)] / f, q_01=qg[list(np.round(Pg, 6)).index(0.1)], q_1=qg[list(np.round(Pg, 6)).index(1.0)], q_10=qg[list(np.round(Pg, 6)).index(10.0)], rmsre_window_vs_full=""))
dump("si_worked_summary.csv", rows)
dump("si_worked_misc.csv", [dict(key="K0_widom", value=np.exp(k0w)), dict(key="K0_tmmc", value=K[0]), dict(key="factor", value=f), dict(key="Nmax", value=n - 1), dict(key="g4", value=5 * ai[4]), dict(key="g8", value=9 * ai[8]), dict(key="g7", value=np.exp(lg[7])),
                             dict(key="g0", value=ai[0]), dict(key="gmin14", value=min((i + 1) * ai[i] for i in range(1, 5))), dict(key="gmax14", value=max((i + 1) * ai[i] for i in range(1, 5))), dict(key="K3", value=Kn[0]), dict(key="K7", value=Kn[1]),
                             dict(key="prod_lin", value=float(np.prod(Kl[:4] / K[:4]))), dict(key="maxdev_interp_pct", value=100 * float(np.max(np.abs(np.exp(lnKw[:8]) / np.r_[np.exp(k0w), K[1:8]] - 1)))),
                             dict(key="widom_rel_pct", value=100 * B[g]["rel"][cid])] + [dict(key=f"ratio_lin_{i}", value=Kl[i] / K[i]) for i in range(4)] + [dict(key=f"ratio_adel_{i}", value=ad[i] / adl[i]) for i in range(1, 4)])
np.savez(TAB / "si_worked_arrays.npz", N=N, ai=ai, ad=ad, ail=ail, adl=adl, K=K, lnKw=lnKw, lnKc=lnKc, Kl=Kl, Pg=Pg, qg=qg, f=f, k0w=k0w, **{"lnpi_" + k: v for k, v in mp.items()})

# ---------------------------------------------------------------- J. timings
T = lc.timings(); rows = []
for g in GASES:
    ids = B[g]["ids"]
    for st, lab in (("TMMC", "TMMC"), ("saturation_GCMC", "saturation GCMC")):
        v = np.array([T[(g, st)][m] for m in ids]); rows.append(dict(gas=g, stage=lab, n=len(v), mean=v.mean(), median=np.median(v), p90=q(v, .9), max=v.max()))
    v = np.array([W[g][m]["cpu"] for m in ids]) / 3600; rows.append(dict(gas=g, stage="Widom", n=len(v), mean=v.mean(), median=np.median(v), p90=q(v, .9), max=v.max()))
v = np.array([WS[m] for m in B["CO2"]["ids"]]); rows.append(dict(gas="all", stage="Widom, 10,000 cycles", n=len(v), mean=v.mean(), median=np.median(v), p90=q(v, .9), max=v.max()))      # version 89: inputs of the models, one simulation for the three gases
dump("si_timing.csv", rows)
bench = collections.defaultdict(dict)
for r in csv.DictReader(open("/home/claude/thong_1119/a4/A4_cpu_hours.csv")):
    if r["stage"].startswith("benchmark"): bench[(r["gas"], r["stage"])][r["coreid"]] = float(r["core_hours"])
rows = []
for mof, cid in BEN.items():
    for g in GASES:
        g1 = bench[(g, "benchmark_GCMC_298K")][cid]; rows.append(dict(MOF=mof, gas=g, gcmc_298=g1, gcmc_3T=sum(bench[(g, f"benchmark_GCMC_{t}K")][cid] for t in (278, 298, 318)), tmmc_dN4=bench[(g, "benchmark_TMMC_planned_dN4")][cid],
                                                                         tmmc_dN1=bench[(g, "benchmark_TMMC_full_dN1")][cid], tmmc_database=T[(g, "TMMC")][cid], sat_gcmc=T[(g, "saturation_GCMC")][cid], widom=W[g][cid]["cpu"] / 3600, ratio_iso_sat=g1 / T[(g, "saturation_GCMC")][cid]))
dump("si_cost_bench.csv", rows)

# ---------------------------------------------------------------- K. deletion probabilities above one-half (insertion trials that are not counted)
rows = []
for g in GASES:
    pdn = np.concatenate([S[g][m]["pd"][S[g][m]["N"] > 0] for m in B[g]["ids"]]); mx = np.array([S[g][m]["pd"].max() for m in B[g]["ids"]])
    rows.append(dict(gas=g, n_states=len(pdn), pd_max=pdn.max(), frac_states_gt_half_pct=100 * np.mean(pdn > 0.5), n_mof_gt_half=int((mx > 0.5).sum()), frac_mof_gt_half_pct=100 * np.mean(mx > 0.5)))
dump("si_pdown.csv", rows)
rows = []
for mof, cid in BEN.items():
    for g in GASES:
        N, pu, pd = full_run(mof, g); rows.append(dict(MOF=mof, gas=g, pd_max=pd.max(), gt_half=int(pd.max() > 0.5)))
dump("si_pdown_bench.csv", rows)

# ---------------------------------------------------------------- L. size of the effect of the uncounted insertion trials (estimate: a_del = 1 wherever P_down > 1/2)
def corrected(l, s):
    """ln Pi with the factors (2 - phi_N)/(2 - phi_{N+1}) restored, phi_N estimated as max(0, 2 - 1/P_down(N))."""
    pos = s["N"] > 0; c = np.minimum(2.0, 1.0 / np.maximum(s["pd"][pos], 1e-12)); lc_ = np.interp(np.arange(len(l)), s["N"][pos], np.log(c)); out = l + (lc_[1] if len(l) > 1 else 0.0) - lc_; out[0] = l[0]
    return R.norm(out)
rows = []
for g in GASES:
    b = B[g]; ch, ch1 = [], []
    for m in b["ids"]:
        l0, e0, _ = b["ref"][m]; lcn = corrected(l0, S[g][m]); q0 = R.loading(l0, e0, 298.0, P); q1 = R.loading(lcn, e0, 298.0, P); fl = max(1e-8, 1e-6 * q0.max())
        ch.append(100 * np.sqrt(np.mean((((q1 - q0) / np.maximum(q0, fl))[EV]) ** 2))); ch1.append(100 * np.max(np.abs((q1 - q0) / np.maximum(q0, fl))[EV]))
    ch, ch1 = np.array(ch), np.array(ch1); rows.append(dict(gas=g, n=len(ch), rms_median=np.median(ch), rms_p90=q(ch, .9), rms_max=ch.max(), maxdev_median=np.median(ch1), maxdev_p90=q(ch1, .9), frac_rms_gt1_pct=100 * np.mean(ch > 1)))
dump("si_overlap.csv", rows)
rows = []
for mof, cid in BEN.items():
    for g in GASES:
        b = B[g]; l0, e0, _ = b["ref"][cid]; lcn = corrected(l0, S[g][cid]); r = dict(MOF=mof, gas=g)
        for T in (278, 298, 318):
            c = curves[(mof, g, T)]; Pg = np.array(c["pressure_bar"]); qg = np.array(c["GCMC_mmolg"]); w = (Pg >= 0.05) & (qg > 0); f = fac[(mof, g)]
            for lab, l in (("recipe", l0), ("corrected", lcn)): r[f"{lab}_{T}"] = 100 * np.sqrt(np.mean(((R.loading(l, e0, float(T), Pg)[w] * f - qg[w]) / qg[w]) ** 2))
            wh = w & (Pg >= 10); r[f"bias_high_recipe_{T}"] = 100 * np.mean((R.loading(l0, e0, float(T), Pg)[wh] * f - qg[wh]) / qg[wh]); r[f"bias_high_corrected_{T}"] = 100 * np.mean((R.loading(lcn, e0, float(T), Pg)[wh] * f - qg[wh]) / qg[wh])
        rows.append(r)
dump("si_overlap_bench.csv", rows)

# ---------------------------------------------------------------- M. released energies against the run averages at the simulated macrostates
rows = []
for g in GASES:
    b = B[g]; eo = np.load(OLD / f"reweighting_energy_{g}.npz")["energy_K"]; z = []; same = 0; tot = 0
    for i, m in enumerate(b["ids"]):
        s = S[g][m]; ok = (s["N"] > 0) & (s["N"] < b["n"][m]) & (s["var"] > 0)
        d = (eo[i, s["N"][ok]] - eo[i, 0]) - (s["e"][ok] - s["e"][0]); z.extend(d / np.sqrt(s["var"][ok])); tot += int(ok.sum()); same += int((np.abs(d) < 1e-3).sum())
    z = np.array(z); rows.append(dict(gas=g, n_states=tot, n_equal=same, z_mean=z.mean(), z_sd=z.std(), z_robust_sd=1.4826 * np.median(np.abs(z - np.median(z))), frac_abs_gt2_pct=100 * np.mean(np.abs(z) > 2)))
dump("si_energy_check.csv", rows)
print("done")
