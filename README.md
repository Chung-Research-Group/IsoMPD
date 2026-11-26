# Derived data of the IsoMPD article

This branch (`derived-data`) holds the data that were derived from the simulation results of the article "IsoMPD: Predicting
Macrostate Probability Distributions of Gas Adsorption in Metal–Organic Frameworks" (Siah, Hassan, and Chung) and on which the
numbers of the article rest. It is a backup until the data record is deposited on Zenodo upon publication. The branch has no
common history with `main` and is not meant to be merged.

The simulations themselves (TMMC transition probabilities and macrostate energies, Widom insertions of 100,000 and 10,000 cycles,
saturation simulations, GCMC benchmarks and the GCMC isotherms of 20 test MOFs, CPU times) were run and delivered by the students.
They are not in this branch. The files below are those that differ from that delivery or are new: they were written by the
analysis scripts in the directory `analysis` of the branch `main`. Files of the data tree that are identical to
the delivery are not repeated here.

`MANIFEST.sha256` lists the SHA-256 checksum of every file.

## data/ (data tree of the models; paths as in the data tree that `training/train.py` reads)

| Path | Content |
| --- | --- |
| `ml_package/data/<gas>/mpd_values.npz` | Reference MPDs: `lnpi` (2,064 MOFs x 206 macrostates, ln of the MPD at 298 K and 0.1 bar), `n_axis`. Reassembled from the delivered transition probabilities with K(0) from the Widom insertions of 100,000 cycles (recipe in `analysis/reassemble_c.py`) |
| `ml_package/data/<gas>/mpd_masks.npz` | `valid_mask`: macrostates 0 to N_max of each MOF |
| `ml_package/data/<gas>/feature_values.npz`, `mof_ids.csv`, `splits.json` | Inputs and split of the 2,064 MOFs (structures with bromine removed) |
| `ml_package/data/reweighting_energy_<gas>.npz` | Mean potential energy of each macrostate (`energy_K`, K), interpolated linearly in N |
| `ml_package/data/reweighting_variance_<gas>.npz` | Variance of the potential energy of each macrostate (`variance_K2`, K^2), for the second-order form |
| `ml_package/data/saturation_energy_<gas>.npz` | Saturation simulations: `usat_K` (energy per molecule, K), `N_avg`, energy terms and errors |
| `ml_package/data/widom_<gas>.npz` | Widom insertions: `lnK0`, `energy_K`, `rel_err` from the short insertions (10,000 cycles; inputs of all models) and `lnK0_100k`, `energy_K_100k`, `rel_err_100k` from the long insertions (100,000 cycles; K(0) of the reference MPDs); `cpu_h` of the long insertions |
| `ml_package/data/mof_manifest.csv`, `parent_groups_and_splits.csv` | MOF list; clusters of related structures (`parent_group_id`) and split (train, val, test, unused) |
| `metadata/split_assignment.csv` | Cluster (`group_id`) and split of each MOF; `parent_group_v47` is the earlier grouping |
| `metadata/excluded_Br_structures.txt`, `BR_EXCLUSION.json` | The 31 structures with bromine that were removed |
| `REASSEMBLY_LOG.json` | Log of the reassembly of the MPDs |
| `metadata/MOF_metadata.txt`, `coverage/coverage_membership.csv`, `process/membership.csv`, `selection/embedding_features.npz` | Metadata and memberships rewritten for the 2,064 MOFs |

## predictions/

| Path | Content |
| --- | --- |
| `routes_<gas>.pkl.gz` | Predictions for the 206 test MOFs by route (`kn3` K(x) model, `kn3_nousat`, `kn2`, `kn3_geow` Widom-only model, `langmuir`, descriptor baselines `all`, `all_kh`, `nn_kh`, `nearest`, and others), with the inputs (`k0`, `uw`, `us`, `Nmax`, ...) and the reference of each MOF. Python pickle (gzip), protocol 4; the regressor objects were removed (the models of record are the files of `src/isompd/data/models` on `main`) |
| `routes_ext.pkl.gz`, `routes_ext_nousat.pkl.gz` | The same for the extended K(x) model, by gas |
| `sat_pred.pkl.gz` | Inputs and predictions of the first stage of the Widom-only model (N_max and U_sat) |
| `kcurve_nodes.npz` | ln K at the 14 nodes for all 2,064 MOFs: reference (`<gas>|true`) and descriptor baselines |

Per-structure errors of the cross-validation and the CSV tables of the article are in `analysis/ext_cv` and `analysis/tables` of the
branch `main`.

## process/

| Path | Content |
| --- | --- |
| `IsoData_v48.zip` | Isotherm tables at 278, 298, and 318 K for the 50 MOFs of the process evaluation (reference MPDs, K(x) model, extended K(x) model, Widom-only model), as sent to the students on 23 Nov 2026. These models used the inputs from the Widom insertions of 100,000 cycles |
| `n2_fit_check/` | Check of the isotherm-model fits of N2 for the process simulation (25 and 26 Nov 2026): IAST anchor points (`IAST_N2_anchor_points.csv`) and the MOF selections of the check |

## Not included

Raw simulation outputs; copies of the delivered data that were not changed; the stored regressor objects; older prediction files
(before the removal of the bromine structures and before version 36); outputs of the network baselines, which are no longer part of
the article.

## License

CC BY 4.0, copyright 2026 Chung Research Group. See LICENSE. The code of IsoMPD (branch `main`) is under the MIT license.
