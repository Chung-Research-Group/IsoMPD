# Data delivered by the students for the IsoMPD article

This branch (`delivered-data`) holds the files that Thong Siah and Muhammad Hassan sent for the article "IsoMPD: Predicting
Macrostate Probability Distributions of Gas Adsorption in Metal–Organic Frameworks", as they were received, so that the
simulation results and the process evaluation behind the article are kept with the code. It is a backup until the data record
is deposited on Zenodo upon publication. The branch has no common history with `main` and is not meant to be merged.

The files are in one folder per sender (`thong_siah/`, `muhammad_hassan/`) and one subfolder per date on which they were
received for the analysis (2026). They are unchanged; only the prefix that the upload added to the file names was removed. The
data derived from these files by the analysis are on the branch `derived-data`, and the scripts are in the directory `analysis`
of the branch `analysis-and-manuscript`.

## Files over 45 MB

Four archives are split into parts of 45 MB, because GitHub does not accept files over 100 MB. Join the parts before use, for
example:

```
cat thong_siah/2026-11-16/data.zip.part-* > thong_siah/2026-11-16/data.zip
```

`ORIGINAL_FILES.sha256` gives the checksums of the original, unsplit files (`sha256sum -c ORIGINAL_FILES.sha256` after the parts
are joined in place). `MANIFEST.sha256` lists the checksums of the files as stored in this branch.

## thong_siah/ (simulations)

| Folder | File | Content |
| --- | --- | --- |
| 2026-11-16 | `261113_Siah_Manuscript.docx`, `261113_Siah_SupportingInformation.docx` | First draft of the manuscript and the SI (13 Nov 2026) |
| 2026-11-16 | `data.zip` (two parts) | Released data tree: MPDs from TMMC (transition probabilities and ln Pi of 2,095 MOFs for three gases), macrostate energies, Widom and saturation data, metadata, split, GCMC validation, process data, and earlier analyses |
| 2026-11-16 | `MPD_MLprediction-main.zip` | Code repository of the first analysis (scripts, historical ML code, data manifest) |
| 2026-11-18 | `261118_WIdom_results_CO2.zip` | First delivery to the PI: Widom insertions of CO2 (100,000 cycles) for 2,095 MOFs, inputs and scripts |
| 2026-11-19 | `short/short_answers.md`, `a4/` | Answers to the first questions; CPU hours per MOF and their reconciliation (A4) |
| 2026-11-20 | `followup_data_delivery.zip` | Widom insertions of the three gases (A1), timings (A4), energy fluctuations of the database runs (A5) |
| 2026-11-22 | `saturation_energies_and_Br_outputs.zip` | Energies per molecule of the saturation simulations for the three gases; logs of the check of the bromine parameters |
| 2026-11-22 | `affected_structures.csv` | The 31 structures with bromine |
| 2026-11-23 | `M4_SI1_SI3_SI5.zip` | Responses to notes M4, SI1, SI3, and SI5; GCMC of N2 in ZIF-9 at 298 K rerun with framework charges (raw outputs); CIF files |
| 2026-11-23 | `MPD_manuscript_v34_annotated.pdf` | Version 34 of the manuscript with comments of the student |
| 2026-11-23 | `ZIF20_simulation_examples.zip` | Example inputs and outputs for ZIF-20: TMMC (NVT+W), Widom insertions |
| 2026-11-23 | `SI1_UiO66_N2_298K_GCMC_rerun.zip` | GCMC of N2 in UiO-66 at 298 K rerun with framework charges (raw outputs) |
| 2026-11-23 | `Item1_GCMC_20MOFs_3gases_3temperatures.zip` (four parts) | GCMC of 20 test MOFs, three gases, 250, 298, and 350 K, eight pressures: results table and the 1,440 raw outputs (tar.gz) |
| 2026-11-23 | `Item3_Widom_206MOFs_3gases_298K_10000cycles.zip` | Widom insertions of 10,000 cycles for the 206 test MOFs |
| 2026-11-25 | `widom_10000cycles_2064.zip` | Widom insertions of 10,000 cycles (three gases in one run) for the 2,064 MOFs, with core hours |
| 2026-11-25 | `CPU_timing_delivery.zip` | CPU times of 131,698 runs, node hardware, excluded states |

## muhammad_hassan/ (isotherm-model fits and process evaluation)

| Folder | File | Content |
| --- | --- | --- |
| 2026-11-20 | `isotherm_fit_opt.m`, `Isotherm_Fitting_Wrapper.zip` | MATLAB code of the isotherm-model fits: single-site and dual-site Langmuir forms, bounds, initial guesses; wrapper scripts for CO2 and N2 at one or several temperatures |
| 2026-11-23 | `IsothermFittingResults_v48.zip` (two parts) | Fits (.mat) of the isotherm tables IsoData_v48 for the 50 MOFs of the process evaluation: reference MPDs, K(x) model, extended K(x) model, Widom-only model; CO2 and N2 |
| 2026-11-23 | `ParetoPointPVSAEvaluation_Kx.csv`, `ParetoPointPVSAEvaluation_Kx_extended.csv` | Purity, recovery, and cost of the PVSA cycle at the operating points of the reference Pareto fronts, with the fits of the K(x) and the extended K(x) model |
| 2026-11-24 | `ParetoPointPVSAEvaluation_reference.csv`, `ModelvsReferenceComparisonSummary.csv`, `ModelvsReferenceComparisonDifferences.csv` | The same with the fits of the reference MPDs; differences between the model fits and the reference fits and their summary |
| 2026-11-25 | `N2FitsUpdated.zip` (two parts) | First refit of N2 |
| 2026-11-25 | `CO2_N2_Updated_Fits_Log_Residual.zip` | Refit of CO2 and N2 with residuals of the logarithm of the loading |
| 2026-11-26 | `N2_Updated_Fits_20261126.zip` | Refit of N2 with the mixture term from IAST; with the CO2 fits of 25 Nov these are the fits of the non-isothermal optimization started on 26 Nov |
