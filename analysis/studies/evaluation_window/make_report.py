"""Writes report.md from the CSV files of task C (no calculation; every number of the report is read from a CSV file of calc_C).
Usage: python3 -B make_report.py (after c1_window.py, c2_second_order.py, c3_monotonic.py, c4_ranges.py, check_independent.py)"""
import sys
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
D = "/home/claude/x/v48/calc_C/"; GASES = ("CO2", "CH4", "N2"); ROUTES = ("kn3", "kn3x", "kn3_geow", "langmuir")
LAB = {"kn3": "K(x)", "kn3x": "extended K(x)", "kn3_geow": "Widom-only", "langmuir": "Langmuir"}
w = pd.read_csv(D + "c1_window.csv"); fx = pd.read_csv(D + "c1_fixed_set.csv"); af = pd.read_csv(D + "c1_affected.csv"); se = pd.read_csv(D + "c1_sensitivity.csv")
so = pd.read_csv(D + "c2_second_order.csv"); mo = pd.read_csv(D + "c3_monotonic.csv"); va = pd.read_csv(D + "c3_variants.csv"); by = pd.read_csv(D + "c3_by_mpd.csv"); c4 = pd.read_csv(D + "c4_ranges.csv", dtype={"range_bar": str})
W = w.set_index(["gas", "T_K", "route", "filter"]); TS = sorted(w.T_K.unique()); FX = fx.set_index(["gas", "T_K", "route", "set"])
ci = lambda m, lo, hi, k=2: f"{m:.{k}f} [{lo:.{k}f}, {hi:.{k}f}]"
def sg(x, k=2): t = f"{x:+.{k}f}"; return t if float(t) != 0 else f"{0:.{k}f}"
def table(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]) + "\n"
def wv(g, T, r, f, k="rmsre"): x = W.loc[(g, T, r, f)]; return ci(x[k + "_median"], x[k + "_lo"], x[k + "_hi"])
def v(g, T, r, f, k="rmsre_median"): return float(W.loc[(g, T, r, f), k])
L = []; A = L.append

A("# Task C: truncation at the largest macrostate, temperature range, second-order term, monotonicity of P_N, pressure ranges\n")
A("Directory: /home/claude/x/v48/calc_C. Written by make_report.py from the CSV files; every number is [computed] by the scripts listed in section 5 unless a sentence is marked [judgment]. "
  "Routes: kn3 = K(x) model, kn3x = extended K(x) model, kn3_geow = Widom-only model, langmuir = Langmuir model. Test set: 201 MOFs in 172 parent groups. RMSRE in percent.\n")

# ---------------------------------------------------------------- 0 summary
A("## 0. Short answers\n")
d250 = {g: {r: (v(g, 250.0, r, "a"), v(g, 250.0, r, "b"), v(g, 250.0, r, "c")) for r in ROUTES} for g in GASES}
db = (w[w["filter"] == "b"].set_index(["gas", "T_K", "route"]).rmsre_median - w[w["filter"] == "a"].set_index(["gas", "T_K", "route"]).rmsre_median)
dc = (w[w["filter"] == "c"].set_index(["gas", "T_K", "route"]).rmsre_median - w[w["filter"] == "a"].set_index(["gas", "T_K", "route"]).rmsre_median)
kb = db.xs("kn3", level="route"); kc = dc.xs("kn3", level="route")
b250 = {g: W.loc[(g, 250.0, "kn3", "b")] for g in GASES}
AF = lambda g, r="kn3": af[(af.gas == g) & (af.T_K == 250.0) & (af.route == r)].iloc[0]
A("**C1.** [judgment from the numbers that follow] The suspicion is not supported: removing the truncated pressures changes the medians by a few hundredths to a few tenths of a percentage point, in both directions. At 250 K the reference MPD holds 1% or more in its largest macrostate at "
  + ", ".join(f"{100 * (1 - b250[g].frac_points_pass):.1f}% ({g})" for g in GASES) + " of the 201 x 47 MOF-pressure points; "
  + ", ".join(f"{201 - int(b250[g].n_mof_all47)} ({g})" for g in GASES) + " of the 201 MOFs have at least one such pressure, and the median highest pressure kept is "
  + ", ".join(f"{b250[g].pmax_kept_median_bar:.0f} bar ({g})" for g in GASES) + ". "
  "Median RMSRE of the K(x) model at 250 K, (a) full window / (b) reference below 1% / (c) reference and prediction below 1%: "
  + "; ".join(f"{g} {d250[g]['kn3'][0]:.2f} / {d250[g]['kn3'][1]:.2f} / {d250[g]['kn3'][2]:.2f}" for g in GASES) + ". "
  f"Over the nine temperatures and three gases, (b) minus (a) lies between {kb.min():+.2f} and {kb.max():+.2f} percentage points for the K(x) model and between {db.min():+.2f} and {db.max():+.2f} for all four routes; "
  f"(c) minus (a) between {kc.min():+.2f} and {kc.max():+.2f} for the K(x) model and between {dc.min():+.2f} and {dc.max():+.2f} for all routes. "
  "K(x) model at 250 / 298 / 350 K: " + "; ".join(f"{g}: full window {v(g, 250.0, 'kn3', 'a'):.2f} / {v(g, 298.0, 'kn3', 'a'):.2f} / {v(g, 350.0, 'kn3', 'a'):.2f}, "
  f"MOFs with all 47 pressures at 250 K ({int(FX.loc[(g, 250.0, 'kn3', 'all47_at_250K')].n_mof_set)} MOFs, {int(FX.loc[(g, 250.0, 'kn3', 'all47_at_250K')].n_group_set)} groups) "
  f"{FX.loc[(g, 250.0, 'kn3', 'all47_at_250K')].rmsre_b_median:.2f} / {FX.loc[(g, 298.0, 'kn3', 'all47_at_250K')].rmsre_b_median:.2f} / {FX.loc[(g, 350.0, 'kn3', 'all47_at_250K')].rmsre_b_median:.2f}, "
  f"fixed truncation-free MOF-pressure points {FX.loc[(g, 250.0, 'kn3', 'fixed_points_all_T')].rmsre_b_median:.2f} / {FX.loc[(g, 298.0, 'kn3', 'fixed_points_all_T')].rmsre_b_median:.2f} / {FX.loc[(g, 350.0, 'kn3', 'fixed_points_all_T')].rmsre_b_median:.2f}" for g in GASES)
  + " (Tables C1.4 and C1.5; the fixed set of N2 has only 10 groups and wide CIs). "
  "In the MOFs that lose pressures at 250 K and keep at least 10 (" + ", ".join(f"{int(AF(g).n_mof_affected)} {g}" for g in GASES) + "), the K(x) error over the dropped pressures alone ("
  + ", ".join(f"{AF(g).rmsre_dropped_pressures_median:.2f}" for g in GASES) + ") is lower than over the kept ones (" + ", ".join(f"{AF(g).rmsre_b_median:.2f}" for g in GASES)
  + "), as the reviewers expected. But a median of " + "/".join(sorted({f"{AF(g).dropped_pressures_median:.0f}" for g in GASES})) + " of the 47 pressures is dropped in each gas, so the per-MOF ratio of the RMSRE without and with them has a median of "
  + ", ".join(f"{AF(g).ratio_b_over_a_median:.3f} ({g})" for g in GASES) + f" and cannot exceed sqrt(47 / kept pressures), median {AF('CO2').bound_ratio_median:.3f} (Table C1.6).\n")
s2 = so[so.in_task == 1].set_index(["gas", "T_K"])
A("**C2.** Second-order term, median over the group means (90th percentile; maximum): "
  + "; ".join(f"{T:.0f} K: " + ", ".join(f"{g} {s2.loc[(g, T)].change_median:.2f} ({s2.loc[(g, T)].change_p90:.2f}; {s2.loc[(g, T)].change_max:.2f})" for g in GASES) for T in (318.0, 350.0, 373.0, 400.0))
  + ". The values at 318 and 373 K reproduce c_second_order.csv and those at 350 and 400 K c_temp_range.csv (differences below 1e-14).\n")
M = mo.set_index(["gas", "set"]); cnt = lambda s: " / ".join(str(int(M.loc[(g, s)].n_not_strictly_decreasing)) for g in GASES)
VA = va.set_index(["gas", "route"]); ov = [len(set(by[(by.gas == g) & (by.set == "reference_test_201")].mof) & set(by[(by.gas == g) & (by.set == r)].mof)) for g in GASES for r in ("kn3", "kn3x", "kn3_geow")]; overlap = max(ov); assert overlap == 0
for g in GASES:
    for r, pm in (("kn3", "kx"), ("kn3x", "kx-extended"), ("kn3_geow", "widom-only")): assert M.loc[(g, r)].n_not_strictly_decreasing == M.loc[(g, "package_" + pm)].n_not_strictly_decreasing
    assert all(M.loc[(g, s)].n_mean_isotherm_increasing_fine == M.loc[(g, s)].n_not_strictly_decreasing == M.loc[(g, s)].n_mean_isotherm_increasing_47 for s in M.loc[g].index) and all(M.loc[(g, s)].n_all_mean_isotherm_increasing_fine == M.loc[(g, s)].n_mpd for s in M.loc[g].index)
    assert all(M.loc[(g, s)].n_tolerance_1e9 == M.loc[(g, s)].n_not_strictly_decreasing for s in M.loc[g].index)
    assert M.loc[(g, "reference_test_201")].n_mode_jump_in_window == 0
A(f"**C3.** MPDs for which ln K(N) - ln(N+1) is not strictly decreasing (CO2 / CH4 / N2): reference, all 2,064 MOFs: {cnt('reference_all_2064')}; reference, 201 test MOFs: {cnt('reference_test_201')}; "
  f"predicted, K(x): {cnt('kn3')}; extended K(x): {cnt('kn3x')}; Widom-only: {cnt('kn3_geow')}; Langmuir: {cnt('langmuir')}. "
  f"I agree with the reviewer: the released package (isompd 0.3.0) gives {cnt('package_kx')} for the K(x) model, and its MPDs equal the stored route kn3 within 1.2e-13 in ln Pi. "
  "The isotherm of the mean loading at 298 K is strictly increasing between 0.05 and 100 bar for every one of these MPDs. Most predicted cases come from the last interval between nodes (x from 0.9 to 1): "
  "the predicted ln K at x = 1 lies above that at x = 0.9 in " + ", ".join(f"{int(VA.loc[(g, 'kn3')].integer_N_and_node_x1_above_x0p9)} of {int(VA.loc[(g, 'kn3')].integer_N_all)} ({g})" for g in GASES)
  + " counted K(x) MPDs, and " + " / ".join(str(int(VA.loc[(g, 'kn3')].integer_N_only_x_le_0p9)) for g in GASES) + " MPDs remain when only the loadings up to x = 0.9 are tested. "
  f"No test MOF is counted both for its reference MPD and for a predicted MPD (overlap {overlap}). "
  "In " + " / ".join(str(int(M.loc[(g, 'kn3')].n_mode_jump_in_window)) for g in GASES) + " K(x) MPDs the most probable loading jumps over loadings at a pressure inside the window (largest jump "
  + " / ".join(str(int(M.loc[(g, 'kn3')].mode_jump_in_window_max)) for g in GASES) + " molecules); in the reference MPDs of the test MOFs this does not occur.\n")
C4 = c4.set_index(["gas", "T_K", "route", "range_bar", "filter"]).rmsre_median
c4max = max(abs(C4[(g, T, "kn3", rg, "b")] - C4[(g, T, "kn3", rg, "none")]) for g in GASES for T in (250.0, 298.0, 350.0) for rg in ("0.05-1", "1-10", "10-100") if not (T == 250.0 and rg == "10-100"))
A("**C4.** K(x) model, median RMSRE in 0.05 to 1 / 1 to 10 / 10 to 100 bar without filter: "
  + "; ".join(f"{g}: " + ", ".join(f"{T:.0f} K {C4[(g, T, 'kn3', '0.05-1', 'none')]:.2f} / {C4[(g, T, 'kn3', '1-10', 'none')]:.2f} / {C4[(g, T, 'kn3', '10-100', 'none')]:.2f}" for T in (250.0, 298.0, 350.0)) for g in GASES)
  + ". Filter (b) changes the values of 10 to 100 bar at 250 K to " + ", ".join(f"{C4[(g, 250.0, 'kn3', '10-100', 'b')]:.2f} ({g})" for g in GASES) + f" and changes no other entry of the K(x) model in the three ranges by more than {c4max:.2f} (Table C4.1).\n")

# ---------------------------------------------------------------- 1 definitions
A("## 1. Definitions\n")
A("Common to C1, C2, and C4 (as in temp_range.py, which was read and not run):\n"
  "- Pressures: P = np.geomspace(1e-5, 100, 100); evaluation window EV = P >= 0.05 (1 - 1e-9), 47 pressures from 0.0559 to 100 bar.\n"
  "- Isotherm: mean N of the MPD reweighted to T and P with the first-order temperature extrapolation (same operations as R.loading). The reference uses its simulated macrostate energies, each route its predicted energies "
  "(Langmuir: N U_W). Predicted ln Pi are normalized with R.norm; the routes are b[\"routes\"][\"kn3\"], [\"kn3_geow\"], [\"langmuir\"] of R.build(g) and routes_ext.pkl (kn3x).\n"
  "- Relative error at a pressure: (q - q_ref) / max(q_ref, fl), fl = max(1e-8, 1e-6 max of q_ref over the 100 pressures at the same temperature).\n"
  "- RMSRE of a MOF over a set S of pressures: 100 sqrt(mean over S of the squared relative error).\n"
  "- Statistic: mean over the MOFs of a parent group, then the median over the groups. CI: 95% percentile bootstrap over the groups, 10,000 resamples, numpy default_rng(0) (function boot copied from metrics_c.py). "
  "When MOFs are dropped, the group mean is taken over the remaining MOFs and groups without a remaining MOF are left out.\n"
  "- Edge probability: probability of the largest macrostate (N_max = number of macrostates minus 1) of the normalized reweighted MPD at T and P, first order. For the reference it is that of the reference MPD; for a route that of the predicted MPD, "
  "which has the N_max of the reference except for the Widom-only route (own predicted N_max).\n")
A("**C1.** For T in (250, 260, 270, 278, 298, 318, 330, 340, 350) K and each route, per MOF:\n"
  "- (a) S = the 47 pressures.\n"
  "- (b) S = the pressures of the window with an edge probability of the reference below 0.01.\n"
  "- (c) S = the pressures of the window with an edge probability below 0.01 for the reference and for the predicted MPD of the route.\n"
  "- A MOF is dropped at a temperature when S has fewer than 10 pressures (for (c) this depends on the route).\n"
  "- The edge probability of the reference increases with pressure at every temperature (checked for all MOFs), so S is always the range from 0.0559 bar up to a highest pressure kept.\n"
  "- Columns of c1_window.csv: n_mof, n_group (kept); n_mof_all47 (MOFs with all 47 pressures in S); frac_points_pass (pressures in S over 201 x 47, before MOFs are dropped); frac_points_used (pressures that enter the statistic over 201 x 47); "
  "pmax_kept_median_bar and pmax_kept_p10_bar (median and 10th percentile over the kept MOFs of the highest pressure in S); rmsre_median, rmsre_lo, rmsre_hi; rmsre_fullwindow_same_mofs_* ((a) on the MOFs kept by the filter); "
  "paired_diff_* (median over the group means of the per-MOF difference filter minus (a), same groups resampled).\n"
  "- Fixed sets (c1_fixed_set.csv): all47_at_250K = the MOFs with all 47 pressures in S of (b) at 250 K, evaluated with (b) at every temperature; not_all47_at_250K = the other MOFs; "
  "fixed_points_all_T = per MOF the pressures that pass (b) at all nine temperatures (MOFs with at least 10 of them), the same MOF-pressure points at every temperature.\n"
  "- c1_affected.csv: MOFs kept by (b) that lose at least one pressure; RMSRE on the full window, on the kept pressures, and on the dropped pressures. c1_sensitivity.csv: (b) with thresholds 0.001 and 0.1, and with a minimum of 20 and of 1 pressures. "
  "c1_by_mof.csv: per MOF values.\n")
A("**C2.** change = 100 sqrt(mean over the 47 pressures of ((q2 - q1) / max(q1, fl))^2) for the reference MPD of each test MOF; q1 first order, q2 with the term 0.5 var (1/T - 1/T0)^2 in the exponent (R.loading with var). "
  "fl from q1 at the same temperature (temp_range.py); metrics_c.py takes fl from the isotherm at 298 K, which gives identical group means (largest difference 0). Statistics over the 172 group means: median, 90th percentile (np.quantile 0.9), maximum.\n")
A("**C3.** D(N) = ln K(N) - ln(N+1) = ln Pi(N+1) - ln Pi(N) for N = 0 .. N_max - 1 at the reference state (298 K, 0.1 bar), so that ln(P_N / P0) = -D(N). "
  "An MPD is counted when D(N+1) - D(N) >= 0 for at least one N = 0 .. N_max - 2 (the counts are the same with the threshold 1e-9). "
  "Largest increase of an MPD: max over N of D(N+1) - D(N). x of the largest increase: N / (N_max - 1). "
  "Mean-loading isotherm: mean N at 298 K on the 47 pressures and on 2,001 pressures (geometric, 0.05 to 100 bar); strictly increasing means all successive differences are positive. "
  "Additional columns: mode_jump = largest distance in N between successive vertices of the upper concave hull of ln Pi (1 when every loading is the most probable one at some pressure); "
  "n_mode_jump_in_window = MPDs with a jump above 1 at a coexistence pressure between 0.05 and 100 bar; has_step = criterion of the existing tables (analysis_paired.has_step, ln Pi at least 1 below its concave envelope, pressure in the window). "
  "Sets: reference MPDs of all 2,064 MOFs and by split; of the 201 test MOFs; predicted MPDs of the 201 test MOFs (stored routes and the released package, /home/claude/isompd, version 0.3.0, run on its own examples/benchmark/test_set_inputs.csv); "
  "reference MPDs rebuilt from their 14 nodes (km.lnk_nodes, km.lnpi_from_nodes).\n")
A("**C4.** Ranges of the 47 pressures: 0.05 <= P < 1 bar (18 pressures, 0.0559 to 0.890 bar), 1 <= P < 10 bar (14 pressures, 1.05 to 8.70 bar), 10 <= P <= 100 bar (15 pressures, 10.2 to 100 bar). "
  "RMSRE of a MOF over the pressures of the range; relative error and floor as above (floor from the whole isotherm). Filters: none; b = only the pressures of the range that pass (b) of C1, a MOF being dropped for a range when fewer than 5 of them remain "
  "(10 for the whole window, which then equals C1); b_all (in the CSV) = only the MOFs for which every pressure of the range passes.\n")

# ---------------------------------------------------------------- 2 results
A("## 2. Results\n")
A("### C1. Truncation-free window\n")
A("Table C1.1. Filter (b), which does not depend on the route. Pass: MOF-pressure points with a reference edge probability below 1%, of 201 x 47. Used: points that enter the statistic. Pmax: highest pressure kept (bar), median and 10th percentile over the kept MOFs.\n")
rows = []
for g in GASES:
    for T in TS:
        x = W.loc[(g, T, "kn3", "b")]; rows.append([g, f"{T:.0f}", int(x.n_mof), int(x.n_group), int(x.n_mof_all47), f"{100 * x.frac_points_pass:.1f}", f"{100 * x.frac_points_used:.1f}", f"{x.pmax_kept_median_bar:.1f}", f"{x.pmax_kept_p10_bar:.1f}"])
A(table(["gas", "T (K)", "MOFs kept", "groups kept", "MOFs with all 47", "pass (%)", "used (%)", "Pmax median", "Pmax p10"], rows))
for g in GASES:
    A(f"Table C1.2 ({g}). Median RMSRE [95% CI] over the group means. (a) 201 MOFs, 172 groups, all points, 100 bar. (b) MOFs, groups, points, and Pmax as in Table C1.1. (c) MOFs/groups kept, points passed (%), and median Pmax (bar) in the last columns.\n")
    rows = []
    for T in TS:
        for r in ROUTES:
            x = W.loc[(g, T, r, "c")]; rows.append([f"{T:.0f}", LAB[r], wv(g, T, r, "a"), wv(g, T, r, "b"), wv(g, T, r, "c"), f"{int(x.n_mof)}/{int(x.n_group)}", f"{100 * x.frac_points_pass:.1f}", f"{x.pmax_kept_median_bar:.1f}"])
    A(table(["T (K)", "route", "(a)", "(b)", "(c)", "(c) MOFs/groups", "(c) pass (%)", "(c) Pmax median"], rows))
A("Table C1.3. Difference of the medians, (b) minus (a) and (c) minus (a), in percentage points, at 250 K.\n")
A(table(["gas"] + [f"{LAB[r]} b-a" for r in ROUTES] + [f"{LAB[r]} c-a" for r in ROUTES], [[g] + [sg(d250[g][r][1] - d250[g][r][0]) for r in ROUTES] + [sg(d250[g][r][2] - d250[g][r][0]) for r in ROUTES] for g in GASES]))
F = fx.set_index(["gas", "T_K", "route", "set"])
n0 = {g: F.loc[(g, 250.0, "kn3", "all47_at_250K")] for g in GASES}
assert all(F.loc[(g, T, "kn3", "all47_at_250K")].frac_points_pass_b == 1.0 for g in GASES for T in TS)
A("Table C1.4. Fixed set of MOFs: the MOFs that keep all 47 pressures at 250 K under (b) (" + ", ".join(f"{g}: {int(n0[g].n_mof_set)} MOFs in {int(n0[g].n_group_set)} groups" for g in GASES)
  + "). These MOFs keep all 47 pressures at every higher temperature, so that (b) equals (a) on this set. Median RMSRE [95% CI].\n")
for g in GASES:
    rows = [[f"{T:.0f}"] + [ci(F.loc[(g, T, r, "all47_at_250K")].rmsre_b_median, F.loc[(g, T, r, "all47_at_250K")].rmsre_b_lo, F.loc[(g, T, r, "all47_at_250K")].rmsre_b_hi) for r in ROUTES] for T in TS]
    A(f"{g}:\n\n" + table(["T (K)"] + [LAB[r] for r in ROUTES], rows))
k0 = {g: F.loc[(g, 250.0, "kn3", "fixed_points_all_T")] for g in GASES}
A("Table C1.5. Fixed set of MOF-pressure points: per MOF the pressures that pass (b) at all nine temperatures (they equal the pressures kept at 250 K, because the kept ranges are nested in temperature); "
  + ", ".join(f"{g}: {int(k0[g].n_mof_b)} MOFs in {int(k0[g].n_group_b)} groups, {100 * k0[g].frac_points_pass_b:.1f}% of the points" for g in GASES) + ". Median RMSRE [95% CI].\n")
for g in GASES:
    rows = [[f"{T:.0f}"] + [ci(F.loc[(g, T, r, "fixed_points_all_T")].rmsre_b_median, F.loc[(g, T, r, "fixed_points_all_T")].rmsre_b_lo, F.loc[(g, T, r, "fixed_points_all_T")].rmsre_b_hi) for r in ROUTES] for T in TS]
    A(f"{g}:\n\n" + table(["T (K)"] + [LAB[r] for r in ROUTES], rows))
A("Table C1.6. MOFs that lose at least one pressure by (b) at 250 K (and keep at least 10). Median over the group means of the RMSRE on the full window (a), on the kept pressures (b), and on the dropped pressures; "
  "median [95% CI] of the per-MOF ratio (b)/(a); bound = median of sqrt(47 / number of kept pressures), the largest ratio possible (reached when the error at the dropped pressures is zero). "
  "The medians of (a) and (b) are taken separately over the groups, so their order need not follow the median of the ratio (a ratio below 1 occurs where the dropped pressures carry the larger errors of a MOF).\n")
rows = []
for g in GASES:
    for r in ROUTES:
        x = af[(af.gas == g) & (af.T_K == 250.0) & (af.route == r)].iloc[0]
        rows.append([g, LAB[r], f"{int(x.n_mof_affected)}/{int(x.n_group_affected)}", f"{x.dropped_pressures_median:.0f}", f"{x.rmsre_a_median:.2f}", f"{x.rmsre_b_median:.2f}", f"{x.rmsre_dropped_pressures_median:.2f}", ci(x.ratio_b_over_a_median, x.ratio_lo, x.ratio_hi, 3), f"{x.bound_ratio_median:.3f}"])
A(table(["gas", "route", "MOFs/groups", "dropped pressures (median)", "(a)", "(b)", "dropped pressures only", "ratio (b)/(a)", "bound"], rows))
A("Table C1.7. Sensitivity of (b) at 250 K, K(x) model: threshold of the edge probability and minimum number of pressures. Median RMSRE [95% CI]; MOFs kept; points passed (%).\n")
rows = []
for g in GASES:
    for thr, mp in ((0.01, 10), (0.001, 10), (0.1, 10), (0.01, 20), (0.01, 1)):
        if (thr, mp) == (0.01, 10): x = W.loc[(g, 250.0, "kn3", "b")]; rows.append([g, thr, mp, ci(x.rmsre_median, x.rmsre_lo, x.rmsre_hi), int(x.n_mof), f"{100 * x.frac_points_pass:.1f}"])
        else: x = se[(se.gas == g) & (se.T_K == 250.0) & (se.route == "kn3") & (se.threshold == thr) & (se.min_pressures == mp)].iloc[0]; rows.append([g, thr, mp, ci(x.rmsre_b_median, x.rmsre_b_lo, x.rmsre_b_hi), int(x.n_mof), f"{100 * x.frac_points_pass:.1f}"])
A(table(["gas", "threshold", "minimum pressures", "RMSRE (b)", "MOFs", "pass (%)"], rows))

A("### C2. Second-order term\n")
A("Table C2.1. Change of the reference isotherms of the 201 test MOFs by the second-order term (%), statistics over the 172 group means. Signed: median over the group means of the mean relative change (positive: the second-order isotherm is higher).\n")
rows = [[g, f"{T:.0f}", ci(s2.loc[(g, T)].change_median, s2.loc[(g, T)].change_median_lo, s2.loc[(g, T)].change_median_hi), f"{s2.loc[(g, T)].change_p90:.2f}", f"{s2.loc[(g, T)].change_max:.2f}", f"{s2.loc[(g, T)].signed_change_median:+.2f}"] for g in GASES for T in (318.0, 350.0, 373.0, 400.0)]
A(table(["gas", "T (K)", "median [95% CI]", "90th percentile", "maximum", "signed median"], rows))
A("c2_second_order.csv also has 250, 278, 348, and 398 K (in_task = 0), which were used for the comparison with the existing tables.\n")

A("### C3. Monotonicity of P_N (eq 5)\n")
A("Table C3.1. MPDs for which D(N) = ln K(N) - ln(N+1) is not strictly decreasing. Increase: largest D(N+1) - D(N) of an MPD, median and maximum over the counted MPDs. x > 0.9: counted MPDs whose largest increase lies at N/(N_max - 1) > 0.9. "
  "Mean isotherm: counted MPDs whose mean-loading isotherm at 298 K is strictly increasing between 0.05 and 100 bar (2,001 pressures; the same on the 47 pressures). "
  "Jump: counted MPDs in which the most probable loading jumps over at least one loading at a pressure within the window, and the largest such jump in molecules. Step: has_step of the existing tables.\n")
names = [("reference_all_2064", "reference, all MOFs"), ("reference_train", "reference, training"), ("reference_validation", "reference, validation"), ("reference_test", "reference, test (206)"), ("reference_test_201", "reference, test (201)"),
         ("kn3", "K(x), test (201)"), ("kn3x", "extended K(x), test (201)"), ("kn3_geow", "Widom-only, test (201)"), ("langmuir", "Langmuir, test (201)"), ("package_kx", "package kx, test (201)"),
         ("reference_test_201_from_14_nodes", "reference from 14 nodes, test (201)"), ("reference_all_2064_from_14_nodes", "reference from 14 nodes, all MOFs")]
rows = []
for g in GASES:
    for s, lab in names:
        x = M.loc[(g, s)]; k = int(x.n_not_strictly_decreasing)
        rows.append([g, lab, int(x.n_mpd), k, "" if k == 0 else f"{x.largest_increase_median:.3f}", "" if k == 0 else f"{x.largest_increase_max:.3f}", "" if k == 0 else int(x.n_largest_increase_at_x_gt_0p9),
                     "" if k == 0 else f"{int(x.n_mean_isotherm_increasing_fine)} of {k}", "" if k == 0 else (f"{int(x.n_mode_jump_in_window)} (max {int(x.mode_jump_in_window_max)})" if x.n_mode_jump_in_window > 0 else "0"), int(x.n_has_step_all)])
A(table(["gas", "set", "MPDs", "counted", "increase median", "increase max", "x > 0.9", "mean isotherm increasing", "jump in window", "step"], rows))
A("Table C3.2. Predicted MPDs of the released package (201 test MOFs): the count under other definitions. Integer N: the definition of Table C3.1. x <= 0.9: only the steps of N up to the node x = 0.9. "
  "Nodes: y_j - ln(N_j + 1) at the 14 nodes, N_j = x_j (N_max - 1), not strictly decreasing; the same without the node x = 1. Last node up: predicted ln K at x = 1 above that at x = 0.9; counted and last node up: both.\n")
rows = [[x.gas, LAB[x.route], x.integer_N_all, x.integer_N_only_x_le_0p9, x.nodes_14, x.nodes_without_x1, x.lnK_node_x1_above_node_x0p9, x.integer_N_and_node_x1_above_x0p9] for x in va.itertuples()]
A(table(["gas", "model", "integer N (Table C3.1)", "integer N, x <= 0.9", "14 nodes", "nodes without x = 1", "last node up", "counted and last node up"], rows))
ra = by[by.set == "reference_all_2064"]; rt = by[by.set == "reference_test_201"]
sp = pd.read_csv(D + "c3_reference_spacing.csv"); k3 = by[by.set == "kn3"]; ex = k3[k3.gas == "CO2"].sort_values("mode_jump_in_window_max").iloc[-1]
A("Further facts on the counted MPDs (c3_by_mpd.csv lists them):\n"
  "- Reference MPDs: ln K of the stored reference MPDs is piecewise linear in N with kinks every 4 macrostates, so D can fail to decrease only over whole intervals between kinks; "
  f"the median number of increasing steps per counted MPD is {M.loc[('CO2', 'reference_all_2064')].n_increasing_steps_median:.0f} (CO2) and {M.loc[('CH4', 'reference_all_2064')].n_increasing_steps_median:.0f} (CH4). "
  f"The pressure P_N at the largest increase lies within 0.05 to 100 bar for {int(ra[ra.gas == 'CO2'].P_N_bar_at_largest_increase.between(0.05, 100).sum())} of the {int((ra.gas == 'CO2').sum())} CO2 MPDs, "
  f"{int(ra[ra.gas == 'CH4'].P_N_bar_at_largest_increase.between(0.05, 100).sum())} of the {int((ra.gas == 'CH4').sum())} CH4 MPDs, and {int(ra[ra.gas == 'N2'].P_N_bar_at_largest_increase.between(0.05, 100).sum())} of the {int((ra.gas == 'N2').sum())} N2 MPD; "
  f"for the test MOFs it lies above {rt[rt.x_of_largest_increase > 0.9].P_N_bar_at_largest_increase.min():.0f} bar in the {int((rt.x_of_largest_increase > 0.9).sum())} MPDs with the largest increase at x > 0.9 "
  f"and at {', '.join(f'{p:.4f}' if p < 1 else f'{p:.0f}' for p in sorted(rt[rt.x_of_largest_increase <= 0.9].P_N_bar_at_largest_increase))} bar in the other {int((rt.x_of_largest_increase <= 0.9).sum())}.\n"
  "- Kinks of ln K of the reference MPDs (c3_reference_spacing.csv): spacing of 4 macrostates in " + ", ".join(f"{int(sp[(sp.gas == g) & (sp.largest_spacing == 4)].n_mof.sum())} of {int(sp[sp.gas == g].n_mof_with_4_or_more_kinks.iloc[0])} ({g})" for g in GASES) + " MOFs with at least four kinks.\n"
  f"- Example of a predicted jump: CO2 in {ex.mof}, K(x) model, N_max = {int(ex.n_max)}: predicted ln K at x = 0.9 and 1: {ex.pred_lnK_x0p9:.2f} and {ex.pred_lnK_x1:.2f}; reference: {ex.ref_lnK_x0p9:.2f} and {ex.ref_lnK_x1:.2f}; "
  f"the most probable loading jumps by {int(ex.mode_jump_in_window_max)} molecules at {ex.mode_jump_max_pressure_bar:.1f} bar; largest ratio of the predicted to the reference loading in the window {ex.max_q_pred_over_q_ref_window:.2f}; RMSRE at 298 K {ex.rmsre298:.1f}%. "
  f"Over the counted K(x) MPDs of the three gases, the predicted ln K at x = 1 minus the reference value has a median of {(k3.pred_lnK_x1 - k3.ref_lnK_x1).median():.2f} (range {(k3.pred_lnK_x1 - k3.ref_lnK_x1).min():.2f} to {(k3.pred_lnK_x1 - k3.ref_lnK_x1).max():.2f}).\n"
  "- Predicted MPDs: the counts of the stored routes and of the released package are identical for the three models (rows package_kx, package_kx-extended, package_widom-only of c3_monotonic.csv). "
  "No test MOF is counted both for its reference MPD and for a predicted MPD (overlap 0 for the three models and gases).\n"
  f"- Largest logarithmic slope d ln q / d ln P of the mean-loading isotherm (298 K, 0.05 to 100 bar) among the counted MPDs: reference of all MOFs {M.loc[('CO2', 'reference_all_2064')].max_dlnq_dlnP_max:.2f} (CO2); "
  f"K(x) {M.loc[('CO2', 'kn3')].max_dlnq_dlnP_max:.2f}, extended K(x) {M.loc[('CO2', 'kn3x')].max_dlnq_dlnP_max:.2f}, Widom-only {M.loc[('CO2', 'kn3_geow')].max_dlnq_dlnP_max:.2f} (CO2).\n"
  "- Median RMSRE at 298 K over the MOFs (not over groups) of the counted predicted MPDs against the other test MOFs, K(x) model: "
  + ", ".join(f"{g} {float(M.loc[(g, 'kn3')].rmsre298_counted_median_over_mofs):.2f} against {float(M.loc[(g, 'kn3')].rmsre298_others_median_over_mofs):.2f}" for g in GASES) + ".\n")

A("### C4. Pressure ranges\n")
C = c4.set_index(["gas", "T_K", "route", "range_bar", "filter"])
A("Table C4.1. Median over the group means of the RMSRE restricted to a pressure range: without filter / with filter (b). Ranges in bar. The column 0.05-100 repeats (a) / (b) of C1.\n")
rows = []
for g in GASES:
    for r in ROUTES:
        for T in (250.0, 298.0, 350.0):
            rows.append([g, LAB[r], f"{T:.0f}"] + [f"{C.loc[(g, T, r, rg, 'none')].rmsre_median:.2f} / {C.loc[(g, T, r, rg, 'b')].rmsre_median:.2f}" for rg in ("0.05-1", "1-10", "10-100", "0.05-100")])
A(table(["gas", "route", "T (K)", "0.05-1", "1-10", "10-100", "0.05-100"], rows))
A("Table C4.2. Filter (b) in the ranges, which does not depend on the route: MOFs/groups kept (at least 5 pressures of the range) and points passed (%); in parentheses the MOFs/groups for which every pressure of the range passes (filter b_all of the CSV).\n")
rows = []
for g in GASES:
    for T in (250.0, 298.0, 350.0):
        rows.append([g, f"{T:.0f}"] + [f"{int(C.loc[(g, T, 'kn3', rg, 'b')].n_mof)}/{int(C.loc[(g, T, 'kn3', rg, 'b')].n_group)}, {100 * C.loc[(g, T, 'kn3', rg, 'b')].frac_points_pass:.1f}% ({int(C.loc[(g, T, 'kn3', rg, 'b_all')].n_mof)}/{int(C.loc[(g, T, 'kn3', rg, 'b_all')].n_group)})" for rg in ("0.05-1", "1-10", "10-100")])
A(table(["gas", "T (K)", "0.05-1", "1-10", "10-100"], rows))
A("Table C4.3. As Table C4.1 for the range 10 to 100 bar with filter b_all (only the MOFs whose 15 pressures all pass), median RMSRE [95% CI], K(x) and extended K(x) models.\n")
rows = [[g, f"{T:.0f}", f"{int(C.loc[(g, T, 'kn3', '10-100', 'b_all')].n_mof)}/{int(C.loc[(g, T, 'kn3', '10-100', 'b_all')].n_group)}"] + [ci(*C.loc[(g, T, r, "10-100", f)][["rmsre_median", "rmsre_lo", "rmsre_hi"]]) for r in ("kn3", "kn3x") for f in ("none", "b_all")] for g in GASES for T in (250.0, 298.0, 350.0)]
A(table(["gas", "T (K)", "MOFs/groups (b_all)", "K(x), no filter", "K(x), b_all", "extended, no filter", "extended, b_all"], rows))
A("c4_ranges.csv has the CIs, the numbers of MOFs and groups, and the fractions of points for every entry.\n")
# ---------------------------------------------------------------- 3 checks
chk = open(D + "check_independent.log").read().strip().splitlines(); c1log = open(D + "c1_window.log").read().strip().splitlines(); c2log = open(D + "c2_second_order.log").read().strip().splitlines(); c3log = open(D + "c3_monotonic.log").read()
A("## 3. Checks\n")
A("1. Numbers of record at 298 K (full window, from c1_window.csv): " + "; ".join(f"{LAB[r]} " + " / ".join(f"{v(g, 298.0, r, 'a'):.3f}" for g in GASES) for r in ROUTES)
  + ". They agree with the briefing (6.74/4.72/2.26; 5.16/4.10/1.88; 9.85/8.10/3.96; 17.6/12.2/6.4) within 0.004 (Langmuir, given to one decimal: within 0.05). "
  "Medians and CIs at 298 K equal those of tables/c_summary.csv. Log line: `" + chk[-1] + "`.\n")
A("2. C1 (a) against tables/c_temp_range.csv, 108 medians (3 gases, 9 temperatures, columns kn3_median, kn3x_median, kn3_geow_median, langmuir_median). Log line of c1_window.py: `" + c1log[-1] + "`.\n")
A("3. Independent recomputation (check_independent.py: plain loops, R.loading, scipy logsumexp for the edge probability, no function of lib_c.py) of (a), (b), (c) with CIs, numbers of MOFs and groups, and the median highest pressure for "
  "CO2 250 K K(x), N2 250 K Widom-only, CH4 260 K extended K(x), N2 298 K Langmuir, and of the 10 to 100 bar entries of C4 with filter (b). Log line: `" + [x for x in chk if x.startswith("largest difference")][0] + "`.\n")
A("4. C2 against tables/c_second_order.csv (median, 90th percentile, maximum at 318, 348, 373, 398 K) and tables/c_temp_range.csv (median and 90th percentile at 250, 278, 318, 350, 373, 398, 400 K). Log line of c2_second_order.py: `" + c2log[-1] + "`.\n")
A("5. C3: the MPDs of the released package equal the stored routes (largest |difference of ln Pi| 1.2e-13 over the three models and gases; lines 'package ... against the stored route' of c3_monotonic.log), and the counts are identical. "
  "The numbers of MPDs with a step by has_step equal step_pct of tables/c_summary.csv for the four routes (K(x): " + " / ".join(str(int(M.loc[(g, 'kn3')].n_has_step_all)) for g in GASES) + " of 201). "
  "The counts do not change when the threshold 0 is replaced by 1e-9. The mean-loading isotherm at 298 K is strictly increasing on the 2,001 pressures for all MPDs of all sets (also the ones that are not counted).\n")
A("6. C1: the edge probability of the reference increases with pressure for every test MOF at the nine temperatures (assertion in c1_window.py), and the kept pressure ranges are nested in temperature (lines 'kept pressures nested in temperature: True' of c1_window.log).\n")
A("7. C4: the column 0.05-100 equals C1 (a) and (b) (same code path; compared in check 3 for the range 10 to 100 bar).\n")

# ---------------------------------------------------------------- 4 caveats
n2 = W.loc[("N2", 250.0, "kn3", "b")]; fl = so[so.floor_active_points > 0]
A("## 4. Caveats and things that look wrong\n")
A(f"1. Reference at 250 K. For N2 at 250 K, {201 - int(n2.n_mof_all47)} of the 201 test MOFs have a reference edge probability of 1% or more at some pressure of the window, the median highest pressure without truncation is {n2.pmax_kept_median_bar:.0f} bar "
  f"(10th percentile {n2.pmax_kept_p10_bar:.0f} bar), and {100 * (1 - C.loc[('N2', 250.0, 'kn3', '10-100', 'b')].frac_points_pass):.0f}% of the points between 10 and 100 bar fail "
  f"(CO2 {100 * (1 - C.loc[('CO2', 250.0, 'kn3', '10-100', 'b')].frac_points_pass):.0f}%, CH4 {100 * (1 - C.loc[('CH4', 250.0, 'kn3', '10-100', 'b')].frac_points_pass):.0f}%). "
  "The error of the prediction against the reference is not affected much (C1), but the reference isotherms themselves are too low at these points, because the macrostates above N_max are missing. [judgment] A statement that the range extends to 250 K should carry this limit for N2 above about 50 bar.\n")
A("2. Why the errors are lower at 250 K. [judgment] The numbers point to saturation, not to the truncation: between 10 and 100 bar the K(x) error at 250 K is low also for the MOFs whose 15 pressures are all free of truncation "
  "(Table C4.3: " + ", ".join(f"{g} {C.loc[(g, 250.0, 'kn3', '10-100', 'b_all')].rmsre_median:.2f} against {C.loc[(g, 250.0, 'kn3', '10-100', 'none')].rmsre_median:.2f} without filter" for g in ("CO2", "CH4"))
  + f"; N2 {C.loc[('N2', 250.0, 'kn3', '10-100', 'b_all')].rmsre_median:.2f} against {C.loc[('N2', 250.0, 'kn3', '10-100', 'none')].rmsre_median:.2f}, but with only 10 groups and a CI of "
  f"[{C.loc[('N2', 250.0, 'kn3', '10-100', 'b_all')].rmsre_lo:.2f}, {C.loc[('N2', 250.0, 'kn3', '10-100', 'b_all')].rmsre_hi:.2f}]), and the error of this range grows with temperature in the three gases ("
  + "; ".join(f"{g} " + ", ".join(f"{C.loc[(g, T, 'kn3', '10-100', 'none')].rmsre_median:.2f}" for T in (250.0, 298.0, 350.0)) for g in GASES) + " at 250, 298, 350 K). N_max is an input, so the isotherm is pinned where the loading approaches saturation. "
  "The filter cannot separate this from a truncation effect at the dropped pressures themselves; Table C1.6 bounds the latter (ratio at most sqrt(47 / kept pressures)).\n")
A("3. Fixed set of N2. Only " + f"{int(n0['N2'].n_mof_set)} MOFs in {int(n0['N2'].n_group_set)} groups keep all 47 pressures at 250 K; their medians (Table C1.4) are higher than those of the test set and the CIs are wide. "
  "Table C1.5 (fixed MOF-pressure points) keeps 201 MOFs and should be preferred for N2. [judgment]\n")
_b = w[(w.route == "langmuir") & (w["filter"] == "b")].set_index(["gas", "T_K"]); _c = w[(w.route == "langmuir") & (w["filter"] == "c")].set_index(["gas", "T_K"])
assert len(_b) == 27 and all((_c[k] - _b[k]).abs().max() == 0 for k in ("rmsre_median", "rmsre_lo", "rmsre_hi", "frac_points_pass", "n_mof_all47", "n_mof"))
A("4. Langmuir route and filter (c). The Langmuir MPD has N_max/1.1 sites, so its largest macrostate is almost never occupied: (c) equals (b) for this route in all 27 cases (3 gases, 9 temperatures: same pressures kept, same medians and CIs). "
  "At pressures where the reference is truncated, the Langmuir loading tends to N_max/1.1 and the reference to N_max.\n")
A("5. Widom-only route. Its MPD has its own N_max, so at truncated pressures its error tends to the error of the predicted N_max and does not vanish: at 250 K the RMSRE on the dropped pressures is "
  + ", ".join(f"{af[(af.gas == g) & (af.T_K == 250.0) & (af.route == 'kn3_geow')].rmsre_dropped_pressures_median.iloc[0]:.2f} ({g})" for g in GASES) + " against "
  + ", ".join(f"{af[(af.gas == g) & (af.T_K == 250.0) & (af.route == 'kn3_geow')].rmsre_b_median.iloc[0]:.2f}" for g in GASES) + " on the kept pressures of the same MOFs (Table C1.6).\n")
A("6. Equation 5 and the predicted node at x = 1. The counted predicted MPDs are mostly not the MOFs with a non-monotonic reference; they arise because the regressor of the node x = 1 is independent of that of x = 0.9 and sometimes returns a higher ln K. "
  "The result is a second maximum of Pi at N_max and, in " + " / ".join(str(int(M.loc[(g, 'kn3')].n_mode_jump_in_window)) for g in GASES) + " K(x) MPDs (CO2 / CH4 / N2), a jump of the most probable loading inside the window that the reference does not have. "
  "[judgment] The sentence after eq 5 should be limited to the loadings where P_N increases with N, and the text could state the counts above; a constraint on the last node (for example ln K at x = 1 not above ln K at x = 0.9) would be a change of the model and was not tested here.\n")
A("7. Counted reference MPDs (all 2,064 MOFs). In the reference MPDs ln K is linear between every fourth macrostate, and the increases of D span such intervals. The largest increase lies at x > 0.9 in "
  + ", ".join(f"{int(M.loc[(g, 'reference_all_2064')].n_largest_increase_at_x_gt_0p9)} of {int(M.loc[(g, 'reference_all_2064')].n_not_strictly_decreasing)} ({g})" for g in GASES) + "; its pressure P_N lies above 100 bar in "
  + ", ".join(f"{int((ra[ra.gas == g].P_N_bar_at_largest_increase > 100).sum())}" for g in GASES) + ", below 0.05 bar in " + ", ".join(f"{int((ra[ra.gas == g].P_N_bar_at_largest_increase < 0.05).sum())}" for g in GASES)
  + ", and inside the window in " + ", ".join(f"{int(ra[ra.gas == g].P_N_bar_at_largest_increase.between(0.05, 100).sum())}" for g in GASES) + " MPDs (CO2, CH4, N2). "
  "No reference MPD has a step by the criterion has_step. [judgment] The cases at x > 0.9 look like sampling noise of ln K at loadings close to N_max, not like adsorption steps; the cases at low pressure were not examined further.\n")
A("8. Floor of the relative error. It is active only for one test MOF of CH4 (0000[Co][nan]2[ASR]2, N_max = 4, loading below 1e-8 molecules per cell; " + ", ".join(f"{int(x.floor_active_points)} pressures at {x.T_K:.0f} K" for x in fl[fl.T_K.isin([250.0, 350.0])].itertuples())
  + "; lines 'floor active' of c2_second_order.log). metrics_c.py takes the floor from the isotherm at 298 K and temp_range.py from the isotherm at the temperature of the comparison; the group means of C2 and the medians at 278 and 318 K are identical with both.\n")
A("9. paired_diff_median of c1_window.csv is 0 whenever more than half of the groups lose no pressure; c1_affected.csv gives the comparison for the MOFs that lose pressures.\n")
A("10. The criterion of 1% is a convention. With 0.1% the fraction of points kept at 250 K falls to "
  + ", ".join(f"{100 * se[(se.gas == g) & (se.T_K == 250.0) & (se.route == 'kn3') & (se.threshold == 0.001)].frac_points_pass.iloc[0]:.1f}% ({g})" for g in GASES) + " and the K(x) medians are "
  + ", ".join(f"{se[(se.gas == g) & (se.T_K == 250.0) & (se.route == 'kn3') & (se.threshold == 0.001)].rmsre_b_median.iloc[0]:.2f}" for g in GASES) + " (Table C1.7).\n")

# ---------------------------------------------------------------- 5 files
A("## 5. Files (all in /home/claude/x/v48/calc_C)\n")
A("Run order: `OMP_NUM_THREADS=1 python3 -B c1_window.py; python3 -B c2_second_order.py; python3 -B c3_monotonic.py; python3 -B c4_ranges.py; python3 -B check_independent.py; python3 -B make_report.py` (about 2, 0.2, 1, 0.5, 0.1 minutes). "
  "The scripts read the stored predictions (R.build(g) with the default cache, routes_ext.pkl), the data tree, and the released package; they train nothing and write only into calc_C (python3 -B writes no bytecode elsewhere).\n")
A(table(["file", "content"], [
    ["lib_c.py", "shared functions (boot and the reweighting copied from metrics_c.py and routes.py)"],
    ["c1_window.py, c1_window.log", "C1"], ["c1_window.csv", "per gas, temperature, route, and filter a/b/c (324 rows)"], ["c1_fixed_set.csv", "fixed sets: all47_at_250K, not_all47_at_250K, fixed_points_all_T"],
    ["c1_affected.csv", "MOFs that lose pressures by (b)"], ["c1_sensitivity.csv", "(b) with other thresholds and minimum numbers of pressures"], ["c1_by_mof.csv", "per MOF: pressures kept, RMSRE (a), (b), (c), edge probabilities at 100 bar"],
    ["c2_second_order.py, .log, c2_second_order.csv", "C2 (rows with in_task = 1: 318, 350, 373, 400 K)"],
    ["c3_monotonic.py, .log", "C3"], ["c3_monotonic.csv", "per gas and set"], ["c3_by_mpd.csv", "the counted MPDs"], ["c3_variants.csv", "other definitions of the count (nodes, last interval)"], ["c3_reference_spacing.csv", "spacing of the kinks of ln K of the reference MPDs"],
    ["c4_ranges.py, .log, c4_ranges.csv", "C4 (filters none, b, b_all; ranges and the whole window)"],
    ["check_independent.py, .log", "independent recomputation and comparison with the existing tables"], ["make_report.py", "writes report.md from the CSV files"]]))
open(D + "report.md", "w").write("\n".join(L))
print("written report.md,", sum(len(x) for x in L), "characters")
