# A4 simulation timings

A4_cpu_hours.csv has the requested columns coreid, gas, stage, core_hours.
All core_hours values come from RASPA's total CPU timing, divided by 3600.
A4_mean_cpu_hours.csv reports the mean and the number of MOFs in each group.
The exact MOF set for each mean is the corresponding gas/stage subset of
A4_cpu_hours.csv.

Stages

- saturation_GCMC_archived and TMMC_archived reproduce the original timing
  sample membership used for the v25 simulation-cost means, including
  structures outside the current released split. The original TMMC sample
  contains some partial macrostate series.
- saturation_GCMC_common_three_gas_set restricts each gas to the same 345
  MOFs. Sum its three gas means for the three-gas saturation cost reported
  in v25. This preserves the original common-set averaging definition.
- TMMC_current_selected uses only represented MOFs in the 2,095-ID split,
  checks every delivered sampled macrostate has a timing, and incorporates
  the supplied missing-state logs. The supplied low-uptake N=0 runs replace
  older N=0 timings in those selected series.
- benchmark_TMMC_full_dN1 sums the full benchmark macrostate series.
- benchmark_TMMC_planned_dN4 sums only the sampled states recorded for that
  method in validation_comparisons.json. These are subsets of the full series.
- benchmark_GCMC_278K, _298K, and _318K each sum 22 pressure points.

Benchmark TMMC selection follows validation_comparisons.json provenance.
The calculation/ series is selected inside the ZIF-9 and MFU-5 archives.
The additional UiO-66 and ZIF-20 folders and the dedicated N2 folders are
selected where named by provenance. Other dN folders are excluded from
these sums. Stages are alternative cost definitions and must not be
added together.

A4_v25_mean_reconciliation.csv retains the original elapsed-time means
and compares them to measured CPU means over the same archived MOF sets.
The original v25 figures used start/end elapsed durations of single-core
runs as core-hour estimates. The new CPU means therefore differ.
Use the measured CPU means and clearly state the sample when updating
the cost tables. The current selected sample also changes the membership
and repairs incomplete series, so its means are reported separately.

Files labelled INTERNAL contain machine-specific paths and remain for
local verification. Send A4_cpu_hours.csv, A4_mean_cpu_hours.csv,
A4_v25_mean_reconciliation.csv and this README.
