"""Train the IsoMPD models from the reference data and export them to the array format of the package.

usage: python training/train.py --data-root DATA --out src/isompd/data/models

DATA is the root of the data record of the article (reference MPDs, macrostate energies and variances,
Widom results, saturation energies, descriptors, and the data split). Needs scikit-learn; the package
itself does not.

For each gas (CO2, CH4, N2) three files are written:

    kx_<gas>.npz            K(x) model, 4 inputs
    kx_extended_<gas>.npz   extended K(x) model, 18 inputs
    kx_geometry_<gas>.npz   Widom-only route, 8 inputs (N_max predicted from the geometry)

Targets (one gradient-boosted tree ensemble per node, settings fixed in advance and not tuned):
    K   ln K(x_j) - ln K(0) at the 13 fractional loadings x_j above zero
    U   u(x_j) - U_W at the 14 fractional loadings, u = [eps(N) - eps(0)] / N
    S   ln[sigma^2(N) / N] at the 14 fractional loadings (second-order temperature term)
    N   ln N_max (kx_geometry only)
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


def fit(Z, y):
    return HistGradientBoostingRegressor(**GBT).fit(Z, y)


def load(D):
    """Reference data of the three gases, in the order of the structures of the record."""
    meta = {r["coreid"]: r for r in csv.DictReader((D / "metadata/MOF_metadata.txt").open(), delimiter="\t")}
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
        L[g] = dict(ids=ids, split=split, n=n, n_max=(n - 1).astype(float), lnk0=W["lnK0"].astype(float), u_widom=W["energy_K"].astype(float),
                    u_sat=S["usat_K"].astype(float), cell_mass=cm, geometry=X[:, [names.index(k) for k in GEO_COLUMNS]],
                    K=np.array([core.lnk_nodes(lnpi[i, :n[i]]) for i in range(len(ids))]),
                    U=np.array([core.energy_nodes(en[i, :n[i]]) for i in range(len(ids))]),
                    S=np.array([core.variance_nodes(var[i, :n[i]]) for i in range(len(ids))]))
        assert np.allclose(L[g]["K"][:, 0], L[g]["lnk0"], atol=1e-9), "the first step of the MPDs must be the Widom K(0)"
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    L = load(a.data_root)
    lnk0 = {g: L[g]["lnk0"] for g in core.GASES}
    nmax = {g: L[g]["n_max"] for g in core.GASES}
    uw = {g: L[g]["u_widom"] for g in core.GASES}
    us = {g: L[g]["u_sat"] for g in core.GASES}
    common = dict(package="isompd", trained=datetime.date.today().isoformat(), scikit_learn=sklearn.__version__, settings=GBT,
                  regressor="HistGradientBoostingRegressor", nodes=core.XN.tolist(), reference_state=dict(T0_K=core.T0, P0_bar=core.P0),
                  n_structures=len(L["CO2"]["ids"]), targets=dict(K="ln K(x_j) - ln K(0), j = 1..13", U="u(x_j) - U_W, j = 0..13",
                                                                   S="ln[sigma^2(N)/N] at x_j, j = 0..13", N="ln N_max"))
    for g in core.GASES:
        d = L[g]
        tr = d["split"] == "train"
        geo, cm = d["geometry"], d["cell_mass"]
        o = models.others(g)
        meta = dict(common, gas=g, n_training=int(tr.sum()))
        sets = {}
        # K(x) model
        Z = models.features_kx(lnk0[g], nmax[g], uw[g], us[g])
        dom, ref = domain(models.domain_kx(lnk0[g], nmax[g], uw[g], us[g]), tr)
        sets["kx"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                           **ensemble(Z[tr], np.log(d["S"][tr]), "S/"), **dom),
                      dict(meta, model="kx", n_inputs=4, domain_reference=ref,
                           features=["lnK0", "ln_Nmax", "lnK0 - ln_Nmax", "U_W", "U_sat"]))
        # extended K(x) model
        Z = models.features_extended(g, lnk0, nmax, uw, us, geo, cm)
        dom, ref = domain(models.domain_extended(g, lnk0, nmax, uw, us, geo, cm), tr)
        sets["kx_extended"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                                    **ensemble(Z[tr], np.log(d["S"][tr]), "S/"), **dom),
                               dict(meta, model="kx-extended", n_inputs=18, domain_reference=ref,
                                    features=["lnK0", "ln_Nmax", "lnK0 - ln_Nmax", "U_W", "U_sat", "PLD", "LCD", "ASA", "void_fraction", "density", "ln_cell_mass"]
                                    + [f"lnK0_{h}" for h in o] + [f"U_W_{h}" for h in o] + [f"ln_Nmax_{h}" for h in o] + [f"U_sat_{h}" for h in o]))
        # Widom-only route: K(x) regressors without U_sat, N_max from the geometry and the Widom results
        Z = models.features_kx(lnk0[g], nmax[g], uw[g])
        Zn = models.features_nmax(geo, cm, lnk0[g], uw[g])
        sets["kx_geometry"] = (dict(**ensemble(Z[tr], d["K"][tr, 1:] - lnk0[g][tr, None], "K/"), **ensemble(Z[tr], d["U"][tr] - uw[g][tr, None], "U/"),
                                    **ensemble(Zn[tr], np.log(nmax[g][tr])[:, None], "N/")),
                               dict(meta, model="kx-geometry", n_inputs=8, features=["lnK0", "ln_Nmax", "lnK0 - ln_Nmax", "U_W"],
                                    features_nmax=["PLD", "LCD", "ASA", "void_fraction", "density", "ln_cell_mass", "lnK0", "U_W"]))
        for name, (arrays, m) in sets.items():
            f = a.out / f"{name}_{g}.npz"
            np.savez_compressed(f, meta=np.array(json.dumps(m)), **arrays)
            print(f"{f.name}: {f.stat().st_size / 1e6:.2f} MB", flush=True)


if __name__ == "__main__":
    main()
