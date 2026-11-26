"""Pilot of transfer learning with the data in hand: the K(x) model of two gases (source) is adapted to the third gas (target) with k reference MPDs of the target.
A stand-in for the transfer to another potential or adsorbate. Test MOFs of the target gas, median RMSRE against the reference MPDs (mean of three random subsets).
  scratch   GBT of the article trained on the k target MOFs alone
  source    model of the two other gases, applied without change
  transfer  source model plus a ridge regression of its residuals on the k target MOFs (per node, four inputs)"""
import sys, warnings
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV
sys.path[:0] = ["/home/claude/x/v14/c", "/home/claude/x/v48/calc_B"]
import routes as R, blib as B
warnings.filterwarnings("ignore"); D = {g: B.load(g) for g in R.GASES}; Bd = {g: R.build(g) for g in R.GASES}
def err(g, G):                                            # G: predicted ln K(x) - ln K(0) at the 13 nodes for the test MOFs
    d = D[g]; te = d["te"]; Kp = np.c_[d["k0"][te], G + d["k0"][te][:, None]]; return B.summary(B.rows298(d, Bd[g], B.mpds(d, Kp, te), te, "pilot"))["rmsre_median"]
print("target  k     scratch  source  transfer")
for g in R.GASES:
    d = D[g]; te = d["te"]; src = [h for h in R.GASES if h != g]
    Zs = np.vstack([D[h]["Zg"][D[h]["tr"]] for h in src]); ms = [R.fit(Zs, np.concatenate([D[h]["Y"][D[h]["tr"], j] - D[h]["k0"][D[h]["tr"]] for h in src])) for j in range(1, 14)]
    Ps = lambda idx: np.column_stack([m.predict(d["Zg"][idx]) for m in ms]); e_src = err(g, Ps(te))
    for k in (20, 50, 100, 200):
        a, c = [], []
        for seed in range(3):
            sub = np.random.default_rng(seed).choice(d["tr"], k, replace=False)
            a.append(err(g, np.column_stack([R.fit(d["Zg"][sub], d["Y"][sub, j] - d["k0"][sub]).predict(d["Zg"][te]) for j in range(1, 14)])))
            res = (d["Y"][sub, 1:] - d["k0"][sub][:, None]) - Ps(sub)
            c.append(err(g, Ps(te) + np.column_stack([make_pipeline(StandardScaler(), RidgeCV(alphas=B.ALPHAS)).fit(d["Za"][sub], res[:, j]).predict(d["Za"][te]) for j in range(13)])))
        print(f"{g:5s} {k:4d}    {np.mean(a):5.1f}   {e_src:5.1f}   {np.mean(c):5.1f}", flush=True)
