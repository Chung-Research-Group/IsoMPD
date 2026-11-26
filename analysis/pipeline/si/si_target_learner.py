"""Supporting analysis for Section S6 (v14 data, refit rank-30 bases). Control: separate the effect of the target (30 basis coefficients vs ln K nodes) from that of the learner (GBT vs MLP).
Same descriptors (all descriptors of Table 2), same splits, same evaluation (298 K, 0.05-100 bar, parent-group medians, test set).
The MLP is the sklearn helper of improve_routes.py (3 seeds averaged), used for both targets so that the comparison is matched."""
import argparse, csv, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/claude/paper/scripts"); import mpdlib as ml
from analysis_paired import has_step
sys.path.insert(0, "/home/claude/x/v14/c"); from metrics_c_const import EXCL, RT
ap = argparse.ArgumentParser(); ap.add_argument("--gases", default="CO2,CH4,N2"); A = ap.parse_args()
D = "/home/claude/repo_v48/data/"; TAB = Path("/home/claude/x/v14/c/tables"); P = np.geomspace(1e-5, 100, 100); ev = P >= 0.05 * (1 - 1e-9)
XN = np.array([0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
GRP = {r["coreid"]: r["group_id"] for r in csv.DictReader(open(D + "metadata/split_assignment.csv"))}
norm = lambda l: l - np.logaddexp.reduce(l)
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor

def gbt(Ztr, Ttr, Zte):
    return np.column_stack([HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0).fit(Ztr, Ttr[:, j]).predict(Zte) for j in range(Ttr.shape[1])])

def mlp(Ztr, Ttr, Zte, seeds=(0, 1, 2)):
    zm, zs = Ztr.mean(0), Ztr.std(0) + 1e-12; tm, ts = Ttr.mean(0), Ttr.std(0) + 1e-12; out = []
    for s in seeds:
        m = MLPRegressor(hidden_layer_sizes=(128, 128), alpha=1e-3, learning_rate_init=1e-3, early_stopping=True, max_iter=3000, random_state=s).fit((Ztr - zm) / zs, (Ttr - tm) / ts)
        out.append(m.predict((Zte - zm) / zs) * ts + tm)
    return np.mean(out, 0)

def rebuild(y, n):
    lnK = np.interp(np.arange(n - 1), XN * (n - 2), y); return norm(np.r_[0.0, np.cumsum(lnK - np.log(np.arange(1, n)))])

rows = []
for g in A.gases.split(","):
    F = np.load(D + f"ml_package/data/{g}/feature_values.npz", allow_pickle=True); X = F["features"].astype(float); names = [str(x) for x in F["feature_names"]]
    ln = np.load(D + f"ml_package/data/{g}/mpd_values.npz")["lnpi"]; mk = np.load(D + f"ml_package/data/{g}/mpd_masks.npz")["valid_mask"]
    meta = list(csv.DictReader(open(D + f"ml_package/data/{g}/mof_ids.csv"))); ids = [r["mof_id"] for r in meta]
    split = np.array([{"val": "validation"}.get(r["split"], r["split"]) for r in meta]); n_all = mk.sum(1).astype(int)
    lr = np.load(RT / f"fits/{g}/rank_30/masked_low_rank_model.npz"); mu, B = lr["mean_curve"], lr["basis"]
    co = {r["mof_id"]: r for r in csv.DictReader(open(RT / f"fits/{g}/rank_30/latent_coefficients.csv"))}; cols = sorted([c for c in next(iter(co.values())) if c.startswith("LC")], key=lambda c: int(c[2:]))
    C = np.array([[float(co[m][c]) for c in cols] if m in co else [np.nan] * len(cols) for m in ids]); assert C.shape == (len(ids), B.shape[1]) and all(ids[i] in co for i in np.where(split != "unused")[0])   # the unused structures have no coefficients
    Y = np.array([np.interp(XN * (n_all[i] - 2), np.arange(n_all[i] - 1), np.diff(ln[i, :n_all[i]]) + np.log(np.arange(1, n_all[i]))) for i in range(len(ids))])
    nm = names.index("Nmax"); k0 = Y[:, 0]; lnN = np.log(X[:, nm])
    tr = np.where(split == "train")[0]; te = np.array([i for i in np.where(split == "test")[0] if ids[i] not in EXCL])
    rec = [norm((mu + B @ C[i])[:n_all[i]]) for i in te]
    ref = {i: norm(ln[i, :n_all[i]]) for i in te}; qref = {i: ml.loading(ref[i], np.zeros(n_all[i]), 298.0, P) for i in te}
    grp = np.array([GRP[ids[i]] for i in te]); G = sorted(set(grp))
    Zc = X; Zk = np.c_[X, k0, k0 - lnN]
    preds = {}
    for lname, f in (("GBT", gbt), ("MLP", mlp)):
        pc = f(Zc[tr], C[tr], Zc[te]); preds[("basis coefficients", lname, "without K_H")] = [norm((mu + B @ pc[j])[:n_all[i]]) for j, i in enumerate(te)]
        pk = f(Zc[tr], Y[tr], Zc[te]); preds[("ln K nodes", lname, "without K_H")] = [rebuild(pk[j], n_all[i]) for j, i in enumerate(te)]
        pc = f(Zk[tr], C[tr], Zk[te]); preds[("basis coefficients", lname, "with K_H as descriptor")] = [norm((mu + B @ pc[j])[:n_all[i]]) for j, i in enumerate(te)]
        pa = f(Zk[tr], (Y - k0[:, None])[tr][:, 1:], Zk[te]); yy = np.c_[k0[te], pa + k0[te, None]]
        preds[("ln K nodes", lname, "with K_H, anchored")] = [rebuild(yy[j], n_all[i]) for j, i in enumerate(te)]
    for key, L in preds.items():
        rm, tv, st = [], [], []
        for j, i in enumerate(te):
            q = ml.loading(L[j], np.zeros(n_all[i]), 298.0, P); fl = max(1e-8, 1e-6 * qref[i].max())
            rm.append(100 * np.sqrt(np.mean(((q - qref[i]) / np.maximum(qref[i], fl))[ev] ** 2))); tv.append(0.5 * np.abs(np.exp(L[j]) - np.exp(ref[i])).sum())
            st.append(has_step(L[j], 0.05, 100.0))
        rm, tv = np.array(rm), np.array(tv); rg = np.array([rm[grp == x].mean() for x in G]); tg = np.array([tv[grp == x].mean() for x in G])
        rows.append(dict(gas=g, target=key[0], learner=key[1], k_h=key[2], n_mof=len(te), n_group=len(G), rmsre_median=float(np.median(rg)), rmsre_p90=float(np.quantile(rg, .9)), tv_mean=float(tg.mean()), tv_median=float(np.median(tg)), step_pct=100 * float(np.mean(st))))
        print(rows[-1], flush=True)
    with open(TAB / f"si_target_learner_{g}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows([r for r in rows if r["gas"] == g])
