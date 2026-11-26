"""Version 37: the regression inputs K(0) and N_max enter per mass of the simulation cell, and the cell mass is no longer an input."""
import re
def sub(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a))
        s = s.replace(a, b)
    open(path, "w").write(s); print("patched", path, len(pairs))
C = "/home/claude/x/v14/c/"
# ---------------------------------------------------------------- routes.py
sub(C + "routes.py", [
 ("  kn2            K(x) and u(x) = [eps(N) - eps(0)]/N at 14 fractional loadings from gradient-boosted trees on (ln K(0), ln N_sat)\n",
  "  kn2            K(x) and u(x) = [eps(N) - eps(0)]/N at 14 fractional loadings from gradient-boosted trees on (ln K(0), ln N_max), both per mass\n"
  "                 of the simulation cell (ln[K(0)/M] is the Henry coefficient up to a constant; version 37: the inputs no longer depend on the supercell)\n"),
 ("  kn3_geo        as kn3_nousat with N_sat predicted from five geometric descriptors and the cell mass (no saturation GCMC run, hence no U_sat)\n",
  "  kn3_geo        as kn3_nousat with N_max per mass predicted from five geometric descriptors (no saturation GCMC run, hence no U_sat)\n"),
 ("  kn3_geow8      as kn3_nousat with N_sat predicted from the geometric descriptors, the cell mass, K(0) and U_W (the Widom-only route of the versions up to v35)\n",
  "  kn3_geow8      as kn3_nousat with N_max per mass predicted from the geometric descriptors, K(0)/M and U_W (the Widom-only route of the versions up to v35)\n"),
 ("                 from the Widom results of the three gases, the geometric descriptors and the cell mass (sat_predictions); the K(x) and u(x) regressors take\n"
  "                 ln K(0), U_W, the predicted N_max and U_sat of the gas, the geometry, and the Widom results and predicted values of the other two gases\n"
  "                 (12 input quantities), and are trained on the out-of-fold predictions of the training MOFs\n",
  "                 from the Widom results of the three gases and the geometric descriptors (sat_predictions); the K(x) and u(x) regressors take\n"
  "                 ln[K(0)/M], U_W, the predicted N_max/M and U_sat of the gas, the geometry, and the Widom results and predicted values of the other two gases\n"
  "                 (11 input quantities), and are trained on the out-of-fold predictions of the training MOFs\n"),
 ('    """Widom-only model, first stage: predicted ln N_max and U_sat of the three gases for all structures. Inputs: five geometric descriptors, ln of the cell mass,\n'
  "    ln of the pore volume per cell and per mass, the surface area per cell, and ln K(0) and U_W of the three gases. Targets: ln N_max minus ln of the pore volume per cell,\n",
  '    """Widom-only model, first stage: predicted ln N_max and U_sat of the three gases for all structures. Inputs: five geometric descriptors,\n'
  "    ln of the pore volume per mass, and ln[K(0)/M] and U_W of the three gases (no quantity depends on the supercell). Targets: ln N_max minus ln of the pore volume per cell,\n"),
 ('    F2 = np.c_[geo, lnMc, lnVp, lnVg, SAc, np.column_stack([L[h]["k0"] for h in GASES] + [L[h]["uw"] for h in GASES])]\n',
  '    F2 = np.c_[geo, lnVg, np.column_stack([L[h]["k0"] - lnMc for h in GASES] + [L[h]["uw"] for h in GASES])]\n'),
 ('    """Inputs of the K(x) and u(x) regressors of the Widom-only model. k0, uw, NH, UH: dicts with one array per gas."""\n',
  '    """Inputs of the K(x) and u(x) regressors of the Widom-only model. k0, uw, NH, UH: dicts with one array per gas (k0 and NH per cell; they enter per mass)."""\n'),
 ("    return np.c_[k0[g], NH[g], k0[g] - NH[g], uw[g], UH[g], geo, lnMc, lnVp, np.column_stack([k0[h] for h in oth] + [uw[h] for h in oth] + [NH[h] for h in oth] + [UH[h] for h in oth])]\n",
  "    return np.c_[k0[g] - lnMc, NH[g] - lnMc, k0[g] - NH[g], uw[g], UH[g], geo, lnVp - lnMc, np.column_stack([k0[h] - lnMc for h in oth] + [uw[h] for h in oth] + [NH[h] - lnMc for h in oth] + [UH[h] for h in oth])]\n"),
 ("    Z2 = lambda N: np.c_[k0, np.log(N), k0 - np.log(N)]; Z3n = lambda N: np.c_[k0, np.log(N), k0 - np.log(N), uw]; Z3 = lambda N: np.c_[k0, np.log(N), k0 - np.log(N), uw, us]\n",
  "    lnM = np.log(Mc)                                                                     # inputs per mass of the simulation cell\n"
  "    Z2 = lambda N: np.c_[k0 - lnM, np.log(N) - lnM, k0 - np.log(N)]; Z3n = lambda N: np.c_[Z2(N), uw]; Z3 = lambda N: np.c_[Z2(N), uw, us]\n"),
 ("    geo = np.c_[X[:, [c[k] for k in GEO]], np.log(Mc)]; geow = np.c_[geo, k0, uw]\n"
  "    Ngeo = np.exp(fit(geo[tr], lnN[tr]).predict(geo)); Ngeow = np.exp(fit(geow[tr], lnN[tr]).predict(geow))\n",
  "    geo = X[:, [c[k] for k in GEO]]; geow = np.c_[geo, k0 - lnM, uw]\n"
  "    Ngeo = np.exp(fit(geo[tr], (lnN - lnM)[tr]).predict(geo) + lnM); Ngeow = np.exp(fit(geow[tr], (lnN - lnM)[tr]).predict(geow) + lnM)\n"),
 ("    mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd == 0] = 1; Zs = (X - mu) / sd; itr = np.where(tr)[0]\n",
  "    Xm = X.copy(); Xm[:, c[\"Nmax\"]] = Nmax / Mc                                          # N_max per mass in the descriptor space\n"
  "    mu, sd = Xm[tr].mean(0), Xm[tr].std(0); sd[sd == 0] = 1; Zs = (Xm - mu) / sd; itr = np.where(tr)[0]\n"),
])
# ---------------------------------------------------------------- kcurve_model.py (descriptor baselines)
sub("/home/claude/paper/scripts/kcurve_model.py", [
 ("    widom = {}\n    if a.widom:\n        for r in csv.DictReader(a.widom.open()): widom[(r[\"gas\"], r[\"coreid\"])] = float(r[\"K_H_mol_kg_Pa\"])\n        meta = {r[\"coreid\"]: r for r in csv.DictReader((D / \"metadata/MOF_metadata.txt\").open(), delimiter=\"\\t\")}\n",
  "    widom = {}; meta = {r[\"coreid\"]: r for r in csv.DictReader((D / \"metadata/MOF_metadata.txt\").open(), delimiter=\"\\t\")}\n    if a.widom:\n        for r in csv.DictReader(a.widom.open()): widom[(r[\"gas\"], r[\"coreid\"])] = float(r[\"K_H_mol_kg_Pa\"])\n"),
 ("        Y = np.array([lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); k0 = Y[:, 0].copy()\n        if a.widom and any(k[0] == g for k in widom):\n            M = np.array([float(meta[m][\"unit_cell_molar_mass_g_mol\"]) * int(meta[m][\"uc_x\"]) * int(meta[m][\"uc_y\"]) * int(meta[m][\"uc_z\"]) / 1000.0 for m in ids])\n",
  "        Y = np.array([lnk_nodes(ln[i], n[i]) for i in range(len(ids))]); k0 = Y[:, 0].copy()\n        M = np.array([float(meta[m][\"unit_cell_molar_mass_g_mol\"]) * int(meta[m][\"uc_x\"]) * int(meta[m][\"uc_y\"]) * int(meta[m][\"uc_z\"]) / 1000.0 for m in ids]); lnM = np.log(M)\n        if a.widom and any(k[0] == g for k in widom):\n"),
 ("        Z = {\"geometric\": X[:, geo], \"geometric_nmax\": X[:, geo + [nm]], \"all\": X, \"all_kh\": np.c_[X, k0, k0 - lnN]}\n",
  "        Xm = X.copy(); Xm[:, nm] = X[:, nm] / M                                             # N_max per mass of the simulation cell (version 37)\n        Z = {\"geometric\": X[:, geo], \"geometric_nmax\": Xm[:, geo + [nm]], \"all\": Xm, \"all_kh\": np.c_[Xm, k0 - lnM, k0 - lnN]}\n"),
 ("                pred = predict(Z[s][tr], Y[tr], Z[s])\n",
  "                pred = predict(Z[s][tr], Y[tr] - lnM[tr, None], Z[s]) + lnM[:, None]          # ln[K(x)/M] is the target; the cell mass is not an input\n"),
 ("Descriptor sets: geometric (5 descriptors); + Nmax; + energy histograms (all current descriptors); + K_H (all current\ndescriptors, ln K(0), and ln K(0) - ln Nmax; anchored).",
  "Descriptor sets: geometric (5 descriptors); + Nmax; + energy histograms (all current descriptors); + K_H (all current\ndescriptors, ln K(0), and ln K(0) - ln Nmax; anchored). Nmax and K(0) enter per mass of the simulation cell, and the sets\nwithout K_H predict ln[K(x)/M], so that no input depends on the supercell."),
])
# ---------------------------------------------------------------- metrics_c.py (K_H with the error of short insertions)
sub(C + "metrics_c.py", [
 ("        Z = np.c_[k0n, np.log(Nm), k0n - np.log(Nm), uw, usn]; Kp",
  "        lnMn = np.log(np.array([b[\"Mc\"][m] for m in test])); Z = np.c_[k0n - lnMn, np.log(Nm) - lnMn, k0n - np.log(Nm), uw, usn]; Kp"),
])
# ---------------------------------------------------------------- ext_route.py
sub(C + "ext_route.py", [
 ('"""Extended K(x) model (route kn3x): the inputs of the K(x) model (ln K(0), ln N_max, their difference, U_W, U_sat) plus five geometric descriptors,\nthe mass of the simulation cell, and ln K(0), U_W, ln N_max and U_sat of the other two gases (18 input quantities). Same regressors and settings as the K(x) model.\nRoute kn3x_nousat: the same without the three saturation energies (15 input quantities; the extended model of the versions before 22 Nov 2026).',
  '"""Extended K(x) model (route kn3x): the inputs of the K(x) model (ln[K(0)/M], ln[N_max/M], their difference, U_W, U_sat) plus five geometric descriptors\nand ln[K(0)/M], U_W, ln[N_max/M] and U_sat of the other two gases (17 input quantities; M is the mass of the simulation cell, which is not an input). Same regressors and settings as the K(x) model.\nRoute kn3x_nousat: the same without the three saturation energies (14 input quantities).'),
 ("    basen = np.c_[k0, lnN, k0 - lnN, uw]; base = np.c_[basen, d[\"us\"]]; geo = np.c_[X[:, [c[k] for k in R.GEO]], np.log(Mc)]\n",
  "    lnM = np.log(Mc); basen = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw]; base = np.c_[basen, d[\"us\"]]; geo = X[:, [c[k] for k in R.GEO]]\n"),
 ("    crossn = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others])\n",
  "    crossn = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others])\n"),
 ("        assert Z.shape[1] == {\"kn3x\": 19, \"kn3x_nousat\": 16}[NAME]                                   # 18 and 15 input quantities and ln K(0) - ln N_max\n",
  "        assert Z.shape[1] == {\"kn3x\": 18, \"kn3x_nousat\": 15}[NAME]                                   # 17 and 14 input quantities and ln K(0) - ln N_max\n"),
])
# ---------------------------------------------------------------- ext_ablation.py
sub(C + "ext_ablation.py", [
 ("base3 = np.c_[k0, lnN, k0 - lnN, uw]; base = np.c_[base3, d[\"us\"]]; geo = np.c_[X[:, [c[k] for k in R.GEO]], np.log(Mc)]\n",
  "lnM = np.log(Mc); base3 = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw]; base = np.c_[base3, d[\"us\"]]; geo = X[:, [c[k] for k in R.GEO]]\n"),
 ("    cross = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others]); xu",
  "    cross = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others]); xu"),
])
# ---------------------------------------------------------------- domain_distance.py
sub(C + "domain_distance.py", [
 ("base = np.c_[k0, lnN, k0 - lnN, d[\"uw\"], d[\"us\"]]\n", "lnM = np.log(d[\"Mc\"]); base = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, d[\"uw\"], d[\"us\"]]\n"),
 ("    geo = np.c_[d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]], np.log(d[\"Mc\"])]; cross = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others] + [L[h][\"us\"] for h in others]); crossd = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others]",
  "    geo = d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]]; cross = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others] + [L[h][\"us\"] for h in others]); crossd = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others]"),
 ("((\"kx\", base, np.c_[k0, d[\"uw\"], lnN, d[\"usd\"]]), (\"kx_ext\", np.c_[base, geo, cross], np.c_[k0, d[\"uw\"], lnN, d[\"usd\"], geo, crossd]))",
  "((\"kx\", base, np.c_[k0 - lnM, d[\"uw\"], lnN - lnM, d[\"usd\"]]), (\"kx_ext\", np.c_[base, geo, cross], np.c_[k0 - lnM, d[\"uw\"], lnN - lnM, d[\"usd\"], geo, crossd]))"),
])
# ---------------------------------------------------------------- learning_curve.py
sub(C + "learning_curve.py", [
 ("base = np.c_[d[\"k0\"], lnN, d[\"k0\"] - lnN, d[\"uw\"], d[\"us\"]]\n", "lnM = np.log(d[\"Mc\"]); base = np.c_[d[\"k0\"] - lnM, lnN - lnM, d[\"k0\"] - lnN, d[\"uw\"], d[\"us\"]]\n"),
 ("    geo = np.c_[d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]], np.log(d[\"Mc\"])]\n", "    geo = d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]]\n"),
 ("    cross = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others] + [L[h][\"us\"] for h in others])\n",
  "    cross = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others] + [L[h][\"us\"] for h in others])\n"),
 ("F = np.column_stack([np.c_[L[g][\"k0\"], L[g][\"uw\"], np.log((L[g][\"n\"] - 1).astype(float))] for g in R.GASES])[tr_all]",
  "F = np.column_stack([np.c_[L[g][\"k0\"] - np.log(L[g][\"Mc\"]), L[g][\"uw\"], np.log((L[g][\"n\"] - 1).astype(float)) - np.log(L[g][\"Mc\"])] for g in R.GASES])[tr_all]"),
])
# ---------------------------------------------------------------- transfer_gas.py
sub(C + "transfer_gas.py", [
 ("    D[g] = dict(ids=ids, Z=np.c_[k0, np.log(N), k0 - np.log(N), uw, us],", "    lnM = np.log(np.array([b[\"Mc\"][m] for m in ids])); D[g] = dict(ids=ids, Z=np.c_[k0 - lnM, np.log(N) - lnM, k0 - np.log(N), uw, us],"),
])
# ---------------------------------------------------------------- var_model.py
sub(C + "var_model.py", [
 ("    base = np.c_[k0, lnN, k0 - lnN, uw, d[\"us\"]]; geo = np.c_[d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]], np.log(d[\"Mc\"])]\n",
  "    lnM = np.log(d[\"Mc\"]); base = np.c_[k0 - lnM, lnN - lnM, k0 - lnN, uw, d[\"us\"]]; geo = d[\"X\"][:, [d[\"c\"][k] for k in R.GEO]]\n"),
 ("    cross = np.column_stack([L[h][\"k0\"] for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) for h in others] + [L[h][\"us\"] for h in others])\n",
  "    cross = np.column_stack([L[h][\"k0\"] - lnM for h in others] + [L[h][\"uw\"] for h in others] + [np.log((L[h][\"n\"] - 1).astype(float)) - lnM for h in others] + [L[h][\"us\"] for h in others])\n"),
])
# ---------------------------------------------------------------- noise_geow.py
sub(C + "noise_geow.py", [
 ("    F2 = np.c_[geo, lnMc, lnVp, lnVg, SAc, np.column_stack([k0n[h] for h in R.GASES] + [uw[h] for h in R.GASES])]; NH, UH = {}, {}\n",
  "    F2 = np.c_[geo, lnVg, np.column_stack([k0n[h] - lnMc for h in R.GASES] + [uw[h] for h in R.GASES])]; NH, UH = {}, {}\n"),
])
# ---------------------------------------------------------------- ext_cv/common.py
sub(C + "ext_cv/common.py", [
 ("    base3 = np.c_[d[\"k0\"], lnN, d[\"k0\"] - lnN, d[\"uw\"]]\n", "    lnM = np.log(L[\"Mc\"]); base3 = np.c_[d[\"k0\"] - lnM, lnN - lnM, d[\"k0\"] - lnN, d[\"uw\"]]                 # per mass of the simulation cell (version 37)\n"),
 ("                xw=np.column_stack([L[h][\"k0\"] for h in oth] + [L[h][\"uw\"] for h in oth]), xn=np.column_stack([np.log(L[h][\"n\"] - 1.0) for h in oth]),\n",
  "                xw=np.column_stack([L[h][\"k0\"] - lnM for h in oth] + [L[h][\"uw\"] for h in oth]), xn=np.column_stack([np.log(L[h][\"n\"] - 1.0) - lnM for h in oth]),\n"),
 ("VARIANTS = {\"baseline\": [\"base\"], \"nousat\": [\"base3\"], \"A\": [\"base\", \"geo\", \"mass\", \"xw\", \"xn\", \"xu\"], \"A_nousat\": [\"base3\", \"geo\", \"mass\", \"xw\", \"xn\"]}\n",
  "VARIANTS = {\"baseline\": [\"base\"], \"nousat\": [\"base3\"], \"A\": [\"base\", \"geo\", \"xw\", \"xn\", \"xu\"], \"A_nousat\": [\"base3\", \"geo\", \"xw\", \"xn\"]}        # the cell mass is not an input\n"),
])
