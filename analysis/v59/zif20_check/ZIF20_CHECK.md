# Check of the ZIF-20 example files (23 Nov 2026)

Source: `ZIF20_simulation_examples.zip` (29 run folders for 2007[Zn][lta]3[ASR]1; each has `simulation.input` and one RASPA output).
Scripts: `zif20_probe.py` (settings), `zif20_compare.py` (values against the data set), `zif20_speed.py` (CPU time by host and build), `zif20_ff.py` (force-field tables).

## Agreement with the manuscript

| Item | Files | Manuscript | Result |
| --- | --- | --- | --- |
| LJ cutoff 10 A, unshifted, tail corrections, Lorentz-Berthelot | all 29 | Methods, SI S1.1 | agrees |
| Ewald, relative precision 1e-6 (alpha 0.265, k 9 9 9), charges from the CIF | all 29 | SI S1.1 | agrees |
| Framework LJ parameters (Zn, N, C, H from DREIDING) | output list | SI Table S2 | 100 of 101 elements agree; lawrencium has the label Lw in the force-field file |
| CO2, N2 (-0.4048 e, +0.8096 e), CH4 (158.5 K, 3.72 A) | outputs | SI Table S1 | agrees |
| Fugacity coefficient 1.0 | all GCMC and TMMC inputs | Methods | agrees |
| Saturation: 273 K, 100 bar, 10,000 + 20,000 cycles | 3 runs | Methods | agrees |
| N_max = floor(1.1 N_sat): 163, 122, 92 (N_sat 149.06, 111.70, 83.65) | saturation outputs | Methods | agrees; highest sampled N 160, 120, 92 |
| Widom: 298 K, 100,000 cycles, no initialization; N2 and CH4 in one run | 2 runs | SI S1.2 | agrees |
| TMMC: 298 K, 0.1 bar, 100,000 + 100,000 cycles, four moves with equal probability, 10 trial positions | 6 runs | Methods, SI S1.3 | agrees |
| Benchmark GCMC: 10,000 + 20,000 cycles; version 2.0.47 at 298 K, 2.0.50 at 278 and 318 K | 18 runs | SI S1.3 | agrees |
| Charges from the CIF in the benchmark runs | 18 inputs | (problem found earlier for UiO-66 and ZIF-9) | "yes" in all 18 |

## Agreement with the data set

- ln K(0) of the data set equals ln(beta P0 V W) with the Widom Rosenbluth weights of the outputs (2.8993, 1.8895, -0.4374).
- U_W of the data set equals the Widom energies of the outputs to all digits (-3449.01, -2829.62, -1862.32 K).
- U_sat of the data set equals (framework-adsorbate + adsorbate-adsorbate energy)/N of the saturation outputs (-2862.32, -1782.88, -1346.92 K). The tail correction is not part of it.
- The macrostate energy of the data set at the highest sampled N equals the total energy of the TMMC output minus the total energy at N = 0 (-23,679.42 K, a tail-correction constant of the framework): -473,857.5, -227,191.2, -127,414.0 K.
- The 18 benchmark loadings equal the values used in the comparison with the MPDs.

## Findings that were not in the manuscript

1. Definition of U_sat (no tail correction) and of the macrostate energy (total energy relative to the empty framework, with the tail corrections of the adsorbate). Added to SI S1.3 and S2.
2. Two builds: the TMMC code (reports 2.0.47, gcc 15.1) and RASPA 2.0.50 (gcc 8.5). The benchmark runs at 298 K used the installation of the TMMC code. Added to SI S1.3.
3. CPU times come from nodes of different speed. Same build, loadings within 2%: SG03, SG03, SG02 needed 1.30, 1.30, and 1.22 times the CPU time of SG12, SG13, SG14 (CO2, N2, CH4; benchmark at 278 K and 100 bar against the saturation run). In this example the saturation runs and the 298 K benchmark runs ran on SG12 to SG14, and all other runs on SG01 to SG10. Added to SI S9 and to the Cost section, with note Z1.

## Not checked (not in the archive)

- Ghost-trial probabilities and energy variances (the probability files are not included).
- Node hardware and the nodes used for the other 2,063 structures.
- Whether the supercells of structures with cell widths between 20 and 24 A satisfy the charge-charge cutoff of 12 A (ZIF-20 has 26.25 A and one cell).
