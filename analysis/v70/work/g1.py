"""Note G1: routes from GCMC alone for the 20 test MOFs (GCMC at eight pressures and 250, 298, 350 K), tested out of sample against GCMC, next to the K(x) model.
A  fit of a single-site or dual-site Langmuir isotherm to GCMC at 298 K; each pressure is left out in turn and predicted from the other seven
B  the fit to the eight pressures at 298 K, moved to 250 and 350 K with one heat of adsorption from the Widom insertion (RASPA printed no heats in these runs)
C  fit with one heat of adsorption per gas to the three temperatures; each pressure is left out at the three temperatures and predicted from the other 21 points
D  log-log interpolation between the neighboring GCMC pressures at the same temperature (inner six pressures)
The K(x) predictions are compared with the same GCMC loadings. Medians over the 20 MOFs."""
import csv, sys, collections, warnings
import numpy as np
from scipy.optimize import least_squares
sys.path[:0] = ["/home/claude/x/v14/c", "/home/claude/x/v48/calc_B"]
import routes as R, blib as B
warnings.filterwarnings("ignore"); table, out = sys.argv[1:3]; RG = 8.314462618; KB = 1.380649e-23 * 6.02214076e23      # J/(mol K)
G = collections.defaultdict(list)
for r in csv.DictReader(open(table)): G[(r["coreid"], r["gas"], float(r["temperature_K"]))].append((float(r["pressure_bar"]), float(r["mean_loading_mol_kg"])))
mofs = sorted({k[0] for k in G}); TS = (250.0, 298.0, 350.0)
def model(p, P, T, n, dH=None, Tf=298.0):
    q = 0.0
    for k in range(n):
        b = np.exp(p[2 * k + 1]) * (np.exp(-dH / RG * (1 / T - 1 / Tf)) if dH is not None else 1.0); q = q + np.exp(p[2 * k]) * b * P / (1 + b * P)
    return q
def fit(P, T, q, heat):                                             # relative residuals; n = 1 or 2 by the error per degree of freedom; heat: None (one temperature) or "fit"
    best = None; ok = q > 0; P, T, q = P[ok], T[ok], q[ok]
    for n in (1, 2):
        npar = 2 * n + (1 if heat == "fit" else 0)
        if len(q) <= npar: continue
        qs0 = 1.2 * q.max(); b0 = np.median(q[:2] / P[:2]) / qs0; starts = [[np.log(qs0), np.log(b0)]] if n == 1 else [[np.log(0.6 * qs0), np.log(3 * b0), np.log(0.6 * qs0), np.log(0.05 * b0)], [np.log(0.3 * qs0), np.log(10 * b0), np.log(qs0), np.log(0.2 * b0)], [np.log(0.9 * qs0), np.log(b0), np.log(0.3 * qs0), np.log(0.01 * b0)]]
        for s in starts:
            x0 = s + ([-20000.0] if heat == "fit" else [])
            f = (lambda x: (model(x[:2 * n], P, T, n, x[-1]) - q) / q) if heat == "fit" else (lambda x: (model(x, P, T, n) - q) / q)
            try: r = least_squares(f, x0, x_scale=[1.0] * (2 * n) + ([5000.0] if heat == "fit" else []), max_nfev=400)
            except Exception: continue
            sc = np.sqrt(np.sum(r.fun ** 2) / (len(q) - npar))
            if best is None or sc < best[0]: best = (sc, n, r.x)
    return best
rms = lambda x: 100 * np.sqrt(np.mean(np.square(x)))
res = collections.defaultdict(list)
for g in R.GASES:
    d = B.load(g); b = R.build(g); uw = {d["ids"][i]: float(d["uw"][i]) for i in range(len(d["ids"]))}
    for m in mofs:
        D = {T: np.array(sorted(G[(m, g, T)])) for T in TS}; Mc = b["Mc"][m]; l, e = b["routes"]["kn3"][m]; l = R.norm(np.asarray(l, float)); e = np.asarray(e, float)
        kx = {T: R.loading(l, e, T, D[T][:, 0]) / Mc for T in TS}; rel = lambda pred, T, idx=slice(None): ((pred - D[T][:, 1]) / np.maximum(D[T][:, 1], 1e-12))[idx]
        P8 = D[298.0][:, 0]; q8 = D[298.0][:, 1]; n8 = len(P8); T8 = np.full(n8, 298.0)
        # A: leave one pressure out at 298 K
        a = np.full(n8, np.nan)
        for j in range(n8):
            k = np.arange(n8) != j; bf = fit(P8[k], T8[k], q8[k], None)
            if bf: a[j] = model(bf[2], P8[j], 298.0, bf[1])
        res[(g, "A all 8, 298 K")].append(rms(rel(a, 298.0))); res[(g, "A inner 6, 298 K")].append(rms(rel(a, 298.0, slice(1, -1)))); res[(g, "K(x) all 8, 298 K")].append(rms(rel(kx[298.0], 298.0))); res[(g, "K(x) inner 6, 298 K")].append(rms(rel(kx[298.0], 298.0, slice(1, -1))))
        # D: log-log interpolation between neighbors (inner six)
        dint = np.array([np.exp(np.interp(np.log(P8[j]), np.log(P8[[j - 1, j + 1]]), np.log(np.maximum(q8[[j - 1, j + 1]], 1e-12)))) for j in range(1, n8 - 1)])
        res[(g, "D inner 6, 298 K")].append(rms((dint - q8[1:-1]) / q8[1:-1]))
        # B: fit at 298 K, moved with the heat from the Widom insertion
        bf = fit(P8, T8, q8, None); dH = KB * uw[m] - RG * 298.0
        for T in (250.0, 350.0):
            pb = model(bf[2], D[T][:, 0], T, bf[1], dH); res[(g, f"B {T:.0f} K")].append(rms(rel(pb, T))); res[(g, f"K(x) {T:.0f} K")].append(rms(rel(kx[T], T)))
        # C: three temperatures, one pressure left out at the three temperatures
        Pall = np.concatenate([D[T][:, 0] for T in TS]); Tall = np.concatenate([np.full(len(D[T]), T) for T in TS]); qall = np.concatenate([D[T][:, 1] for T in TS]); jall = np.concatenate([np.arange(len(D[T])) for T in TS]); c = np.full(len(qall), np.nan)
        for j in range(n8):
            k = jall != j; bf3 = fit(Pall[k], Tall[k], qall[k], "fit")
            if bf3: c[~k] = model(bf3[2][:-1], Pall[~k], Tall[~k], bf3[1], bf3[2][-1])
        relc = (c - qall) / np.maximum(qall, 1e-12); res[(g, "C all, 3 T")].append(rms(relc)); res[(g, "C inner 6, 3 T")].append(rms(relc[(jall > 0) & (jall < n8 - 1)]))
        kall = np.concatenate([kx[T] for T in TS]); relk = (kall - qall) / np.maximum(qall, 1e-12); res[(g, "K(x) all, 3 T")].append(rms(relk)); res[(g, "K(x) inner 6, 3 T")].append(rms(relk[(jall > 0) & (jall < n8 - 1)]))
keys = ["A all 8, 298 K", "K(x) all 8, 298 K", "A inner 6, 298 K", "D inner 6, 298 K", "K(x) inner 6, 298 K", "B 250 K", "K(x) 250 K", "B 350 K", "K(x) 350 K", "C all, 3 T", "K(x) all, 3 T", "C inner 6, 3 T", "K(x) inner 6, 3 T"]
rows = [["route"] + [f"{g} median" for g in R.GASES] + [f"{g} 90th" for g in R.GASES] + ["MOFs where the GCMC route is more accurate than K(x): " + "/".join(R.GASES)]]
for k in keys:
    med = [np.nanmedian(res[(g, k)]) for g in R.GASES]; p90 = [np.nanpercentile(res[(g, k)], 90) for g in R.GASES]; win = ""
    if not k.startswith("K(x)"):
        kk = {"A all 8, 298 K": "K(x) all 8, 298 K", "A inner 6, 298 K": "K(x) inner 6, 298 K", "D inner 6, 298 K": "K(x) inner 6, 298 K", "B 250 K": "K(x) 250 K", "B 350 K": "K(x) 350 K", "C all, 3 T": "K(x) all, 3 T", "C inner 6, 3 T": "K(x) inner 6, 3 T"}[k]
        win = "/".join(str(int(np.sum(np.array(res[(g, k)]) < np.array(res[(g, kk)])))) for g in R.GASES)
    print(f"{k:22s} median {med[0]:5.1f} {med[1]:5.1f} {med[2]:5.1f} | 90th {p90[0]:6.1f} {p90[1]:6.1f} {p90[2]:6.1f} | {win}"); rows.append([k] + [f"{x:.2f}" for x in med + p90] + [win])
csv.writer(open(out, "w", newline="")).writerows(rows)
