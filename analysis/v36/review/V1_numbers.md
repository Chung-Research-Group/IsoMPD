# V1 Numbers check of main.tex (version 36)

Checked: main.tex (lines 71 to 270, red notes skipped), tables_v14/tab_models.tex, si.tex with si_tables_v14/numbers.tex, the CSV tables in x/v14/c/tables, the five figure scripts and the rendered figures. Read-only; scripts in /tmp/v1chk.

Verdict: no printed number in main.tex disagrees with the CSV of record at the printed precision. Table 1 agrees with the CSVs in every cell. Three items of medium weight are inconsistencies of presentation (F1 to F3); the rest are small.

## Findings, most serious first

| # | Weight | main.tex line | Printed | Value of record | Source | Problem and fix |
|---|---|---|---|---|---|---|
| F1 | medium | 72, 202, Table 1 (GCMC at eight pressures), Figure 2 against Figure 3 | 298 K: 1.9, 1.9, 1.3; range 250 to 350 K: 2.0 to 4.6, 2.0 to 3.6, 1.4 to 3.9 | 298 K: 1.927, 1.929, 1.350 (c_sparse_scan.csv, k = 8, dsl, noise 0.02); 298 K in the range: 2.002, 1.961, 1.351 (c_gcmc_heats.csv, noise) | two CSVs, two noise samples | Each value matches its file, but the 298 K entry lies below the lower end of its own range for the three gases, and Figure 2 (1.9, 1.9, 1.3) and Figure 3 (2.0, 2.0, 1.4) show different values for the same route at 298 K. The same pair is in SI Tables S18 and S19. Use one noise sample for both, or say in note g that the range is from a second noise sample. |
| F2 | medium | 178 and 176 | 178: "9.9, 7.2, 3.9 ..., which is 2.0, 2.3, and 1.4 percentage points above the K(x) model and 8.7, 5.2, and 1.9 below the Langmuir model". 176: "5.0, 4.0, 1.7 ..., which is 2.0, 0.6, and 0.4 percentage points below" | The printed values are median paired differences (c_paired.csv: 1.987, 2.317, 1.411; -8.669, -5.227, -1.921; -1.996, -0.581, -0.419). Differences of the medians: 2.9, 2.5, 1.7; 7.7, 5.1, 2.4; 1.9, 0.7, 0.5 (c_summary.csv) | c_paired.csv, c_summary.csv | "which is" makes the reader subtract the medians printed in the same sentence and in Table 1, which gives other numbers (3.0 against 2.0 for CO2). Write "with median paired differences of", as line 129 does. |
| F3 | medium | 229 | "agree with GCMC within 1.5% for four MOFs" | 1.5% is the median RMSRE per gas over 12 cases (1.47, 1.55, 1.54); maxima 16.3% (CO2, MFU-5), 7.7% (N2, ZIF-9, 298 K), 2.3% (CH4) | c_benchmark_gcmc.csv, first_order | "within" states a bound that does not hold and contradicts line 217 (7% to 16% for MFU-5). Write "with a median RMSRE of 1.5%", as lines 125 and 217 do. |
| F4 | low | 217, SIref sec:interval (S2.4) | "for CO2 in MFU-5, the RMSRE against GCMC is 7% to 16%" | 7.2, 8.6, 16.3 are in Table S5 (Section S3). Section S2.4, Table S4, gives 5.8% against every macrostate and 4.2% against GCMC at 298 K for the same case | c_benchmark_gcmc.csv; si_tables_v14/interval.tex | The cited section does not hold the quoted numbers and shows 4.2% where Table S5 shows 8.6% (benchmark run against data-set run). Cite Table S5 for the numbers and S2.4 for "every macrostate"; explain the two values in the SI. |
| F5 | low | 125, SIref sec:gcmc (S3) | "median RMSRE of 1.5% for each of the three gases" | correct (pooled over 12 cases per gas) | c_benchmark_gcmc.csv | Table S5 prints only the medians per temperature (1.1 to 2.5%; N2 at 298 K, 2.5%); the pooled 1.5% is not in the SI. Add it to Table S5 or to the text of S3. |
| F6 | low | 127 | "close to the median of the test set (7.6%; Langmuir model, 27.3%)" | 7.589 and 27.281 are the values of the example MOF, 2019[La][nan]3[ASR]4 | c_metrics_by_mof.csv | Reads as "the median is 7.6%", against 6.9% at line 129. 7.59 is the median over the 201 MOFs (c_domain_distance.csv); 6.9 is the median over the 172 group means. Reword. |
| F7 | low | 127 | "71% to 74% ... below the Langmuir line, by a median factor of 1.5, 1.4, 1.2" | 70.6, 74.1, 72.1%; factors 1.54, 1.37, 1.21 over all 201 test MOFs; 2.3, 1.6, 1.3 over the MOFs that lie below the line | recomputed from kcurve_nodes.npz (no CSV) | The factors are medians over all test MOFs, not over the 71% to 74%. State which. |
| F8 | low | 168, SIref tab:extfitsens | Henry constants: 11% to 16% against 1% to 3% | 10.6, 10.5, 15.6 and 1.1, 1.7, 2.5 | c_extfitwf_P_params.csv, c_extfitwf_Pb_params.csv | Correct, but these values are in the text of Section S9.2, not in Table S25. |
| F9 | low | 174 | "for N2 it is the more accurate by 0.2 percentage points" (CI excludes zero) | 0.241 (0.026 to 0.500) | c_paired.csv | True; SI Table S8 prints the interval as (0.0, 0.5), so the reader cannot see that it excludes zero. Print two decimals there. |
| F10 | low | 213 | "65,000 to 200,000 MOFs, or 8,000 to 25,000" | 64,526 to 200,167; 8,178 to 25,371 | c_learning_cost.csv | Correct; the main text does not say what the range spans (SI S10.1: the lower numbers are for insertions of 10,000 cycles). |
| F11 | low | 221 | CO2 "rises from 6.3% to 8.0%" (nearest to farthest quartile) | Q1 to Q4: 6.3, 6.8, 8.4, 8.0 | c_domain_distance.csv | Correct for Q1 and Q4; Q3 is above Q4. |
| F12 | low | 176 | "with 100 training MOFs or fewer ... less accurate ... for CO2" | random subsets: 10.8 against 10.6 (50), 10.8 against 9.3 (100), 7.5 against 8.4 (200) | c_learning_cost.csv | True for the random subsets; with farthest-point selection the extended model is also less accurate at 200 (10.4 against 9.5). |

## Results by group

1. Numbers against the CSVs: all agree (Abstract, Introduction, Results, Conclusions, Methods, captions, table notes). Only F1 to F3 need a change of text.
2. Same quantity, same value: agrees everywhere in main.tex and in the SI text where repeated (262; 1,653; 201; 172; 2,064; 6.9, 4.7, 2.2; 17.6, 12.2, 6.4; 9.9, 7.2, 3.9; 5.0, 4.0, 1.7; 7.3, 5.1, 2.5; 10.3, 7.6, 4.1; ranges at 250 to 350 K; costs 8.4, 5.1, 3.8, 0.5, 4.0, 6.6, 10.6; 3% to 8%; cross-validation 7.6, 5.1, 2.4 and 5.6, 4.0, 1.8). Exception: F1.
3. Table 1: all ten rows agree with c_cost.csv (29.160 x k/22 = 3.976, 6.627, 10.604), c_summary.csv, c_temp_range.csv (nine temperatures), c_gcmc_heats.csv (noise), c_sparse_scan.csv, c_widom_noise.csv, c_widom_noise_geow.csv. Exception: F1.
4. Statements of comparison: all true. GCMC with heats against the K(x) model: below it for CO2 and CH4 at the nine temperatures and for N2 at 270, 278, 298, 318 K only. Top 20% contain all of the top 10% for the six quantities (K(x) model); Langmuir 17 of 20, then 19, 20, 20, 20, 20. Within 0.3 points (largest 0.24). 84% to 90% (84.3, 87.2, 89.5). One group in ten (15.2, 13.3, 7.7). Five of 201 (2.49%). Five to nine times (21 to 35 inputs against 4). One-twentieth (0.512/10.604). Ratios 1.7 to 2.1 (1.70, 1.90, 2.12). Wording only: F2, F3.
5. Figures, table, cross-references: Figures 1 to 5, the TOC graphic and Table 1 exist and build without unresolved references; the captions describe what the scripts plot and what the rendered figures show. All 32 SI labels cited resolve, and the SI item matches the citing sentence, except F4, F5, F8 (partly). The references of the SI to the main text (Figures 2 and 3; eqs 1, 3, 4, 6) are correct.

## Values that round near a boundary (pass now; could flip on a rerun)

GCMC at eight pressures, N2: 1.34988 (printed 1.3). Benchmark median, CH4: 1.5494 (1.5). Mean curve, CH4: 7.49989 (7.5). Fitted working capacity 5 to 1 bar, K(x): 11.492 (11). Langmuir bias, CH4: 8.50 (9). Widom-only CI, N2 lower bound: 2.99955 (3.0). K(x) with short insertions, N2: 2.5055 (2.5). "At most 0.5%" (line 252) is 0.517 before rounding.

## Numbers not traceable to a CSV

| Line | Number | Status |
|---|---|---|
| 83 | approximately 2,900 MOFs (database of ref Tu2025) | literature; not checked |
| 213 | 13,512 (ToBaCCo), 137,953 (hMOF) | literature; they match the column names of c_learning_cost.csv only |
| 217 | 304 K, approximately 64 bar (CO2) | literature constants |
| 235 | 8,856 and 2,910 | typed by hand in main.tex and si.tex; consistent with each other and with 5,946 and 846 in the caption of Figure S5; no CSV |
| 239 | 56 (CH4) and 32 (N2) structures without U_sat | SI macros us.CH4.nan and us.N2.nan; no CSV among those listed |
| 127 | 0.2, 3.5, 22, 71% to 74%, 1.5, 1.4, 1.2 | no CSV; reproduced from kcurve_nodes.npz (3.48, 21.9; see F7) |
| 168 | 11% to 16%, 1% to 3% | SI macros wf.P.henry and wf.Pb.henry; reproduced from the params CSVs (F8) |
| 239 to 270 | settings (cycles, 10 A cutoff, 300 iterations, 0.05, 47 and 50 pressures, floor, 10,000 resamples, 278 K) | agree with the SI text and with metrics_c.py; not in CSVs |

## Notes on the files of record (no printed value affected)

- c_cost.csv labels the TMMC cost "measured, 2,095 MOFs"; the value 262.198 is the sum of the means over 2,064 MOFs (si_timing.csv). Table 1, note a, is right; the label is stale.
- c_referee_checks.csv (block B, 18:35) and c_gcmc_heats.csv (18:48) differ in later digits (N2, 278 K, noise: 1.874 against 1.863).
- "Approximately 119,000" (line 248) is the simulated count, 118,524 (si_dataset.csv); the planned count in si_interval_counts.csv is 118,152.
