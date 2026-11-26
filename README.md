# Data delivered by Thong Siah for the IsoMPD article

This branch (`delivered-data`) holds the files that Thong Siah sent for the article "IsoMPD: Predicting Macrostate Probability
Distributions of Gas Adsorption in Metal–Organic Frameworks", as they were received, so that the simulation results behind the
article are kept with the code. It is a backup until the data record is deposited on Zenodo upon publication. The branch has no
common history with `main` and is not meant to be merged.

The folders are named by the date on which the files were received for the analysis (2026). The files are unchanged; only the
prefix that the upload added to the file names was removed. The data derived from these files by the analysis are on the branch
`derived-data`, and the scripts are in the directory `analysis` of the branch `analysis-and-manuscript`.

## Files over 45 MB

Two archives are split into parts of 45 MB, because GitHub does not accept files over 100 MB. Join the parts before use:

```
cat 2026-11-16/data.zip.part-* > data.zip
cat 2026-11-23/Item1_GCMC_20MOFs_3gases_3temperatures.zip.part-* > Item1_GCMC_20MOFs_3gases_3temperatures.zip
sha256sum -c ORIGINAL_FILES.sha256   # checksums of the original, unsplit files (run in a copy where the joined files sit at these paths)
```

`MANIFEST.sha256` lists the checksums of the files as stored in this branch.

## Contents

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

Files from Muhammad Hassan (isotherm-model fits and process evaluation) are not in this branch.
