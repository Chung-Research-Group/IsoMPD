# Version 48: tables and numbers of the controls for the split of version 48 (tables/v48; scripts in /home/claude/x/v48/calc_*). Executed by si_tables.py in its namespace.
T47 = TAB / "v48"; rd47 = lambda name: list(csv.DictReader(open(T47 / name)))
# ---- regression with a polynomial and target without the subtraction of ln K(0) (calc_B)
B1 = rd47("b1_test.csv"); B3 = {(r["gas"], int(float(r["T"])), r["model"]): r for r in rd47("b3_cv.csv")}; B5 = rd47("b5_target.csv"); B5C = {r["gas"]: r for r in rd47("b5_target_cv.csv")}
def b1row(g, deg):
    if deg is None: rr = [r for r in B1 if r["gas"] == g and r["model"].startswith("GBT K(x), stored")]
    else: rr = [r for r in B1 if r["gas"] == g and r["degree"] == str(deg) and r["regression"] == "RidgeCV" and r["n_inputs"] == "4"]
    assert len(rr) == 1, (g, deg, len(rr)); return rr[0]
b5row = lambda g: [r for r in B5 if r["gas"] == g and r["model"].startswith("GBT, target ln[K(x)/M], node x = 0")][0]
for g in GASES: assert abs(float(b1row(g, None)["rmsre_median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9 and abs(float(B3[(g, 298, "gbt_refit")]["median_rmsre"]) - float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"])) < 1e-6
cell = lambda r: f"{F(r['rmsre_median'])} ({F(r['rmsre_lo'])} to {F(r['rmsre_hi'])}) & {F(r['rmsre_p90'])}"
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
write("polylearn", [f"{I(n)} & " + " & ".join(f"{F(B4[(g, n)]['gbt_mean'])} & {F(B4[(g, n)]['poly2a_mean'])}" for g in GASES) + r" \\" for n in (50, 100, 200, 400, 800, 1470)])
for g in GASES:
    for n in (50, 200): put(f"po.{g}.n{n}", F(B4[(g, n)]["poly2a_mean"])); put(f"po.{g}.gbt{n}", F(B4[(g, n)]["gbt_mean"]))
TL = {(r["gas"], r["model"]): r for r in rd47("b3_cv_tail.csv")}; put("po.tail.poly", F(TL[("CO2", "poly2a")]["max"], 0)); put("po.tail.gbt", F(TL[("CO2", "gbt_record")]["max"], 0)); put("po.tail.n", str(int(TL[("CO2", "poly2a")]["n_above_100"])))
# statements of the main text
assert [V[f"po.{g}.te"] for g in GASES] == ["6.9", "5.6", "2.5"] and [V[f"po.{g}.cv"] for g in GASES] == ["7.6", "5.9", "2.7"] and [V[f"ua.{g}.te"] for g in GASES] == ["7.5", "6.1", "3.2"], "main text: polynomial of degree 2 and target without ln K(0)"
assert all(float(b1row(g, 2)["diff_lo"]) < 0 < float(b1row(g, 2)["diff_hi"]) for g in GASES), "main text: paired CIs of the polynomial on the test set include zero"
assert float(B3[("CO2", 298, "poly2a")]["diff_hi"]) < 0 and all(float(B3[(g, 298, "poly2a")]["diff_lo"]) < 0 < float(B3[(g, 298, "poly2a")]["diff_hi"]) for g in ("CH4", "N2")) and (round(float(B3[("CO2", 298, "poly2a")]["diff_to_gbt_median"]), 1), round(float(B3[("CO2", 298, "poly2a")]["diff_lo"]), 1), round(float(B3[("CO2", 298, "poly2a")]["diff_hi"]), 1)) == (-0.5, -0.7, -0.3), "main text: cross-validation, polynomial more accurate for CO2; CIs include zero for CH4 and N2"
assert [V[f"po.{g}.n200"] for g in GASES] == ["7.7", "5.8", "2.9"] and [V[f"po.{g}.gbt200"] for g in GASES] == ["8.8", "7.1", "3.2"], "main text: 200 training MOFs"
assert (V["po.tail.poly"], V["po.tail.gbt"]) == ("977", "108"), "main text and SI: largest error of a structure in the cross-validation"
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
dmax = max(abs(float(C1[(g, T, "kn3", "b")]["rmsre_median"]) - float(C1[(g, T, "kn3", "a")]["rmsre_median"])) for g in GASES for T in (260, 270, 278, 298, 318, 330, 340, 350)); put("tw.dmax", F(dmax)); assert F(dmax) == "0.2", "main text: truncated pressures at the temperatures other than 250 K"
dall = max(abs(float(C1[(g, T, k, "b")]["rmsre_median"]) - float(C1[(g, T, k, "a")]["rmsre_median"])) for g in GASES for T in (250, 260, 270, 278, 298, 318, 330, 340, 350) for k in ("kn3", "kn3x", "kn3_geow", "langmuir")); put("tw.dall", F(dall))
assert [V[f"tw.{g}.excl"] for g in GASES] == ["4", "5", "9"] and [V[f"tw.{g}.b"] for g in GASES] == ["6.2", "5.9", "3.0"] and [V[f"tw.{g}.a"] for g in GASES] == ["6.3", "5.9", "2.9"], "main text: errors at 250 K without the truncated pressures"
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
# ---- clusters, sets, and cross-validation (version 48; /home/claude/x/v48/calc_S)
CK = {r["key"]: int(r["value"]) for r in rd47("s2_counts.csv")}
for k_, key_ in (("clusters", "ck.n"), ("clusters_single", "ck.single"), ("cluster_largest", "ck.largest"), ("clusters_10_or_more", "ck.ge10"), ("parent_groups", "ck.pg"), ("parent_groups_single", "ck.pgsingle"),
                 ("clusters_with_two_or_more_parent_groups", "ck.multi"), ("unused_from_training", "ck.rmtrain"), ("unused_from_validation", "ck.rmval"), ("unused", "ck.unused"), ("train", "ck.train"), ("validation", "ck.val"),
                 ("test", "ck.test"), ("test_evaluated", "ck.testused"), ("test_clusters", "ck.testcl"), ("test_with_removed_structure", "ck.testhas"), ("train_without_same_mass", "ck.trainM"), ("clusters_with_same_mass", "ck.clM"),
                 ("train_validation_shared_clusters", "ck.tvshared"), ("test_clusters_all206", "ck.testcl206")): put(key_, I(CK[k_]))
put("ck.notused", I(CK["unused"] + CK["validation"])); assert V["ck.notused"] == "388", "Figure 2b: structures that are not used"
put("ck.train0", I(CK["train"] + CK["unused_from_training"])); put("ck.val0", I(CK["validation"] + CK["unused_from_validation"])); put("ck.testno", I(CK["test_evaluated"] - CK["test_with_removed_structure"]))
assert (CK["structures"], CK["clusters"], CK["parent_groups"], CK["train"], CK["validation"], CK["test"], CK["unused"], CK["test_evaluated"], CK["test_clusters"]) == (2064, 1315, 1633, 1470, 182, 206, 206, 201, 165), "main text: clusters and sets"
assert (V["ck.single"], V["ck.rmtrain"], V["ck.rmval"], V["ck.train0"], V["ck.val0"]) == ("1,072", "183", "23", "1,653", "205"), "main text: clusters and sets"
assert (V["sp.train"], str(V["sp.val"]), str(V["sp.test"]), V["sp.gall"], str(V["sp.testused"]), str(V["sp.gtestused"])) == ("1,470", "182", "206", "1,315", "201", "165"), "S4: sets of the split file agree with the cluster counts"
A1 = {r["criterion"]: r for r in rd47("a1_counts.csv")}                                                   # direct comparison of the test MOFs with the training set of the first assignment (version 47)
for c_ in "GSW": put(f"nt.{c_}.n", str(int(A1[c_]["test_with_twin_in_train"])))
TS = {(r["gas"], r["model"], r["training_set"]): r for r in rd47("s2_training_sets.csv")}; SUBS = {(r["gas"], r["model"], r["training_set"], r["subset"]): r for r in rd47("s2_subsets.csv")}
for g in GASES: assert abs(float(TS[(g, "kx", "record")]["median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9 and abs(float(TS[(g, "ext", "record")]["median"]) - float(SM[(g, "kn3x")]["rmsre_median"])) < 1e-9, "S4.1: training set of record reproduces the stored routes"
rows = []
for mk, lab in (("kx", r"$K(x)$ model"), ("ext", r"Extended $K(x)$ model")):
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{4}}{{l}}{{\emph{{{lab}}}}} \\")
    for sk, sl in (("record", f"Training set of the main text ({V['ck.train']} structures)"), ("with_removed", f"With the {V['ck.rmtrain']} removed structures ({V['ck.train0']})"), ("without_same_mass", f"Also without structures of equal cell mass ({V['ck.trainM']})")):
        rows.append(rf"\quad {sl} & " + " & ".join(f"{F(TS[(g, mk, sk)]['median'])} ({F(TS[(g, mk, sk)]['ci_lo'])} to {F(TS[(g, mk, sk)]['ci_hi'])})" for g in GASES) + r" \\")
        for g in GASES:
            put(f"ts.{g}.{mk}.{sk}", F(TS[(g, mk, sk)]["median"]))
            if sk != "record": put(f"ts.{g}.{mk}.{sk}.d", SG(TS[(g, mk, sk)]["diff_to_record_median"], 2)); put(f"ts.{g}.{mk}.{sk}.dlo", SG(TS[(g, mk, sk)]["diff_lo"], 2)); put(f"ts.{g}.{mk}.{sk}.dhi", SG(TS[(g, mk, sk)]["diff_hi"], 2))
    for g in GASES:
        for sk in ("record", "with_removed"):
            for sub, su in (("with_removed_structure", "has"), ("without", "no")): put(f"ss.{g}.{mk}.{sk}.{su}", F(SUBS[(g, mk, sk, sub)]["median"]))
write("clsets", rows)
CVF = {(r["gas"], r["model"]): r for r in rd47("s2_cv_folds.csv")}; rows = []
for mk, lab in (("kx", r"$K(x)$ model"), ("ext", r"Extended $K(x)$ model")):
    for g in GASES: assert abs(float(CVF[(g, mk)]["cluster_folds_record"]) - float(XA[(g, "five-fold cross-validation", "kx" if mk == "kx" else "kx_ext")]["rmsre_median"])) < 1e-4, "S4.1: cross-validation of record"
    sd = {g: [float(CVF[(g, mk)][f"cluster_folds_seed{s_}"]) for s_ in (2025, 2026, 2027)] for g in GASES}
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{4}}{{l}}{{\emph{{{lab}}}}} \\")
    rows.append(r"\quad Folds from clusters (main text) & " + " & ".join(F(CVF[(g, mk)]["cluster_folds_record"]) for g in GASES) + r" \\")
    rows.append(r"\quad Folds from clusters, three other assignments & " + " & ".join(f"{F(min(sd[g]))} to {F(max(sd[g]))}" for g in GASES) + r" \\")
    rows.append(r"\quad Folds from parent groups & " + " & ".join(F(CVF[(g, mk)]["parent_group_folds"]) for g in GASES) + r" \\")
    rows.append(r"\quad Folds from clusters that also join equal cell masses & " + " & ".join(F(CVF[(g, mk)]["cluster_same_mass_folds"]) for g in GASES) + r" \\")
    for g in GASES:
        put(f"cl.{g}.{mk}", F(CVF[(g, mk)]["cluster_folds_record"])); put(f"cl.{g}.{mk}.pg", F(CVF[(g, mk)]["parent_group_folds"])); put(f"cl.{g}.{mk}.m", F(CVF[(g, mk)]["cluster_same_mass_folds"]))
        put(f"cl.{g}.{mk}.smin", F(min(sd[g]))); put(f"cl.{g}.{mk}.smax", F(max(sd[g])))
write("clustercv", rows)
RS = {(r["gas"], r["model"]): r for r in rd47("s2_random_sets.csv")}; rows = []
for mk, lab in (("kx", r"$K(x)$ model"), ("ext", r"Extended $K(x)$ model")):
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{4}}{{l}}{{\emph{{{lab}}}}} \\")
    rows.append(r"\quad Cross-validation, all structures & " + " & ".join(F(RS[(g, mk)]["cv_all"]) for g in GASES) + r" \\")
    rows.append(r"\quad Random sets, mean (standard deviation) & " + " & ".join(f"{F(RS[(g, mk)]['mean'])} ({F(RS[(g, mk)]['sd'], 2)})" for g in GASES) + r" \\")
    rows.append(r"\quad Random sets, 2.5th to 97.5th percentile & " + " & ".join(f"{F(RS[(g, mk)]['p2_5'])} to {F(RS[(g, mk)]['p97_5'])}" for g in GASES) + r" \\")
    rows.append(r"\quad Test set (percentile among the random sets) & " + " & ".join(f"{F(RS[(g, mk)]['test_set_record'])} ({F(RS[(g, mk)]['percentile_of_test_set_record'], 0)})" for g in GASES) + r" \\")
    for g in GASES:
        r_ = RS[(g, mk)]; assert abs(float(r_["test_set_record"]) - float(TS[(g, mk, "record")]["median"])) < 1e-9
        put(f"rs.{g}.{mk}.lo", F(r_["p2_5"])); put(f"rs.{g}.{mk}.hi", F(r_["p97_5"])); put(f"rs.{g}.{mk}.sd", F(r_["sd"], 2)); put(f"rs.{g}.{mk}.pct", F(r_["percentile_of_test_set_record"], 0)); put(f"rs.{g}.{mk}.mean", F(r_["mean"]))
write("randsets", rows)
assert all(float(RS[(g, mk)]["p2_5"]) < float(RS[(g, mk)]["test_set_record"]) < float(RS[(g, mk)]["p97_5"]) for g in ("CH4", "N2") for mk in ("kx", "ext")) and all(float(RS[("CO2", mk)]["test_set_record"]) < float(RS[("CO2", mk)]["p2_5"]) and float(RS[("CO2", mk)]["percentile_of_test_set_record"]) < 2.5 for mk in ("kx", "ext")), "main text and S4.1 (version 89): the test-set medians lie within the central 95% of random test sets for CH4 and N2 and below it for CO2"
# cross-validation: Langmuir model for all structures (calc_S/s3_cv_more.py)
CVM = {(r["gas"], r["model"]): r for r in rd47("s3_cv_models.csv")}
for g in GASES:
    assert abs(float(CVM[(g, "kx")]["median"]) - float(CVF[(g, "kx")]["cluster_folds_record"])) < 1e-4 and abs(float(CVM[(g, "langmuir_test_set")]["median"]) - float(SM[(g, "langmuir")]["rmsre_median"])) < 1e-9
    r_ = CVM[(g, "langmuir")]; put(f"cvl.{g}", F(r_["median"])); put(f"cvl.{g}.lo", F(r_["ci_lo"])); put(f"cvl.{g}.hi", F(r_["ci_hi"])); put(f"cvl.{g}.d", NEG(r_["kx_minus_model_median"], 1)); put(f"cvl.{g}.dlo", NEG(r_["diff_lo"], 1)); put(f"cvl.{g}.dhi", NEG(r_["diff_hi"], 1))
    put(f"cvl.{g}.frac", F(100 * float(r_["frac_clusters_kx_better"]), 0)); put(f"cvk.{g}.lo", F(CVM[(g, "kx")]["ci_lo"])); put(f"cvk.{g}.hi", F(CVM[(g, "kx")]["ci_hi"]))
# UMAP projection of the structures (figs/fig_umap_si.py)
UM = {r["key"]: r["value"] for r in rd47("umap_stats.csv")}; put("um.nin", UM["n_inputs"]); put("um.nnb", UM["n_neighbors"]); put("um.md", UM["min_dist"]); put("um.tt", F(UM["test_to_training_median"], 2)); put("um.trtr", F(UM["training_to_training_median"], 2))
put("um.tu", F(UM["test_to_training_or_unused_median"], 2)); put("um.nun", UM["test_nearest_is_unused"]); assert (UM["n_inputs"], UM["n_test"]) == ("17", "206") and float(UM["test_to_training_median"]) > float(UM["training_to_training_median"])
# ---- Widom-only model: first stage with out-of-fold predictions of N_max for the regressor of U_sat (calc_D)
DR = rd47("d_results.csv"); dsel = lambda pre, g, seed=None: [r for r in DR if r["section"].startswith(pre) and r["gas"] == g and (seed is None or r["inner_seed"] == seed)]
for g in GASES:
    st = dsel("D1", g)[0]; assert abs(float(st["rmsre_median"]) - float(SM[(g, "kn3_geow")]["rmsre_median"])) < 1e-9
    ne = dsel("D2", g, "11")[0]; nc = dsel("D3", g)[0]
    put(f"wd.{g}.nest", F(ne["rmsre_median"])); put(f"wd.{g}.nd", SG(ne["paired_diff_to_stored"], 2)); put(f"wd.{g}.ndlo", SG(ne["paired_lo"], 2)); put(f"wd.{g}.ndhi", SG(ne["paired_hi"], 2)); put(f"wd.{g}.noch", F(nc["rmsre_median"]))
    assert (float(ne["paired_lo"]) < 0 < float(ne["paired_hi"]) or (g == "CO2" and -0.3 < float(ne["paired_lo"]) < float(ne["paired_hi"]) < 0)) and float(nc["paired_lo"]) < 0 < float(nc["paired_hi"]), "S5 (version 89): CIs of the nested variants include zero, except CO2 with out-of-fold predictions"
    put(f"wd.{g}.neutral", F(max(abs(float(r["rmsre_median"]) - float(st["rmsre_median"])) for r in dsel("D4", g)), 2)); put(f"wd.{g}.nneutral", str(len(dsel("D4", g))))
# Widom-only model against the K(x) model by pressure range, one definition for the test set and the nested cross-validation (calc_D, d5_pressure.py and d5_cv.py)
D5T = {(r["gas"], r["route"], r["pressure_range"]): r for r in rd47("d5_pressure_test.csv")}; D5C = {(r["gas"], r["pressure_range"]): r for r in rd47("d5_cv.csv")}
for g in GASES:
    for rk, kk in (("below_1bar", "lo"), ("1_to_10bar", "mid"), ("from_10bar", "hi")):
        t = D5T[(g, "kn3_geow", rk)]; c = D5C[(g, rk)]
        put(f"wp.{g}.te.{kk}", SG(t["paired_diff_to_kn3"], 1)); put(f"wp.{g}.te.{kk}.lo", SG(t["paired_lo"], 1)); put(f"wp.{g}.te.{kk}.hi", SG(t["paired_hi"], 1))
        put(f"wp.{g}.cv.{kk}", SG(c["paired_diff_widom_only_minus_kx"], 1)); put(f"wp.{g}.cv.{kk}.lo", SG(c["paired_lo"], 2)); put(f"wp.{g}.cv.{kk}.hi", SG(c["paired_hi"], 2))
_t = lambda g, rk: round(float(D5T[(g, "kn3_geow", rk)]["paired_diff_to_kn3"]), 1); _c = lambda g, rk: round(float(D5C[(g, rk)]["paired_diff_widom_only_minus_kx"]), 1)
assert [_t(g, "below_1bar") for g in GASES] == [0.5, 0.1, 0.0] and [_t(g, "1_to_10bar") for g in GASES] == [1.9, 1.5, 0.7] and [_t(g, "from_10bar") for g in GASES] == [4.9, 6.5, 4.1], "main text: Widom-only model by pressure range, test set"
assert [_c(g, "below_1bar") for g in GASES] == [0.8, 0.0, 0.0] and [_c(g, "1_to_10bar") for g in GASES] == [2.6, 1.2, 0.4] and [_c(g, "from_10bar") for g in GASES] == [5.1, 4.9, 3.2], "main text: Widom-only model by pressure range, nested cross-validation"
assert (round(float(D5T[("CO2", "kn3_geow", "below_1bar")]["paired_lo"]), 1), round(float(D5T[("CO2", "kn3_geow", "below_1bar")]["paired_hi"]), 1)) == (-0.7, 1.7) and all(abs(float(D5T[(g, "kn3_geow", "below_1bar")]["paired_diff_to_kn3"])) < 0.1 for g in ("CH4", "N2"))
# ---- further statements of the main text (round 2)
_rec = {g: float(SM[(g, "kn3")]["rmsre_median"]) for g in GASES}; _cvr = {g: float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"]) for g in GASES}
assert [mp_ for mp_ in open(OUT / "mpderr.tex").read().split("\n")[:3]] and [l.split("&")[1].strip() for l in open(OUT / "mpderr.tex").read().strip().split("\n")] == ["0.66", "0.43", "0.09"] and [l.split("&")[4].strip() for l in open(OUT / "mpderr.tex").read().strip().split("\n")] == ["1.31", "0.81", "0.46"], "main text: errors of ln K"
assert [V[f"mo.{g}.kn3"] for g in GASES] == ["10", "21", "6"], "main text: predicted MPDs with a non-monotonic P*_N"
assert [V[f"ps.{g}.geow.hi"] for g in GASES] == ["9.4", "9.8", "6.6"] and [V[f"ps.{g}.langmuir.hi"] for g in GASES] == ["9.9", "9.0", "6.9"], "main text: Widom-only and Langmuir models at and above 10 bar"
_dd = [abs(float(b1row(g, d)["rmsre_median"]) - _rec[g]) for g in GASES for d in (2, 3)] + [abs(float(B3[(g, 298, f"poly{d}a")]["median_rmsre"]) - _cvr[g]) for g in GASES for d in (2, 3)]
assert max(_dd) < 0.8, ("GBT against polynomials of degree two and three (no statement in the text)", _dd)
assert [V[f"s.{g}.kn3.p90"] if f"s.{g}.kn3.p90" in V else None for g in GASES] in ([None, None, None], ["17.3", "14.4", "7.7"])


# ---- statements of the main text of version 48
assert [V[f"cl.{g}.kx"] for g in GASES] == ["8.1", "5.7", "2.6"] and [V[f"cl.{g}.ext"] for g in GASES] == ["6.4", "4.8", "2.3"] and [(V[f"cvk.{g}.lo"], V[f"cvk.{g}.hi"]) for g in GASES] == [("7.9", "8.5"), ("5.4", "6.0"), ("2.4", "2.8")], "main text: cross-validation over clusters"
assert [V[f"cvl.{g}"] for g in GASES] == ["20.0", "12.0", "6.6"] and [(V[f"cvl.{g}.d"], V[f"cvl.{g}.dlo"], V[f"cvl.{g}.dhi"]) for g in GASES] == [("$-$12.0", "$-$12.9", "$-$11.2"), ("$-$6.7", "$-$7.2", "$-$6.1"), ("$-$3.9", "$-$4.2", "$-$3.5")] and sorted(V[f"cvl.{g}.frac"] for g in GASES) == ["84", "84", "88"], "main text: Langmuir model for all structures"
assert [F(CVT[(g, 250, "baseline")]["median_rmsre"]) for g in GASES] == ["6.6", "5.9", "3.0"] and [F(CVT[(g, 350, "baseline")]["median_rmsre"]) for g in GASES] == ["7.7", "5.1", "2.3"], "main text: cross-validation at 250 and 350 K"
assert [V[f"ts.{g}.kx.with_removed"] for g in GASES] == ["7.0", "5.1", "2.4"] and [V[f"ss.{g}.kx.record.has"] for g in GASES] == ["8.0", "5.2", "2.6"] and [V[f"ss.{g}.kx.with_removed.has"] for g in GASES] == ["5.5", "3.6", "1.5"], "main text: related structures in the training set"
assert [V[f"ss.{g}.kx.record.no"] for g in GASES] == ["6.7", "5.8", "2.7"] and [V[f"ss.{g}.kx.with_removed.no"] for g in GASES] == ["7.3", "5.5", "2.5"] and (V["ck.testhas"], V["ck.testno"]) == ("53", "148"), "main text: test MOFs without a removed structure"
assert [(V[f"rs.{g}.kx.lo"], V[f"rs.{g}.kx.hi"]) for g in GASES] == [("7.1", "9.2"), ("4.9", "6.7"), ("2.2", "3.2")], "main text: random test sets"
assert [F(CL[(g, "langmuir", "c fitted")]["test_median"]) for g in GASES] == ["12.6", "8.3", "4.9"] and [F(MSH[(g, "mean")]["rmsre_median"]) for g in GASES] == ["12.9", "7.3", "5.3"], "main text: Langmuir model with a fitted capacity and mean curve"
assert [F(WCV[(g, "b1")]["rmsre"]) for g in GASES] == ["11.2", "8.9", "4.8"], "main text: Widom-only model in the nested cross-validation"
assert [F(SM[(g, "nn_kh")]["rmsre_median"]) for g in GASES] == ["9.9", "6.7", "2.5"], "main text: curve of the nearest training MOF"
_net = [float(SM[(g, k_)]["rmsre_median"]) for g in GASES for k_ in ("pcamlp (median of seeds; range)", "deeponet")]; assert (round(min(_net)), round(max(_net))) == (18, 28), ("main text: errors of the networks", _net)
assert (round(float(SO47[("CH4", 400)]["change_median"]), 1), round(float(SO47[("CO2", 400)]["change_median"]), 1)) == (2.3, 5.6) and min(float(SO47[(g, 400)]["change_median"]) for g in GASES) > 2.25, "main text: second-order term at 400 K"
_tr = [float(V["tg.loo"].split("\\%")[i].replace(", and ", "").replace(", ", "")) / float(SM[(g, "kn3")]["rmsre_median"]) for i, g in enumerate(GASES)]; assert (round(min(_tr), 1), round(max(_tr), 1)) == (1.3, 2.1), ("main text: transfer between adsorbates, ratios", _tr)
assert (V["m4.meta"], V["m4.co2lt4"], V["m4.nother"], V["m4.n"]) == ("2,135", "32", "8", "40"), ("version 49, Methods, caption of Figure 2, and SI S4: selection counts", V["m4.meta"], V["m4.co2lt4"], V["m4.nother"], V["m4.n"])
assert (V["br.before"], V["br.n"], V["w.n"], V["m4.allzero"]) == ("2,095", "31", "2,064", "27"), ("version 50, Methods and SI S4: selection counts", V["br.before"], V["br.n"], V["w.n"], V["m4.allzero"])
# version 59: control with the isotherm as the regression target (x/v59/calc_iso/iso_control.py)
ISO = {(r["gas"], r["evaluation"], r["model"]): r for r in csv.DictReader(open(TAB / "v59/iso_control.csv"))}
_sg = lambda x, nd=2: ("$-$" if float(x) < 0 and float(f"{abs(float(x)):.{nd}f}") != 0 else ("+" if float(f"{abs(float(x)):.{nd}f}") != 0 else "")) + f"{abs(float(x)):.{nd}f}"
_iso_rows = []
for _m, _tag, _lab in (("kx", "kx", r"$K(x)$ model"), ("iso_fixed_pressure", "p", r"Loading at fixed pressures\tn{b}"), ("iso_reduced_pressure", "r", r"Fractional loading at fixed reduced pressures\tn{c}")):
    _c = [_lab]
    for _ev in ("cv", "test"):
        for g in GASES:
            r_ = ISO[(g, _ev, _m)]; put(f"iso.{_ev}.{_tag}.{g}", F(r_["median"])); put(f"iso.{_ev}.{_tag}.{g}.d", _sg(r_["diff_to_kx"])); put(f"iso.{_ev}.{_tag}.{g}.dlo", _sg(r_["diff_lo"])); put(f"iso.{_ev}.{_tag}.{g}.dhi", _sg(r_["diff_hi"]))
            _c.append(F(r_["median"]))
    for g in GASES:
        r_ = ISO[(g, "cv", _m)]; _c.append("{--}" if _m == "kx" else f"{_sg(r_['diff_to_kx'])} ({_sg(r_['diff_lo'])} to {_sg(r_['diff_hi'])})")
    _iso_rows.append(" & ".join(_c) + r" \\")
open(OUT / "isotarget.tex", "w").write("\n".join(_iso_rows) + "\n")
assert [V[f"iso.cv.kx.{g}"] for g in GASES] == ["8.1", "5.7", "2.6"] and [V[f"iso.test.kx.{g}"] for g in GASES] == ["6.9", "5.6", "2.6"], "version 59: the K(x) model refitted in the control agrees with the record"
assert [V[f"iso.cv.r.{g}"] for g in GASES] == ["8.1", "5.6", "2.6"] and [V[f"iso.cv.p.{g}"] for g in GASES] == ["8.9", "6.0", "2.8"], "version 59, main text: isotherm targets in the cross-validation"
assert [V[f"iso.cv.r.{g}.d"] for g in GASES] == ["$-$0.04", "$-$0.07", "0.00"] and [V[f"iso.cv.p.{g}.d"] for g in GASES] == ["+0.56", "+0.23", "+0.13"], "version 59, main text: paired differences of the isotherm targets"
assert all(float(ISO[(g, "cv", "iso_fixed_pressure")]["diff_lo"]) > 0 for g in GASES) and float(ISO[("CO2", "cv", "iso_reduced_pressure")]["diff_lo"]) < 0 < float(ISO[("CO2", "cv", "iso_reduced_pressure")]["diff_hi"]) and float(ISO[("N2", "cv", "iso_reduced_pressure")]["diff_lo"]) < 0 < float(ISO[("N2", "cv", "iso_reduced_pressure")]["diff_hi"]) and float(ISO[("CH4", "cv", "iso_reduced_pressure")]["diff_hi"]) < 0, "version 59: CIs of the paired differences of the isotherm targets"
# version 59: statistics of the cost per MOF and cost ratio for two larger databases (tables/v59/cost_extra.csv)
CX = {r["quantity"]: float(r["value"]) for r in csv.DictReader(open(TAB / "v59/cost_extra.csv"))}
assert (f"{CX['tmmc_mean']:.0f}", f"{CX['tmmc_median']:.0f}", f"{CX['tmmc_q25']:.0f}", f"{CX['tmmc_q75']:.0f}", f"{CX['inputs_mean']:.1f}", f"{CX['inputs_median']:.1f}") == ("262", "177", "77", "375", "3.8", "3.3"), "version 59, Cost: statistics of the cost per MOF"
assert (f"{CX['ratio_13512']:.1f}", f"{CX['ratio_137953']:.0f}", f"{CX['ratio_280000']:.0f}", f"{CX['ratio_300000']:.0f}") == ("8.0", "40", "51", "52"), "version 88, Cost: ratio for the databases"
put("cx.tmmc.med", f"{CX['tmmc_median']:.0f}"); put("cx.tmmc.q25", f"{CX['tmmc_q25']:.0f}"); put("cx.tmmc.q75", f"{CX['tmmc_q75']:.0f}")
put("cx.in.med", f"{CX['inputs_median']:.1f}"); put("cx.in.q25", f"{CX['inputs_q25']:.1f}"); put("cx.in.q75", f"{CX['inputs_q75']:.1f}"); put("cx.r.arc", f"{CX['ratio_280000']:.0f}")
# version 64: GCMC of 20 test MOFs at 250, 298, and 350 K (tables/v64/gcmc20_summary.csv) and Widom insertions with 10,000 cycles (tables/v64/short_widom.csv)
_G20 = {(r["gas"], r["T"]): r for r in csv.DictReader(open(TAB / "v64/gcmc20_summary.csv"))}; _g20 = []
for g in GASES:
    for _T, _lab in (("250.0", "250"), ("298.0", "298"), ("350.0", "350"), ("all", "All")):
        r_ = _G20[(g, _T)]; _g20.append((CE[g] if _T == "250.0" else "") + f" & {_lab} & " + " & ".join(F(r_[k]) for k in ("gcmc_rel_unc_median", "ref", "kn3", "kn3x", "kn3_geow", "langmuir")) + r" \\")
        for k_, kk in (("ref", "ref"), ("kn3", "kx"), ("kn3x", "ext"), ("kn3_geow", "wo"), ("langmuir", "lang"), ("kn3_vs_ref", "kxref"), ("gcmc_rel_unc_median", "unc")): put(f"g20.{g}.{_lab}.{kk}", F(r_[k_]))
    _g20.append(r"\addlinespace")
open(OUT / "gcmc20.tex", "w").write("\n".join(_g20[:-1]) + "\n")
put("g20.ref.min", F(min(float(_G20[(g, T_)]["ref"]) for g in GASES for T_ in ("250.0", "298.0", "350.0")))); put("g20.ref.max", F(max(float(_G20[(g, T_)]["ref"]) for g in GASES for T_ in ("250.0", "298.0", "350.0"))))
assert [V[f"g20.{g}.All.ref"] for g in GASES] == ["2.2", "2.7", "2.1"] and [V[f"g20.{g}.All.kx"] for g in GASES] == ["7.4", "6.6", "4.1"] and [V[f"g20.{g}.All.ext"] for g in GASES] == ["6.2", "5.7", "3.1"], "version 64, main text: 20 test MOFs against GCMC"
assert [V[f"g20.{g}.All.kxref"] for g in GASES] == ["6.9", "5.7", "2.3"] and (V["g20.ref.min"], V["g20.ref.max"]) == ("1.4", "3.1") and [V[f"g20.{g}.All.lang"] for g in GASES] == ["14.8", "9.3", "7.2"], "version 64, main text: 20 test MOFs, reference and Langmuir"
# version 89: predicted MPDs against the reference MPDs (figs/fig_mpd_si.py, tables/v89/mpd_parity.csv)
_MP = {r["gas"]: r for r in csv.DictReader(open(TAB / "v89/mpd_parity.csv"))}; assert all(int(_MP[g]["n_mof"]) == 201 for g in GASES)
for g in GASES: put(f"mp.{g}.lnpi", F(_MP[g]["lnPi_absdiff_median"], 1)); put(f"mp.{g}.rebuilt", F(_MP[g]["rms_lnK_median_per_mof_rebuilt"], 2))
put("mp.medmax", F(max(float(_MP[g]["dlnK_median_absmax"]) for g in GASES), 1)); assert max(float(_MP[g]["dlnK_median_absmax"]) for g in GASES) < 0.2 and all(float(_MP[g]["lnPi_axis_low"]) <= -500 for g in GASES), "version 89, S5: predicted MPDs against the reference MPDs"
# version 89: second-order form at 400 K with the reference variances (c_var_model.csv), formerly literal numbers in S8
_VM4 = {r["gas"]: r for r in csv.DictReader(open(TAB / "c_var_model.csv")) if float(r["T"]) == 400.0}
for g in GASES: put(f"vm.{g}.refvar400", F(_VM4[g]["kn3_second_refvar"]))
put("vm.refvar.cost", f"{np.ceil(10 * max(float(_VM4[g]['kn3_second']) - float(_VM4[g]['kn3_second_refvar']) for g in GASES) - 1e-9) / 10:.1f}"); assert 0 < float(V["vm.refvar.cost"]) <= 0.5
# version 89: cost of the Widom insertions with 100,000 cycles (K(0) of the reference MPDs) for the training MOFs
_sp89 = {r["coreid"]: r["split"] for r in csv.DictReader(open("/home/claude/repo_v48/data/metadata/split_assignment.csv"))}; _wl89 = {"CO2": {}, "CH4": {}}
for r in csv.DictReader(open(TAB / "widom_KH_298K.csv")):
    if r["gas"] in _wl89: _wl89[r["gas"]][r["coreid"]] = float(r["cpu_seconds"]) / 3600
_wt89 = sum(_wl89["CO2"][m] + _wl89["CH4"][m] for m, s_ in _sp89.items() if s_ == "train"); assert sum(1 for s_ in _sp89.values() if s_ == "train") == 1470
put("c.wlong.train", rnd(_wt89, 100)); put("c.wlong.pct", F(100 * _wt89 / float(full["tmmc_train_core_hours"]), 1)); assert (V["c.wlong.train"], V["c.wlong.pct"]) == ("7,500", "1.9"), "version 89, S10: long Widom insertions of the training MOFs"
# version 89: models of this article (inputs from Widom insertions of 10,000 cycles) against the models trained with inputs from 100,000 cycles (tables/v89/s20_from_pipeline.csv, x/v89/work/verify_s20.py)
_S20 = {(r["evaluation"], r["model"], r["gas"]): r for r in csv.DictReader(open(TAB / "v89/s20_from_pipeline.csv"))}; _s20 = []
_n2 = lambda x: (lambda t: t[1:] if t in ("$-$0.00",) else t)(NEG(x, 2))
for _ev, _head in (("cv", r"\multicolumn{5}{l}{Five-fold cross-validation over clusters (2,064 MOFs)} \\"), ("test", r"\multicolumn{5}{l}{Test MOFs (training on 1,470 MOFs)} \\")):
    _s20.append(_head)
    for _m, _lab in (("K(x)", r"$K(x)$ model"), ("extended K(x)", r"Extended $K(x)$ model")):
        rr_ = {g: _S20[(_ev, _m, g)] for g in GASES}
        _s20.append(_lab + " & 10,000 & " + " & ".join(rf"\cv{{{F(rr_[g]['median_10000'])}}}" for g in GASES) + r" \\"); _s20.append(" & 100,000 & " + " & ".join(rf"\cv{{{F(rr_[g]['median_100000'])}}}" for g in GASES) + r" \\")
        _s20.append(r" & Difference\tn{b} & " + " & ".join(rf"\ci{{{_n2(rr_[g]['diff_median'])}}}{{{_n2(rr_[g]['diff_lo'])}}}{{{_n2(rr_[g]['diff_hi'])}}}" for g in GASES) + r" \\"); _s20.append(r"\addlinespace")
open(OUT / "shortwidomall.tex", "w").write("\n".join(_s20[:-1]) + "\n")
for g in GASES:
    assert abs(float(_S20[("cv", "K(x)", g)]["median_10000"]) - float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"])) < 1e-4 and abs(float(_S20[("test", "K(x)", g)]["median_10000"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9
    assert abs(float(_S20[("test", "extended K(x)", g)]["median_10000"]) - float(SM[(g, "kn3x")]["rmsre_median"])) < 1e-9
put("s20.dmax", f"{max(abs(float(r['diff_median'])) for r in _S20.values() if r['model'] in ('K(x)', 'extended K(x)')):.2f}"); put("s20.cvmax", f"{max(abs(float(r['median_10000']) - float(r['median_100000'])) for k, r in _S20.items() if k[0] == 'cv' and k[1] in ('K(x)', 'extended K(x)')):.2f}")
put("s20.testmax", f"{max(abs(float(r['median_10000']) - float(r['median_100000'])) for k, r in _S20.items() if k[0] == 'test' and k[1] in ('K(x)', 'extended K(x)')):.2f}")
assert (V["s20.dmax"], V["s20.cvmax"], V["s20.testmax"]) == ("0.08", "0.20", "0.51"), "version 89, main text and S5: models with inputs from 100,000 Widom cycles"
assert [F(_S20[("cv", "extended K(x)", g)]["median_100000"]) for g in GASES] == ["6.4", "4.7", "2.2"] and [F(_S20[("cv", "extended K(x)", g)]["median_10000"]) for g in GASES] == ["6.4", "4.8", "2.3"], "version 89, main text (cost section): extended model with the two sets of insertions"
assert max(abs(float(_S20[("cv", m_, g)]["diff_median"])) for m_ in ("K(x)", "extended K(x)") for g in GASES) < 0.075, "version 89, main text: median paired differences in the cross-validation at most 0.07"
_r = [float(_G20[(g, T_)]["ref"]) for g in GASES for T_ in ("250.0", "350.0")]; _k = [float(_G20[(g, T_)]["kn3"]) for g in GASES for T_ in ("250.0", "350.0")]
assert (F(min(_r)), F(max(_r)), F(min(_k)), F(max(_k))) == ("1.5", "3.1", "3.9", "7.6"), "version 64, main text: 20 test MOFs at 250 and 350 K"
assert V["gn.median"] == "1.4", "version 64, main text: median statistical uncertainty of the benchmark GCMC"

