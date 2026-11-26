"""Read every RASPA output of the Item 1 archive from the tar.gz without unpacking it (data only) and compare with the student's table.
Writes item1_scan.csv: one row per output with the loading, its uncertainty, the settings, the CPU time, and the enthalpy of adsorption."""
import tarfile, re, sys, csv, io
tgz, table, out = sys.argv[1:4]
T = {}
for r in csv.DictReader(open(table)): T[(r["coreid"], r["gas"], float(r["temperature_K"]), round(float(r["pressure_Pa"]), 3))] = r
rows, inputs, n = [], {}, 0
f = lambda pat, s, g=1: (re.search(pat, s).group(g) if re.search(pat, s) else "")
with tarfile.open(tgz, "r:gz") as tf:
    for m in tf:
        if not m.isfile(): continue
        name = m.name
        if name.endswith("simulation.input"):
            s = tf.extractfile(m).read().decode("utf-8", "replace"); inputs[name.rsplit("/", 1)[0]] = (f(r"UseChargesFromCIFFile\s+(\S+)", s), f(r"FugacityCoefficient\s+(\S+)", s), f(r"CutOffVDW\s+(\S+)", s), f(r"MoleculeName\s+(\S+)", s), f(r"Forcefield\s+(\S+)", s)); continue
        if not (name.endswith(".data") and "/Output/System_0/" in name): continue
        s = tf.extractfile(m).read().decode("utf-8", "replace"); n += 1
        lm = re.findall(r"Average loading absolute \[molecules/unit cell\]\s+(\S+) \+/-\s+(\S+)", s); lk = re.findall(r"Average loading absolute \[mol/kg framework\]\s+(\S+) \+/-\s+(\S+)", s)
        uc = [int(f(r"Number of unitcells \[%s\]: (\d+)" % a, s) or 0) for a in "abc"]
        hm = re.search(r"Enthalpy of adsorption:\s*\n=+\n(?:.*\n)*?\s*-+\n\s*(-?\d+\.\d+)\s+\+/-\s+(\S+)\s+\[K\]", s)
        rows.append(dict(path=name, mof=f(r"FrameworkName\s*:?\s*(\S+)", s) or name.split("/")[-5], T=f(r"External temperature: (\S+)", s), P=f(r"External Pressure: (\S+)", s), mol_uc=lm[-1][0] if lm else "", mol_uc_err=lm[-1][1] if lm else "", molkg=lk[-1][0] if lk else "", molkg_err=lk[-1][1] if lk else "",
                         ucx=uc[0], ucy=uc[1], ucz=uc[2], version=f(r"^RASPA (\S+)", s) or f(r"RASPA (\d\.\d\.\d+)", s), gcc=f(r"Compiler: (gcc \S+)", s), host=f(r"Hostname:\s+(\S+)", s), cycles=f(r"Number of cycles: (\d+)", s), init=f(r"Number of initializing cycles: (\d+)", s),
                         cpu=(re.findall(r"total time:\s+(\S+)", s) or [""])[-1], finished=int("Simulation finished" in s), dH_K=hm.group(1) if hm else "", dH_err_K=hm.group(2) if hm else "", cutoff=f(r"CutOff VDW : (\S+)", s), tail=int("TailCorrections are used" in s), charges=int("charge from structure file" in s)))
print("outputs read:", n, "| input files read:", len(inputs))
csv.DictWriter(open(out, "w", newline=""), fieldnames=list(rows[0].keys())).writeheader() or None
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
# comparison with the table
bad, seen = [], set()
for r in rows:
    parts = r["path"].split("/"); i = parts.index("Output"); mof, gas = parts[i - 4], parts[i - 3]; gas = {"methane": "CH4"}.get(gas, gas); key = (mof, gas, float(r["T"]), round(float(r["P"]), 3)); seen.add(key); t = T.get(key)
    if t is None: bad.append((key, "not in the table")); continue
    cells = r["ucx"] * r["ucy"] * r["ucz"]
    if abs(float(t["mean_loading_mol_kg"]) - float(r["molkg"])) > 5e-10 or abs(float(t["error_mol_kg"]) - float(r["molkg_err"])) > 5e-10 or abs(float(t["mean_loading_molecules_simulation_cell"]) - float(r["mol_uc"]) * cells) > 1e-6 * max(1, float(r["mol_uc"]) * cells): bad.append((key, t["mean_loading_mol_kg"], r["molkg"], t["mean_loading_molecules_simulation_cell"], r["mol_uc"], cells))
print("rows of the table:", len(T), "| outputs matched:", len(seen & set(T)), "| differences:", len(bad), bad[:3])
from collections import Counter
print("settings:", Counter((r["version"], r["gcc"], r["cycles"], r["init"], r["cutoff"], r["tail"], r["charges"], r["finished"]) for r in rows).most_common(4))
print("inputs:", Counter(inputs.values()).most_common(6)); print("hosts:", sorted(Counter(r["host"] for r in rows).items())); print("temperatures:", sorted(Counter(r["T"] for r in rows).items()), "| enthalpy found in", sum(1 for r in rows if r["dH_K"]), "outputs | CPU core-hours:", round(sum(float(r["cpu"]) for r in rows) / 3600, 3))
