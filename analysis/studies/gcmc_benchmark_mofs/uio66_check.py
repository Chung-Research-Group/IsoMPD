"""Check the rerun of the GCMC isotherm of N2 in UiO-66 at 298 K against its table and report the settings (data only)."""
import re, sys, glob, os, csv
root = sys.argv[1]; rows = {float(r["pressure_Pa"]): (float(r["absolute_uptake_mol_kg"]), float(r["reported_uncertainty_mol_kg"])) for r in csv.DictReader(open(os.path.join(root, "UiO66_N2_298K_GCMC_corrected.csv")))}
bad, seen, cpu, info = [], set(), 0.0, set()
for d in sorted(glob.glob(os.path.join(root, "raw", "*Pa"))):
    out = glob.glob(os.path.join(d, "Output", "System_0", "*.data")); assert len(out) == 1, d
    s = open(out[0], errors="replace").read(); i = open(os.path.join(d, "simulation.input"), errors="replace").read()
    P = float(re.search(r"External Pressure: (\S+)", s).group(1)); m = re.findall(r"Average loading absolute \[mol/kg framework\]\s+(\S+) \+/-\s+(\S+)", s)[-1]; q, u = float(m[0]), float(m[1])
    seen.add(P); cpu += float(re.findall(r"total time:\s+(\S+)", s)[-1])
    info.add((re.search(r"^RASPA (\S+)", s, re.M).group(1), re.search(r"Compiler: (gcc \S+)", s).group(1), re.search(r"External temperature: (\S+)", s).group(1), re.search(r"Number of cycles: (\d+)", s).group(1), re.search(r"Number of initializing cycles: (\d+)", s).group(1),
              re.search(r"UseChargesFromCIFFile\s+(\S+)", i).group(1), re.search(r"FugacityCoefficient\s+(\S+)", i).group(1), re.search(r"CutOff VDW : (\S+)", s).group(1), "finished" if "Simulation finished" in s else "NOT finished",
              "charges from the structure file" if "charge from structure file" in s else "no structure charges", re.search(r"Framework has net charge: (\S+)", s).group(1), re.search(r"FrameworkName\s+(\S+)", i).group(1)))
    if P not in rows or abs(rows[P][0] - q) > 5e-10 or abs(rows[P][1] - u) > 5e-10: bad.append((P, q, u, rows.get(P)))
print("pressures in the table:", len(rows), "| outputs:", len(seen), "| same set:", seen == set(rows), "| values that differ:", bad)
print("settings (one line per distinct combination):"); [print("  ", x) for x in sorted(info)]
print("hosts:", sorted(set(re.search(r"Hostname:\s+(\S+)", open(f, errors="replace").read()).group(1) for f in glob.glob(os.path.join(root, "raw", "*Pa", "Output", "System_0", "*.data")))), "| CPU core-hours:", round(cpu / 3600, 4))
