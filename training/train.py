"""Train the IsoMPD models from the reference data and export them to the array format of the package.

usage: python training/train.py --data-root DATA --out src/isompd/data/models/article [--training-set train]
       python training/train.py --data-root DATA --out src/isompd/data/models/full --training-set all

DATA is the root of the data record of the article (reference MPDs, macrostate energies and variances,
Widom results, saturation energies, descriptors, and the data split). Needs scikit-learn; the package
itself does not.

For each gas (CO2, CH4, N2) three files are written:

    kx_<gas>.npz            K(x) model, 4 inputs
    kx_extended_<gas>.npz   extended K(x) model, 17 inputs
    widom_only_<gas>.npz    Widom-only model, 11 inputs (N_max and U_sat predicted in a first stage)

K(0) and N_max enter the regressors per mass of the simulation cell (isompd.models.features_*), so that
no input depends on the size of the simulation cell.

Targets (one gradient-boosted tree ensemble per grid point, settings fixed in advance and not tuned):
    K   ln K(x_j) - ln K(0) at the 13 fractional loadings x_j above zero
    U   u(x_j) - U_W at the 14 fractional loadings, u = [eps(N) - eps(0)] / N
    S   ln[sigma^2(N) / N] at the 14 fractional loadings (second-order temperature term; kx and kx_extended)
    N   ln(N_max / pore volume of the cell) of the gas (first stage of widom_only)
    W   U_sat - U_W of the gas (first stage of widom_only)

Widom-only model: the first stage is trained on the training MOFs. The K and U regressors of the second
stage are trained on first-stage predictions that are out of fold for the training MOFs (five folds over
the parent groups, seed 7), so that they see inputs of the quality that a new MOF gives.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
from pathlib import Path

import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingRegressor

from isompd import core, models
from isompd.trees import export_sklearn

GBT = dict(max_iter=300, learning_rate=0.05, random_state=0)
GEO_COLUMNS = ["PLD", "LCD", "ASA", "void_fraction", "density"]      # names in the data record
FOLDS, FOLD_SEED = 5, 7
TRAINING_SETS = ("train", "all")   # train: the 1,470 training MOFs of the article; all: the 2,064 MOFs of the data set


def fit(Z, y):
    return HistGradientBoostingRegressor(**GBT).fit(Z, y)


def load(D):
    """Reference data of the three gases, in the order of the structures of the record."""
    meta = {r["coreid"]: r for r in csv.DictReader((D / "metadata/MOF_metadata.txt").open(), delimiter="\t")}
    group = {r["coreid"]: r["group_id"] for r in csv.DictReader((D / "metadata/split_assignment.csv").open())}
    L = {}
    for g in core.GASES:
        F = np.load(D / "ml_package/data" / g / "feature_values.npz", allow_pickle=True)
        X = F["features"].astype(float)
        names = [str(x) for x in F["feature_names"]]
        lnpi = np.load(D / "ml_package/data" / g / "mpd_values.npz")["lnpi"]
        n = np.load(D / "ml_package/data" / g / "mpd_masks.npz")["valid_mask"].sum(1).astype(int)
        rows = list(csv.DictReader((D / "ml_package/data" / g / "mof_ids.csv").open()))
        ids = [r["mof_id"] for r in rows]
        split = np.array([{"val": "validation"}.get(r["split"], r["split"]) for r in rows])
        W = np.load(D / f"ml_package/data/widom_{g}.npz")
        S = np.load(D / f"ml_package/data/saturation_energy_{g}.npz")
        assert [str(x) for x in W["mof_ids"]] == ids == [str(x) for x in S["mof_ids"]]
        en = np.load(D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]
        var = np.load(D / f"ml_package/data/reweighting_variance_{g}.npz")["variance_K2"]
        cm = np.array([float(meta[m]["unit_cell_molar_mass_g_mol"]) * int(meta[m]["uc_x"]) * int(meta[m]["uc_y"]) * int(meta[m]["uc_z"]) / 1000.0 for m in ids])
        L[g] = dict(ids=ids, split=split, group=np.array([group[m] for m in ids]), n=n, n_max=(n - 1).astype(float), lnk0=W["lnK0"].astype(float),
                    u_widom=W["energy_K"].astype(float), u_sat=S["usat_K"].astype(float), cell_mass=cm, geometry=X[:, [names.index(k) for k in GEO_COLUMNS]],
                    K=np.array([core.lnk_nodes(lnpi[i, :n[i]]) for i in range(len(ids))]),
                    U=np.array([core.energy_nodes(en[i, :n[i]]) for i in range(len(ids))]),
                    S=np.array([core.variance_nodes(var[i, :n[i]]) for i in range(len(ids))]))
        # The inputs K(0) and U_W come from the Widom insertions with 10,000 cycles (lnK0, energy_K). The first step of the reference MPDs is the
        # Henry coefficient of the insertions with 100,000 cycles (lnK0_100k), which the record holds next to them.
        ref0 = W["lnK0_100k"].astype(float) if "lnK0_100k" in W.files else L[g]["lnk0"]
        assert np.allclose(L[g]["K"][:, 0], ref0, atol=1e-9), "the first step of the MPDs must be the Widom K(0) of the insertions with 100,000 cycles"
    assert all(L[g]["ids"] == L["CO2"]["ids"] for g in core.GASES)
    return L


def ensemble(Z, Y, prefix):
    return {prefix + k: v for k, v in export_sklearn([fit(Z, Y[:, j]) for j in range(Y.shape[1])]).items()}


def domain(q, tr):
    mean, std = q[tr].mean(0), q[tr].std(0)
    s = (q - mean) / std
    d = models.knn_distance(s[tr], s[tr], skip_self=True)
    ref = dict(train_median=float(np.median(d)), train_p95=float(np.quantile(d, 0.95)), train_p99=float(np.quantile(d, 0.99)), neighbors=5)
    return {"domain/mean": mean, "domain/std": std, "domain/train": s[tr].astype(np.float32)}, ref


def training_mask(split, which):
    return split == "train" if which == "train" else np.ones(len(split), bool)


def saturation_stage(L, lnk0, uw, geo, cm, which="train"):
    """First stage of the Widom-only model.

    Returns the regressors trained on the whole training set, {gas: (model of ln(N_max / pore volume), model of
    U_sat - U_W)}, and their predictions ln N_max and U_sat for all structures, out of fold for the training MOFs.
    """
    F = models.features_saturation(geo, cm, lnk0, uw)
    lnvp = models.ln_pore_volume_cell(geo, cm)
    lnn = {g: np.log(L[g]["n_max"]) for g in core.GASES}
    itr = np.where(training_mask(L["CO2"]["split"], which))[0]
    grp = L["CO2"]["group"]

    def stage(idx):
        out = {}
        for g in core.GASES:
            mn = fit(F[idx], (lnn[g] - lnvp)[idx])
            nhat = mn.predict(F) + lnvp
            ok = idx[np.isfinite(L[g]["u_sat"][idx])]                   # U_sat is not defined below one molecule per cell
            F3 = np.column_stack([F, nhat - lnvp])                      # same arithmetic as isompd.models.predict_saturation
            mu = fit(F3[ok], (L[g]["u_sat"] - uw[g])[ok])
            out[g] = (mn, mu, nhat, mu.predict(F3) + uw[g])
        return out

    full = stage(itr)
    ln_n = {g: full[g][2].copy() for g in core.GASES}
    us = {g: full[g][3].copy() for g in core.GASES}
    gt = np.unique(grp[itr])
    perm = np.random.default_rng(FOLD_SEED).permutation(len(gt))
    fold_of = {x: k for k, part in enumerate(np.array_split(gt[perm], FOLDS)) for x in part}
    fk = np.array([fold_of[grp[i]] for i in itr])
    for k in range(FOLDS):
        s = stage(itr[fk != k])
        held = itr[fk == k]
        for g in core.GASES:
            ln_n[g][held] = s[g][2][held]
            us[g][held] = s[g][3][held]
    return {g: full[g][:2] for g in core.GASES}, ln_n, us


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--training-set", choices=TRAINING_SETS, default="train",
                    help="train: the 1,470 training MOFs (models of the article); all: the 2,064 MOFs (models for use)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    L = load(a.data_root)
    lnk0 = {g: L[g]["lnk0"] for g in core.GASES}
    nmax = {g: L[g]["n_max"] for g in core.GASES}
    uw = {g: L[g]["u_widom"] for g in core.GASES}
    us = {g: L[g]["u_sat"] for g in core.GASES}
    geo, cm = L["CO2"]["geometry"], L["CO2"]["cell_mass"]
    assert all(np.array_equal(L[g]["cell_mass"], cm) and np.array_equal(L[g]["geometry"], geo) for g in core.GASES)
    first, ln_n_hat, us_hat = saturation_stage(L, lnk0, uw, geo, cm, a.training_set)
    common = dict(package="isompd", trained=datetime.date.today().isoformat(), scikit_learn=sklearn.__version__, settings=GBT,
                  regressor="HistGradientBoostingRegressor", nodes=core.XN.tolist(), reference_state=dict(T0_K=core.T0, P0_bar=core.P0),
                  n_structures=len(L["CO2"]["ids"]), training_set={"train": "training MOFs of the article", "all": "all MOFs of the data set"}[a.training_set], cell_dependence="K(0) and N_max enter per mass of the simulation cell",
                  targets=dict(K="ln K(x_j) - ln K(0), j = 1..13", U="u(x_j) - U_W, j = 0..13", S="ln[sigma^2(N)/N] at x_j, j = 0..13",
                               N="ln(N_max / pore volume of the cell)", W="U_sat - U_W"))
    own = ["ln[K(0)/M]", "ln(N_max/M)", "ln K(0) - ln N_max", "U_W", "U_sat"]
    geo_names = ["PLD", "LCD", "ASA", "void_fraction", "density"]
    for g in core.GASES:
        d = L[g]
        tr = training_mask(d["split"], a.training_set)
        o = models.others(g)
        cross = [f"ln[K(0)/M]_{h}" for h in o] + [f"U_W_{h}" for h in o] + [f"ln(N_max/M)_{h}" for h in o] + [f"U_sat_{h}" for h in o]
        meta = dict(common, gas=g, n_training=int(tr.sum()))
        sets = {}
        # K(x) model
        Z = models.features_kx(lnk0[g], nmax[g], uw[g], cm, us[g])
        dom, ref = domain(models.domain_kx(lnk0[g], nmax[g], uw[g], us[g], cm), tr)
        sets["kx"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                           **ensemble(Z[tr], np.log(d["S"][tr]), "S/"), **dom),
                      dict(meta, model="kx", n_inputs=4, domain_reference=ref, features=own))
        # extended K(x) model
        Z = models.features_extended(g, lnk0, nmax, uw, us, geo, cm)
        dom, ref = domain(models.domain_extended(g, lnk0, nmax, uw, us, geo, cm), tr)
        sets["kx_extended"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                                    **ensemble(Z[tr], np.log(d["S"][tr]), "S/"), **dom),
                               dict(meta, model="kx-extended", n_inputs=17, domain_reference=ref, features=own + geo_names + cross))
        # Widom-only model: K(x) regressors on the predicted N_max and U_sat of the three gases
        Z = models.features_widom_only(g, lnk0, ln_n_hat, uw, us_hat, geo, cm)
        mn, mu = first[g]
        sat_names = geo_names + ["ln(pore volume per mass)"] + [f"ln[K(0)/M]_{h}" for h in core.GASES] + [f"U_W_{h}" for h in core.GASES]
        sets["widom_only"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                                   **{"N/" + k: v for k, v in export_sklearn([mn]).items()}, **{"W/" + k: v for k, v in export_sklearn([mu]).items()}),
                              dict(meta, model="widom-only", n_inputs=11, folds=FOLDS, fold_seed=FOLD_SEED,
                                   features=[own[0], "ln(N_max/M), predicted", "ln K(0) - ln N_max, predicted", "U_W", "U_sat, predicted"] + geo_names
                                   + ["ln(pore volume per mass)"] + [c + (", predicted" if c.startswith(("ln(N_max", "U_sat")) else "") for c in cross],
                                   features_saturation=sat_names, features_saturation_energy=sat_names + ["ln(N_max / pore volume), predicted"]))
        for name, (arrays, m) in sets.items():
            f = a.out / f"{name}_{g}.npz"
            np.savez_compressed(f, meta=np.array(json.dumps(m)), **arrays)
            print(f"{f.name}: {f.stat().st_size / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
