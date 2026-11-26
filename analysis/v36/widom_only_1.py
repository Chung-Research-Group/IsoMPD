"""Widom-only route, first look (test set): how well can N_max and U_sat be predicted without the saturation simulation,
and what do the existing regressors give with the predicted values in place of the simulated ones?"""
import sys, pickle, numpy as np
sys.path.insert(0, "/home/claude/x/v14/c/ext_cv"); import common as C
R = C.R; km = C.km
L = C.load(); ids = L["ids"]; split = L["split"]; tr = split == "train"; te = np.where((split == "test") & ~L["excl"])[0]; grp = L["grp"]; Mc = L["Mc"]
GEO = {g: L[g]["X"][:, [L[g]["names"].index(k) for k in R.GEO]] for g in C.GASES}; geo = GEO["CO2"]
PLD, LCD, ASA, VF, RHO = geo.T; lnMc = np.log(Mc)
lnVp = np.log(VF) + lnMc - np.log(RHO)             # pore volume per simulation cell, up to a constant
lnVg = np.log(VF) - np.log(RHO)                    # pore volume per mass
SAc = ASA * Mc                                     # surface area per simulation cell, up to a constant
k0 = {g: L[g]["k0"] for g in C.GASES}; uw = {g: L[g]["uw"] for g in C.GASES}; us = {g: L[g]["us"] for g in C.GASES}; lnN = {g: np.log(L[g]["n"] - 1.0) for g in C.GASES}
Wall = np.column_stack([k0[g] for g in C.GASES] + [uw[g] for g in C.GASES])
def gmed(e, idx):
    return float(np.median(C.group_means(e, grp[idx])[1]))
def stats_n(pred, true):
    r = np.exp(pred - true); return "ratio median %.3f, p10-p90 %.2f-%.2f, median |ln ratio| %.3f" % (np.median(r), np.quantile(r, .1), np.quantile(r, .9), np.median(np.abs(pred - true)))
NP, UP = {}, {}
for g in C.GASES:
    own = np.c_[k0[g], uw[g]]
    F0 = np.c_[geo, lnMc, own]; F1 = np.c_[geo, lnMc, lnVp, lnVg, SAc, own]; F2 = np.c_[geo, lnMc, lnVp, lnVg, SAc, Wall]
    NP[g] = {"N0": R.fit(F0[tr], lnN[g][tr]).predict(F0), "N1": R.fit(F1[tr], (lnN[g] - lnVp)[tr]).predict(F1) + lnVp, "N2": R.fit(F2[tr], (lnN[g] - lnVp)[tr]).predict(F2) + lnVp,
             "N1raw": R.fit(F1[tr], lnN[g][tr]).predict(F1)}
    print(g, "N_max:", flush=True)
    for k, v in NP[g].items(): print("   %-6s %s" % (k, stats_n(v[te], lnN[g][te])))
    ok = np.isfinite(us[g]); tru = tr & ok; tt = te[ok[te]]
    UP[g] = {"U1": R.fit(F1[tru], (us[g] - uw[g])[tru]).predict(F1) + uw[g], "U2": R.fit(F2[tru], (us[g] - uw[g])[tru]).predict(F2) + uw[g]}
    F3 = np.c_[F2, NP[g]["N2"] - lnVp]; UP[g]["U3"] = R.fit(F3[tru], (us[g] - uw[g])[tru]).predict(F3) + uw[g]
    print("   U_sat: median |U_sat| %.0f K; median |U_sat - U_W| %.0f K; errors (median abs, K):" % (np.median(np.abs(us[g][tt])), np.median(np.abs(us[g][tt] - uw[g][tt]))),
          " ".join("%s %.0f" % (k, np.median(np.abs(v[tt] - us[g][tt]))) for k, v in UP[g].items()), flush=True)
pickle.dump(dict(NP=NP, UP=UP), open("/home/claude/x/v36/sat_pred.pkl", "wb"))
# isotherm errors at 298 K with the stored regressors and the predicted saturation values
B = {g: R.build(g) for g in C.GASES}
def err(g, Kp, nn):
    d = L[g]; out = []
    for k, i in enumerate(te):
        l = C.lnpi_from_nodes(Kp[k], int(nn[k])); q = C.isotherm(l); out.append(C.rmsre(q, d["q0"][i]))
    return np.array(out)
print("\nmedian RMSRE (%) at 298 K, test set (201 MOFs, 172 groups)")
for g in C.GASES:
    d = L[g]; m = B[g]["models"]; res = {}
    def kn(models, Z): return np.c_[k0[g][te], np.column_stack([mm.predict(Z) for mm in models]) + k0[g][te, None]]
    N = np.exp(lnN[g][te]); Z = np.c_[k0[g][te], np.log(N), k0[g][te] - np.log(N), uw[g][te], us[g][te]]; res["kx, simulated N_sat and U_sat"] = gmed(err(g, kn(m["mK3"], Z), N + 1), te)
    for key in ("N0", "N1", "N2"):
        N = np.exp(NP[g][key][te]); Z = np.c_[k0[g][te], np.log(N), k0[g][te] - np.log(N), uw[g][te]]; res["3-input regressors, %s" % key] = gmed(err(g, kn(m["mK3n"], Z), np.maximum(3, np.rint(N) + 1)), te)
    for nk, uk in (("N2", "U2"), ("N2", "U3")):
        N = np.exp(NP[g][nk][te]); U = UP[g][uk][te].copy(); U[np.rint(N) <= 4] = np.nan
        Z = np.c_[k0[g][te], np.log(N), k0[g][te] - np.log(N), uw[g][te], U]; res["4-input regressors, %s and %s" % (nk, uk)] = gmed(err(g, kn(m["mK3"], Z), np.maximum(3, np.rint(N) + 1)), te)
    # simulated N with predicted U_sat, and predicted N with simulated U_sat: which of the two costs more?
    N = np.exp(lnN[g][te]); U = UP[g]["U2"][te].copy(); U[~np.isfinite(us[g][te])] = np.nan; Z = np.c_[k0[g][te], np.log(N), k0[g][te] - np.log(N), uw[g][te], U]; res["4-input regressors, simulated N, U2"] = gmed(err(g, kn(m["mK3"], Z), N + 1), te)
    N = np.exp(NP[g]["N2"][te]); Z = np.c_[k0[g][te], np.log(N), k0[g][te] - np.log(N), uw[g][te], us[g][te]]; res["4-input regressors, N2, simulated U_sat"] = gmed(err(g, kn(m["mK3"], Z), np.maximum(3, np.rint(N) + 1)), te)
    print(g); [print("   %-44s %5.1f" % (k, v)) for k, v in res.items()]
