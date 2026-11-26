"""Pilot of delta learning under a shift of the binding strength, with the data in hand (a stand-in for a shift to stronger sites; it is not a test with open metal sites).
Source domain: training MOFs with ln K(0) below the 80th percentile. Target domain: MOFs above it. Evaluation: test MOFs of the target domain.
Median RMSRE (%) of the isotherms at 298 K against the reference MPDs, K(x) model (four inputs of one gas), mean of three random subsets of k target MOFs.
  source   GBT trained on the source domain, applied without change
  scratch  GBT trained on the k target MOFs alone
  delta    source model plus a ridge regression of its residuals on the k target MOFs
  pooled   GBT trained on the source domain and the k target MOFs together
  all      GBT trained on all training MOFs (both domains)"""
import sys, warnings
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV
sys.path[:0] = ["/home/claude/x/v14/c", "/home/claude/x/v48/calc_B"]
import routes as R, blib as B
warnings.filterwarnings("ignore"); gases = sys.argv[1:] or R.GASES; D = {g: B.load(g) for g in gases}; Bd = {g: R.build(g) for g in gases}
def err(g, G, idx):
    d = D[g]; Kp = np.c_[d["k0"][idx], G + d["k0"][idx][:, None]]; return B.summary(B.rows298(d, Bd[g], B.mpds(d, Kp, idx), idx, "pilot"))["rmsre_median"]
def gbt(d, tr): return [R.fit(d["Zg"][tr], d["Y"][tr, j] - d["k0"][tr]) for j in range(1, 14)]
def pred(ms, d, idx): return np.column_stack([m.predict(d["Zg"][idx]) for m in ms])
for g in gases:
    d = D[g]; tr = np.asarray(d["tr"]); te = np.asarray(d["te"]); q = np.percentile(d["k0"][tr], 80)
    S = tr[d["k0"][tr] < q]; Tp = tr[d["k0"][tr] >= q]; Te = te[d["k0"][te] >= q]; Tw = te[d["k0"][te] < q]
    ms = gbt(d, S); ma = gbt(d, tr)
    print(f"{g}: source {len(S)}, target pool {len(Tp)}, target test {len(Te)}, other test {len(Tw)}", flush=True)
    print(f"  source model on its own domain (test) {err(g, pred(ms, d, Tw), Tw):5.1f} | on the target {err(g, pred(ms, d, Te), Te):5.1f} | all training MOFs, on the target {err(g, pred(ma, d, Te), Te):5.1f}", flush=True)
    print("     k   scratch   delta  pooled", flush=True)
    for k in (10, 20, 50, 100):
        a, c, p = [], [], []
        for seed in range(3):
            sub = np.random.default_rng(seed).choice(Tp, k, replace=False)
            a.append(err(g, pred(gbt(d, sub), d, Te), Te))
            res = (d["Y"][sub, 1:] - d["k0"][sub][:, None]) - pred(ms, d, sub)
            c.append(err(g, pred(ms, d, Te) + np.column_stack([make_pipeline(StandardScaler(), RidgeCV(alphas=B.ALPHAS)).fit(d["Za"][sub], res[:, j]).predict(d["Za"][Te]) for j in range(13)]), Te))
            p.append(err(g, pred(gbt(d, np.r_[S, sub]), d, Te), Te))
        print(f"  {k:4d}    {np.mean(a):5.1f}   {np.mean(c):5.1f}   {np.mean(p):5.1f}", flush=True)
