"""LaTeX table rows and text numbers of the v14 Supporting Information, generated from the CSV tables.
Writes /home/claude/paper/si_tables_v14/*.tex (rows of each table) and numbers.tex (\\setV{key}{value} for \\V{key} in si.tex),
then assembles /home/claude/paper/si.tex from the parts and reports keys that si.tex uses and this script does not define."""
import csv, json, re, sys, collections
from pathlib import Path
import numpy as np
TAB = Path("/home/claude/x/v14/c/tables"); OUT = Path("/home/claude/paper/si_tables_v14"); OUT.mkdir(exist_ok=True)
for f_ in OUT.glob("*.tex"): f_.unlink()
PARTS = Path("/home/claude/x/v14/c/si/parts"); D = Path("/home/claude/repo_v48/data"); RT = Path("/home/claude/x/v14/c/retrain")
GASES = ("CO2", "CH4", "N2"); CE = {"CO2": r"\ce{CO2}", "CH4": r"\ce{CH4}", "N2": r"\ce{N2}"}
BLAB = {"UiO66": "UiO-66", "ZIF9": "ZIF-9", "ZIF20": "ZIF-20", "MFU5": "MFU-5"}
EXCL = ["2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"]
read = lambda name: list(csv.DictReader(open(TAB / name)))
V = {}; PEND = r"\textcolor{red}{\textsf{[pending]}}"
def put(k, v): V[k] = str(v)
F = lambda x, nd=1: f"{float(x):.{nd}f}"
I = lambda x: f"{int(round(float(x))):,}"
def SG(x, nd=3):      # signed number for running text
    x = float(x); s = f"{abs(x):.{nd}f}"; return (r"\ensuremath{-}" if x < 0 and float(s) != 0 else "+") + s
def TS(x, nd=3):      # signed number for an S column
    x = float(x); s = f"{abs(x):.{nd}f}"; return ("-" if x < 0 and float(s) != 0 else "+") + s
def NEG(x, nd=1):     # number with a proper minus sign for text cells
    x = float(x); s = f"{abs(x):.{nd}f}"; return ("$-$" if x < 0 and float(s) != 0 else "") + s
def sig(x, n=3):
    x = float(x)
    if x == 0: return "0"
    d = n - 1 - int(np.floor(np.log10(abs(x)))); return f"{x:.{max(d, 0)}f}"
DROP = {   # version 101: rows that the text of the SI no longer uses
    "p90": (r"$K(x)$ with ", r"$K(x)$ without $\Usat$, $\Nmax$ from geometry"),
    "paired_rmsre": ("Widom-only minus geometry+Widom", "geometry+Widom minus", "geometry minus"),
    "process": (r"$K(x)$ without $\Usat$, $\Nmax$ from geometry",),
    "learning": ("Farthest point",),
    "clsets": ("Also without structures of equal cell mass",),
    "routes": (r"Structure descriptors and $\KH$",)}
def _keep(name, line):
    t = line.strip()
    for pre in (r"\quad", "&"): t = t[len(pre):].strip() if t.startswith(pre) else t
    t = t.split("&")[1].strip() if name == "learning" and "&" in t else t
    return not any(t.startswith(d) for d in DROP.get(name, ()))
def write(name, lines):
    lines = [l for l in lines if _keep(name, l)]
    if name == "learning":   # no empty block between two sizes
        lines = [l for i, l in enumerate(lines) if not (l == r"\addlinespace" and (i == 0 or lines[i - 1] == r"\addlinespace"))]
    (OUT / f"{name}.tex").write_text("\n".join(lines) + "\n")
RLAB = {"pcamlp": "PCA+MLP (seed of 42)", "langmuir": "Langmuir model", "kn2": r"$K(x)$ model without $\UW$ and $\Usat$", "kn3_nousat": r"$K(x)$ model without $\Usat$", "kn3": r"$K(x)$ model", "kn3x_nousat": r"Extended $K(x)$ model without $\Usat$", "kn3x": r"Extended $K(x)$ model",
        "kn3_geow": "Widom-only model", "kn3_geow8": r"$K(x)$ without $\Usat$, $\Nmax$ from geometry and Widom inputs", "kn3_geo": r"$K(x)$ without $\Usat$, $\Nmax$ from geometry",
        "all_kh": r"Structure descriptors and $\KH$", "nn_kh": r"Nearest training MOF with $\KH$", "all": "Structure descriptors", "nearest": "Nearest training MOF", "representation": r"14 nodes of the reference $\ln K$"}
RKEY = {"pcamlp": "pcamlp", "pcamlp_seed42": "pcamlp", "langmuir": "langmuir", "kn2": "kn2", "kn3_nousat": "kn3n", "kn3": "kn3", "kn3x_nousat": "extn", "kn3x": "ext", "kn3_geo": "geo", "kn3_geow": "geow", "kn3_geow8": "geow8", "all_kh": "allkh", "nn_kh": "nnkh", "all": "all", "nearest": "nearest", "representation": "rep"}
RSHORT = {"pcamlp_seed42": "PCA+MLP", "langmuir": "Langmuir", "kn2": r"$K(x)$ without $\UW$, $\Usat$", "kn3_nousat": r"$K(x)$ without $\Usat$", "kn3": r"$K(x)$", "kn3x_nousat": r"Extended without $\Usat$", "kn3x": r"Extended $K(x)$", "kn3_geo": "geometry", "kn3_geow": "Widom-only", "kn3_geow8": "geometry+Widom",
          "all_kh": r"Descriptors+$\KH$", "nn_kh": r"Nearest+$\KH$", "all": "Descriptors", "nearest": "Nearest"}
ORDER = ["langmuir", "kn2", "kn3_nousat", "kn3", "kn3_geow", "kn3_geo", "all_kh", "nn_kh", "all", "nearest", "representation"]
def gasrows(rows_by_gas):
    out = []
    for i, g in enumerate(GASES):
        for j, r in enumerate(rows_by_gas[g]): out.append((CE[g] if j == 0 else "") + " & " + r + r" \\")
        if i < 2: out.append(r"\addlinespace")
    return out

# ------------------------------------------------------------ S1: force field (from the force-field files), Widom statistics
FF = Path("/home/claude/repo_data/data/raw_examples/nvtw/inputs/forcefield/TraPPE")
ch = {l.split()[0]: l.split()[6] for l in open(FF / "pseudo_atoms.def", errors="replace") if l.split() and l.split()[0] in ("CH4_sp3", "C_co2", "O_co2", "N_n2", "N_com")}     # charges as written in the file
lj = {l.split()[0]: (float(l.split()[2]), float(l.split()[3])) for l in open(FF / "force_field_mixing_rules.def", errors="replace") if len(l.split()) >= 4 and l.split()[0] in ch and l.split()[1] == "lennard-jones"}
chs = lambda a: "0" if float(ch[a]) == 0 else ("+" if float(ch[a]) > 0 else "-") + ch[a].lstrip("+-")
ffrow = lambda a: (f"{lj[a][0]:.1f}" if lj[a][0] else "0") + " & " + (f"{lj[a][1]:.2f}" if lj[a][1] else "0") + " & " + chs(a)
write("ff", [r"\ce{CO2} & O (two sites) & " + ffrow("O_co2") + r" \\", r"         & C & " + ffrow("C_co2") + r" \\", r"\addlinespace", r"\ce{CH4} & \ce{CH4} (united atom) & " + ffrow("CH4_sp3") + r" \\", r"\addlinespace",
             r"\ce{N2}  & N (two sites) & " + ffrow("N_n2") + r" \\", r"         & Center of mass & " + ffrow("N_com") + r" \\"])
# framework atom types of the force-field file: element entries (label with one trailing underscore), four per table row
DRE = {"N", "O", "C", "H", "S", "F", "B", "Al", "Si", "P", "Cl", "Ca", "Zn", "Fe"}      # from DREIDING according to the comment line of the file
ffl = [l for l in open(FF / "force_field_mixing_rules.def", errors="replace")]
assert any("N/O/C/H/S/F/B/Al/Si/P/Cl/Ca/Zn/Fe from DREIDING; other metals from UFF" in l for l in ffl) and ffl[1].strip() == "truncated" and ffl[3].strip() == "yes" and any(l.strip() == "Lorentz-Berthelot" for l in ffl)
fel = sorted(((("Lr" if p[0] == "Lw_" else p[0][:-1]), p[2], p[3]) for p in (l.split() for l in ffl) if len(p) >= 4 and p[1] == "lennard-jones" and p[0].endswith("_") and "_" not in p[0][:-1]), key=lambda x: x[0])
assert DRE <= {e for e, _, _ in fel} and "Br" not in {e for e, _, _ in fel}
cellf = lambda e, a, b: (e + (r"\tn{b}" if e in DRE else "")) + f" & {float(a):.2f} & {float(b):.2f}"
nrow = -(-len(fel) // 4); cols = [fel[i * nrow:(i + 1) * nrow] for i in range(4)]
write("ffframework", [" & ".join(cellf(*cols[c][r]) if r < len(cols[c]) else " & & " for c in range(4)) + r" \\" for r in range(nrow)])
put("ff.nel", len(fel)); put("ff.ndre", len(DRE))
W = {r["gas"]: r for r in read("si_widom_stats.csv")}; put("w.n", I(W["CO2"]["n"])); assert all(int(W[g]["n_cycle_values"]) == 1 and float(W[g]["cycles"]) == 100000 for g in GASES)
WSH = {r["gas"]: r for r in read("si_widom_stats_short.csv")}; assert all(int(WSH[g]["cycles"]) == 10000 and WSH[g]["n"] == W[g]["n"] for g in GASES)      # version 89: second set, the inputs of the models
rows = []
for lab, src, pre in (("10,000", WSH, "ws"), ("100,000", W, "w")):
    for j, g in enumerate(GASES):
        w = src[g]; put(f"{pre}.{g}.n10", w["n_gt10"]); put(f"{pre}.{g}.n30", w["n_gt30"]); put(f"{pre}.{g}.npos", w["n_pos_U"]); put(f"{pre}.{g}.med", F(w["rel_median_pct"], 1))
        rows.append((lab if j == 0 else "") + f" & {CE[g]} & {F(w['rel_median_pct'], 2)} & {F(w['rel_p90_pct'], 1)} & {w['n_gt10']} & {w['n_gt30']} & {TS(w['U_median'], 0).replace('+', '')} & {F(w['cpu_mean_h'], 2)}" + r" \\")
    if lab == "10,000": rows.append(r"\addlinespace")
write("widom", rows); put("w.cpu.tot", F(float(W["CO2"]["cpu_mean_h"]) + float(W["CH4"]["cpu_mean_h"]), 2)); put("w.cpu.tot1", F(float(W["CO2"]["cpu_mean_h"]) + float(W["CH4"]["cpu_mean_h"]), 1))
put("ws.cpu.tot", F(WSH["CO2"]["cpu_mean_h"], 2)); put("ws.cpu.total", I(WSH["CO2"]["cpu_total_h"])); assert len({WSH[g]["cpu_total_h"] for g in GASES}) == 1
for g in GASES: put(f"ws.{g}.dln", F(WSH[g]["dlnK0_median_abs"], 3)); put(f"ws.{g}.n05", WSH[g]["n_dlnK0_gt05"]); put(f"ws.{g}.n01", WSH[g]["n_dlnK0_gt01"])
assert (V["ws.CO2.med"], V["ws.CH4.med"], V["ws.N2.med"], V["ws.CO2.n10"], V["w.CO2.n10"]) == ("2.5", "1.4", "1.1", "225", "67") and (V["w.N2.med"], V["w.CO2.med"]) == ("0.3", "0.8"), "version 89, main text (Methods): uncertainty of K_H in the two sets of Widom insertions"
for r in read("si_pdown.csv"): put(f"pd.{r['gas']}.frac", F(r["frac_states_gt_half_pct"], 1)); put(f"pd.{r['gas']}.max", F(r["pd_max"], 2))
for r in read("si_overlap.csv"): put(f"ov.{r['gas']}.med", F(r["rms_median"], 2)); put(f"ov.{r['gas']}.max", F(r["rms_max"], 1))

# ------------------------------------------------------------ S2
KT = {r["gas"]: r for r in read("si_k0_tmmc.csv")}
for g in GASES:
    k = KT[g]; put(f"kt.{g}.med", SG(k["ext_median"])); put(f"kt.{g}.held", SG(k["held_median"])); put(f"kt.{g}.Uratio", F(k["U_ratio_median"], 3)); put(f"kt.{g}.n1", k["n_first1"]); put(f"kt.{g}.n", I(k["n"]))
put("kt.min5", SG(min(float(KT[g]["ext_p5"]) for g in GASES), 2)); put("kt.max95", SG(max(float(KT[g]["ext_p95"]) for g in GASES), 2))
KB = read("si_k0_bench.csv"); lw = []
for i, r in enumerate(KB):
    m, g = r["MOF"], r["gas"]; put(f"kb.{m}.{g}.nmax", r["Nmax"]); put(f"kb.{m}.{g}.lntw", SG(r["ln_tmmc_over_widom"])); put(f"kb.{m}.{g}.wrel", F(r["widom_rel_pct"], 0 if float(r["widom_rel_pct"]) > 5 else 1))
    if r["K0_gcmc"] != "": put(f"kb.{m}.{g}.lnwg", SG(r["ln_widom_over_gcmc"])); put(f"kb.{m}.{g}.grel", F(r["gcmc_rel_pct"], 0)); lw.append(abs(float(r["ln_widom_over_gcmc"])))
assert len(lw) == 11; put("kb.max10", F(sorted(lw)[-2], 2))
put("kb.ch4max3", F(max(abs(float(r["ln_tmmc_over_widom"])) for r in KB if r["gas"] == "CH4" and r["MOF"] != "ZIF9"), 2))
IV = read("si_interval.csv"); iv = {(r["MOF"], r["gas"], int(r["interval"])): r for r in IV}; rows = []
for i, (m, g) in enumerate([(m, g) for m in BLAB for g in GASES]):
    for k in (1, 2, 4, 6, 8): put(f"iv.{m}.{g}.{k}.full", F(iv[(m, g, k)]["rmsre_vs_full"], 1)); put(f"iv.{m}.{g}.{k}.gcmc", F(iv[(m, g, k)]["rmsre_vs_gcmc"], 1))
    rows.append((BLAB[m] if i % 3 == 0 else "") + f" & {CE[g]} & {iv[(m, g, 1)]['Nmax']} & " + " & ".join(F(iv[(m, g, k)]["rmsre_vs_full"], 1) for k in (2, 4, 6, 8)) + f" & {F(iv[(m, g, 1)]['rmsre_vs_gcmc'], 1)} & {F(iv[(m, g, 4)]['rmsre_vs_gcmc'], 1)}" + r" \\")
    if i % 3 == 2 and i < 11: rows.append(r"\addlinespace")
write("interval", rows); put("iv.max4x", F(max(float(iv[(m, g, 4)]["rmsre_vs_full"]) for m in BLAB for g in GASES if (m, g) != ("MFU5", "CO2")), 1))
for r in read("si_interval_counts.csv"): put(f"ivc.{r['interval']}.n", I(r["simulations"])); put(f"ivc.{r['interval']}.red", F(r["reduction_pct"], 1))
DS = {r["gas"]: r for r in read("si_dataset.csv")}
for g in GASES:
    d = DS[g]; put(f"ds.{g}.low", d["n_full_low"]); put(f"ds.{g}.states", I(d["sampled_states"])); put(f"ds.{g}.Nmed", I(d["Nmax_median"])); put(f"ds.{g}.Nmin", d["Nmax_min"]); put(f"ds.{g}.Nmax", d["Nmax_max"])
put("ds.all.tot", I(sum(int(DS[g]["macrostates_all"]) for g in GASES))); put("ds.states.tot", I(sum(int(DS[g]["sampled_states"]) for g in GASES)))
assert V["ds.all.tot"] == V["ivc.1.n"], (V["ds.all.tot"], V["ivc.1.n"])

# ------------------------------------------------------------ S3
BG = read("c_benchmark_gcmc.csv"); bg = {(r["MOF"], r["gas"], int(r["T"])): r for r in BG}; rows = []; assert all(int(r["n_points"]) == 15 for r in BG)
for i, (m, g) in enumerate([(m, g) for m in BLAB for g in GASES]):
    for T in (278, 298, 318): put(f"bgi.{m}.{g}.{T}.fo", F(bg[(m, g, T)]["first_order"], 1))
    rows.append((BLAB[m] if i % 3 == 0 else "") + f" & {CE[g]} & " + " & ".join(F(bg[(m, g, T)]["first_order"], 1) for T in (278, 298, 318)) + " & " + " & ".join(F(bg[(m, g, T)]["second_order"], 1) for T in (278, 318)) + r" \\")
    if i % 3 == 2: rows.append(r"\addlinespace")
MAIN = {l.split("&")[0].strip(): [x.strip().rstrip("\\").strip() for x in l.split("&")[1:]] for l in open("/home/claude/paper/tables_v14/tab_benchmark.tex") if "&" in l}
for name, fn in (("Median", np.median), ("Maximum", np.max)):
    for j, g in enumerate(GASES):
        st_ = lambda col, T: fn([float(bg[(m, g, T)][col]) for m in BLAB])
        if name == "Median":
            for T in (278, 298, 318): put(f"bg.{g}.{T}.fo", F(st_("first_order", T), 1))
        rows.append((name if j == 0 else "") + f" & {CE[g]} & " + " & ".join(F(st_("first_order", T), 1) for T in (278, 298, 318)) + " & " + " & ".join(F(st_("second_order", T), 1) for T in (278, 318)) + r" \\")
        assert [F(st_("first_order", T), 1) for T in (278, 298, 318)] == MAIN[CE[g]][(0 if name == "Median" else 1)::2], (name, g, "differs from the former main-text table")
    if name == "Median": rows.append(r"\addlinespace")
for g in GASES: put(f"bg.{g}.all", F(np.median([float(bg[(m, g, T)]["first_order"]) for m in BLAB for T in (278, 298, 318)]), 1))
assert [V[f"bg.{g}.all"] for g in GASES] == ["1.5", "1.5", "1.5"], "main text: agreement of the reference MPDs with GCMC"
assert (V["iv.MFU5.CO2.1.gcmc"], V["iv.MFU5.CO2.4.gcmc"], V["bgi.MFU5.CO2.298.fo"], V["bgi.ZIF9.N2.298.fo"], V["iv.ZIF9.N2.1.gcmc"]) == ("0.9", "4.2", "8.6", "2.2", "0.5"), "S2.4 and S3: MFU-5 and ZIF-9"
write("gcmc", rows); put("bg.somax", F(max(abs(float(r["second_order"]) - float(r["first_order"])) for r in BG), 1))
MF = read("si_mfu5.csv"); assert max(abs(float(a[f"rmsre_{T}"]) - float(MF[0][f"rmsre_{T}"])) for a in MF for T in (278, 298, 318)) < 0.1
put("mf.k0w", F(MF[0]["lnK0"], 2)); put("mf.k0t", F(MF[1]["lnK0"], 2))
for r in read("si_mfu5_lnK.csv"): put(f"mf.lnK.{r['N']}", F(r["lnK_full"], 2))

# ------------------------------------------------------------ S4 (metadata, split, near-identical structures)
META = {r["coreid"]: r for r in csv.DictReader(open(D / "metadata/MOF_metadata.txt"), delimiter="\t")}; SPL = list(csv.DictReader(open(D / "metadata/split_assignment.csv")))
ids = [r["mof_id"] for r in csv.DictReader(open(D / "ml_package/data/CO2/mof_ids.csv"))]; sp = {r["coreid"]: r["split"] for r in SPL}; assert set(ids) == set(sp)
rem = [m for m in META if m not in sp]; c4 = [m for m in rem if int(float(META[m]["CO2_Nmax"])) < 4]; z = [m for m in c4 if all(int(float(META[m][k])) == 0 for k in ("CO2_Nmax", "methane_Nmax", "N2_Nmax"))]; oth = sorted(set(rem) - set(c4))
BRX = json.load(open(D / "BR_EXCLUSION.json")); BRS = collections.Counter(r["split"] for r in csv.DictReader(open("/mnt/user-data/uploads/6c6a057a-affected_structures.csv")))
assert len(BRX["removed"]) == sum(BRS.values()) == 31 and BRX["n_after"] == 2064
put("br.n", len(BRX["removed"])); put("br.before", I(BRX["n_before"])); put("br.gbefore", I(1661)); put("br.train", BRS["train"]); put("br.val", BRS["val"]); put("br.test", BRS["test"])
put("m4.meta", I(len(META) + len(BRX["removed"])))      # the metadata file of the data tree no longer lists the structures with Br
put("m4.n", len(rem)); put("m4.co2lt4", len(c4)); put("m4.allzero", len(z)); put("m4.nother", len(oth)); put("m4.others", ", ".join(oth[:-1]) + ", and " + oth[-1])
kc = collections.Counter(r["key_coverage"] for r in SPL); put("sp.full", I(kc["full_key"])); put("sp.notopo", kc["topology_unknown"]); put("sp.nomofid", kc["no_MOFid"])
d = DS["CO2"]; put("sp.gall", I(d["g_all"])); put("sp.train", I(d["n_train"])); put("sp.val", d["n_val"]); put("sp.test", d["n_test"]); put("sp.gtrain", I(d["g_train"])); put("sp.gval", d["g_val"]); put("sp.gtest", d["g_test"])
put("sp.testused", d["n_test_used"]); put("sp.gtestused", d["g_test_used"]); put("sp.single", d["n_single_groups_test"])
Fz = np.load(D / "ml_package/data/CO2/feature_values.npz", allow_pickle=True); names = [str(x) for x in Fz["feature_names"]]; X = Fz["features"]; e0 = np.load(D / "ml_package/data/reweighting_energy_CO2.npz")["energy_K"][:, 0]
key = collections.defaultdict(list)
for i, m in enumerate(ids): key[(round(float(X[i, names.index("density")]), 5), round(float(META[m]["unit_cell_molar_mass_g_mol"]), 3), META[m]["uc_x"], META[m]["uc_y"], META[m]["uc_z"], round(float(e0[i]), 2))].append(m)
sets = [v for v in key.values() if len(v) > 1]; cross = [v for v in sets if len(set(sp[m] for m in v)) > 1]; tdup = sorted(m for v in cross for m in v if sp[m] == "test" and any(sp[x] != "test" for x in v))
assert sorted(tdup) == sorted(EXCL), tdup; sizes = collections.Counter(map(len, sets)); big = max(sizes)
put("dup.sets", len(sets)); put("dup.members", sum(map(len, sets))); put("dup.redundant", sum(map(len, sets)) - len(sets)); put("dup.pairs", sizes[2]); put("dup.big", big); put("dup.cross", len(cross)); put("dup.ntest", len(tdup)); put("dup.list", ", ".join(EXCL[:-1]) + ", and " + EXCL[-1])
assert sizes[2] + 1 == len(sets)

# ------------------------------------------------------------ S5
SM = {(r["gas"], r["route"]): r for r in read("c_summary.csv")}; assert all(int(SM[(g, "kn3")]["n_mof"]) == int(d["n_test_used"]) and int(SM[(g, "kn3")]["n_group"]) == int(d["g_test_used"]) for g in GASES)
def sumrow(g, route, label=None):
    s = SM[(g, route)]; return f"{label or RLAB[route]} & {F(s['rmsre_median'])} & {F(s['rmsre_lo'])} to {F(s['rmsre_hi'])} & {F(s['rmsre_p75'])} & {F(s['rmsre_p90'])} & {F(s['mae_mean'], 3)} & {TS(s['bias_median'], 1)} & {F(s['step_pct'])}"
for (g, route), s in SM.items():
    k = RKEY.get(route, {"rank30": "rank30", "deeponet": "deeponet", "pcamlp (median of seeds; range)": "pcamlp"}.get(route))
    if k: put(f"s.{g}.{k}.med", F(s["rmsre_median"])); put(f"s.{g}.{k}.step", F(s["step_pct"], 0)); put(f"s.{g}.{k}.p90", F(s["rmsre_p90"]))
write("routes", [f"{RLAB[r]} & " + " & ".join(f"{F(SM[(g, r)]['mae_mean'], 3)} & {TS(SM[(g, r)]['bias_median'], 1)} & {F(SM[(g, r)]['step_pct'])}" for g in GASES) + r" \\" for r in ["langmuir", "kn3", "kn3x", "kn3_geow", "all_kh"]])
for g in GASES:
    for r in ORDER + ["kn3x", "kn3x_nousat", "kn3_geow8"]: put(f"s.{g}.{RKEY[r]}.bias", SG(SM[(g, r)]["bias_median"], 0))
PR = {(r["gas"], r["first"], r["second"], r["metric"]): r for r in read("c_paired.csv")}
PAIRS = [("kn3", "langmuir"), ("kn2", "langmuir"), ("kn3_nousat", "kn2"), ("kn3", "kn3_nousat"), ("kn3x", "kn3"), ("kn3x", "kn3x_nousat"), ("kn3x", "all_kh"), ("kn3", "all_kh"), ("kn3", "nn_kh"), ("all_kh", "nn_kh"), ("kn3_geow", "kn3"), ("kn3_geow", "langmuir"), ("kn3_geow", "kn3_geow8"), ("kn3_geow8", "kn3"), ("kn3_geo", "kn3"), ("all", "nearest"), ("kn3", "all")]
for metric, nd, fn in (("rmsre", 1, "paired_rmsre"), ("mae", 3, "paired_mae")):
    rows = []
    for a, b in PAIRS:
        cells = []
        for g in GASES:
            p = PR[(g, a, b, metric)]; cells.append(f"{NEG(p['diff'], nd)} ({NEG(p['lo'], nd)} to {NEG(p['hi'], nd)})")
            if metric == "rmsre": put(f"p.{g}.{RKEY[a]}.{RKEY[b]}.dabs", F(abs(float(p["diff"])), 1))
        rows.append(f"{RSHORT[a]} minus {RSHORT[b]} & " + " & ".join(cells) + r" \\")
    write(fn, rows)
WI = {(r["gas"], r["route"]): r for r in read("si_window.csv")}
win_bad = [(g, r) for g in GASES for r in ORDER if abs(float(WI[(g, r)]["0.05-100"]) - float(SM[(g, r)]["rmsre_median"])) > 1e-6]     # must be empty in the final build (rerun si_extra.py after METRICS_FINAL)
write("window", gasrows({g: [f"{RLAB[r]} & " + " & ".join(F(WI[(g, r)][k]) for k in ("0.05-100", "0.01-100", "0.1-10", "1e-5-100")) for r in ORDER] for g in GASES}))
assert [int(WI[("CO2", "kn3")]["n_" + k]) for k in ("0.05-100", "0.01-100", "0.1-10", "1e-5-100")] == [47, 57, 28, 100]
for g in GASES: put(f"rep.{g}", F(WI[(g, "representation")]["0.05-100"]))   # version 101: error of the 14 nodes, in the text
NS = {(r["gas"], r["model"]): r for r in read("c_nsat.csv")}
for (g_, k_), r_ in NS.items(): put(f"ns.{g_}.{k_}.w20", F(r_["within_20pct"], 0)); put(f"ns.{g_}.{k_}.med", F(r_["ratio_median"], 2)); put(f"ns.{g_}.{k_}.p10", F(r_["ratio_p10"], 2)); put(f"ns.{g_}.{k_}.p90", F(r_["ratio_p90"], 2))
put("ns.minmed", F(min(float(r["ratio_median"]) for r in NS.values()), 2)); put("ns.maxmed", F(max(float(r["ratio_median"]) for r in NS.values()), 2))

TRG0 = {(r["gas"], int(float(r["T"]))): r for r in read("c_temp_range.csv")}
SMT = {r["gas"]: r for r in read("c_sat_models_test.csv")}
for g in GASES:
    r_ = SMT[g]; put(f"sm.{g}.p10", F(r_["ratio_p10"], 2)); put(f"sm.{g}.p90", F(r_["ratio_p90"], 2)); put(f"sm.{g}.w20", F(r_["within_20pct"], 0)); put(f"sm.{g}.uerr", F(r_["usat_abs_err_median_K"], 0)); put(f"sm.{g}.uspan", F(r_["usat_minus_uw_abs_median_K"], 0))
    assert abs(float(r_["ratio_p10"]) - float(NS[(g, "Ngeow")]["ratio_p10"])) < 1e-9
PSP = {(r["gas"], r["route"]): r for r in read("c_pressure_split.csv")}
for (g, rt), r_ in PSP.items(): put(f"ps.{g}.{RKEY[rt]}.lo", F(r_["abs_err_pct_below_1bar"])); put(f"ps.{g}.{RKEY[rt]}.hi", F(r_["abs_err_pct_from_10bar"]))
assert [V[f"ps.{g}.geow.lo"] for g in GASES] == ["7.8", "3.5", "1.0"] and [V[f"ps.{g}.kn3.lo"] for g in GASES] == ["7.4", "3.3", "0.9"] and [V[f"ps.{g}.geow.hi"] for g in GASES] == ["9.4", "9.8", "6.6"] and [V[f"ps.{g}.kn3.hi"] for g in GASES] == ["3.5", "3.3", "2.9"], "main text: errors of the Widom-only model below 1 bar and from 10 bar"
WCV = {(r["gas"], r["route"]): r for r in csv.DictReader(open("/home/claude/x/v37/widom_only_cv.csv"))}
for g in GASES:
    for rt, k_ in (("kx", "kx"), ("kx-geometry", "old"), ("b1", "wo")): put(f"wcv.{g}.{k_}", F(WCV[(g, rt)]["rmsre"])); put(f"wcv.{g}.{k_}.lo", F(WCV[(g, rt)]["low"])); put(f"wcv.{g}.{k_}.hi", F(WCV[(g, rt)]["high"]))
    assert abs(float(WCV[(g, "kx")]["rmsre"]) - float(read("c_ext_ablation.csv") and [r for r in read("c_ext_ablation.csv") if r["gas"] == g and r["evaluation"] == "five-fold cross-validation" and r["inputs"] == "kx"][0]["rmsre_median"])) < 0.01, "cross-validation of the K(x) model in the pilot of the Widom-only model"
assert [F(SM[(g, "kn3_geow")]["rmsre_median"]) for g in GASES] == ["10.1", "9.3", "5.1"] and [F(SM[(g, "kn3_geow8")]["rmsre_median"]) for g in GASES] == ["11.5", "10.0", "5.4"], "main text: Widom-only model and earlier route"
assert [(F(SM[(g, "kn3_geow")]["rmsre_lo"]), F(SM[(g, "kn3_geow")]["rmsre_hi"])) for g in GASES] == [("9.1", "11.9"), ("7.8", "11.2"), ("4.1", "5.9")], "main text: CIs of the Widom-only model"
assert [(F(PR[(g, "kn3_geow", "kn3", "rmsre")]["diff"]), F(abs(float(PR[(g, "kn3_geow", "langmuir", "rmsre")]["diff"])))) for g in GASES] == [("2.8", "7.7"), ("3.1", "3.6"), ("2.1", "1.2")], "main text: paired differences of the Widom-only model"
RC = {(r["check"], r["gas"], r["case"]): r for r in read("c_referee_checks.csv")}
for g in GASES:
    put(f"rc.{g}.double", F(RC[("A supercell", g, "cell doubled")]["value"])); put(f"rc.{g}.half", F(RC[("A supercell", g, "cell halved")]["value"]))
    put(f"rc.{g}.pc.double", F(RC[("A supercell, per-cell inputs", g, "cell doubled")]["value"])); put(f"rc.{g}.pc.half", F(RC[("A supercell, per-cell inputs", g, "cell halved")]["value"]))
    for T in (250, 298, 350): put(f"rc.{g}.pc.{T}", F(RC[("A per-cell inputs", g, f"K(x) regression with per-cell inputs, {T} K")]["value"])); assert abs(float(RC[("A per-cell inputs", g, f"K(x) model, {T} K")]["value"]) - float(TRG0[(g, T)]["kn3_median"])) < 1e-6
    kd = {"CO2": "3.30", "N2": "3.64", "CH4": "3.80"}[g]; put(f"rc.{g}.kd", kd); put(f"rc.{g}.nlow", I(RC[("C pore-limiting diameter", g, f"test MOFs with PLD below {kd} A")]["value"]))
    for rt in ("kn3", "langmuir", "kn3_geow"):
        put(f"rc.{g}.{RKEY[rt]}.open", F(RC[("C pore-limiting diameter", g, f"{rt}, PLD at or above the kinetic diameter")]["value"])); put(f"rc.{g}.{RKEY[rt]}.narrow", F(RC[("C pore-limiting diameter", g, f"{rt}, PLD below the kinetic diameter")]["value"]))
assert [V[f"rc.{g}.double"] for g in GASES] == ["0.4", "0.4", "0.3"], "main text: change of the predicted isotherm for a cell twice as large"
assert [V[f"rc.{g}.pc.double"] for g in GASES] == ["4.2", "4.3", "1.4"] and [V[f"rc.{g}.pc.298"] for g in GASES] == ["7.0", "5.3", "2.5"], "regression with per-cell inputs: values of the model of version 36 are reproduced"
assert [V[f"rc.{g}.nlow"] for g in GASES] == ["61", "99", "87"] and [V[f"rc.{g}.kn3.open"] for g in GASES] == ["6.4", "4.8", "2.3"] and [V[f"rc.{g}.geow.open"] for g in GASES] == ["9.0", "7.4", "3.8"], "main text: narrow pores"
# Langmuir capacity
f = TAB / "c_langmuir_capacity.csv"
if f.exists():
    LC = {}
    for r in read("c_langmuir_capacity.csv"):
        c = r["capacity"]; k = "q100" if "100" in c else "nmax" if c.strip().startswith("N_max") else "nsat" if c.strip().startswith("N_sat") else None; assert k, c; LC[(r["gas"], k)] = float(r["rmsre_median"])
    lang_ok = all(abs(LC[(g, "nsat")] - float(SM[(g, "langmuir")]["rmsre_median"])) < 0.05 for g in GASES)
    trip = lambda k: ", ".join(F(LC[(g, k)]) + r"\%" for g in GASES[:2]) + r", and " + F(LC[("N2", k)]) + r"\%"
    put("lc.sentence", rf"With this capacity the median RMSRE at 298~K is {trip('nsat')} for \ce{{CO2}}, \ce{{CH4}}, and \ce{{N2}}; with $\Nmax = \lfloor 1.1\,\Nsat \rfloor$ as the capacity it is {trip('nmax')}, and with the loading of the reference MPD at 100~bar and 298~K as the capacity it is {trip('q100')}.")
else: lang_ok = False; put("lc.sentence", r"\fillin[SI9]{Give the errors for the two other capacities, $\Nmax$ and the reference loading at 100~bar.}")
# closed forms with a fitted capacity (../closures.py)
CL = {(r["gas"], r["closure"], r["capacity"][:8]): r for r in read("c_closures.csv")}; CP = {(r["gas"], r["closure"]): r for r in read("c_closures_paired.csv")}
assert all(abs(float(CL[(g, "langmuir", "c = 1")]["test_median"]) - float(SM[(g, "langmuir")]["rmsre_median"])) < 1e-6 for g in GASES)
t3 = lambda f, nd=1, pc=r"\%": ", ".join(F(f(g), nd) + pc for g in GASES[:2]) + ", and " + F(f("N2"), nd) + pc
cl = lambda name, cap, key: (lambda g: CL[(g, name, cap)][key])
cs = lambda name: F(CL[('CO2', name, 'c fitted')]['c'], 2) + '$, ' + F(CL[('CH4', name, 'c fitted')]['c'], 2) + ', and ' + F(CL[('N2', name, 'c fitted')]['c'], 2)
dm = ', '.join('$' + F(CP[(g, 'langmuir')]['diff_median']) + '$' for g in GASES[:2]) + ', and $' + F(CP[('N2', 'langmuir')]['diff_median']) + '$'
put("lc2.sentence", rf"With the capacity $c\,\Nsat$ and one constant $c$ for each gas, chosen on a grid from 0.80 to 3.00 with a spacing of 0.05 to minimize the median RMSRE of the training set ($c = {cs('langmuir')}), the Langmuir model gives {t3(cl('langmuir', 'c fitted', 'test_median'))} on the test set. "
    rf"The $K(x)$ model remains the more accurate for {t3(lambda g: CP[(g, 'langmuir')]['kx_better_pct'], 0)} of the test clusters, with median paired differences of {dm} points "
    rf"(95\% bootstrap confidence intervals, CIs, ${F(CP[('CO2', 'langmuir')]['lo'])}$ to ${F(CP[('CO2', 'langmuir')]['hi'])}$, ${F(CP[('CH4', 'langmuir')]['lo'])}$ to ${F(CP[('CH4', 'langmuir')]['hi'])}$, and ${F(CP[('N2', 'langmuir')]['lo'])}$ to ${F(CP[('N2', 'langmuir')]['hi'])}$).")
# truncation at N_max (../truncation.py) and errors of the MPDs themselves (../mpd_error.py)
TR = {(r["gas"], float(r["T"]), float(r["P_bar"])): r for r in read("c_truncation.csv")}
trp = lambda T, P, key, nd=0: t3(lambda g: TR[(g, T, P)][key], nd)
put("tr.p01", trp(278.0, 100.0, "frac_plast_gt_0p01", 1)); put("tr.p01b", trp(298.0, 100.0, "frac_plast_gt_0p01", 1)); assert V["tr.p01b"].replace("\\%", "%").startswith("4.5"), ("version 130: Scope and Limitations of the main text gives 4.5%, 9.1%, and 13.4%", V["tr.p01b"]); put("tr.g1", trp(278.0, 100.0, "frac_loss_gt_1pct")); put("tr.g1b", trp(298.0, 100.0, "frac_loss_gt_1pct"))
put("tr.g5", trp(278.0, 100.0, "frac_loss_gt_5pct", 1)); put("tr.p90", trp(278.0, 100.0, "loss_p90_pct", 2))
assert all(float(TR[(g, T, 10.0)]["frac_plast_gt_0p01"]) < 1.0 for g in GASES for T in (278.0, 298.0, 318.0))
ME = {(r["gas"], r["route"]): r for r in read("c_mpd_error.csv")}
write("mpderr", [f"{CE[g]} & {F(ME[(g, 'kn3')]['rms_lnK_median'], 2)} & {F(ME[(g, 'kn3')]['rms_lnK_window_median'], 2)} & {F(ME[(g, 'kn3')]['tv_median'], 3)} & {F(ME[(g, 'langmuir')]['rms_lnK_median'], 2)} & {F(ME[(g, 'langmuir')]['rms_lnK_window_median'], 2)} & {F(ME[(g, 'langmuir')]['tv_median'], 3)} \\\\" for g in GASES])
print("MPD errors (window):", [F(ME[(g, r)]["rms_lnK_window_median"], 2) for r in ("kn3", "langmuir") for g in GASES], "| truncation:", V["tr.p01"], "|", V["tr.g1"], "|", V["tr.g5"], "|", V["tr.p90"], "|", V["tr.p01b"], "|", V["tr.g1b"])
# medians and 90th percentiles of the predictors of the main text and of the input combinations (figs/features.py)
sys.path.insert(0, "/home/claude/x/v14/c/figs"); import features as FT
XAT = {(r["gas"], r["inputs"]): r for r in read("c_ext_ablation.csv") if r["evaluation"] == "test set"}
accr = lambda g, k: XAT[(g, k[2:])] if k.startswith("x:") else SM[(g, k)]
PLAB = {"kn2": r"$K(x)$ model without $\UW$ and $\Usat$", "langmuir": "Langmuir model", "kn3_nousat": r"$K(x)$ model without $\Usat$", "kn3": r"$K(x)$ model", "x:kx_xn": r"$K(x)$ with $\Nmax$ of the other gases", "x:kx_xu": r"$K(x)$ with $\Usat$ of the other gases",
        "x:kx_xw": r"$K(x)$ with $\KH$, $\UW$ of the other gases", "kn3x_nousat": r"Extended $K(x)$ model without $\Usat$", "kn3_geow8": r"$K(x)$ without $\Usat$, $\Nmax$ from geometry and Widom inputs",
        "kn3_geow": "Widom-only model", "x:kx_cross": r"$K(x)$ with $\KH$, $\UW$, $\Nmax$, $\Usat$ of the other gases", "x:kx_geo": r"$K(x)$ with geometry", "kn3x": r"Extended $K(x)$ model",
        "all": "Structure descriptors", "nearest": "Nearest training MOF", "all_kh": r"Structure descriptors and $\KH$", "nn_kh": r"Nearest training MOF with $\KH$"}
MSH = {(r["gas"], r["route"]): r for r in read("c_mean_shape.csv")}
assert all(abs(float(MSH[(g, k)]["rmsre_median"]) - float(SM[(g, k)]["rmsre_median"])) < 1e-9 for g in GASES for k in ("kn3", "kn2", "langmuir")), "mean_shape.py and c_summary.csv differ"
p90cell = lambda r: f"{F(r['rmsre_median'])} ({F(r['rmsre_lo'])} to {F(r['rmsre_hi'])}) & {F(r['rmsre_p90'])}"
p90rows = [f"{PLAB[k]} & {FT.NFEAT[k][1].replace(' to ', '--')} & " + " & ".join(p90cell(accr(g, k)) for g in GASES) + r" \\"
           for k in FT.order_by_inputs(list(FT.INPUTS), lambda g, k: float(accr(g, k)["rmsre_median"]))]
p90rows.insert(0, r"Mean curve of the training MOFs\tn{b} & 2 & " + " & ".join(f"{F(MSH[(g, 'mean')]['rmsre_median'])} ({F(MSH[(g, 'mean')]['lo'])} to {F(MSH[(g, 'mean')]['hi'])}) & {F(MSH[(g, 'mean')]['p90'])}" for g in GASES) + r" \\")
write("p90", p90rows)
for g in GASES: put(f"ms.{g}", F(MSH[(g, "mean")]["rmsre_median"])); put(f"ms.{g}.median", F(MSH[(g, "median")]["rmsre_median"]))
# extended K(x) model (../ext_route.py, ../ext_ablation.py, ../ext_cv/run2_cv.py)
XA = {(r["gas"], r["evaluation"], r["inputs"]): r for r in read("c_ext_ablation.csv")}; rows = []
for ev, head, items in (("test set", None, (("kx_nousat", r"$K(x)$ model without $\Usat$"), ("kx", r"$K(x)$ model"), ("kx_geo", r"with geometry"), ("kx_xn", r"with $\Nmax$ of the other gases"), ("kx_xu", r"with $\Usat$ of the other gases"), ("kx_xw", r"with $\KH$, $\UW$ of the other gases"),
                                    ("kx_cross", r"with $\KH$, $\UW$, $\Nmax$, $\Usat$ of the other gases"), ("kx_ext_nousat", r"extended $K(x)$ model without $\Usat$"), ("kx_ext", r"extended $K(x)$ model"))),
                        ("five-fold cross-validation", None, (("kx_nousat", r"$K(x)$ model without $\Usat$"), ("kx", r"$K(x)$ model"), ("kx_ext_nousat", r"extended $K(x)$ model without $\Usat$"), ("kx_ext", r"extended $K(x)$ model")))):
    ng = {XA[(g, ev, "kx")]["n_group"] for g in GASES}; assert len(ng) == 1; ng = int(ng.pop())
    rows.append((r"\addlinespace" + "\n" if rows else "") + r"\multicolumn{7}{l}{\emph{" + ("Test set" if ev == "test set" else "Five-fold cross-validation") + f" ({I(ng)} clusters)" + r"}} \\")
    for key, lab in items:
        cells = []
        for g in GASES:
            r = XA[(g, ev, key)]; cells += [F(r["rmsre_median"]), "--" if key == "kx" else f"{NEG(r['diff'], 1)} ({NEG(r['lo'], 1)} to {NEG(r['hi'], 1)})"]
            put(f"x.{g}.{'cv' if ev != 'test set' else 'te'}.{key}", F(r["rmsre_median"]))
        rows.append(r"\quad " + lab + " & " + " & ".join(cells) + r" \\")
    put("x.ng." + ("cv" if ev != "test set" else "te"), I(ng))
write("ext", rows)
# saturation energies as inputs: cross-validation at three temperatures (../ext_cv/run2_cv.py), test-set differences, errors of the predicted energies (../energy_nodes_error.py)
CVD = "/home/claude/x/v14/c/ext_cv/"; CVT = {(r["gas"], int(float(r["T"])), r["inputs"]): r for r in csv.DictReader(open(CVD + "cv_temperature.csv"))}
CVP = {(r["gas"], int(float(r["T"])), r["first"], r["second"]): r for r in csv.DictReader(open(CVD + "cv_pairs.csv"))}; rows = []
for T in (250, 298, 350):
    rows.append((r"\addlinespace" + "\n" if rows else "") + rf"\multicolumn{{5}}{{l}}{{\emph{{{T} K}}}} \\")
    for a_, b_, la, lb, na, nb in (("baseline", "nousat", r"$K(x)$ model", r"$K(x)$ model without $\Usat$", 4, 3), ("A", "A_nousat", r"Extended $K(x)$ model", r"Extended $K(x)$ model without $\Usat$", 17, 14)):
        rows.append(rf"\quad {lb} & {nb} & " + " & ".join(F(CVT[(g, T, b_)]["median_rmsre"]) for g in GASES) + r" \\")
        rows.append(rf"\quad {la} & {na} & " + " & ".join(F(CVT[(g, T, a_)]["median_rmsre"]) for g in GASES) + r" \\")
        rows.append(r"\quad\quad Difference & & " + " & ".join(f"{NEG(CVP[(g, T, a_, b_)]['diff_median'], 2)} ({NEG(CVP[(g, T, a_, b_)]['diff_lo'], 2)} to {NEG(CVP[(g, T, a_, b_)]['diff_hi'], 2)})" for g in GASES) + r" \\")
write("cvtemp", rows)
put("cvt.n", I(CVT[("CO2", 298, "baseline")]["n_mofs"])); put("cvt.ng", I(CVT[("CO2", 298, "baseline")]["n_groups"])); assert V["cvt.ng"] == V["x.ng.cv"]
for g in GASES: assert abs(float(CVT[(g, 298, "baseline")]["median_rmsre"]) - float(XA[(g, "five-fold cross-validation", "kx")]["rmsre_median"])) < 1e-9 and abs(float(CVT[(g, 298, "A")]["median_rmsre"]) - float(XA[(g, "five-fold cross-validation", "kx_ext")]["rmsre_median"])) < 1e-9
cvd = {(m, g, T): float(CVP[(g, T, a_, b_)]["diff_median"]) for m, a_, b_ in (("kx", "baseline", "nousat"), ("ext", "A", "A_nousat")) for g in GASES for T in (250, 298, 350)}
cv_all = all(float(CVP[(g, T, a_, b_)]["diff_hi"]) < 0 for a_, b_ in (("baseline", "nousat"), ("A", "A_nousat")) for g in GASES for T in (250, 298, 350))
cv_folds = min(int(CVP[(g, T, a_, b_)]["folds_first_better"]) for a_, b_ in (("baseline", "nousat"), ("A", "A_nousat")) for g in GASES for T in (250, 298, 350))
kmax = min(cvd, key=cvd.get); kmin = max(cvd, key=cvd.get); MLAB = {"kx": "$K(x)$ model", "ext": "extended $K(x)$ model"}
assert cv_all, "S5: the saturation energies lower the errors of both models for the three gases at the three temperatures (cross-validation)"
put("cvt.sentence", rf"With the saturation energies, the errors are lower for both models, the three gases, and the three temperatures, and the CIs of the paired differences exclude zero. The difference is largest for {CE[kmax[1]]} at {kmax[2]}~K with the {MLAB[kmax[0]]} ({NEG(cvd[kmax], 1)} points) and smallest for {CE[kmin[1]]} at {kmin[2]}~K with the {MLAB[kmin[0]]} ({NEG(cvd[kmin], 2)} points).")
put("cvt.folds", cv_folds)
tep = lambda a_, b_: ", ".join(f"{NEG(PR[(g, a_, b_, 'rmsre')]['diff'], 2)} ({NEG(PR[(g, a_, b_, 'rmsre')]['lo'], 2)} to {NEG(PR[(g, a_, b_, 'rmsre')]['hi'], 2)})" for g in GASES[:2]) + f", and {NEG(PR[('N2', a_, b_, 'rmsre')]['diff'], 2)} ({NEG(PR[('N2', a_, b_, 'rmsre')]['lo'], 2)} to {NEG(PR[('N2', a_, b_, 'rmsre')]['hi'], 2)})"
put("us.te.kx", tep("kn3", "kn3_nousat")); put("us.te.ext", tep("kn3x", "kn3x_nousat"))
zero = {m: [CE[g] for g in GASES if float(PR[(g, a_, b_, "rmsre")]["hi"]) >= 0] for m, a_, b_ in (("kx", "kn3", "kn3_nousat"), ("ext", "kn3x", "kn3x_nousat"))}
ncv = int(CVT[("CO2", 298, "baseline")]["n_mofs"]) / int(d["n_test_used"]); assert 9.5 < ncv < 10.5
_j = lambda v: v[0] if len(v) == 1 else " and ".join(v) if len(v) == 2 else ", ".join(v[:-1]) + ", and " + v[-1]
_zs = [f"for {_j(zero[m])} with the {lab}" for m, lab in (("kx", "$K(x)$ model"), ("ext", "extended $K(x)$ model")) if zero[m]]
put("us.te.sentence", ("On the test set, the CIs exclude zero for the three gases and both models." if not _zs else "On the test set, the CIs include zero " + " and ".join(_zs) + "; the cross-validation, which has approximately ten times as many structures, resolves " + ("this difference." if sum(len(zero[m]) for m in zero) == 1 else "these differences.")))
EN = {(r["gas"], r["route"]): r for r in read("c_energy_nodes.csv")}
for route, k_ in (("kn3_nousat", "kn3n"), ("kn3", "kn3"), ("kn3x_nousat", "extn"), ("kn3x", "ext")): put(f"en.{k_}", ", ".join(F(EN[(g, route)]["mae_x08_K"], 0) for g in GASES[:2]) + ", and " + F(EN[("N2", route)]["mae_x08_K"], 0))
assert all(float(EN[(g, a_)]["mae_x08_K"]) < float(EN[(g, b_)]["mae_x08_K"]) for g in GASES for a_, b_ in (("kn3", "kn3_nousat"), ("kn3x", "kn3x_nousat"))), "S5: errors of the predicted energies near saturation"
for g in GASES: put(f"us.{g}.nan", int(np.isnan(np.load(D / f"ml_package/data/saturation_energy_{g}.npz")["usat_K"]).sum()))
assert V["us.CO2.nan"] == "0"
for g in GASES:
    assert abs(float(XA[(g, "test set", "kx_ext")]["rmsre_median"]) - float(SM[(g, "kn3x")]["rmsre_median"])) < 1e-6 and abs(float(XA[(g, "test set", "kx")]["rmsre_median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-6
    put(f"x.{g}.mae", F(SM[(g, "kn3x")]["mae_mean"], 2)); put(f"x.{g}.steps", I(float(SM[(g, "kn3x")]["step_pct"]) * int(SM[(g, "kn3x")]["n_mof"]) / 100))
assert all(float(XA[(g, ev, "kx_ext")]["hi"]) < 0 for g in GASES for ev in ("test set", "five-fold cross-validation")), "S5: the extended model is more accurate than the K(x) model"
assert all(int(V[f"x.{g}.steps"]) <= 5 for g in GASES), "S5: steps of the extended model"
assert all(float(r["diff_to_baseline_median"]) < 0 for r in csv.DictReader(open("/home/claude/x/v14/c/ext_cv/cv_per_fold.csv")) if r["inputs"] == "A"), "S5: sign of the difference in each fold"
xm = lambda g, k: float(XA[(g, "test set", k)]["rmsre_median"])
assert all(xm(g, "kx_ext") < min(xm(g, "kx_geo"), xm(g, "kx_cross")) for g in ("CO2", "N2")) and xm("CH4", "kx_cross") < xm("CH4", "kx_ext") < xm("CH4", "kx_geo") and float(XA[("CH4", "test set", "kx_cross")]["rmsre_hi"]) > xm("CH4", "kx_ext") and float(XA[("CH4", "test set", "kx_ext")]["rmsre_lo"]) < xm("CH4", "kx_cross"), "S5 (version 89): both groups give the lowest error for CO2 and N2; for CH4 the inputs of the other two gases alone give a lower median, within the CIs"
# transfer between adsorbates (../transfer_gas.py)
TG = {(r["inputs"], r["test_gas"], r["training"]): r for r in read("c_transfer_gas.csv")}
assert all(abs(float(TG[("K(x) model", g, "same")]["rmsre_median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 0.05 for g in GASES)
tg = lambda inp, tr: (lambda g: TG[(inp, g, tr)]["rmsre_median"])
write("transfer", [f"{CE[g]} & {F(tg('K(x) model', 'same')(g))} & {F(tg('K(x) model', 'loo')(g))} & {F(tg('K(x) model', 'pooled')(g))} & {F(SM[(g, 'langmuir')]['rmsre_median'])} & {F(CL[(g, 'langmuir', 'c fitted')]['test_median'])} \\\\" for g in GASES])
put("tg.loo", t3(tg("K(x) model", "loo"))); put("tg.same", t3(tg("K(x) model", "same"))); put("tg.pooled", t3(tg("K(x) model", "pooled"))); put("tg.loo.nousat", t3(tg("without U_sat", "loo"))); put("tg.loo.nouw", t3(tg("without U_W and U_sat", "loo")))


# ------------------------------------------------------------ S6
have_net = all((g, "pcamlp (median of seeds; range)") in SM and (g, "deeponet") in SM and (g, "rank30") in SM for g in GASES); final = (TAB / "METRICS_FINAL").exists()
def netrows(g):
    out = []
    for route, lab in (("rank30", "Rank-30 reconstruction"), ("pcamlp (median of seeds; range)", "PCA+MLP, five seeds"), ("deeponet", "DeepONet"), ("all", r"GBT, 14 nodes of $\ln K$, same descriptors"), ("kn3", r"$K(x)$ model")):
        if (g, route) in SM:
            s = SM[(g, route)]; out.append(f"{lab} & {F(s['rmsre_median'])} & {F(s['rmsre_lo'])} to {F(s['rmsre_hi'])} & {F(s['rmsre_p90'])} & {F(s['mae_mean'], 3)} & {F(s['step_pct'])}")
        else: out.append(f"{lab} & " + r"{--} & -- & {--} & {--} & {--}")
    return out
write("networks", gasrows({g: netrows(g) for g in GASES}))
for g in GASES:
    for k in ("pcamlp", "deeponet", "rank30"):
        for q_ in ("med", "step", "p90"): V.setdefault(f"s.{g}.{k}.{q_}", PEND)
for g in GASES:
    for a_, k_ in (("kn3", "kn3"), ("kn3_geow", "geow")):
        p_ = PR[(g, a_, "pcamlp_seed42", "rmsre")]; put(f"pn.{g}.{k_}", f"{NEG(p_['diff'], 1)} ({NEG(p_['lo'], 1)} to {NEG(p_['hi'], 1)})")
if all((g, a_, "pcamlp_seed42", "rmsre") in PR for g in GASES for a_ in ("kn3", "kn3_geow")): assert all(float(PR[(g, a_, "pcamlp_seed42", "rmsre")]["hi"]) < 0 for g in GASES for a_ in ("kn3", "kn3_geow")), "text of S6.3 on the paired differences no longer holds"
for g in GASES:
    for sd in (42, 43, 44, 45, 46):
        if (g, f"pcamlp_seed{sd}") in SM: put(f"s.{g}.seed{sd}.med", F(SM[(g, f"pcamlp_seed{sd}")]["rmsre_median"]))
        else: V.setdefault(f"s.{g}.seed{sd}.med", PEND)
TL = {}
for g in GASES:
    f = TAB / f"si_target_learner_{g}.csv"
    if f.exists():
        for r in csv.DictReader(open(f)): TL[(g, r["target"], r["k_h"], r["learner"])] = r
def tlrows(g):
    out = []
    for tgt, kh, l1, l2 in (("basis coefficients", "without K_H", "30 basis coefficients", "none"), ("ln K nodes", "without K_H", r"14 nodes of $\ln K$", "none"),
                            ("basis coefficients", "with K_H as descriptor", "30 basis coefficients", r"$\KH$ as a descriptor"), ("ln K nodes", "with K_H, anchored", r"14 nodes of $\ln K$", "anchored at $K(0)$")):
        if (g, tgt, kh, "GBT") in TL:
            a, b = TL[(g, tgt, kh, "GBT")], TL[(g, tgt, kh, "MLP")]; assert int(a["n_mof"]) == int(d["n_test_used"])
            out.append(f"{l1} & {l2} & {F(a['rmsre_median'])} & {F(b['rmsre_median'])} & {F(a['tv_mean'], 3)} & {F(b['tv_mean'], 3)} & {F(a['step_pct'], 0)} & {F(b['step_pct'], 0)}")
            kk = ("coef" if tgt.startswith("basis") else "lnk") + ("kh" if kh.startswith("with ") else ""); put(f"tl.{g}.{kk}.gbt", F(a["rmsre_median"])); put(f"tl.{g}.{kk}.mlp", F(b["rmsre_median"])); put(f"tl.{g}.{kk}.gbtstep", F(a["step_pct"], 0)); put(f"tl.{g}.{kk}.mlpstep", F(b["step_pct"], 0))
        else: out.append(f"{l1} & {l2} & " + " & ".join(["{--}"] * 6))
    return out
write("targetlearner", gasrows({g: tlrows(g) for g in GASES})); have_tl = all((g, "ln K nodes", "without K_H", "GBT") in TL for g in GASES)
for g in GASES:
    for kk in ("coef", "lnk", "coefkh", "lnkkh"):
        for l in ("gbt", "mlp", "gbtstep", "mlpstep"): V.setdefault(f"tl.{g}.{kk}.{l}", PEND)
if have_tl:
    tv = lambda g, t, k, l, c="rmsre_median": float(TL[(g, t, k, l)][c]); KHS = ("without K_H", {"basis coefficients": "with K_H as descriptor", "ln K nodes": "with K_H, anchored"})
    for g in GASES:
        for l in ("GBT", "MLP"):
            assert tv(g, "ln K nodes", "without K_H", l) < tv(g, "basis coefficients", "without K_H", l) and tv(g, "ln K nodes", "with K_H, anchored", l) < tv(g, "basis coefficients", "with K_H as descriptor", l)
            assert tv(g, "ln K nodes", "with K_H, anchored", l) == min(tv(g, t, k, l) for (gg, t, k, ll) in TL if gg == g and ll == l)
    st = lambda t: [float(r["step_pct"]) for (g, tt, k, l), r in TL.items() if tt == t]
    put("tl.maxlnkstep", F(max(st("ln K nodes")), 0)); put("tl.mincoefstep", F(min(st("basis coefficients")), 0)); put("tl.maxcoefstep", F(max(st("basis coefficients")), 0))
for k in ("tl.maxlnkstep", "tl.mincoefstep", "tl.maxcoefstep"): V.setdefault(k, PEND)
pend = []
if not have_net: pend.append(r"the errors of PCA+MLP (five seeds), DeepONet, and the rank-30 reconstruction (Table~\ref{tab:networks})")
if not have_tl: pend.append(r"the target-against-learner control for " + ", ".join(CE[g] for g in GASES if (g, "ln K nodes", "without K_H", "GBT") not in TL) + r" (Table~\ref{tab:targetlearner})")
if have_net and not final: pend.append(r"the confirmation that the tables of the main analysis are final")
put("net.note", (r"\fillin[SI7]{Pending, after the retraining on the MPDs of this work has finished: " + "; ".join(pend) + ".}") if pend else "")
for g in GASES:
    f = RT / f"fits/{g}/rank_30/fit_history.csv"; h = list(csv.DictReader(open(f))) if f.exists() else []
    put(f"fit.{g}.iter", I(h[-1]["iteration"]) if h and float(h[-1]["relative_rmse_change"]) < 1e-6 else PEND)
log = (RT / "logs/run_all.log").read_text() if (RT / "logs/run_all.log").exists() else ""
tt = {k: [int(x) for x in re.findall(k + r".*?WALL_S=(\d+)", log)] for k in ("FIT", "PCAMLP", "DEEPONET")}
for k, lab in (("FIT", "fit"), ("PCAMLP", "mlp"), ("DEEPONET", "don")): put(f"tr.{lab}min", I(min(tt[k])) if tt[k] else PEND); put(f"tr.{lab}max", I(max(tt[k])) if tt[k] else PEND)
put("tr.note", "" if "ALL_DONE" in log else r"\fillin[SI8]{The retraining for \ce{CO2} had not finished when these times were read; update them.}")

# ------------------------------------------------------------ S7
CO = read("c_cost.csv"); cost = {r["route"]: float(r["core_hours_per_MOF_three_gases"]) for r in CO[:8]}; c22 = cost["GCMC, 22 pressures, one temperature"]; put("sc.cost8", F(c22 * 8 / 22, 1))
GN = {r["gas"]: r for r in read("c_gcmc_noise.csv")}; put("gn.n", I(GN["all"]["n"])); put("gn.mean", F(GN["all"]["mean_pct"])); put("gn.median", F(GN["all"]["median_pct"])); put("gn.p90", F(GN["all"]["p90_pct"]))


# ------------------------------------------------------------ S8
TP = {(r["gas"], int(float(r["T"])), r["case"]): r for r in read("c_temperature.csv")}
CASES = [("langmuir", "Langmuir", "langmuir", "lang"), ("kn2", RLAB["kn2"], "kn2", "kn2"), ("kn3_nousat", RLAB["kn3_nousat"], "kn3_nousat", "kn3n"), ("kn3", r"$K(x)$ model", "kn3", "kn3"), ("kn3x_nousat", RLAB["kn3x_nousat"], "kn3x_nousat", "extn"), ("kn3x", RLAB["kn3x"], "kn3x", "ext"), ("kn3_geo", RLAB["kn3_geo"], "kn3_geo", "geo"),
         ("kn3_geow", RLAB["kn3_geow"], "kn3_geow", "geow"), ("reference MPD, predicted energies (kn3)", r"Reference MPD, energies of the $K(x)$ model", None, "refpe"),
         ("kn3 MPD, simulated energies", r"MPD of the $K(x)$ model, reference energies", "kn3", "kn3se"), ("reference MPD, second order", "Reference MPD, second-order term", None, "ref2")]
rows = []
for case, lab, r298, kk in CASES:
    cells = []
    for g in GASES:
        for T in (278, 318): put(f"t.{g}.{T}.{kk}", F(TP[(g, T, case)]["rmsre_median"]))
        cells += [F(TP[(g, 278, case)]["rmsre_median"]), F(SM[(g, r298)]["rmsre_median"]) if r298 else "{--}", F(TP[(g, 318, case)]["rmsre_median"])]
    if kk == "refpe": rows.append(r"\addlinespace")
    rows.append(f"{lab} & " + " & ".join(cells) + r" \\")
write("temp", rows)
SO = {(r["gas"], int(float(r["T"]))): r for r in read("c_second_order.csv")}; rows = []
for T in (318, 373):                                 # the table is written by si_v47.py for 318, 350, 373, and 400 K
    for g in GASES: put(f"so.{g}.{T}.med", F(SO[(g, T)]["change_median"])); put(f"so.{g}.{T}.p90", F(SO[(g, T)]["change_p90"]))
    rows.append(f"{T} & " + " & ".join(f"{F(SO[(g, T)]['change_median'])} & {F(SO[(g, T)]['change_p90'])} & {F(SO[(g, T)]['change_max'])}" for g in GASES) + r" \\")
write("second", rows)

# temperature range of the first-order form (../temp_range.py)
TRG = {(r["gas"], int(float(r["T"]))): r for r in read("c_temp_range.csv")}
write("temprange", [f"{T} & " + " & ".join(f"{F(TRG[(g, T)]['second_order_median'])} & {F(TRG[(g, T)]['langmuir_median'])} & {F(TRG[(g, T)]['kn3_geow_median'])} & {F(TRG[(g, T)]['kn3_median'])} & {F(TRG[(g, T)]['kn3x_median'])}" for g in GASES) + r" \\" for T in (200, 220, 240, 250, 260, 270, 278, 298, 318, 330, 340, 350, 373, 400)])
for g in GASES:
    for key, kk in (("kn3_median", "kn3"), ("kn3x_median", "ext"), ("kn3_geow_median", "geow"), ("langmuir_median", "lang")):
        v = [float(TRG[(g, T)][key]) for T in (250, 260, 270, 278, 298, 318, 330, 340, 350)]; put(f"trr.{g}.{kk}.min", F(min(v))); put(f"trr.{g}.{kk}.max", F(max(v)))
    put(f"so250.{g}.p90", F(TRG[(g, 250)]["second_order_p90"])); put(f"so350.{g}.p90", F(TRG[(g, 350)]["second_order_p90"])); put(f"so250.{g}", F(TRG[(g, 250)]["second_order_median"])); put(f"so350.{g}", F(TRG[(g, 350)]["second_order_median"]))
assert [(V[f"trr.{g}.kn3.min"], V[f"trr.{g}.kn3.max"]) for g in GASES] == [("6.3", "7.1"), ("5.1", "6.0"), ("2.3", "2.9")] and [(V[f"trr.{g}.lang.min"], V[f"trr.{g}.lang.max"]) for g in GASES] == [("14.7", "20.0"), ("12.3", "13.1"), ("6.3", "7.1")], "main text: 250 to 350 K"
for g in GASES:
    for pc in (10, 30, 100): put(f"tr250.{g}.{pc}", F(TRG[(g, 250)][f"plast_gt1pct_{pc}bar"], 0)); put(f"tr200.{g}.{pc}", F(TRG[(g, 200)][f"plast_gt1pct_{pc}bar"], 0))
    put(f"so200.{g}", F(TRG[(g, 200)]["second_order_median"])); put(f"so200.{g}.p90", F(TRG[(g, 200)]["second_order_p90"]))
    assert abs(float(TRG[(g, 298)]["kn3_median"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9 and abs(float(TRG[(g, 398)]["second_order_median"]) - float(SO[(g, 398)]["change_median"])) < 1e-9
assert max(float(TRG[(g, T)]["second_order_median"]) for g in GASES for T in (250, 260, 270, 278, 318, 330, 340, 350)) < 1.5 and max(float(TRG[(g, T)]["second_order_p90"]) for g in GASES for T in (250, 260, 270, 278, 318, 330, 340, 350)) < 2.75, "range of the first-order form in the main text"
# second-order form for the predicted MPDs (../var_model.py)
VM = {(r["gas"], int(float(r["T"]))): r for r in read("c_var_model.csv")}
write("varmodel", [f"{T} & " + " & ".join(f"{F(VM[(g, T)]['kn3_first'])} & {F(VM[(g, T)]['kn3_second'])} & {F(VM[(g, T)]['kn3x_second'])}" for g in GASES) + r" \\" for T in (200, 220, 240, 250, 278, 298, 318, 350, 373, 400)])
for g in GASES: put(f"vm.{g}.node", F(VM[(g, 298)]["var_node_err_kn3"], 0)); put(f"vm.{g}.nodex", F(VM[(g, 298)]["var_node_err_kn3x"], 0)); assert abs(float(VM[(g, 298)]["kn3_second"]) - float(SM[(g, "kn3")]["rmsre_median"])) < 1e-9
assert [F(VM[(g, 400)]["kn3_second"]) for g in GASES] == ["6.8", "4.7", "2.3"] and [F(VM[(g, 400)]["kn3_first"]) for g in GASES] == ["9.7", "5.7", "4.0"] and [F(VM[(g, 400)]["kn3x_second"]) for g in GASES] == ["5.2", "4.1", "2.0"], "main text: second-order form at 400 K"
# ------------------------------------------------------------ S9
PM = {(r["set"], r["route"], r["metric"]): r for r in read("c_process_metrics.csv")}; rows = []; st = "test set"
GROUPS = (("Working capacity between 1 and 0.1 bar; selectivities at 1 bar", (("wc", "wc"), ("s_n2", "sn2"), ("s_ch4", "sch4"))),
          ("Working capacity between 5 and 1 bar; selectivities at 0.1 bar", (("wc_psa", "wcp"), ("s_n2_01", "sn2l"), ("s_ch4_01", "sch4l"))))
PLAB = dict(RLAB, pcamlp=r"PCA+MLP\tn{b}"); PROUTES = ORDER[:4] + ["kn3x", "kn3_geow", "kn3_geo"] + ORDER[6:-1]
for gi, (head, mets) in enumerate(GROUPS):
    rows.append(rf"\multicolumn{{10}}{{l}}{{\emph{{{head}}}}} \\")
    for route in PROUTES:
        cells = []
        for m_, mk in mets:
            p = PM[(st, route, m_)]; put(f"pm.test.{RKEY[route]}.{mk}.rho", F(p["spearman"], 2)); put(f"pm.test.{RKEY[route]}.{mk}.r20", F(100 * float(p["top10_recall_in_top20"]), 0)); put(f"pm.test.{RKEY[route]}.{mk}.err", F(p["median_abs_rel_err_pct"], 0))
            cells += [F(p["spearman"], 2), F(p["median_abs_rel_err_pct"], 0), F(100 * float(p["top10_recall_in_top20"]), 0)]
        rows.append(rf"\quad {PLAB[route]} & " + " & ".join(cells) + r" \\")
    if gi == 0: rows.append(r"\addlinespace")
assert all(V[f"pm.test.{k_}.{mk}.r20"] == "100" for k_ in ("kn3", "ext") for mk in ("wc", "wcp", "sn2", "sn2l", "sch4", "sch4l")) and [V[f"pm.test.geow.{mk}.r20"] for mk in ("wc", "wcp", "sn2", "sn2l", "sch4", "sch4l")] == ["100", "100", "100", "95", "100", "100"], "main text (version 89): the top 20% contain all of the top 10% for the K(x) and extended models; Widom-only model, 95% for the CO2/N2 selectivity at 0.1 bar"
assert (V["pm.test.kn3.wc.rho"], V["pm.test.kn3.wcp.rho"], V["pm.test.kn3.wc.err"], V["pm.test.kn3.wcp.err"], V["pm.test.langmuir.wc.err"], V["pm.test.langmuir.wcp.err"], V["pm.test.langmuir.wc.r20"]) == ("0.94", "0.95", "12", "14", "30", "33", "85"), "main text: ranking by the working capacities"
write("process", rows)
# isotherm-model fits with the Python port of the fitting procedure (ext_fit_port.py, wf/wrapper_port.py):
# P the procedure as it is with uniform weights (main text), Pord the same with the order of the sites imposed, Pb the procedure as it is with biased weights
QS = ("wc", "wc_psa", "s_n2", "s_n2_01", "s_ch4", "s_ch4_01"); SEL = QS[2:]; TAGS = ("P", "Pord", "Pb")
EFW = {t: {(r["set"], r["quantity"]): r for r in read(f"c_extfitwf_{t}_metrics.csv")} for t in TAGS}
for t, tx in (("P", "Px"), ("Pb", "Pxb")):      # extended K(x) model: the same fits from ext_fit_port_x.py; its reference fits must be those of ext_fit_port.py
    EX_ = {(r["set"], r["quantity"]): r for r in read(f"c_extfitwf_{tx}_metrics.csv")}
    assert all(EX_[k]["extra"] == EFW[t][k]["extra"] and EX_[k]["median_abs_rel_err_pct"] == EFW[t][k]["median_abs_rel_err_pct"] for k in EX_ if k[0] == "reference"), f"reference fits of {tx} differ from {t}"
    EFW[t].update({k: v for k, v in EX_.items() if k[0] == "kn3x"})
cell = lambda r: f"{F(r['spearman'], 2)} ({F(r['median_abs_rel_err_pct'], 0)})"; rows = []
SETT = {"Pb": "Relative weighting", "P": "Uniform weighting", "Pord": "Uniform weighting, order of the sites imposed"}
for key, lab, tags in (("langmuir", "Langmuir model", ("Pb", "P", "Pord")), ("kn3_geow", "Widom-only model", ("Pb", "P")), ("kn3", r"$K(x)$ model", ("Pb", "P", "Pord")), ("kn3x", r"Extended $K(x)$ model", ("Pb", "P"))):
    rows.append(rf"\multicolumn{{7}}{{l}}{{\emph{{{lab}}}}} \\")
    for t in tags:
        rows.append(rf"\quad {SETT[t]} & " + " & ".join(cell(EFW[t][(key, q)]) for q in QS) + r" \\")
        for q in QS: put(f"wf.{t}.{RKEY[key]}.{q}.rho", F(EFW[t][(key, q)]["spearman"], 2)); put(f"wf.{t}.{RKEY[key]}.{q}.err", F(EFW[t][(key, q)]["median_abs_rel_err_pct"], 0))
    rows.append(r"\addlinespace")
write("extfitsens", rows)
for t in ("P", "Pb"):
    put(f"wf.{t}.fitwc", F(EFW[t][("reference", "fit_vs_isotherm_wc")]["median_abs_rel_err_pct"], 0)); put(f"wf.{t}.fitwcp", F(EFW[t][("reference", "fit_vs_isotherm_wc_psa")]["median_abs_rel_err_pct"], 0))
    for g in GASES: put(f"wf.{t}.dH.{g}", F(EFW[t][("kn3", f"dH_{g}_kJ")]["extra"], 2))   # version 121: two decimals (relative weighting gives 0.03 to 0.11 kJ/mol)
# statements of the main text on the fitted models (relative weighting unless stated)
e_ = lambda t, k, q: V[f"wf.{t}.{RKEY[k]}.{q}.err"]; r_ = lambda t, k, q: V[f"wf.{t}.{RKEY[k]}.{q}.rho"]
assert [e_("Pb", "kn3", q) for q in QS] == ["10", "13", "3", "2", "5", "3"] and [e_("Pb", "langmuir", q) for q in QS] == ["24", "23", "4", "3", "4", "3"] and [e_("Pb", "kn3_geow", q) for q in QS] == ["11", "21", "3", "2", "4", "2"] and [e_("Pb", "kn3x", q) for q in QS] == ["8", "12", "2", "1", "3", "2"], "main text and Figure 4: errors of the fitted models"
assert min(float(r_("Pb", "kn3", q)) for q in SEL) == 0.96 and max(float(r_("Pb", "kn3", q)) for q in SEL) == 1.00 and sorted(int(e_("P", "kn3", q)) for q in SEL) == [16, 17, 20, 21] and (V["wf.P.fitwcp"], V["wf.Pb.fitwcp"]) == ("7", "12"), "main text: selectivities and weighting"
# version 133: competitive selectivities at 5 and 10 bar from the fitted models (../ext_fit_hp.py) and the fitted model against IAST on the isotherms of the same
# reference MPD (../iast_hp.py); statements of the main text (Results, Process-Relevant Quantities) and of S9
HPM = {(r["set"], r["quantity"]): r for r in read("c_extfitwf_hp_metrics.csv")}; IAM = {(r["set"], r["quantity"]): r for r in read("c_iast_hp_metrics.csv")}; HQ = ("s_n2_5", "s_n2_10", "s_ch4_5", "s_ch4_10")
for k_ in ("langmuir", "kn3_geow", "kn3", "kn3x"):
    assert all(abs(float(HPM[(k_, q)]["median_abs_rel_err_pct"]) - float(EFW["Pb"][(k_, q)]["median_abs_rel_err_pct"])) < 1e-9 for q in SEL), f"ext_fit_hp.py: selectivities at 0.1 and 1 bar of {k_} differ from the fits"
    eh = [float(HPM[(k_, q)]["median_abs_rel_err_pct"]) for q in HQ]; rh_ = [float(HPM[(k_, q)]["spearman"]) for q in HQ]; assert max(eh) == eh[-1], f"S9: largest error at CO2/CH4 10 bar ({k_})"
    for q in HQ: put(f"hp.{RKEY[k_]}.{q}.err", F(HPM[(k_, q)]["median_abs_rel_err_pct"], 0))
    put(f"hp.{RKEY[k_]}.min", F(min(eh), 0)); put(f"hp.{RKEY[k_]}.max", F(max(eh), 0)); put(f"hp.{RKEY[k_]}.rhomin", F(min(rh_), 2)); put(f"hp.{RKEY[k_]}.rhomax", F(max(rh_), 2))
FB = {r["mof"]: r for r in read("c_extfitwf_hp_by_mof.csv") if r["set"] == "reference"}; IB = {r["mof"]: r for r in read("c_iast_hp_by_mof.csv") if r["set"] == "reference"}
for q in SEL + HQ:
    put(f"iast.{q}", F(IAM[("reference", q)]["fit_ref_vs_iast_ref_pct"], 0)); put(f"iast.{q}.trunc", IAM[("reference", q)]["n_truncated_ref"])
    kp = [m for m in IB if float(IB[m][q + "_plast"]) <= 0.01]; put(f"iast.{q}.keep", F(100 * np.median([abs(float(FB[m][q]) / float(IB[m][q]) - 1) for m in kp]), 0))
assert (V["hp.ext.min"], V["hp.ext.max"], V["hp.ext.rhomin"], V["hp.ext.rhomax"], V["hp.kn3.min"], V["hp.kn3.max"], V["hp.langmuir.min"], V["hp.langmuir.max"], V["hp.geow.min"], V["hp.geow.max"]) == \
    ("4", "6", "0.96", "0.98", "4", "12", "5", "7", "4", "12"), "main text: selectivities at 5 and 10 bar"
assert (V["hp.kn3.s_ch4_5.err"], V["hp.kn3.s_ch4_10.err"], V["hp.langmuir.s_ch4_5.err"], V["hp.langmuir.s_ch4_10.err"]) == ("9", "12", "6", "7"), "main text: K(x) model against the Langmuir model for CO2/CH4 at 5 and 10 bar"
assert (V["iast.s_n2_5"], V["iast.s_n2_10"], V["iast.s_ch4_5"], V["iast.s_ch4_10"]) == ("13", "13", "18", "19") and max(int(V[f"hp.{k_}.max"]) for k_ in ("langmuir", "geow", "kn3", "ext")) < 13, \
    "main text: fitted model against IAST on the same reference MPD, larger than the errors in Figure 5d"
ntest = int(d["n_test_used"])
for t in TAGS:
    for g in GASES: put(f"wf.{t}.dev.{g}", F(EFW[t][("reference", f"fit_dev_0.1_10bar_298K_{g}")]["median_abs_rel_err_pct"], 1))
    put(f"wf.{t}.ds", ntest - int(EFW[t][("reference", "single_site_count")]["extra"])); put(f"wf.{t}.samemodel", F(100 * float(EFW[t][("kn3", "same_model_as_reference")]["extra"]), 0))
    o_ = EFW[t][("reference", "same_site_order_n2_ch4")]["extra"].split("/"); put(f"wf.{t}.ordern2", F(100 * float(o_[0]), 0)); put(f"wf.{t}.orderch4", F(100 * float(o_[1]), 0))
    PR_ = read(f"c_extfitwf_{t}_params.csv"); hr = {(r["mof"], r["gas"]): float(r["henry_298"]) for r in PR_ if r["set"] == "reference"}; hv = []
    ds_ = [r for r in PR_ if r["set"] == "reference" and r["gas"] == "CO2" and r["model"] == "DS"]; assert len(ds_) == ntest - int(EFW[t][("reference", "single_site_count")]["extra"])
    put(f"wf.{t}.strong", sum(float(r["b1_278_per_bar"]) >= float(r["b2_278_per_bar"]) for r in ds_))            # dual-site reference fits of CO2 with the stronger site as site 1
    for g in GASES:
        h_ = 100 * float(np.median([abs(float(r["henry_298"]) / hr[(r["mof"], g)] - 1) for r in PR_ if r["set"] == "kn3" and r["gas"] == g])); hv.append(h_); put(f"wf.{t}.henry.{g}", F(h_, 1))   # version 121: one decimal
    put(f"wf.{t}.henry.min", F(min(hv), 1)); put(f"wf.{t}.henry.max", F(max(hv), 1))
    er = lambda r: float(r["median_abs_rel_err_pct"]); rh = lambda r: float(r["spearman"])
    for key in ("kn3", "langmuir", "pcamlp"):
        e_ = [er(EFW[t][(key, q)]) for q in SEL]; r_ = [rh(EFW[t][(key, q)]) for q in SEL]
        put(f"wf.{t}.{RKEY[key]}.sel.errmin", F(min(e_), 0)); put(f"wf.{t}.{RKEY[key]}.sel.errmax", F(max(e_), 0)); put(f"wf.{t}.{RKEY[key]}.sel.rhomin", F(min(r_), 2)); put(f"wf.{t}.{RKEY[key]}.sel.rhomax", F(max(r_), 2))
assert all(abs(float(EFW["P"][("kn3", q)]["spearman"]) - float(EFW["Pb"][("kn3", q)]["spearman"])) < 0.02 and abs(er(EFW["P"][("kn3", q)]) - er(EFW["Pb"][("kn3", q)])) < 3 for q in QS[:2]), "S9.2: working capacities of the K(x) model independent of the weights"
assert all(abs(round(rh(EFW["P"][(k_, q)]), 2) - round(rh(EFW["Pord"][(k_, q)]), 2)) < 0.011 and abs(round(er(EFW["P"][(k_, q)])) - round(er(EFW["Pord"][(k_, q)]))) <= 2 for k_ in ("kn3", "langmuir") for q in QS) and sum(abs(round(er(EFW["P"][(k_, q)])) - round(er(EFW["Pord"][(k_, q)]))) > 1 for k_ in ("kn3", "langmuir") for q in QS) == 1 and all(abs(round(er(EFW["P"][("kn3", q)])) - round(er(EFW["Pord"][("kn3", q)]))) <= 1 for q in QS), "S9.2 (version 89): imposing the order of the sites changes no entry by more than one unit of the last digit, except one entry of the Langmuir model (two units)"
assert max(rh(EFW[t][("pcamlp", q)]) for t in TAGS for q in SEL) < 0.65 and min(er(EFW[t][("pcamlp", q)]) for t in TAGS for q in SEL) > 35, "S9.2 and main text: a model without the Henry coefficient fails for the competitive selectivities (Spearman below 0.65, errors above 35%)"
assert all(int(EFW["P"][(k_, "single_site_count")]["extra"]) >= 0 for k_ in ("reference",))
assert EFW["P"][("reference", "same_site_order_n2_ch4")]["extra"].split("/")[0] == EFW["P"][("reference", "same_site_order_n2_ch4")]["extra"].split("/")[1], "S9.2: N2 and CH4 have the order of CO2 in the same share of the fits"
# validation of the port against fits made with the original code (wf/validate_port.py): 100 MOFs, two sets of isotherms, CO2 and N2
VP = [r for r in csv.DictReader(open("/home/claude/x/v14/c/wf/validate_port.csv")) if r["mof"] not in BRX["removed"]]; fl = lambda x: float(x) if x not in ("", "nan") else float("nan"); SMV = [r for r in VP if r["same_model"] == "True"]
put("vp.n", len(VP)); put("vp.same", len(SMV)); put("vp.par", sum(fl(r["dperm_co2"]) < 0.01 for r in SMV)); put("vp.parraw", sum(fl(r["dpar_co2"]) < 0.01 for r in SMV)); put("vp.parn2", sum(fl(r["dpar_n2"]) < 0.01 for r in VP)); put("vp.dH", sum(fl(r["ddH_co2"]) < 0.01 for r in VP)); assert sum(fl(r["ddH_co2"]) < 0.01 for r in VP) == len(VP), "S9.2: heat of adsorption of CO2 for all fits"
put("vp.rmse", sum(abs(fl(r["rmse_ratio_co2"]) - 1) < 0.01 for r in SMV)); put("vp.rmsen2", sum(abs(fl(r["rmse_ratio_n2"]) - 1) < 0.01 for r in VP)); put("vp.dHn2", sum(fl(r["ddH_n2"]) < 0.01 for r in VP))
DSV = [r for r in VP if r["stored"] == "DS"]; put("vp.ds", len(DSV)); put("vp.strong", sum(r["strong_site_first_stored"] == "True" for r in DSV))
R2 = [r for r in csv.DictReader(open("/home/claude/x/v14/c/wf/rev2.csv")) if r.get("mof", r.get("struc", "")) not in BRX["removed"]]; D2 = [r for r in R2 if r["model"] == "DS-Langmuir"]; assert len(D2) == len(DSV)
put("ck.order", F(100 * np.mean([(float(r["st_b1"]) > float(r["st_b2"])) == (float(r["n_b1"]) > float(r["n_b2"])) for r in D2]), 0))

# ------------------------------------------------------------ S10
TM = {(r["gas"], r["stage"]): r for r in read("si_timing.csv")}; rows = []
for st, lab in (("TMMC", "TMMC, every fourth macrostate"), ("saturation GCMC", "Saturation GCMC"), ("Widom", "Widom, 100,000 cycles")):
    for j, g in enumerate(GASES): t = TM[(g, st)]; rows.append((lab if j == 0 else "") + f" & {CE[g]} & {F(t['mean'], 2)} & {F(t['median'], 2)} & {F(t['p90'], 2)} & {F(t['max'], 1)}" + r" \\")
    rows.append(r"\addlinespace")
_t = TM[("all", "Widom, 10,000 cycles")]; rows.append(f"Widom, 10,000 cycles\\tn{{a}} & All three & {F(_t['mean'], 2)} & {F(_t['median'], 2)} & {F(_t['p90'], 2)} & {F(_t['max'], 1)}" + r" \\")   # version 88: short insertions, three gases in one simulation
write("coststage", rows)
CB = read("si_cost_bench.csv"); rows = []
for i, r in enumerate(CB):
    rows.append((BLAB[r["MOF"]] if i % 3 == 0 else "") + f" & {CE[r['gas']]} & {F(r['gcmc_298'], 2)} & {F(r['gcmc_3T'], 2)} & {F(r['tmmc_dN4'], 1)} & {F(r['tmmc_dN1'], 1)} & {F(r['sat_gcmc'], 2)} & {F(r['widom'], 2)}" + r" \\")
    if i % 3 == 2 and i < 11: rows.append(r"\addlinespace")
write("costbench", rows)
_r3 = [float(r["gcmc_3T"]) / float(r["gcmc_298"]) for r in CB]; assert (F(min(_r3)), F(max(_r3))) == ("3.0", "4.8"), ("S10: cost of three temperatures against one", min(_r3), max(_r3))
put("cb.g3T", F(sum(np.mean([float(r["gcmc_3T"]) for r in CB if r["gas"] == g]) for g in GASES), 1)); put("cb.t4", F(sum(np.mean([float(r["tmmc_dN4"]) for r in CB if r["gas"] == g]) for g in GASES), 1))

gasblock = {r["route"]: r for r in CO if r["route"] in GASES}     # second block of c_cost.csv: gas, TMMC_mean, saturation_GCMC_mean, isotherm_22P_estimate, isotherm_22P_benchmark_mean, widom_100k_mean
gb = {g: [float(gasblock[g][k]) for k in ("core_hours_per_MOF_three_gases", "basis")] + [float(x) for x in gasblock[g][None]] for g in GASES}
put("c.tmmc", F(cost["TMMC, every fourth macrostate (reference MPDs)"], 1)); put("c.sat", F(sum(gb[g][1] for g in GASES), 2)); put("c.w100", F(cost["Widom (100,000 cycles), N_sat from geometry"], 2))
put("c.ws100", F(cost["Widom (100,000 cycles) + saturation GCMC"], 2)); put("c.ratio100", F(cost["TMMC, every fourth macrostate (reference MPDs)"] / cost["Widom (100,000 cycles) + saturation GCMC"], 0)); put("c.ws10", F(cost["Widom (10,000 cycles) + saturation GCMC"], 2)); put("c.w10", F(cost["Widom (10,000 cycles), N_sat from geometry"], 2)); put("c.ratio", F(cost["TMMC, every fourth macrostate (reference MPDs)"] / cost["Widom (10,000 cycles) + saturation GCMC"], 0)); put("c.share", F(100 * cost["Widom (10,000 cycles) + saturation GCMC"] / cost["TMMC, every fourth macrostate (reference MPDs)"], 1))   # version 88: the inputs have Widom insertions of 10,000 cycles
put("c.tmmc30", F(cost["TMMC, every fourth macrostate (reference MPDs)"] * 30000 / 200000, 0)); put("c.g22", F(cost["GCMC, 22 pressures, one temperature"], 1)); put("c.g22b", F(sum(gb[g][3] for g in GASES), 1))
for g in GASES: put(f"cg.{g}.iso", F(gb[g][2], 1)); assert abs(gb[g][0] - float(TM[(g, "TMMC")]["mean"])) < 1e-2 and abs(gb[g][1] - float(TM[(g, "saturation GCMC")]["mean"])) < 1e-3
assert abs(sum(gb[g][0] for g in GASES) - cost["TMMC, every fourth macrostate (reference MPDs)"]) < 0.01 and abs(sum(gb[g][2] for g in GASES) - cost["GCMC, 22 pressures, one temperature"]) < 0.01


# learning curve and cost of the training set (learning_curve.py, learning_cost.py)
_s2 = lambda x: f"{int(round(float(x), -int(np.floor(np.log10(float(x)))) + 1)):,}"
LCR = read("c_learning_cost.csv"); MLT = {r["model"]: r for r in read("c_ml_time.csv")}; LCD = {(r["sampling"], int(r["n_train"])): r for r in LCR}; rows = []
for r in LCR:
    lab = {"random": "Random", "farthest point": "Farthest point", "full": "All"}[r["sampling"]]
    rows.append(f"{int(r['n_train']):,} & {lab} & " + " & ".join(F(r[f"kx_{g}"]) for g in GASES) + " & " + " & ".join(F(r[f"kx_ext_{g}"]) for g in GASES)
                + f" & {float(r['tmmc_train_core_hours']) / 1000:.0f} & {F(r['ratio_N2064'])} & {F(r['ratio_N13512'])} & {F(r['ratio_N137953'], 0)} & " + " & ".join(_s2(r[f"n_for_gain_{k}"]) for k in (5, 10, 20)) + r" \\")
    if r["sampling"] == "farthest point": rows.append(r"\addlinespace")
write("learning", rows)
full = LCD[("full", 1470)]; r200 = LCD[("random", 200)]; rnd = lambda x, k: f"{int(round(float(x) / k) * k):,}"
put("lc.full", rnd(full["tmmc_train_core_hours"], 1000)); put("lc.fit", F(MLT["kx"]["fit_core_seconds"], 0)); put("lc.fitx", F(MLT["kx_ext"]["fit_core_seconds"], 0)); put("lc.pred", F(MLT["kx"]["predict_core_seconds_per_mof"], 3))
put("lc.spread", F(max(float(r[f"kx_{g}_max"]) - float(r[f"kx_{g}_min"]) for r in LCR if r["sampling"] == "random" for g in GASES)))
put("lc.limit", F((cost["TMMC, every fourth macrostate (reference MPDs)"] + cost["Widom (10,000 cycles) + saturation GCMC"]) / cost["Widom (10,000 cycles) + saturation GCMC"], 0))
# statements of the SI text and of the main text on the learning curve
assert [F(full[f"kx_{g}"]) for g in GASES] == [F(SM[(g, "kn3")]["rmsre_median"]) for g in GASES] == ["6.9", "5.6", "2.6"] and [F(full[f"kx_ext_{g}"]) for g in GASES] == [F(SM[(g, "kn3x")]["rmsre_median"]) for g in GASES] == ["5.7", "4.9", "2.2"], "learning curve: full training set differs from Table 1"
assert [F(r200[f"kx_{g}"]) for g in GASES] == ["8.8", "7.1", "3.2"] and [F(r200[f"kx_ext_{g}"]) for g in GASES] == ["8.4", "6.6", "2.9"], "main text: errors with 200 training MOFs"
assert rnd(full["tmmc_train_core_hours"], 1000) == "396,000" and rnd(r200["tmmc_train_core_hours"], 1000) == "54,000", "main text: cost of the training sets"
assert rnd(full["total_tmmc_N2064"], 1000) == "549,000" and rnd(full["total_model_N2064"], 1000) == "404,000" and rnd(r200["total_model_N2064"], 1000) == "62,000", "SI: totals for 2,064 MOFs (version 88)"
assert (F(full["ratio_N2064"]), F(r200["ratio_N2064"]), F(full["ratio_N13512"]), F(full["ratio_N137953"], 0), V["lc.limit"]) == ("1.4", "8.9", "8.0", "40", "70"), "main text: cost ratios (version 88)"
_s2 = lambda x: f"{int(round(float(x), -int(np.floor(np.log10(float(x)))) + 1)):,}"
assert [_s2(full[f"n_for_gain_{k}"]) for k in (5, 10, 20)] == ["8,000", "17,000", "42,000"] and [_s2(r200[f"n_for_gain_{k}"]) for k in (5, 10, 20)] == ["1,100", "2,400", "5,700"], "main text: numbers of MOFs for a gain of 5, 10, and 20"
assert (F(r200["ratio_N13512"], 0), F(r200["ratio_N137953"], 0)) == ("34", "63"), "main text: cost ratios at the database sizes, 200 training MOFs (version 88)"
r50 = LCD[("random", 50)]; assert [F(r50[f"kx_{g}"]) for g in GASES] == ["10.7", "7.8", "4.4"] and V["lc.spread"] == "1.0", "S9: 50 training MOFs, scatter of the subsets"
assert all(float(LCD[("random", n)][f"kx_ext_{g}"]) < float(LCD[("random", n)][f"kx_{g}"]) for n in (400, 800, 1200) for g in GASES), "main text: extended model more accurate with 400 or more training MOFs"
assert (rnd(full["breakeven_gcmc8_3T_lo"], 100), rnd(full["breakeven_gcmc8_3T_hi"], 100), rnd(r200["breakeven_gcmc8_3T_lo"], 100), rnd(r200["breakeven_gcmc8_3T_hi"], 100)) == ("8,300", "9,200", "1,100", "1,300"), "main text (version 137, measured GCMC): break-even, three temperatures"
assert (rnd(full["breakeven_gcmc8_1T_lo"], 1000), rnd(r200["breakeven_gcmc8_1T_lo"], 100)) == ("30,000", "4,100"), "version 137: break-even, 298 K (measured GCMC)"
assert (F(MLT["kx"]["fit_core_seconds"], 0), F(MLT["kx"]["predict_core_seconds_per_mof"], 3)) == ("30", "0.004"), "main text: CPU time of the regression"
assert float(LCD[("random", 50)]["kx_ext_CO2"]) - float(LCD[("random", 50)]["kx_CO2"]) > float(V["lc.spread"]) and all(abs(float(LCD[("random", n)]["kx_ext_CO2"]) - float(LCD[("random", n)]["kx_CO2"])) < float(V["lc.spread"]) for n in (100, 200)) and all(float(LCD[("random", n)]["kx_ext_CO2"]) < float(LCD[("random", n)]["kx_CO2"]) - 0.6 for n in (400, 800, 1200)), "main text and S9 (version 89): for CO2, the K(x) model is more accurate with 50 training MOFs, the two models agree within the scatter with 100 and 200, and the extended model is more accurate from 400"
assert all(float(LCD[("farthest point", n)]["kx_CO2"]) > float(LCD[("random", n)]["kx_CO2"]) for n in (50, 100, 200, 400)) and float(LCD[("farthest point", 800)]["kx_CO2"]) < float(LCD[("random", 800)]["kx_CO2"]) and round(max(abs(float(LCD[("farthest point", n)]["kx_N2"]) - float(LCD[("random", n)]["kx_N2"])) for n in (50, 100, 200, 400, 800, 1200)), 1) == 0.7, "S9: farthest-point sampling, CO2 (up to 400 training MOFs) and N2"
assert all(float(LCD[("farthest point", n)]["tmmc_train_core_hours"]) < float(LCD[("random", n)]["tmmc_train_core_hours"]) for n in (50, 100, 200, 400, 800)), "S9: farthest-point sampling, cost"
put("lc.fps50", F(LCD[("farthest point", 50)]["kx_CO2"])); put("lc.rnd50", F(LCD[("random", 50)]["kx_CO2"]))

# error against the distance to the training set, and cost against the saturation loading (domain_distance.py)
DM = {(r["gas"], r["model"]): r for r in read("c_domain_distance.csv")}; rows = []
for g in GASES:
    for j, (mdl, lab) in enumerate((("kx", "$K(x)$"), ("kx_ext", "Extended"))):
        r = DM[(g, mdl)]; rows.append((CE[g] if j == 0 else "") + f" & {lab} & {F(r['spearman'], 2)} & " + " & ".join(F(r[f"median_q{k}"]) for k in (1, 2, 3, 4)) + f" & {F(r['p90_q1'])} & {F(r['p90_q4'])} & {r['n_beyond_p95']}" + r" \\")
    if g != GASES[-1]: rows.append(r"\addlinespace")
write("domain", rows)
for mdl, key in (("kx", "kx"), ("kx_ext", "ext")):
    v = [float(DM[(g, mdl)]["spearman"]) for g in GASES]; put(f"dm.rho.{key}.min", F(min(v), 2)); put(f"dm.rho.{key}.max", F(max(v), 2))
for q in ("q1", "q4"):
    v = [100 * float(DM[(g, "kx_ext")][f"frac_ext_better_{q}"]) for g in GASES]; put(f"dm.better.{q}.min", F(min(v), 0)); put(f"dm.better.{q}.max", F(max(v), 0))
v = [int(DM[k]["n_beyond_p95"]) for k in DM]; put("dm.n95.min", min(v)); put("dm.n95.max", max(v))
CN = read("c_cost_by_nsat.csv"); assert [int(r["quartile"]) for r in CN] == [1, 2, 3, 4]
for r in CN: put(f"cn.tm{r['quartile']}", F(r["tmmc"], 0)); put(f"cn.in{r['quartile']}", F(r["inputs"])); put(f"cn.r{r['quartile']}", F(r["ratio"], 0))
assert all(float(DM[k]["spearman"]) > 0 and float(DM[k]["median_q4"]) > float(DM[k]["median_q1"]) for k in DM) and all(0.04 < float(DM[(g, "kx")]["p_value"]) < 0.10 for g in GASES) and float(DM[("CO2", "kx_ext")]["p_value"]) < 0.05 and all(0.10 < float(DM[(g, "kx_ext")]["spearman"]) < 0.12 and float(DM[(g, "kx_ext")]["p_value"]) > 0.10 for g in ("CH4", "N2")) and all(float(DM[(g, "kx_ext")]["median_q4"]) < min(float(DM[(g, "kx_ext")]["median_q2"]), float(DM[(g, "kx_ext")]["median_q3"])) for g in ("CH4", "N2")), "main text and S5: the errors depend weakly on the distance to the training MOFs"
assert [(F(DM[(g, "kx")]["median_q1"]), F(DM[(g, "kx")]["median_q4"])) for g in GASES] == [("7.0", "9.0"), ("4.5", "5.7"), ("2.6", "3.4")], "main text: K(x) model, nearest and farthest quartile"
assert (F(DM[("CO2", "kx_ext")]["median_q1"]), F(DM[("CO2", "kx_ext")]["median_q4"])) == ("4.0", "9.5"), "S5: extended model, CO2"
assert (V["dm.better.q1.min"], V["dm.better.q1.max"], V["dm.better.q4.min"], V["dm.better.q4.max"]) == ("66", "68", "55", "63"), "S5: fraction of MOFs for which the extended model is more accurate"
assert (V["cn.tm1"], V["cn.tm4"], V["cn.in1"], V["cn.in4"]) == ("50", "578", "1.9", "6.1"), "cost against the saturation loading (version 88: short insertions)"
# main text: costs for the sizes of the ToBaCCo and hMOF databases (million core-hours)
_ct, _ci = cost["TMMC, every fourth macrostate (reference MPDs)"], cost["Widom (10,000 cycles) + saturation GCMC"]; GS = read("c_gcmc20_summary.csv")[0]; _g3T, _g1T = float(GS["gcmc_3T_mean"]), float(GS["gcmc_298_mean"]); _tr = float(full["tmmc_train_core_hours"]); _t2 = float(r200["tmmc_train_core_hours"])
dbc = lambda N: dict(tmmc=N * (_ct + _ci) / 1e6, g3=_g3T * N / 1e6, g1=_g1T * N / 1e6, kfull=(_tr + N * _ci) / 1e6, k200=(_t2 + N * _ci) / 1e6, kin=N * _ci / 1e6)
tb, hm = dbc(13512), dbc(137953)
assert (F(tb["tmmc"]), F(tb["kfull"], 2), F(tb["g3"], 2), F(tb["k200"], 2), F(tb["kin"], 2), F(tb["tmmc"] / tb["kfull"])) == ("3.6", "0.45", "0.70", "0.11", "0.05", "8.0"), ("SI: ToBaCCo (version 137, measured GCMC)", tb)
assert (F(hm["tmmc"], 0), F(hm["g3"]), F(hm["kfull"]), F(hm["tmmc"] / hm["kfull"], 0), F(hm["g3"] / hm["kfull"]), F(hm["g1"]), F(hm["k200"])) == ("37", "7.1", "0.9", "40", "7.7", "2.3", "0.6"), ("SI: hMOF (version 137, measured GCMC)", hm)

# ------------------------------------------------------------ numbers.tex, si.tex, checks
# statements of the main text of version 37 (inputs per mass; no emulated results)
_m3 = lambda rt, k="rmsre_median", n=1: [F(SM[(g, rt)][k], n) for g in GASES]
assert _m3("kn3") == ["6.9", "5.6", "2.6"] and _m3("langmuir") == ["17.3", "12.5", "6.8"] and _m3("kn3x") == ["5.7", "4.9", "2.2"] and _m3("kn3_geow") == ["10.1", "9.3", "5.1"], "main text: medians of the models at 298 K"
assert _m3("kn2") == ["10.1", "7.2", "2.8"] and _m3("kn3_nousat") == ["8.8", "6.4", "3.0"] and _m3("all") == ["16.2", "14.9", "13.7"] and _m3("all_kh") == ["8.2", "5.3", "2.6"], "main text: models with fewer inputs and with structure descriptors"
assert _m3("kn3", "mae_mean", 2) == ["0.22", "0.12", "0.04"] and [F(SM[(g, "langmuir")]["bias_median"], 0) for g in GASES] == ["14", "9", "4"], "main text: mean absolute errors and bias of the Langmuir model"
assert [F(SM[(g, "kn3")]["rmsre_p90"], 0 if g != "N2" else 1) for g in GASES] == ["17", "14", "7.7"] and [round(float(SM[(g, "kn3")]["step_pct"]) * int(SM[(g, "kn3")]["n_mof"]) / 100) for g in GASES] == [4, 4, 1], "main text: tail of the errors and spurious steps"
_pd = lambda a_, b_: [(F(PR[(g, a_, b_, "rmsre")]["diff"]), F(PR[(g, a_, b_, "rmsre")]["lo"]), F(PR[(g, a_, b_, "rmsre")]["hi"])) for g in GASES]
assert _pd("kn3", "langmuir") == [("-11.2", "-12.7", "-8.8"), ("-7.2", "-8.5", "-5.7"), ("-4.2", "-5.2", "-3.1")] and sorted(round(float(PR[(g, "kn3", "langmuir", "rmsre")]["first_better_pct"])) for g in GASES) == [81, 82, 84], "main text: K(x) model against the Langmuir model"
assert [x[0] for x in _pd("kn3x", "kn3")] == ["-1.6", "-1.1", "-0.4"] and all(float(PR[(g, "kn3x", "kn3", "rmsre")]["hi"]) < 0 for g in GASES), "main text: extended K(x) model against the K(x) model"
assert [F(CVT[(g, 298, "baseline")]["median_rmsre"]) for g in GASES] == ["8.1", "5.7", "2.6"] and [F(CVT[(g, 298, "A")]["median_rmsre"]) for g in GASES] == ["6.4", "4.8", "2.3"], "main text: cross-validation"
assert all(abs(float(TRG0[(g, T)]["kn3_median"]) - float(TRG0[(g, 298)]["kn3_median"])) < 0.5 for g in GASES for T in (278, 318)), "main text: 278 and 318 K within 0.5 points of 298 K"
assert (V["tg.loo"], V["tg.same"]) == ("12.8\\%, 7.5\\%, and 5.6\\%", "6.9\\%, 5.6\\%, and 2.6\\%"), "main text: transfer between adsorbates (ratios 1.5 to 2.3)"
assert (V["dm.rho.kx.min"], V["dm.rho.kx.max"]) == ("0.12", "0.14"), "main text: distance to the training MOFs"
_rg = lambda k_: sorted(float(V[f"pm.test.{k_}.{mk}.rho"]) for mk in ("wc", "wcp", "sn2", "sn2l", "sch4", "sch4l"))
assert (_rg("geow")[0], _rg("geow")[-1]) == (0.87, 0.98) and sorted(float(V[f"pm.test.kn3.{mk}.rho"]) for mk in ("sn2", "sn2l", "sch4", "sch4l"))[::3] == [0.91, 0.97], "main text: Spearman coefficients of the Widom-only model and of the selectivities of the K(x) model"
assert (V["wf.P.henry.min"], V["wf.P.henry.max"], V["wf.Pb.henry.min"], V["wf.Pb.henry.max"]) == ("9.4", "13.7", "0.9", "1.3") and sorted(V[f"wf.Pb.dH.{g}"] for g in GASES)[::2] == ["0.03", "0.11"] and sorted(V[f"wf.P.dH.{g}"] for g in GASES)[::2] == ["0.27", "0.33"], "main text: Henry coefficients and heats of the fitted models"
assert (V["wf.Pb.kn3.wc.err"], V["wf.Pb.kn3.wc_psa.err"], V["wf.Pb.geow.wc.err"], V["wf.Pb.geow.wc_psa.err"]) == ("10", "13", "11", "21"), "main text: working capacities of the fitted models (version 121: weighted pressure factors)"
_ci, _cw, _c22 = cost["Widom (10,000 cycles) + saturation GCMC"], cost["Widom (10,000 cycles), N_sat from geometry"], cost["GCMC, 22 pressures, one temperature"]
assert V["gn.mean"] == "2.0" and F(_c22, 0) == "29" and F(_c22 * 8 / 22) == "10.6" and (F(_ci), F(_cw)) == ("3.8", "0.5"), "S10: estimate from the benchmark structures"
# version 137: GCMC at eight pressures and three temperatures, measured for the 20 test MOFs (../gcmc20_cost.py); statements of the abstract, Results, Conclusions, S3.1, and S10
GS = read("c_gcmc20_summary.csv")[0]; _G = {k: float(v) for k, v in GS.items()}
for k, v in (("g20.sum", f"{_G['gcmc_3T_sum']:,.1f}"), ("g20.mean", F(_G["gcmc_3T_mean"], 1)), ("g20.median", F(_G["gcmc_3T_median"], 1)), ("g20.in", F(_G["inputs_mean"], 2)), ("g20.pct", F(_G["pct_inputs_of_gcmc"], 1)),
             ("g20.ratio", F(_G["ratio_gcmc_inputs"], 0)), ("g20.298", F(_G["gcmc_298_mean"], 1)), ("g20.s250", F(100 * _G["share_250"], 1)), ("g20.s298", F(100 * _G["share_298"], 1)), ("g20.s350", F(100 * _G["share_350"], 1)),
             ("g20.r3", F(_G["ratio_3T_298"], 1)), ("g20.tmmc30", F(_G["tmmc30_mean"], 0)), ("g20.fast", F(100 * _G["sat_fast_share"], 0)),
             ("g20.normlo", F(_G["pct_norm_lo"], 1)), ("g20.normhi", F(_G["pct_norm_hi"], 1))): put(k, v)
assert (V["g20.fast"], V["g20.normlo"], V["g20.normhi"]) == ("57", "7.9", "8.2"), "S10: GCMC of the 20 test MOFs on the slower group, inputs on its scale"
assert (V["g20.sum"], V["g20.mean"], V["g20.median"], V["g20.in"], V["g20.pct"], V["g20.ratio"]) == ("1,032.3", "51.6", "41.3", "3.69", "7.2", "14") and F(_G["gcmc_3T_mean"] / _ci, 0) == "14", "abstract and Results: measured GCMC route (version 137)"
assert (F(_G["gcmc298_plus_widom"], 0), F(_G["ratio_1T_inputs"], 1), V["g20.tmmc30"], F(_G["gcmc_3T_mean"], 0)) == ("17", "4.7", "36", "52") and 3.0 <= _G["ratio_3T_298"] <= 4.8, "Results and S10: GCMC at 298 K with the heat of adsorption, TMMC with 30,000 cycles, three temperatures against 298 K"
assert (F(_G["gcmc_3T_mean"] * 1e6 / 1e6, 0), F(100 * (_ci * 1e6 + _tr) / (_G["gcmc_3T_mean"] * 1e6), 0), F(100 * _ci / _G["gcmc_3T_mean"], 0)) == ("52", "8", "7"), "Results and Conclusions: one million structures, share of GCMC"
assert (F(_G["gcmc_3T_mean"] - _ci, 0), rnd(full["breakeven_gcmc8_3T_lo"], 100), rnd(r200["breakeven_gcmc8_3T_lo"], 100)) == ("48", "8,300", "1,100"), "S10: savings per MOF and break-even"
_ex = open("/home/claude/paper/figures_v14/fig_route_example.txt").read().strip(); _bm = {(r["gas"], r["mof"], r["route"]): r for r in read("c_metrics_by_mof.csv") if r["mof"] == _ex}
assert (F(_bm[("CO2", _ex, "kn3")]["rmsre"]), F(_bm[("CO2", _ex, "langmuir")]["rmsre"])) == ("7.4", "17.6"), "main text: example MOF of Figure 1"
# statements of the text that depend on the data
assert all(float(W[g]["rel_median_pct"]) < 1 for g in GASES) and all(r["split"] == "train" for r in BG)
assert [(F(PR[(g, "kn3", "all_kh", "rmsre")]["diff"]).replace("-0.0", "0.0"), F(PR[(g, "kn3", "all_kh", "rmsre")]["lo"], 2), F(PR[(g, "kn3", "all_kh", "rmsre")]["hi"], 2)) for g in GASES] == [("-1.0", "-1.97", "-0.20"), ("0.0", "-0.43", "0.76"), ("0.2", "-0.15", "0.43")], "main text (version 89): K(x) model against GBT with all descriptors and K_H (the CI excludes zero for CO2 and includes zero for CH4 and N2)"
assert all(float(TP[(g, T, "reference MPD, predicted energies (kn3)")]["rmsre_median"]) < 0.2 * float(TP[(g, T, "kn3")]["rmsre_median"]) for g in GASES for T in (278, 318)), "S8.2: energies"
assert all(float(SO[(g, 318)]["change_median"]) < 0.5 for g in GASES), "S8.3"
assert all(float(SM[(g, "kn3")]["rmsre_median"]) < float(SM[(g, "langmuir")]["rmsre_median"]) for g in GASES)
exec(open("/home/claude/x/v14/c/si/si_v48.py").read())
(OUT / "numbers.tex").write_text("".join(f"\\setV{{{k}}}{{{v}}}\n" for k, v in sorted(V.items())))
# s07 (emulated GCMC at a few pressures and with isosteric heats) is not included since version 37
# ------------------------------------------------------------ alignment of the cells "value (lower to upper)" in the generated table rows
_NUMP = r"(?:\$-\$|\+)?\d[\d,]*(?:\.\d+)?"; _CI = re.compile(rf"^({_NUMP}) \(({_NUMP}) to ({_NUMP})\)$"); _NUM = re.compile(rf"^{_NUMP}$")
def _wid(x): return sum({"$": 0.0, "-": 1.6, "+": 1.6, ".": 0.5, ",": 0.5, " ": 0.5}.get(ch, 1.0) for ch in x)
def align_ci(path):
    """In a column that holds cells of the form "value (lower to upper)", the values are set flush right in a box of one width and the intervals flush left in a second box
    (macros \ci and \cv of the preamble; \cisize sets the two widths from the widest entries of the table)."""
    L = path.read_text().rstrip("\n").split("\n"); rows = {}
    for k, l in enumerate(L):
        if l.rstrip().endswith(r"\\") and "&" in l and r"\multicolumn" not in l and r"\ci{" not in l: rows[k] = [c.strip() for c in re.split(r"(?<!\\)&", l.rstrip()[:-2])]
    cols = {j for c in rows.values() for j, x in enumerate(c) if _CI.match(x)}
    if not cols: return 0
    vals = [m.group(1) for c in rows.values() for j, x in enumerate(c) if j in cols for m in [_CI.match(x)] if m] + [x for c in rows.values() for j, x in enumerate(c) if j in cols and _NUM.match(x)]
    ints = [f"{m.group(2)} to {m.group(3)}" for c in rows.values() for j, x in enumerate(c) if j in cols for m in [_CI.match(x)] if m]
    for k, c in rows.items():
        for j in cols:
            if j < len(c):
                m = _CI.match(c[j]); c[j] = rf"\ci{{{m.group(1)}}}{{{m.group(2)}}}{{{m.group(3)}}}" if m else (rf"\cv{{{c[j]}}}" if _NUM.match(c[j]) else c[j])
        L[k] = " & ".join(c) + r" \\"
    path.write_text(rf"\noalign{{\cisize{{{max(vals, key=_wid)}}}{{{max(ints, key=_wid)}}}}}" + "\n" + "\n".join(L) + "\n"); return len(cols)
_al = {f.name: align_ci(f) for f in sorted(OUT.glob("*.tex")) if f.name != "numbers.tex"}; print("tables with aligned interval columns:", {k: v for k, v in _al.items() if v})
# s06 (basis-coefficient networks) and s07 are not part of the SI
parts = [PARTS / f"s{i:02d}.tex" for i in range(11) if i not in (6, 7)]; tex = "\n".join(p.read_text() for p in parts) + "\n\\clearpage\n\\bibliography{refs}\n\n\\end{document}\n"
Path("/home/claude/paper/si.tex").write_text(tex)
import subprocess as _sp; _sp.run([sys.executable, "-I", "/home/claude/paper/linkify.py", "/home/claude/paper/si.tex"], check=True)   # figure and table references as blue links
used = set(re.findall(r"\\V\{([^}]*)\}", tex)); miss = sorted(used - set(V)); pending = sorted(k for k in used if V.get(k) == PEND)
print("keys defined", len(V), "| used", len(used), "| missing", miss, "| pending", len(pending), pending[:6])
print("window table inconsistent with c_summary for:", win_bad)
print("networks in c_summary:", have_net, "| target-learner complete:", have_tl, "| METRICS_FINAL:", final, "| Langmuir consistent with c_langmuir_capacity:", lang_ok)
body = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%")); assert "\u2014" not in body and "---" not in body, "em dash found"
