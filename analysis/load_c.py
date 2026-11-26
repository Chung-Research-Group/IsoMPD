"""Loaders for the raw data: sampled macrostates (delivery of 18 Nov), Widom K_H and energies, energy variances and timings (20 Nov)."""
import csv, collections, numpy as np
from pathlib import Path
RAW = Path("/home/claude/thong_1118/x/professor_first_delivery/data")
NEW = Path("/home/claude/thong_1120/x/followup_data_delivery")
GASES = ("CO2", "CH4", "N2"); P0_PA = 1.0e4
# structures with Br, removed from the data set (the force field file has no entry for Br; RASPA used the parameters of B)
BRX = set(open("/home/claude/repo_v48/data/metadata/excluded_Br_structures.txt").read().split())
DROPPED = []
def sampled(gas):
    var = {(r["coreid"], int(r["N"])): float(r["energy_variance_K2"]) for r in csv.DictReader(open(NEW / f"A5_database_energy_fluctuations/{gas}_energy_fluctuations.csv"))}
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(RAW / f"{gas}_sampled_macrostates.csv")):
        if r["coreid"] in BRX: continue
        if int(r["N"]) > 0 and float(r["P_down"]) == 0.0:
            DROPPED.append((gas, r["coreid"], int(r["N"]), var[(r["coreid"], int(r["N"]))])); continue   # N = 0 runs filed under a wrong macrostate
        d[r["coreid"]].append((int(r["N"]), float(r["P_up"]), float(r["P_down"]), float(r["mean_energy_K"]), var[(r["coreid"], int(r["N"]))]))
    out = {}
    for k, v in d.items():
        a = np.array(sorted(v)); out[k] = dict(N=a[:, 0].astype(int), pu=a[:, 1], pd=a[:, 2], e=a[:, 3], var=a[:, 4])
    return out
def widom(gas):
    return {r["coreid"]: dict(KH=float(r["K_H_mol_kg_Pa"]), err=float(r["error_mol_kg_Pa"]), cpu=float(r["cpu_seconds"]), cycles=int(r["cycles"]), U=float(r["widom_energy_K"]))
            for r in csv.DictReader(open(NEW / f"A1_widom_results/widom_KH_298K_{gas}.csv")) if r["coreid"] not in BRX}
def timings():
    t = collections.defaultdict(dict)
    for r in csv.DictReader(open(NEW / "A4_timings/A4_cpu_hours.csv")):
        if r["coreid"] not in BRX: t[(r["gas"], r["stage"])][r["coreid"]] = float(r["core_hours"])
    return t
def meta(D):
    return {r["coreid"]: r for r in csv.DictReader((Path(D) / "metadata/MOF_metadata.txt").open(), delimiter="\t")}
def cell_mass(row):
    return float(row["unit_cell_molar_mass_g_mol"]) * int(row["uc_x"]) * int(row["uc_y"]) * int(row["uc_z"]) / 1000.0     # kg per mol of simulation cells
