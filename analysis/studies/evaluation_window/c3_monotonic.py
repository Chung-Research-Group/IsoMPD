"""C3: for which MPDs is P_N = P0 (N + 1)/K(N) (eq 5) not strictly increasing with N?
D(N) = ln K(N) - ln(N + 1) = ln Pi(N + 1) - ln Pi(N), N = 0 .. N_max - 1, at the reference state (298 K, 0.1 bar); ln(P_N/P0) = -D(N).
An MPD is counted when D(N + 1) - D(N) >= 0 for at least one N = 0 .. N_max - 2 (D not strictly decreasing, Pi not strictly log-concave).
Sets: reference MPDs of all 2,064 MOFs (and by split), reference MPDs of the 201 test MOFs, predicted MPDs of the test MOFs (kn3, kn3x, kn3_geow, langmuir),
and the reference MPDs of the test MOFs rebuilt from their 14 nodes. Also: the predictions of the released package (isompd 0.3.0, /home/claude/isompd) and node-level variants.
Writes c3_monotonic.csv, c3_by_mpd.csv, c3_variants.csv, c3_reference_spacing.csv. Usage: OMP_NUM_THREADS=1 python3 -B c3_monotonic.py"""
import sys, warnings, collections, numpy as np
from lib_c import *
from analysis_paired import has_step                                                   # step criterion of the existing tables (c_summary.csv, step_pct)
PF = np.geomspace(0.05, 100, 2001)                                                     # fine pressure grid for the test of the mean-loading isotherm

def upper_hull(y):
    """Indices of the vertices of the upper concave hull of the points (N, y[N])."""
    h = []
    for i in range(len(y)):
        while len(h) >= 2 and (y[h[-1]] - y[h[-2]]) * (i - h[-2]) <= (y[i] - y[h[-2]]) * (h[-1] - h[-2]): h.pop()
        h.append(i)
    return np.array(h)

def analyse(l):
    """Quantities of one MPD (normalized ln Pi at 298 K and 0.1 bar)."""
    l = np.asarray(l, float); D = np.diff(l); dd = np.diff(D); n = len(l); N = np.arange(n); out = dict(n_max=n - 1, largest_increase=float(dd.max()), n_increasing_steps=int((dd >= 0).sum()))
    j = int(np.argmax(dd)); out["N_of_largest_increase"] = j; out["x_of_largest_increase"] = j / max(1, n - 2)          # increase between D(j) and D(j + 1); x = N/(N_max - 1)
    out["P_N_bar_at_largest_increase"] = float(ml.P0 * np.exp(-D[j]))
    h = upper_hull(l); gap = np.diff(h); k = int(np.argmax(gap)); out["mode_jump_max"] = int(gap.max())                 # 1: every loading is the most probable one at some pressure
    pj = ml.P0 * np.exp(-(l[h[1:]] - l[h[:-1]]) / gap); inw = (gap > 1) & (pj >= 0.05) & (pj <= 100.0)                  # pressures at which the most probable loading jumps
    out["mode_jump_max_pressure_bar"] = float(pj[k]); out["mode_jump_in_window_max"] = int(gap[inw].max()) if inw.any() else 1
    q = {}
    for name, Pg in (("47", PW), ("fine", PF)):
        z = l[None, :] + N[None, :] * np.log(Pg[:, None] / ml.P0); z -= z.max(axis=1, keepdims=True); w = np.exp(z); q[name] = (w * N).sum(axis=1) / w.sum(axis=1)
    out["mean_isotherm_increasing_47"] = int(np.all(np.diff(q["47"]) > 0)); out["mean_isotherm_increasing_fine"] = int(np.all(np.diff(q["fine"]) > 0))
    out["has_step"] = int(has_step(l, 0.05, 100.0))
    out["mean_isotherm_min_step_fine"] = float(np.diff(q["fine"]).min()); out["max_dlnq_dlnP_fine"] = float((np.diff(np.log(q["fine"])) / np.diff(np.log(PF))).max())
    return out

def row(g, name, res):
    bad = [r for r in res if r["largest_increase"] >= 0]; inc = np.array([r["largest_increase"] for r in bad]); f = lambda k, fn: float(fn([r[k] for r in bad])) if bad else float("nan")
    return dict(gas=g, set=name, n_mpd=len(res), n_not_strictly_decreasing=len(bad), pct=100 * len(bad) / len(res), largest_increase_median=f("largest_increase", np.median), largest_increase_max=f("largest_increase", np.max),
                n_increase_gt_0p01=int((inc > 0.01).sum()), n_increase_gt_0p1=int((inc > 0.1).sum()), n_increase_gt_1=int((inc > 1).sum()), n_increasing_steps_median=f("n_increasing_steps", np.median),
                n_max_median=f("n_max", np.median), x_of_largest_increase_median=f("x_of_largest_increase", np.median), n_largest_increase_at_x_gt_0p9=int(sum(r["x_of_largest_increase"] > 0.9 for r in bad)),
                n_mean_isotherm_increasing_47=int(sum(r["mean_isotherm_increasing_47"] for r in bad)), n_mean_isotherm_increasing_fine=int(sum(r["mean_isotherm_increasing_fine"] for r in bad)),
                max_dlnq_dlnP_max=f("max_dlnq_dlnP_fine", np.max), mode_jump_max_median=f("mode_jump_max", np.median), mode_jump_max_max=f("mode_jump_max", np.max),
                n_mode_jump_in_window=int(sum(r["mode_jump_in_window_max"] > 1 for r in bad)), mode_jump_in_window_max=f("mode_jump_in_window_max", np.max),
                n_all_mean_isotherm_increasing_fine=int(sum(r["mean_isotherm_increasing_fine"] for r in res)), n_tolerance_1e9=int(sum(r["largest_increase"] > 1e-9 for r in res)),
                n_has_step_all=int(sum(r["has_step"] for r in res)), n_has_step_among_counted=int(sum(r["has_step"] for r in bad)))

rows, by, var, spacing = [], [], [], []
# released package: predictions for its own table of test-set inputs, and the predicted nodes (recorded when the package assembles the MPDs)
sys.path.insert(0, "/home/claude/isompd/src"); import isompd; from isompd import cli, core
NODES = []; _orig = core.lnpi_from_lnk_nodes
def _rec(nodes, n): NODES.append(np.asarray(nodes, float).copy()); return _orig(nodes, n)
core.lnpi_from_lnk_nodes = _rec                                                        # in this process only; no file of the package is changed
inp = cli.read_inputs("/home/claude/isompd/examples/benchmark/test_set_inputs.csv"); pk = {}; pkn = {}
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for pm in isompd.MODELS:
        NODES.clear(); pk[pm] = cli.predict_table(inp, pm); nn = len(inp); assert len(NODES) == 3 * nn; pkn[pm] = {g: NODES[i * nn:(i + 1) * nn] for i, g in enumerate(core.GASES)}
MAP = {"kn3": "kx", "kn3x": "kx-extended", "kn3_geow": "widom-only"}; print("released package: isompd", isompd.__version__)
for g in R.GASES:
    X, names, ln, n, ids, split = km.load_gas(R.D, g); d = load(g); test = d["test"]; assert [r["name"] for r in inp] == test; tset = set(test)
    ref = [analyse(R.norm(ln[i, :n[i]])) for i in range(len(ids))]; isT = np.array([str(m) in tset for m in ids])
    sets = [("reference_all_2064", ref, list(map(str, ids)))] + [(f"reference_{s}", [r for r, x in zip(ref, split) if x == s], [str(m) for m, x in zip(ids, split) if x == s]) for s in ("train", "validation", "test")]
    sets.append(("reference_test_201", [r for r, t in zip(ref, isT) if t], [str(m) for m, t in zip(ids, isT) if t]))
    sets.append(("reference_test_201_from_14_nodes", [analyse(km.lnpi_from_nodes(km.lnk_nodes(d["ref"][m][0], len(d["ref"][m][0])), len(d["ref"][m][0]))) for m in test], test))
    sets.append(("reference_all_2064_from_14_nodes", [analyse(km.lnpi_from_nodes(km.lnk_nodes(ln[i], n[i]), n[i])) for i in range(len(ids))], list(map(str, ids))))
    for r in ROUTES: sets.append((r, [analyse(d["pred"][r][m][0]) for m in test], test))
    # version 48: the released package holds the models of the earlier training set; its predictions are not compared here
    q298 = isotherms(g, 298.0); E298 = {r: dict(zip(test, rms(relerr(q298[2][r], q298[0])[:, EV], np.ones((len(test), int(EV.sum())), bool)))) for r in ROUTES}
    for name, res, mofs in sets:
        rows.append(row(g, name, res)); rr = name if name in ROUTES else {v: k for k, v in MAP.items()}.get(name.replace("package_", ""), None)
        if rr is not None:
            e = np.array([E298[rr][m] for m in mofs]); b1 = np.array([r["largest_increase"] >= 0 for r in res]); b2 = np.array([r["mode_jump_in_window_max"] > 1 for r in res])
            rows[-1].update(rmsre298_counted_median_over_mofs=float(np.median(e[b1])) if b1.any() else float("nan"), rmsre298_others_median_over_mofs=float(np.median(e[~b1])),
                            rmsre298_mode_jump_in_window_median_over_mofs=float(np.median(e[b2])) if b2.any() else float("nan"))
        else: rows[-1].update(rmsre298_counted_median_over_mofs="", rmsre298_others_median_over_mofs="", rmsre298_mode_jump_in_window_median_over_mofs="")
        for k, (m, r) in enumerate(zip(mofs, res)):
            if r["largest_increase"] < 0: continue
            ex = dict(pred_lnK_x0p9="", pred_lnK_x1="", ref_lnK_x0p9="", ref_lnK_x1="", rmsre298="", max_q_pred_over_q_ref_window="", min_q_pred_over_q_ref_window="")
            if rr is not None:
                y = pkn[MAP[rr]][g][k]; yr = km.lnk_nodes(d["ref"][m][0], len(d["ref"][m][0])); rat = (q298[2][rr][k] / q298[0][k])[EV]
                ex = dict(pred_lnK_x0p9=float(y[12]), pred_lnK_x1=float(y[13]), ref_lnK_x0p9=float(yr[12]), ref_lnK_x1=float(yr[13]), rmsre298=float(E298[rr][m]), max_q_pred_over_q_ref_window=float(rat.max()), min_q_pred_over_q_ref_window=float(rat.min()))
            by.append(dict(gas=g, set=name, mof=m, **r, **ex))
        x = rows[-1]; print(g, f"{name:34s} {x['n_not_strictly_decreasing']:4d} of {x['n_mpd']:4d} | largest increase median {x['largest_increase_median']:.3f} max {x['largest_increase_max']:.3f} | at x > 0.9: {x['n_largest_increase_at_x_gt_0p9']}"
                          f" | mean isotherm increasing (fine grid): {x['n_mean_isotherm_increasing_fine']} | mode jump in window: {x['n_mode_jump_in_window']} (max {x['mode_jump_in_window_max']:.0f} molecules; any pressure: max {x['mode_jump_max_max']:.0f})")
    # reference MPDs: ln K is piecewise linear in N; spacing of its kinks (|second difference of ln K| > 1e-9)
    spc = collections.Counter(); nk = 0
    for i in range(len(ids)):
        lk = np.diff(ln[i, :n[i]]) + np.log(np.arange(1, n[i])); kk = np.where(np.abs(np.diff(lk, 2)) > 1e-9)[0] + 1
        if len(kk) >= 4: nk += 1; spc[(int(np.bincount(np.diff(kk)).argmax()), int(np.diff(kk).max()))] += 1
    for (a, b), c in sorted(spc.items()): spacing.append(dict(gas=g, n_mof_with_4_or_more_kinks=nk, most_common_spacing=a, largest_spacing=b, n_mof=c))
    print(g, "kinks of ln K of the reference MPDs (most common spacing, largest spacing): number of MOFs", dict(spc), "of", nk)
    # variants for the predicted MPDs (nodes of the released package): which definition gives which count
    for r, pm in MAP.items():
        c = dict(gas=g, route=r, package_model=pm, n_mpd=len(test), integer_N_all=0, integer_N_without_last_step=0, integer_N_only_x_le_0p9=0, nodes_14=0, nodes_without_x1=0, lnK_node_x1_above_node_x0p9=0, lnK_nodes_not_decreasing=0,
                 lnK_nodes_not_decreasing_without_x1=0, integer_N_and_node_x1_above_x0p9=0)
        for k, m in enumerate(test):
            p = pk[pm][g][k]; y = pkn[pm][g][k]; nn = len(p.lnpi); D = np.diff(p.lnpi); dd = np.diff(D); xs = np.arange(nn - 2) / max(1, nn - 2)      # dd[j]: step from N = j to j + 1
            Dn = y - np.log(core.XN * (nn - 2) + 1.0); a = bool(np.any(dd >= 0)); up = bool(y[13] > y[12])
            c["integer_N_all"] += a; c["integer_N_without_last_step"] += bool(np.any(dd[:-1] >= 0)) if len(dd) > 1 else 0
            c["integer_N_only_x_le_0p9"] += bool(np.any(dd[(np.arange(nn - 2) + 1) <= 0.9 * (nn - 2)] >= 0)); c["nodes_14"] += bool(np.any(np.diff(Dn) >= 0)); c["nodes_without_x1"] += bool(np.any(np.diff(Dn[:-1]) >= 0))
            c["lnK_node_x1_above_node_x0p9"] += up; c["lnK_nodes_not_decreasing"] += bool(np.any(np.diff(y) >= 0)); c["lnK_nodes_not_decreasing_without_x1"] += bool(np.any(np.diff(y[:-1]) >= 0)); c["integer_N_and_node_x1_above_x0p9"] += a and up
        var.append(c); print(g, "variants", {k: v for k, v in c.items() if k not in ("gas", "n_mpd", "package_model")})
dump("c3_monotonic.csv", rows); dump("c3_by_mpd.csv", by); dump("c3_variants.csv", var); dump("c3_reference_spacing.csv", spacing)
