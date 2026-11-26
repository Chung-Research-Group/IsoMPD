"""Pilot: can one more simulated quantity at intermediate loading bring the errors of the model with the inputs of the three gases below 4%?
The extra quantity is taken from the reference MPD of each MOF (training and test) with noise, in place of a new simulation:
  q1     mean loading at 1 bar and 298 K (relative to Henry's law), noise of 2% as for a GCMC point
  q1q10  the same at 1 and 10 bar
  k05    ln K at half of the largest loading, noise of 0.05
Models: GBT with the settings of the article on the 1,470 training MOFs; errors for the 201 test MOFs against the reference MPDs (median over the 165 clusters).
Baseline here: the K(x) inputs of the three gases (15 columns), without the five geometric descriptors of the extended K(x) model."""
import sys, warnings
import numpy as np
sys.path[:0] = ["/home/claude/x/v14/c", "/home/claude/x/v48/calc_B"]
import routes as R, blib as B
warnings.filterwarnings("ignore"); rng = np.random.default_rng(0)
D = {g: B.load(g) for g in R.GASES}; Bd = {g: R.build(g) for g in R.GASES}; ids = D["CO2"]["ids"]; assert all(D[g]["ids"] == ids for g in R.GASES)
def extra(g, kind):
    d, b = D[g], Bd[g]; out = []
    for i, m in enumerate(ids):
        l0, e0, v0 = b["ref"][m]; l0 = R.norm(np.asarray(l0, float)); e0 = np.asarray(e0, float)
        if kind == "k05": out.append([d["Y"][i, 8] - d["k0"][i] + 0.05 * rng.standard_normal()]); continue
        row = []
        for P in ((1.0,) if kind == "q1" else (1.0, 10.0)):
            N = float(R.loading(l0, e0, 298.0, np.array([P]))[0]) * (1 + 0.02 * rng.standard_normal()); row.append(np.log(max(N, 1e-12)) - d["k0"][i] - np.log(P / 0.1))
        out.append(row)
    return np.array(out)
Z3 = np.column_stack([D[g]["Zg"] for g in R.GASES]); X = {k: {g: extra(g, k) for g in R.GASES} for k in ("q1", "q1q10", "k05")}
VAR = {"K(x) inputs of the gas (4 quantities)": lambda g: D[g]["Zg"],
       "inputs of the three gases (baseline)": lambda g: Z3,
       "+ loading at 1 bar of the gas": lambda g: np.c_[Z3, X["q1"][g]],
       "+ loading at 1 bar of the three gases": lambda g: np.c_[Z3] if False else np.column_stack([Z3] + [X["q1"][h] for h in R.GASES]),
       "+ loadings at 1 and 10 bar of the three gases": lambda g: np.column_stack([Z3] + [X["q1q10"][h] for h in R.GASES]),
       "+ ln K at half loading of the three gases": lambda g: np.column_stack([Z3] + [X["k05"][h] for h in R.GASES]),
       "one gas: 4 quantities + loading at 1 bar": lambda g: np.c_[D[g]["Zg"], X["q1"][g]]}
print(f"{'inputs':48s} " + "  ".join(f"{g:>5s}" for g in R.GASES) + "   90th percentile")
for name, zf in VAR.items():
    med, p90 = [], []
    for g in R.GASES:
        d, b = D[g], Bd[g]; Z = zf(g); models = B.fit_gbt_K(d, d["tr"], Z); Kp = B.predict_K(models, d, Z, d["te"]); s = B.summary(B.rows298(d, b, B.mpds(d, Kp, d["te"]), d["te"], "pilot")); med.append(s["rmsre_median"]); p90.append(s["rmsre_p90"])
    print(f"{name:48s} " + "  ".join(f"{x:5.1f}" for x in med) + "   " + " / ".join(f"{x:.1f}" for x in p90), flush=True)
