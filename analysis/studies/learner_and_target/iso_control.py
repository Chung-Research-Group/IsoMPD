"""Control for the representation: the isotherm itself as the regression target, with the inputs and the regressor of the K(x) model.
I1: ln q(P_j) - ln q_Henry(P_j) at the 47 evaluation pressures (0.05 to 100 bar), q_Henry = K(0) P / P0, one regressor per pressure.
I2: fractional loading theta = q / N_max at fixed reduced pressures p = q_Henry / N_max (41 nodes, ln p from -10 to 10); target ln theta - ln[p / (1 + p)]
    (zero for the Langmuir isotherm with the two limits), interpolated in ln p to the evaluation pressures.
Test set (training set of 1,470 MOFs, 201 test MOFs in 165 clusters) and five-fold cross-validation over the clusters (folds of ext_cv/run2_cv.py, seed 2025).
The K(x) model is refitted in the same folds as a check of the pipeline. Statistics as in the other controls (blib: median over cluster means, bootstrap over clusters)."""
import os, sys, csv, time, numpy as np
os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "/home/claude/x/v48/calc_B"); import blib as B
from blib import R
P = B.P; EV = B.EV; PE = P[EV]; P0 = 0.1; LNP = np.linspace(-10.0, 10.0, 41); t0 = time.time(); rows = []; per = []
def targets(d, b):
    n = len(d["ids"]); q = np.zeros((n, len(P))); th = np.zeros((n, len(LNP))); K0 = np.exp(d["k0"]); Nmax = d["n"] - 1.0
    for i, m in enumerate(d["ids"]):
        l0, e0, v0 = b["ref"][m]; q[i] = R.loading(l0, e0, 298.0, P); th[i] = R.loading(l0, e0, 298.0, np.exp(LNP) * P0 * Nmax[i] / K0[i]) / Nmax[i]
    qH = K0[:, None] * PE[None, :] / P0; Y1 = np.log(np.maximum(q[:, EV], 1e-300)) - np.log(qH); pr = np.exp(LNP)[None, :]; Y2 = np.log(np.maximum(th, 1e-300)) - np.log(pr / (1 + pr))
    return q, qH, Y1, Y2, K0, Nmax
def rowsq(d, b, qhat, idx, q, route):
    out = []
    for k, i in enumerate(idx):
        m = d["ids"][i]; qref = q[i]; fl = max(1e-8, 1e-6 * qref.max())
        out.append(dict(gas=d["gas"], mof=m, group=b["grp"][m], route=route, rmsre=100 * np.sqrt(np.mean(((qhat[k] - qref[EV]) / np.maximum(qref[EV], fl)) ** 2)), mae=float(np.mean(np.abs(qhat[k] - qref[EV])) / b["Mc"][m]), step=0))
    return out
def fit_predict(d, tr, idx, qH, Y1, Y2, K0, Nmax):
    Z = d["Zg"]; M1 = [R.fit(Z[tr], Y1[tr, j]) for j in range(Y1.shape[1])]; q1 = qH[idx] * np.exp(np.column_stack([m.predict(Z[idx]) for m in M1]))
    M2 = [R.fit(Z[tr], Y2[tr, j]) for j in range(Y2.shape[1])]; y2 = np.column_stack([m.predict(Z[idx]) for m in M2]); pr = K0[idx, None] * PE[None, :] / (P0 * Nmax[idx, None])
    q2 = Nmax[idx, None] * pr / (1 + pr) * np.exp(np.array([np.interp(np.log(pr[k]), LNP, y2[k]) for k in range(len(idx))]))
    return q1, q2
def add(g, ev, name, rr, base):
    s = B.summary(rr); p = B.paired(rr, base); rows.append(dict(gas=g, evaluation=ev, model=name, n_mof=s["n_mof"], n_clusters=s["n_group"], median=s["rmsre_median"], lo=s["rmsre_lo"], hi=s["rmsre_hi"], p90=s["rmsre_p90"],
                                                             diff_to_kx=p["diff"], diff_lo=p["diff_lo"], diff_hi=p["diff_hi"], kx_better_pct=100 - p["first_better_pct"])); return rows[-1]
for g in R.GASES:
    d = B.load(g); b = R.build(g); q, qH, Y1, Y2, K0, Nmax = targets(d, b); tr, te = d["tr"], d["te"]
    print(g, "range of ln p at the evaluation pressures: %.1f to %.1f" % (np.log(K0[:, None] * PE[None, :] / (P0 * Nmax[:, None])).min(), np.log(K0[:, None] * PE[None, :] / (P0 * Nmax[:, None])).max()), "| max |Y2| at the end nodes: %.3f, %.3f" % (np.abs(Y2[:, 0]).max(), np.abs(Y2[:, -1]).max()), flush=True)
    kx = B.rows298(d, b, B.mpds(d, B.predict_K(B.fit_gbt_K(d, tr), d, d["Zg"], te), te), te, "kx"); q1, q2 = fit_predict(d, tr, te, qH, Y1, Y2, K0, Nmax)
    lang = Nmax[te, None] / 1.1 * (K0[te, None] * PE[None, :] / P0) / (Nmax[te, None] / 1.1 + K0[te, None] * PE[None, :] / P0)          # Langmuir isotherm with N_s = N_max / 1.1 (check against the record)
    for name, rr in (("kx", kx), ("iso_fixed_pressure", rowsq(d, b, q1, te, q, "I1")), ("iso_reduced_pressure", rowsq(d, b, q2, te, q, "I2")), ("langmuir_closed_form", rowsq(d, b, lang, te, q, "L"))):
        r = add(g, "test", name, rr, kx); per += [dict(x, evaluation="test", model=name) for x in rr]; print(f"  test {name:22s} {r['median']:6.2f} [{r['lo']:.2f}, {r['hi']:.2f}] p90 {r['p90']:6.2f} | minus K(x): {r['diff_to_kx']:+.2f} [{r['diff_lo']:+.2f}, {r['diff_hi']:+.2f}] | K(x) better for {r['kx_better_pct']:.0f}% of the clusters", flush=True)
    grp = d["grp"]; G = np.unique(grp); perm = np.random.default_rng(2025).permutation(len(G)); fold_of = {x: k for k, part in enumerate(np.array_split(G[perm], 5)) for x in part}; fold = np.array([fold_of[x] for x in grp])
    allk, all1, all2 = [], [], []
    for k in range(5):
        trk = np.where(fold != k)[0]; idx = np.where(fold == k)[0]; assert not set(grp[trk]) & set(grp[idx])
        allk += B.rows298(d, b, B.mpds(d, B.predict_K(B.fit_gbt_K(d, trk), d, d["Zg"], idx), idx), idx, "kx"); q1, q2 = fit_predict(d, trk, idx, qH, Y1, Y2, K0, Nmax); all1 += rowsq(d, b, q1, idx, q, "I1"); all2 += rowsq(d, b, q2, idx, q, "I2")
    for name, rr in (("kx", allk), ("iso_fixed_pressure", all1), ("iso_reduced_pressure", all2)):
        r = add(g, "cv", name, rr, allk); per += [dict(x, evaluation="cv", model=name) for x in rr]; print(f"  cv   {name:22s} {r['median']:6.2f} [{r['lo']:.2f}, {r['hi']:.2f}] p90 {r['p90']:6.2f} | minus K(x): {r['diff_to_kx']:+.2f} [{r['diff_lo']:+.2f}, {r['diff_hi']:+.2f}] | K(x) better for {r['kx_better_pct']:.0f}% of the clusters", flush=True)
    print(f"  {g} done after {time.time() - t0:.0f} s", flush=True)
for name, data in (("iso_control.csv", rows), ("iso_control_by_mof.csv", per)):
    with open("/home/claude/x/v59/calc_iso/" + name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
