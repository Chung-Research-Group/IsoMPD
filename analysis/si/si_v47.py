# Version 47: tables and numbers from the controls of 23 Nov 2026 (tables/v47; scripts in /home/claude/x/v47/calc_*). Executed by si_tables.py in its namespace.
T47 = TAB / "v47"; rd47 = lambda name: list(csv.DictReader(open(T47 / name)))
# ---- regression with a polynomial and target without the subtraction of ln K(0) (calc_B)
B1 = rd47("b1_test.csv"); B3 = {(r["gas"], int(float(r["T"])), r["model"]): r for r in rd47("b3_cv.csv")}; B5 = rd47("b5_target.csv"); B5C = {r["gas"]: r for r in rd47("b5_target_cv.csv")}
def b1row(g, deg):
    if deg is None: rr = [r for r in B1 if r["gas"] == g and r["model"].startswith("GBT K(x), stored")]
    else: rr = [r for r in B1 if r["gas"] == g and r["degree"] == str(deg) and r["regression"] == "RidgeCV" and r["n_inputs"] == "4"]
    assert len(rr) == 1, (g, deg, len(rr)); return rr[0]
b5row = lambda g: [r for r in B5 if r["gas"] == g and r["model"].startswith("GBT, target ln[K(x)/M], node x = 0")][0]
for g in GASES: assert abs(float(b1row(g, None)["rmsre_median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9 and abs(float(B3[(g, 298, "gbt_refit")]["median_rmsre"]) - float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"])) < 1e-6
cell = lambda r: f"{F(r['rmsre_median'])} ({F(r['rmsre_lo'])}--{F(r['rmsre_hi'])}) & {F(r['rmsre_p90'])}"
rows = []
for lab, ncoef, deg, cvk in ((r"$K(x)$ model (GBT)", r"{--}\tn{b}", None, "gbt_refit"), ("Polynomial of degree 1", "5", 1, "poly1a"), ("Polynomial of degree 2", "15", 2, "poly2a"), ("Polynomial of degree 3", "35", 3, "poly3a")):
    rows.append(f"{lab} & {ncoef} & " + " & ".join(cell(b1row(g, deg)) + " & " + F(B3[(g, 298, cvk)]["median_rmsre"]) for g in GASES) + r" \\")
rows.append(r"GBT, target $\ln[K(x)/M]$\tn{c} & {--}\tn{b} & " + " & ".join(cell(b5row(g)) + " & " + F(B5C[g]["median_rmsre"]) for g in GASES) + r" \\")
write("poly", rows)
for g in GASES:
    r2 = b1row(g, 2); put(f"po.{g}.te", F(r2["rmsre_median"])); put(f"po.{g}.p90", F(r2["rmsre_p90"])); put(f"po.{g}.d", SG(r2["diff_to_gbt_median"], 2)); put(f"po.{g}.dlo", SG(r2["diff_lo"], 2)); put(f"po.{g}.dhi", SG(r2["diff_hi"], 2))
    c2 = B3[(g, 298, "poly2a")]; put(f"po.{g}.cv", F(c2["median_rmsre"])); put(f"po.{g}.cvd", SG(c2["diff_to_gbt_median"], 2)); put(f"po.{g}.cvlo", SG(c2["diff_lo"], 2)); put(f"po.{g}.cvhi", SG(c2["diff_hi"], 2))
    put(f"po.{g}.d1", F(b1row(g, 1)["rmsre_median"])); put(f"po.{g}.d3", F(b1row(g, 3)["rmsre_median"])); put(f"po.{g}.step", str(int(r2["n_step"])))
    u = b5row(g); put(f"ua.{g}.te", F(u["rmsre_median"])); put(f"ua.{g}.cv", F(B5C[g]["median_rmsre"])); put(f"ua.{g}.cvd", SG(B5C[g]["diff_to_kx_median"], 2)); put(f"ua.{g}.cvlo", SG(B5C[g]["diff_lo"], 2)); put(f"ua.{g}.cvhi", SG(B5C[g]["diff_hi"], 2))
B2 = {(r["gas"], int(float(r["T"]))): r for r in rd47("b2_temperature.csv")}
for g in GASES:
    for T in (250, 350): put(f"po.{g}.T{T}", F(B2[(g, T)]["poly2a_median"])); assert abs(float(B2[(g, T)]["gbt_median"]) - float(TRG[(g, T)]["kn3_median"])) < 1e-9
B4 = {(r["gas"], int(r["n_train"])): r for r in rd47("b4_learning.csv")}
write("polylearn", [f"{I(n)} & " + " & ".join(f"{F(B4[(g, n)]['gbt_mean'])} & {F(B4[(g, n)]['poly2a_mean'])}" for g in GASES) + r" \\" for n in (50, 100, 200, 400, 800, 1653)])
for g in GASES:
    for n in (50, 200): put(f"po.{g}.n{n}", F(B4[(g, n)]["poly2a_mean"])); put(f"po.{g}.gbt{n}", F(B4[(g, n)]["gbt_mean"]))
TL = {(r["gas"], r["model"]): r for r in rd47("b3_cv_tail.csv")}; put("po.tail.poly", F(TL[("CO2", "poly2a")]["max"], 0)); put("po.tail.gbt", F(TL[("CO2", "gbt_record")]["max"], 0)); put("po.tail.n", str(int(TL[("CO2", "poly2a")]["n_above_100"])))
# statements of the main text
assert [V[f"po.{g}.te"] for g in GASES] == ["6.9", "5.3", "2.3"] and [V[f"po.{g}.cv"] for g in GASES] == ["7.5", "5.6", "2.6"] and [V[f"ua.{g}.te"] for g in GASES] == ["6.9", "5.0", "2.7"], "main text: polynomial of degree 2 and target without ln K(0)"
assert all(float(b1row(g, 2)["diff_lo"]) < 0 < float(b1row(g, 2)["diff_hi"]) for g in GASES), "main text: paired CIs of the polynomial on the test set include zero"
assert float(B3[("CO2", 298, "poly2a")]["diff_lo"]) < 0 < float(B3[("CO2", 298, "poly2a")]["diff_hi"]) and all(float(B3[(g, 298, "poly2a")]["diff_lo"]) > 0 for g in ("CH4", "N2")), "main text: cross-validation, GBT better for CH4 and N2"
assert [V[f"po.{g}.n200"] for g in GASES] == ["7.5", "5.7", "2.5"] and [V[f"po.{g}.gbt200"] for g in GASES] == ["9.0", "6.3", "3.0"], "main text: 200 training MOFs"
assert (V["po.tail.poly"], V["po.tail.gbt"]) == ("718", "131"), "main text and SI: largest error of a structure in the cross-validation"
# ---- truncation at the largest macrostate (calc_C)
C1 = {(r["gas"], int(float(r["T_K"])), r["route"], r["filter"]): r for r in rd47("c1_window.csv")}; rows = []
for g in GASES:
    for T in (250, 260, 270, 278, 298, 318, 330, 340, 350):
        for k in ("kn3", "kn3x", "kn3_geow", "langmuir"): assert abs(float(C1[(g, T, k, "a")]["rmsre_median"]) - float(TRG[(g, T, )][f"{k}_median"])) < 1e-9, (g, T, k)
for T in (250, 260, 270, 278):
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{7}}{{l}}{{\emph{{{T} K}} (pressures excluded: " + ", ".join(f"{F(100 * (1 - float(C1[(g, T, 'kn3', 'b')]['frac_points_pass'])))}\\%" for g in GASES) + r")} \\")
    for k, lab in (("langmuir", "Langmuir model"), ("kn3_geow", "Widom-only model"), ("kn3", r"$K(x)$ model"), ("kn3x", r"Extended $K(x)$ model")):
        rows.append(rf"\quad {lab} & " + " & ".join(f"{F(C1[(g, T, k, 'a')]['rmsre_median'])} & {F(C1[(g, T, k, 'b')]['rmsre_median'])}" for g in GASES) + r" \\")
write("trunc", rows)
for g in GASES:
    put(f"tw.{g}.excl", F(100 * (1 - float(C1[(g, 250, "kn3", "b")]["frac_points_pass"])), 0)); put(f"tw.{g}.a", F(C1[(g, 250, "kn3", "a")]["rmsre_median"])); put(f"tw.{g}.b", F(C1[(g, 250, "kn3", "b")]["rmsre_median"]))
    put(f"tw.{g}.pmax", F(C1[(g, 250, "kn3", "b")]["pmax_kept_median_bar"], 0)); put(f"tw.{g}.nall", str(201 - int(C1[(g, 250, "kn3", "b")]["n_mof_all47"])))
dmax = max(abs(float(C1[(g, T, "kn3", "b")]["rmsre_median"]) - float(C1[(g, T, "kn3", "a")]["rmsre_median"])) for g in GASES for T in (260, 270, 278, 298, 318, 330, 340, 350)); put("tw.dmax", F(dmax)); assert dmax < 0.1
dall = max(abs(float(C1[(g, T, k, "b")]["rmsre_median"]) - float(C1[(g, T, k, "a")]["rmsre_median"])) for g in GASES for T in (250, 260, 270, 278, 298, 318, 330, 340, 350) for k in ("kn3", "kn3x", "kn3_geow", "langmuir")); put("tw.dall", F(dall))
assert [V[f"tw.{g}.excl"] for g in GASES] == ["4", "5", "9"] and [V[f"tw.{g}.b"] for g in GASES] == ["5.7", "4.8", "2.6"] and [V[f"tw.{g}.a"] for g in GASES] == ["5.9", "4.8", "2.5"], "main text: errors at 250 K without the truncated pressures"
# second-order term at 318, 350, 373, and 400 K (replaces the rows at 348 and 398 K)
SO47 = {(r["gas"], int(float(r["T_K"]))): r for r in rd47("c2_second_order.csv")}
for g in GASES:
    for T in (318, 373): assert abs(float(SO47[(g, T)]["change_median"]) - float(SO[(g, T)]["change_median"])) < 1e-9 and abs(float(SO47[(g, T)]["change_max"]) - float(SO[(g, T)]["change_max"])) < 1e-9
    for T in (350, 400): assert abs(float(SO47[(g, T)]["change_median"]) - float(TRG[(g, T)]["second_order_median"])) < 1e-9 and abs(float(SO47[(g, T)]["change_p90"]) - float(TRG[(g, T)]["second_order_p90"])) < 1e-9
write("second", [f"{T} & " + " & ".join(f"{F(SO47[(g, T)]['change_median'])} & {F(SO47[(g, T)]['change_p90'])} & {F(SO47[(g, T)]['change_max'])}" for g in GASES) + r" \\" for T in (318, 350, 373, 400)])
# P*_N of eq 5 of the main text: MPDs for which it does not increase with N
MO = {(r["gas"], r["set"]): r for r in rd47("c3_monotonic.csv")}
for g in GASES:
    for key, s in (("ref", "reference_all_2064"), ("reft", "reference_test_201"), ("kn3", "kn3"), ("ext", "kn3x"), ("geow", "kn3_geow")): put(f"mo.{g}.{key}", str(int(MO[(g, s)]["n_not_strictly_decreasing"])))
    put(f"mo.{g}.kn3.last", str(int(MO[(g, "kn3")]["n_largest_increase_at_x_gt_0p9"]))); assert int(MO[(g, "kn3")]["n_mean_isotherm_increasing_fine"]) == int(MO[(g, "kn3")]["n_not_strictly_decreasing"]) and int(MO[(g, "reference_all_2064")]["n_mean_isotherm_increasing_fine"]) == int(MO[(g, "reference_all_2064")]["n_not_strictly_decreasing"])
assert [V[f"mo.{g}.ref"] for g in GASES] == ["59", "11", "1"], "main text: reference MPDs for which P*_N does not increase with N"
# ---- test MOFs with a nearly identical training structure, and cross-validation over clusters (calc_A)
A1 = {r["criterion"]: r for r in rd47("a1_counts.csv")}; A2 = {(r["gas"], r["route"], r["subset"]): r for r in rd47("a2_subset_errors.csv")}
A2P = {(r["gas"], r["subset"], r["first"], r["second"]): r for r in rd47("a2_paired.csv")}; A2T = {(r["gas"], int(float(r["T"])), r["route"], r["subset"]): r for r in rd47("a2_subset_temperature.csv")}
for c in "GSW": put(f"nt.{c}.n", str(int(A1[c]["test_with_twin_in_train"]))); put(f"nt.{c}.g", str(int(A1[c]["groups_with_twin_in_train"])))
put("nt.G.tv", str(int(A1["G"]["test_with_twin_in_train_or_val"]))); put("nt.G.no", str(int(A2[("CO2", "kn3", "no_twin_G")]["n_mof"]))); put("nt.G.nog", str(int(A2[("CO2", "kn3", "no_twin_G")]["n_group"])))
assert (V["nt.G.n"], V["nt.G.no"]) == ("40", "161") and all(abs(float(A2[(g, k, "all")]["median"]) - float(SM[(g, k)]["rmsre_median"])) < 1e-9 for g in GASES for k in ("kn3", "kn3_geow", "langmuir", "all_kh", "all"))
RK = (("langmuir", "Langmuir model", "lang"), ("kn3_geow", "Widom-only model", "geow"), ("kn3", r"$K(x)$ model", "kn3"), ("kn3x", r"Extended $K(x)$ model", "ext"), ("all_kh", r"Structure descriptors and $\KH$", "allkh"), ("all", "Structure descriptors", "all"))
write("twins", [f"{lab} & " + " & ".join(f"{F(A2[(g, k, 'all')]['median'])} & {F(A2[(g, k, 'no_twin_G')]['median'])} & {F(A2[(g, k, 'twin_G')]['median'])}" for g in GASES) + r" \\" for k, lab, _ in RK])
for g in GASES:
    for k, _, kk in RK:
        for sub, sk in (("no_twin_G", "no"), ("twin_G", "tw"), ("no_twin_S", "noS"), ("no_twin_W", "noW")): put(f"nt.{g}.{kk}.{sk}", F(A2[(g, k, sub)]["median"]))
    put(f"nt.{g}.kn3.nolo", F(A2[(g, "kn3", "no_twin_G")]["ci_lo"])); put(f"nt.{g}.kn3.nohi", F(A2[(g, "kn3", "no_twin_G")]["ci_hi"]))
    for T in (250, 350): put(f"nt.{g}.kn3.T{T}", F(A2T[(g, T, "kn3", "no_twin_G")]["median"]))
    r = A2P[(g, "no_twin_G", "kn3", "all_kh")]; put(f"nt.{g}.kd", SG(r["diff_median"], 2)); put(f"nt.{g}.kdlo", SG(r["ci_lo"], 2)); put(f"nt.{g}.kdhi", SG(r["ci_hi"], 2)); assert float(r["ci_lo"]) < 0 < float(r["ci_hi"]), "main text: K(x) against descriptors with K_H without the nearly identical MOFs"
put("nt.W.no", str(int(A2[("CO2", "kn3", "no_twin_W")]["n_mof"]))); put("nt.S.no", str(int(A2[("CO2", "kn3", "no_twin_S")]["n_mof"])))
A3 = {(r["gas"], r["variant"], r["seed"]): r for r in rd47("a3_seeds.csv")}; MS = "mean of 3 seeds (min to max in the CI columns)"; CS = rd47("a3_cluster_sizes.csv")
put("cl.n", I(sum(int(r["clusters_G"]) for r in CS))); put("cl.single", I(next(int(r["clusters_G"]) for r in CS if r["size"] == "1"))); put("cl.gsingle", I(next(int(r["parent_groups"]) for r in CS if r["size"] == "1")))
assert sum(int(r["parent_groups"]) for r in CS) == 1633 and sum(int(r["size"]) * int(r["clusters_G"]) for r in CS) == 2064 and V["cl.gsingle"] == "1,512"
rows = []
for v, lab in (("baseline", r"$K(x)$ model"), ("A", r"Extended $K(x)$ model")):
    for g in GASES: assert abs(float(A3[(g, v, "2025")]["parent_group_cv"]) - float(XA[(g, "five-fold cross-validation", "kx" if v == "baseline" else "kx_ext")]["rmsre_median"])) < 1e-6
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{4}}{{l}}{{\emph{{{lab}}}}} \\")
    rows.append(r"\quad Folds from parent groups & " + " & ".join(F(A3[(g, v, "2025")]["parent_group_cv"]) for g in GASES) + r" \\")
    rows.append(r"\quad Folds from clusters & " + " & ".join(F(A3[(g, v, "2025")]["cluster_cv"]) for g in GASES) + r" \\")
    rows.append(r"\quad\quad Difference of the medians & " + " & ".join(f"{NEG(A3[(g, v, '2025')]['difference_of_medians'], 2)} ({NEG(A3[(g, v, '2025')]['dm_ci_lo'], 2)}, {NEG(A3[(g, v, '2025')]['dm_ci_hi'], 2)})" for g in GASES) + r" \\")
    rows.append(r"\quad Folds from clusters, mean of three seeds & " + " & ".join(F(A3[(g, v, MS)]["cluster_cv"]) for g in GASES) + r" \\")
    for g in GASES: put(f"cl.{g}.{'kx' if v == 'baseline' else 'ext'}", F(A3[(g, v, "2025")]["cluster_cv"])); put(f"cl.{g}.{'kx' if v == 'baseline' else 'ext'}.m3", F(A3[(g, v, MS)]["cluster_cv"])); assert float(A3[(g, v, "2025")]["dm_ci_lo"]) > 0
write("clustercv", rows)
assert [V[f"nt.{g}.kn3.no"] for g in GASES] == ["7.2", "5.2", "2.8"] and [V[f"nt.{g}.kn3.tw"] for g in GASES] == ["5.0", "3.0", "1.0"] and [V[f"nt.{g}.lang.no"] for g in GASES] == ["17.5", "12.3", "6.4"], "main text: errors without the nearly identical MOFs"
assert [V[f"nt.{g}.ext.no"] for g in GASES] == ["5.9", "4.8", "2.3"] and [V[f"nt.{g}.geow.no"] for g in GASES] == ["11.6", "9.4", "4.7"] and [V[f"nt.{g}.allkh.no"] for g in GASES] == ["9.1", "5.7", "2.4"], "main text: other models without the nearly identical MOFs"
assert [V[f"cl.{g}.kx"] for g in GASES] == ["7.8", "5.6", "2.5"], "main text: cross-validation over clusters"
# retraining without the training MOFs that are nearly identical to a test MOF (calc_A, a2b_purge.py)
A2B = {(r["gas"], r["route"], r["training_set"], r["subset"]): r for r in rd47("a2b_purge.csv")}
put("pg.n", str(int(A2B[("CO2", "kn3", "purge_G", "all")]["n_removed"])))
for g in GASES:
    assert abs(float(A2B[(g, "kn3", "full", "all")]["median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9
    put(f"pg.{g}.all", F(A2B[(g, "kn3", "purge_G", "all")]["median"])); put(f"pg.{g}.tw", F(A2B[(g, "kn3", "purge_G", "twin_G")]["median"]))
# ---- Widom-only model: first stage with out-of-fold predictions of N_max for the regressor of U_sat (calc_D)
DR = rd47("d_results.csv"); dsel = lambda pre, g, seed=None: [r for r in DR if r["section"].startswith(pre) and r["gas"] == g and (seed is None or r["inner_seed"] == seed)]
for g in GASES:
    st = dsel("D1", g)[0]; assert abs(float(st["rmsre_median"]) - float(SM[(g, "kn3_geow")]["rmsre_median"])) < 1e-9
    ne = dsel("D2", g, "11")[0]; nc = dsel("D3", g)[0]
    put(f"wd.{g}.nest", F(ne["rmsre_median"])); put(f"wd.{g}.nd", SG(ne["paired_diff_to_stored"], 2)); put(f"wd.{g}.ndlo", SG(ne["paired_lo"], 2)); put(f"wd.{g}.ndhi", SG(ne["paired_hi"], 2)); put(f"wd.{g}.noch", F(nc["rmsre_median"]))
    assert float(ne["paired_lo"]) < 0 < float(ne["paired_hi"]) and float(nc["paired_lo"]) < 0 < float(nc["paired_hi"])
    put(f"wd.{g}.neutral", F(max(abs(float(r["rmsre_median"]) - float(st["rmsre_median"])) for r in dsel("D4", g)), 2)); put(f"wd.{g}.nneutral", str(len(dsel("D4", g))))
# Widom-only model against the K(x) model by pressure range, one definition for the test set and the nested cross-validation (calc_D, d5_pressure.py and d5_cv.py)
D5T = {(r["gas"], r["route"], r["pressure_range"]): r for r in rd47("d5_pressure_test.csv")}; D5C = {(r["gas"], r["pressure_range"]): r for r in rd47("d5_cv.csv")}
for g in GASES:
    for rk, kk in (("below_1bar", "lo"), ("1_to_10bar", "mid"), ("from_10bar", "hi")):
        t = D5T[(g, "kn3_geow", rk)]; c = D5C[(g, rk)]
        put(f"wp.{g}.te.{kk}", SG(t["paired_diff_to_kn3"], 1)); put(f"wp.{g}.te.{kk}.lo", SG(t["paired_lo"], 1)); put(f"wp.{g}.te.{kk}.hi", SG(t["paired_hi"], 1))
        put(f"wp.{g}.cv.{kk}", SG(c["paired_diff_widom_only_minus_kx"], 1)); put(f"wp.{g}.cv.{kk}.lo", SG(c["paired_lo"], 2)); put(f"wp.{g}.cv.{kk}.hi", SG(c["paired_hi"], 2))
_t = lambda g, rk: round(float(D5T[(g, "kn3_geow", rk)]["paired_diff_to_kn3"]), 1); _c = lambda g, rk: round(float(D5C[(g, rk)]["paired_diff_widom_only_minus_kx"]), 1)
assert [_t(g, "below_1bar") for g in GASES] == [0.8, 0.0, -0.0] and [_t(g, "1_to_10bar") for g in GASES] == [1.5, 1.6, 0.2] and [_t(g, "from_10bar") for g in GASES] == [3.7, 5.3, 2.6], "main text: Widom-only model by pressure range, test set"
assert [_c(g, "below_1bar") for g in GASES] == [0.3, 0.0, 0.0] and [_c(g, "1_to_10bar") for g in GASES] == [1.9, 0.8, 0.2] and [_c(g, "from_10bar") for g in GASES] == [4.2, 4.0, 2.0], "main text: Widom-only model by pressure range, nested cross-validation"
assert (round(float(D5T[("CO2", "kn3_geow", "below_1bar")]["paired_lo"]), 1), round(float(D5T[("CO2", "kn3_geow", "below_1bar")]["paired_hi"]), 1)) == (-0.1, 2.0) and all(abs(float(D5T[(g, "kn3_geow", "below_1bar")]["paired_diff_to_kn3"])) < 0.1 for g in ("CH4", "N2"))
# ---- further statements of the main text (round 2)
assert [V[f"pg.{g}.all"] for g in GASES] == ["7.2", "5.5", "2.5"] and V["pg.n"] == "78", "main text: K(x) model trained without the training MOFs that are nearly identical to a test MOF"
_rec = {g: float(SM[(g, "kn3")]["rmsre_median"]) for g in GASES}; _cvr = {g: float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"]) for g in GASES}
_rise = [float(A2[(g, "kn3", "no_twin_G")]["median"]) - _rec[g] for g in GASES] + [float(A2B[(g, "kn3", "purge_G", "all")]["median"]) - _rec[g] for g in GASES] + [float(A3[(g, "baseline", "2025")]["cluster_cv"]) - _cvr[g] for g in GASES]
assert (round(min(_rise), 1), round(max(_rise), 1)) == (0.2, 0.8), ("main text: three controls for nearly identical structures", _rise)
_cl = [float(A3[(g, v, "2025")]["cluster_cv"]) - float(A3[(g, v, "2025")]["parent_group_cv"]) for g in GASES for v in ("baseline", "A")]; assert (round(min(_cl), 1), round(max(_cl), 1)) == (0.2, 0.5), ("SI S4.1: rise in the cluster cross-validation", _cl)
assert [mp_ for mp_ in open(OUT / "mpderr.tex").read().split("\n")[:3]] and [l.split("&")[1].strip() for l in open(OUT / "mpderr.tex").read().strip().split("\n")] == ["0.50", "0.39", "0.08"] and [l.split("&")[4].strip() for l in open(OUT / "mpderr.tex").read().strip().split("\n")] == ["1.30", "0.80", "0.46"], "main text: errors of ln K"
assert [V[f"mo.{g}.kn3"] for g in GASES] == ["10", "17", "6"], "main text: predicted MPDs with a non-monotonic P*_N"
assert [V[f"ps.{g}.geow.hi"] for g in GASES] == ["7.4", "8.7", "5.4"] and [V[f"ps.{g}.langmuir.hi"] for g in GASES] == ["9.9", "9.1", "6.9"], "main text: Widom-only and Langmuir models at and above 10 bar"
_dd = [abs(float(b1row(g, d)["rmsre_median"]) - _rec[g]) for g in GASES for d in (2, 3)] + [abs(float(B3[(g, 298, f"poly{d}a")]["median_rmsre"]) - _cvr[g]) for g in GASES for d in (2, 3)]
assert max(_dd) < 0.6, ("main text: GBT against polynomials of degree two and three", _dd)
assert [V[f"s.{g}.kn3.p90"] if f"s.{g}.kn3.p90" in V else None for g in GASES] in ([None, None, None], ["16.5", "12.7", "7.2"])
