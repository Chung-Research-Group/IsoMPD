"""A1: near-twin relation between the test MOFs and the training (and validation) MOFs.
Writes a1_twins.csv (one row per test MOF), a1_counts.csv, a1_pairs_G.csv (every test-training pair under criterion G), a1_log.txt."""
import sys, collections, numpy as np
import common_a as A0
from common_a import R, km, EXCL
ids, split, grp, A = A0.load_geo(); n = len(ids); idx = {m: i for i, m in enumerate(ids)}
te = np.array([i for i in range(n) if split[i] == "test" and ids[i] not in EXCL]); tr = np.where(split == "train")[0]; va = np.where(split == "validation")[0]; tv = np.r_[tr, va]
log = open(f"{A0.OUT}/a1_log.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); log.write(s + "\n")
say("structures", n, "| train", len(tr), "validation", len(va), "test", int((split == "test").sum()), "| test without EXCL:", len(te), "MOFs in", len(set(grp[te])), "parent groups")
assert len(te) == 201 and len(set(grp[te])) == 172
# per-gas quantities for the inspection of the pairs: ln K(0) per mass and N_max per mass
Mc = np.array([R.cell_mass(m) for m in ids]); lnk0m = {}; nmaxm = {}
for g in R.GASES:
    X, names, ln, nn, ids_g, sp = km.load_gas(R.D, g); W = np.load(R.D / f"ml_package/data/widom_{g}.npz"); assert [str(m) for m in W["mof_ids"]] == list(ids)
    lnk0m[g] = W["lnK0"] - np.log(Mc); nmaxm[g] = (nn - 1.0) / Mc
# unit-cell molar mass (metadata): identical values indicate the same composition of the unit cell
UC = np.array([float(R.META[m]["unit_cell_molar_mass_g_mol"]) for m in ids]); SCELL = [(int(R.META[m]["uc_x"]), int(R.META[m]["uc_y"]), int(R.META[m]["uc_z"])) for m in ids]
def same_mass(r, tol=1e-6):
    """Ratio r of two unit-cell molar masses: 1 if equal within tol (relative), 2 if equal up to a factor 2, 3, 4, 6, or 8 (or the inverse), else 0."""
    r = np.asarray(r, float); out = np.where(np.abs(r - 1) < tol, 1, 0)
    for k in (2, 3, 4, 6, 8): out = np.where((out == 0) & ((np.abs(r / k - 1) < tol) | (np.abs(r * k - 1) < tol)), 2, out)
    return out
def category(i, j):
    """Rule-based category of a pair (test i, training j): same_composition (identical unit-cell molar mass, or identical up to a small integer factor);
    metal_analogue (not the same composition; different metal label, same topology label, unit-cell molar masses within 5%: |ln ratio| < 0.05); other."""
    r = UC[j] / UC[i]; pi = A0.parse_id(ids[i]); pj = A0.parse_id(ids[j])
    if same_mass(r) > 0: return "same_composition"
    if pi["metal"] != pj["metal"] and pi["topo"] == pj["topo"] and abs(np.log(r)) < 0.05: return "metal_analogue"
    return "other"
# twin flags
T = {}; counts = []
for c in A0.CRIT:
    Ttr = A0.twin_matrix(A, te, tr, c); Ttv = A0.twin_matrix(A, te, tv, c); T[c] = (Ttr, Ttv)
    ftr = Ttr.any(1); ftv = Ttv.any(1); fva = A0.twin_matrix(A, te, va, c).any(1)
    # boundary check: pairs that change with a slack of 1e-9 on the tolerances
    b_tr = A0.twin_matrix(A, te, tr, c, eps=1e-9).any(1); b_tv = A0.twin_matrix(A, te, tv, c, eps=1e-9).any(1)
    # symmetric variant (relative tolerances fulfilled relative to either member) for information
    Tsym = Ttr | A0.twin_matrix(A, tr, te, c).T; Tboth = Ttr & A0.twin_matrix(A, tr, te, c).T
    counts.append(dict(criterion=c, tol_PLD_LCD_A=A0.CRIT[c][0], tol_rel_VF_density=A0.CRIT[c][1], n_test=len(te), n_test_groups=len(set(grp[te])),
                       test_with_twin_in_train=int(ftr.sum()), groups_with_twin_in_train=len(set(grp[te][ftr])),
                       test_with_twin_in_train_or_val=int(ftv.sum()), groups_with_twin_in_train_or_val=len(set(grp[te][ftv])),
                       test_with_twin_in_val_only=int((fva & ~ftr).sum()), pairs_test_train=int(Ttr.sum()), pairs_test_trainval=int(Ttv.sum()),
                       test_with_twin_in_train_slack1e9=int(b_tr.sum()), test_with_twin_in_train_or_val_slack1e9=int(b_tv.sum()),
                       test_with_twin_in_train_symmetric_either=int(Tsym.any(1).sum()), test_with_twin_in_train_symmetric_both=int(Tboth.any(1).sum())))
    say(counts[-1])
A0.dump("a1_counts.csv", counts)
KEY = {r["coreid"]: r["key_coverage"] for r in __import__("csv").DictReader(open(R.D / "metadata/split_assignment.csv"))}
# nearest structure in the scaled metric of criterion G
Dtr = A0.scaled_distance(A, te, tr); Dtv = A0.scaled_distance(A, te, tv); jtr = Dtr.argmin(1); jtv = Dtv.argmin(1)
rows = []
for a, i in enumerate(te):
    r = dict(mof=ids[i], group=grp[i])
    for c in A0.CRIT: r[f"twin_{c}_train"] = int(T[c][0][a].any()); r[f"twin_{c}_train_or_val"] = int(T[c][1][a].any())
    for c in A0.CRIT: r[f"n_twins_{c}_train"] = int(T[c][0][a].sum())
    r["nearest_train"] = ids[tr[jtr[a]]]; r["nearest_train_distance_G"] = float(Dtr[a, jtr[a]]); r["nearest_train_group"] = grp[tr[jtr[a]]]
    r["nearest_train_or_val"] = ids[tv[jtv[a]]]; r["nearest_train_or_val_distance_G"] = float(Dtv[a, jtv[a]]); r["nearest_train_or_val_split"] = split[tv[jtv[a]]]
    r["nearest_twin_G_train"] = ids[tr[jtr[a]]] if T["G"][0][a].any() else ""        # id of the nearest twin under G in the training set (empty: no twin)
    cats = [category(i, tr[b]) for b in np.where(T["G"][0][a])[0]]                      # category of the test MOF: the closest relation among its twins under G
    r["twin_G_category"] = next((c for c in ("same_composition", "metal_analogue", "other") if c in cats), "")
    sm = same_mass(UC[tr] / UC[i]); r["same_unit_cell_mass_in_train"] = int((sm == 1).any()); r["same_unit_cell_mass_or_multiple_in_train"] = int((sm > 0).any())
    r["same_unit_cell_mass_in_train_or_val"] = int((same_mass(UC[tv] / UC[i]) == 1).any()); r["key_coverage"] = KEY[ids[i]]
    for k, col in zip(A0.GEO4, A[i]): r[k] = col
    rows.append(r)
    assert (Dtr[a, jtr[a]] <= 1.0) == bool(T["G"][0][a].any()) and (Dtr[a, jtr[a]] <= 0.5) == bool(T["S"][0][a].any())
A0.dump("a1_twins.csv", rows)
# all pairs under G (test, training)
key_cov = KEY
pairs = []
for a, i in enumerate(te):
    for b in np.where(T["G"][0][a])[0]:
        j = tr[b]; pi = A0.parse_id(ids[i]); pj = A0.parse_id(ids[j])
        r = dict(test=ids[i], train=ids[j], test_group=grp[i], train_group=grp[j], distance_G=float(Dtr[a, b]), nearest=int(b == jtr[a]),
                 same_metal_label=int(pi["metal"] == pj["metal"]), same_topology_label=int(pi["topo"] == pj["topo"]), same_year=int(pi["year"] == pj["year"]),
                 topo_test=pi["topo"], topo_train=pj["topo"], metal_test=pi["metal"], metal_train=pj["metal"], key_test=key_cov[ids[i]], key_train=key_cov[ids[j]],
                 dPLD=A[j, 0] - A[i, 0], dLCD=A[j, 1] - A[i, 1], dVF_rel_pct=100 * (A[j, 2] - A[i, 2]) / A[i, 2], ddensity_rel_pct=100 * (A[j, 3] - A[i, 3]) / A[i, 3],
                 PLD_test=A[i, 0], LCD_test=A[i, 1], VF_test=A[i, 2], density_test=A[i, 3], dMass_cell_rel_pct=100 * (Mc[j] - Mc[i]) / Mc[i],
                 unit_cell_mass_test=UC[i], unit_cell_mass_train=UC[j], unit_cell_mass_ratio=UC[j] / UC[i], supercell_test="x".join(map(str, SCELL[i])), supercell_train="x".join(map(str, SCELL[j])), category=category(i, j))
        for g in R.GASES:
            r[f"dlnK0_per_mass_{g}"] = lnk0m[g][j] - lnk0m[g][i]; r[f"Nmax_per_mass_ratio_{g}"] = nmaxm[g][j] / nmaxm[g][i]
        pairs.append(r)
A0.dump("a1_pairs_G.csv", pairs)
P = pairs; NP = len(P); near = [p for p in P if p["nearest"]]
say("\nCriterion G, pairs (test MOF, training twin):", NP, "| test MOFs with a twin:", len(near))
for label, S in (("all pairs", P), ("nearest twin of each test MOF", near)):
    sm = sum(p["same_metal_label"] for p in S); st = sum(p["same_topology_label"] for p in S); sb = sum(p["same_metal_label"] and p["same_topology_label"] for p in S)
    # topology label 'nan' on either side: the label cannot be compared
    tn = sum((p["topo_test"] == "nan") or (p["topo_train"] == "nan") for p in S); stk = sum(p["same_topology_label"] and p["topo_test"] != "nan" for p in S)
    say(f"{label}: n {len(S)} | same metal label {sm} | same topology label {st} (of them with a known label, not 'nan': {stk}) | both {sb} | pairs with topology 'nan' on at least one side {tn} | same year {sum(p['same_year'] for p in S)}")
    for g in R.GASES:
        d = np.array([abs(p[f"dlnK0_per_mass_{g}"]) for p in S]); q = np.array([abs(np.log(p[f"Nmax_per_mass_ratio_{g}"])) for p in S])
        say(f"   {g}: |d ln K(0)/M| median {np.median(d):.3f}, p90 {np.quantile(d, .9):.3f}, max {d.max():.3f}; < 0.1 for {int((d < 0.1).sum())}, < 0.3 for {int((d < 0.3).sum())} | |ln ratio of Nmax/M| median {np.median(q):.3f}, p90 {np.quantile(q, .9):.3f}; < 0.05 for {int((q < 0.05).sum())}")
# test MOFs with twin: any twin with the same metal label / same topology label
tw = collections.defaultdict(list)
for p in P: tw[p["test"]].append(p)
say("test MOFs with a twin under G:", len(tw), "| with at least one twin of the same metal label:", sum(any(p["same_metal_label"] for p in v) for v in tw.values()),
    "| same topology label:", sum(any(p["same_topology_label"] for p in v) for v in tw.values()), "| same metal and topology label:", sum(any(p["same_metal_label"] and p["same_topology_label"] for p in v) for v in tw.values()))
# reference level: the same differences for random test-training pairs and for the nearest non-twin training MOF
rng = np.random.default_rng(0); ri = rng.choice(te, 5000); rj = rng.choice(tr, 5000)
for g in R.GASES:
    d = np.abs(lnk0m[g][rj] - lnk0m[g][ri]); q = np.abs(np.log(nmaxm[g][rj] / nmaxm[g][ri])); say(f"   random test-training pairs, {g}: |d ln K(0)/M| median {np.median(d):.3f}; |ln ratio of Nmax/M| median {np.median(q):.3f}")
# strict sameness score of a pair (see report): all three gases |d ln K(0)/M| < 0.1 and |ln ratio Nmax/M| < 0.05
def same_like(p): return all(abs(p[f"dlnK0_per_mass_{g}"]) < 0.1 and abs(np.log(p[f"Nmax_per_mass_ratio_{g}"])) < 0.05 for g in R.GASES)
say("pairs with |d ln K(0)/M| < 0.1 and |ln ratio of Nmax/M| < 0.05 for the three gases:", sum(same_like(p) for p in P), "of", NP, "| nearest twins:", sum(same_like(p) for p in near), "of", len(near),
    "| test MOFs with at least one such twin:", sum(any(same_like(p) for p in v) for v in tw.values()))
# categories of the pairs and of the test MOFs
say("\nCategories (rule-based; see category()):")
for label, S in (("all pairs", P), ("nearest twin of each test MOF", near)):
    say(f"  {label}:", dict(collections.Counter(p["category"] for p in S)))
    for c in ("same_composition", "metal_analogue", "other"):
        Sc = [p for p in S if p["category"] == c]
        if not Sc: continue
        say(f"    {c}: n {len(Sc)} | same metal label {sum(p['same_metal_label'] for p in Sc)} | same topology label {sum(p['same_topology_label'] for p in Sc)} | " +
            " | ".join(f"{g}: median |d ln K(0)/M| {np.median([abs(p[f'dlnK0_per_mass_{g}']) for p in Sc]):.3f}, median |ln ratio Nmax/M| {np.median([abs(np.log(p[f'Nmax_per_mass_ratio_{g}'])) for p in Sc]):.3f}" for g in R.GASES))
say("  test MOFs with a twin under G by the closest relation among their twins:", dict(collections.Counter(r["twin_G_category"] for r in rows if r["twin_G_category"])))
say("  topology labels of the pairs: both known and equal", sum(p["topo_test"] == p["topo_train"] != "nan" for p in P), "| both 'nan'", sum(p["topo_test"] == p["topo_train"] == "nan" for p in P),
    "| one 'nan'", sum((p["topo_test"] == "nan") != (p["topo_train"] == "nan") for p in P), "| both known and different", sum(p["topo_test"] != p["topo_train"] and "nan" not in (p["topo_test"], p["topo_train"]) for p in P))
say("  nearest twins:      both known and equal", sum(p["topo_test"] == p["topo_train"] != "nan" for p in near), "| both 'nan'", sum(p["topo_test"] == p["topo_train"] == "nan" for p in near),
    "| one 'nan'", sum((p["topo_test"] == "nan") != (p["topo_train"] == "nan") for p in near), "| both known and different", sum(p["topo_test"] != p["topo_train"] and "nan" not in (p["topo_test"], p["topo_train"]) for p in near))
say("  key coverage of the parent-group key (split_assignment.csv) of the pairs (test, training):", dict(collections.Counter((p["key_test"], p["key_train"]) for p in P)))
# parent-group key: sizes of the groups by key coverage (all 2,064 structures)
cnt = collections.Counter(grp)
for k in ("full_key", "topology_unknown", "no_MOFid"):
    mm = [i for i in range(n) if KEY[ids[i]] == k]; gs = set(grp[mm]); say(f"  key coverage {k}: {len(mm)} structures in {len(gs)} parent groups; groups with more than one structure: {sum(cnt[x] > 1 for x in gs)}")
say("  test MOFs (201) by key coverage:", dict(collections.Counter(KEY[ids[i]] for i in te)), "| with a twin under G:", dict(collections.Counter(KEY[r["mof"]] for r in rows if r["twin_G_train"])))
say("  test MOFs with a training MOF of identical unit-cell molar mass (relative difference < 1e-6):", sum(r["same_unit_cell_mass_in_train"] for r in rows), "| of them twin under G:", sum(r["same_unit_cell_mass_in_train"] and r["twin_G_train"] for r in rows),
    "| twin under W:", sum(r["same_unit_cell_mass_in_train"] and r["twin_W_train"] for r in rows), "| twin under G or identical mass:", sum(r["same_unit_cell_mass_in_train"] or r["twin_G_train"] for r in rows),
    "| identical mass or integer multiple (2, 3, 4, 6, 8):", sum(r["same_unit_cell_mass_or_multiple_in_train"] for r in rows))
ii, jj = np.where(np.triu(same_mass(UC[None, :] / UC[:, None]) == 1, 1))
say("  all 2,064 structures: pairs with identical unit-cell molar mass:", len(ii), "| in the same parent group:", int((grp[ii] == grp[jj]).sum()), "| in different parent groups:", int((grp[ii] != grp[jj]).sum()),
    "| pairs in the same parent group:", sum(v * (v - 1) // 2 for v in cnt.values()))
say("\nNearest twin of each test MOF with a twin under G (sorted by distance):")
say(f"{'test':28s} {'train':28s} dist  dPLD   dLCD   dVF%  drho%  dM%   dlnK0/M CO2 CH4 N2      Nmax/M ratio CO2 CH4 N2")
for p in sorted(near, key=lambda p: p["distance_G"]):
    say(f"{p['test']:28s} {p['train']:28s} {p['distance_G']:.2f} {p['dPLD']:+.3f} {p['dLCD']:+.3f} {p['dVF_rel_pct']:+.2f} {p['ddensity_rel_pct']:+.2f} {p['dMass_cell_rel_pct']:+7.1f} "
        f"{p['dlnK0_per_mass_CO2']:+.3f} {p['dlnK0_per_mass_CH4']:+.3f} {p['dlnK0_per_mass_N2']:+.3f}   {p['Nmax_per_mass_ratio_CO2']:.3f} {p['Nmax_per_mass_ratio_CH4']:.3f} {p['Nmax_per_mass_ratio_N2']:.3f}  ucM ratio {p['unit_cell_mass_ratio']:.4f}  {p['category']}")
# further checks for the report
gt = collections.defaultdict(set)
for r in rows: gt[r["group"]].add(r["twin_G_train"])
say("\nparent groups of the test set under G: only members without a twin", sum(v == {0} for v in gt.values()), "| only members with a twin", sum(v == {1} for v in gt.values()), "| both", sum(len(v) > 1 for v in gt.values()),
    "(groups:", [g for g, v in gt.items() if len(v) > 1], ")")
ex = [i for i in range(n) if ids[i] in EXCL]
say("the five test MOFs of EXCL: with a twin under G in the training set", int(A0.twin_matrix(A, ex, tr, "G").any(1).sum()), "| in the training or validation set", int(A0.twin_matrix(A, ex, tv, "G").any(1).sum()),
    "| all 206 test MOFs with a twin under G in the training set", int(A0.twin_matrix(A, np.where(split == "test")[0], tr, "G").any(1).sum()))
for g in R.GASES:
    W = np.load(R.D / f"ml_package/data/widom_{g}.npz"); say(f"relative statistical error of K_H (Widom), {g}: median {np.median(W['rel_err']):.4f}, p90 {np.quantile(W['rel_err'], .9):.4f}")
say("same_composition pairs under G with a unit-cell mass ratio of 1 (no integer factor):", sum(p["category"] == "same_composition" and abs(p["unit_cell_mass_ratio"] - 1) < 1e-6 for p in P), "of", sum(p["category"] == "same_composition" for p in P))
say("test MOFs: category by the nearest twin equals the category by the closest relation for", sum(next(p for p in near if p["test"] == r["mof"])["category"] == r["twin_G_category"] for r in rows if r["twin_G_train"]), "of", len(near))
oth = [p for p in near if p["category"] == "other"]; say("nearest twins of category other:", len(oth), "| K(0) of at least one gas apart by a factor of two or more:", sum(any(abs(p[f"dlnK0_per_mass_{g}"]) >= np.log(2) for g in R.GASES) for p in oth),
    "| CO2:", sum(abs(p["dlnK0_per_mass_CO2"]) >= np.log(2) for p in oth))
ma = [p for p in near if p["category"] == "metal_analogue"]; say("nearest twins of category metal_analogue:", len(ma), "| same supercell:", sum(p["supercell_test"] == p["supercell_train"] for p in ma), "| unit-cell masses within 1.5%:", sum(abs(p["unit_cell_mass_ratio"] - 1) < 0.015 for p in ma),
    "| known topology label:", sum(p["topo_test"] != "nan" for p in ma))
log.close()
