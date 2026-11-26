"""B2. Temperatures. Degree-2 polynomial ridge for the 13 K nodes (targets ln K(x_j) - ln K(0)) and for the 14 energy nodes (targets u(x_j) - U_W),
test set, against the GBT K(x) model (stored route "kn3"). Error definition copied from temp_range.py. Writes b2_temperature.csv."""
import csv, numpy as np, blib as B
from blib import R
TS = (250.0, 260.0, 270.0, 278.0, 298.0, 318.0, 330.0, 340.0, 350.0)
REC = {(r["gas"], float(r["T"])): float(r["kn3_median"]) for r in csv.DictReader(open(R.TAB / "c_temp_range.csv"))}
rows = []; worst = 0.0
for g in R.GASES:
    d = B.load(g); b = R.build(g); tr, te = d["tr"], d["te"]; assert np.isfinite(d["U"]).all()
    lg = [R.norm(np.asarray(b["routes"]["kn3"][d["ids"][i]][0], float)) for i in te]; eg = [b["routes"]["kn3"][d["ids"][i]][1] for i in te]
    cases = {"gbt": (lg, eg)}
    for var, Z in (("a", d["Za"]), ("b", d["Zb"])):
        MK = B.fit_poly_K(d, Z, tr, 2); MU = B.fit_poly_U(d, Z, tr, 2); Kp = B.predict_K(MK, d, Z, te); Up = B.predict_U(MU, d, Z, te)
        lp = B.mpds(d, Kp, te); ep = [R.eps_from_nodes(Up[k], int(d["n"][i])) for k, i in enumerate(te)]
        cases[f"poly2{var}"] = (lp, ep)
        if var == "a": cases["poly2a_mpd_gbt_energies"] = (lp, eg); cases["gbt_mpd_poly2a_energies"] = (lg, ep); alU = [float(m[-1].alpha_) for m in MU]
    print(g, "alpha of the energy nodes (variant a):", " ".join(f"{a:g}" for a in alU))
    for T in TS:
        E = {k: B.errT(d, b, l, e, te, T) for k, (l, e) in cases.items()}; V = {k: B.gvec(E[k]) for k in E}; row = dict(gas=g, T=T, gbt_record_c_temp_range=REC[(g, T)])
        for k in E: row[f"{k}_median"], row[f"{k}_p90"] = B.gmed(E[k])
        for k in ("poly2a", "poly2b"):
            dd = V[k] - V["gbt"]; lo, hi = B.boot(dd); row[f"{k}_minus_gbt_median"] = float(np.median(dd)); row[f"{k}_minus_gbt_lo"] = lo; row[f"{k}_minus_gbt_hi"] = hi; row[f"{k}_better_pct"] = float(100 * np.mean(dd < 0))
        worst = max(worst, abs(row["gbt_median"] - REC[(g, T)])); rows.append(row)
        print(f"{g} {T:.0f} K  GBT {row['gbt_median']:.3f} (record {REC[(g, T)]:.3f})  poly2a {row['poly2a_median']:.3f}  poly2b {row['poly2b_median']:.3f}  | poly2a - GBT {row['poly2a_minus_gbt_median']:+.3f} "
              f"[{row['poly2a_minus_gbt_lo']:+.3f}, {row['poly2a_minus_gbt_hi']:+.3f}] better {row['poly2a_better_pct']:.0f}% | poly MPD + GBT energies {row['poly2a_mpd_gbt_energies_median']:.3f}, GBT MPD + poly energies {row['gbt_mpd_poly2a_energies_median']:.3f}", flush=True)
print("largest |GBT recomputed - c_temp_range.csv kn3_median|: %.2e" % worst)
with open("b2_temperature.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
