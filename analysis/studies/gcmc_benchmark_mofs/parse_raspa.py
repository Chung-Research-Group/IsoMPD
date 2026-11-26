"""Reads the RASPA 2 outputs of the corrected GCMC runs (ZIF-9, N2, 298 K): version, cycles, largest framework charge, pressure, and the average absolute loading in mol/kg with its error.
Compares them with the table of the student. Usage: parse_raspa.py RAW_DIR TABLE.csv"""
import sys, re, glob, csv, os
raw, table = sys.argv[1], sys.argv[2]; rows = []
for d in sorted(glob.glob(os.path.join(raw, "*"))):
    f = glob.glob(os.path.join(d, "Output", "System_0", "*.dat*")); assert len(f) == 1, d; t = open(f[0], errors="replace").read()
    ver = re.search(r"RASPA\s+([0-9.]+)", t); ver = ver.group(1) if ver else "?"
    P = float(re.search(r"External Pressure:\s*([0-9.eE+-]+)", t).group(1))
    T = float(re.search(r"External temperature:\s*([0-9.eE+-]+)", t).group(1))
    ncyc = re.search(r"Number of cycles:\s*(\d+)", t); nini = re.search(r"Number of initializing cycles:\s*(\d+)", t)
    ch = [float(x) for x in re.findall(r"Atom:\s+\d+\s+Name:\s+\S+\s+Framework.*?Charge:\s*([-0-9.]+)", t)]
    if not ch: ch = [float(x) for x in re.findall(r"charge:\s*([-0-9.]+)", t, flags=re.I)]
    net = re.search(r"Framework net charge\s*:?\s*([-0-9.eE+]+)", t)
    m = re.findall(r"Average loading absolute \[mol/kg framework\]\s+([-0-9.eE+]+)\s+\+/-\s+([-0-9.eE+]+)", t); fin = "Simulation finished" in t
    use = re.search(r"UseChargesFromCIFFile\s+(\w+)", open(os.path.join(d, "simulation.input")).read()); 
    rows.append(dict(dir=os.path.basename(d), version=ver, P=P, T=T, cycles=ncyc.group(1) if ncyc else "?", init=nini.group(1) if nini else "?", max_abs_charge=max((abs(c) for c in ch), default=float("nan")), q=float(m[-1][0]) if m else float("nan"), dq=float(m[-1][1]) if m else float("nan"), finished=fin, cif_charges=use.group(1) if use else "?"))
rows.sort(key=lambda r: r["P"]); tab = {float(r["pressure_Pa"]): r for r in csv.DictReader(open(table))}
dev = max(abs(r["q"] - float(tab[r["P"]]["absolute_uptake_mol_kg"])) / max(abs(r["q"]), 1e-30) for r in rows); deve = max(abs(r["dq"] - float(tab[r["P"]]["reported_uncertainty_mol_kg"])) for r in rows)
print("runs", len(rows), "| versions", sorted({r["version"] for r in rows}), "| T", sorted({r["T"] for r in rows}), "| cycles", sorted({r["cycles"] for r in rows}), "init", sorted({r["init"] for r in rows}), "| finished", all(r["finished"] for r in rows), "| UseChargesFromCIFFile", sorted({r["cif_charges"] for r in rows}))
print("largest |framework charge| read:", max(r["max_abs_charge"] for r in rows), "| largest relative difference of the loading to the table: %.2e | of the error: %.2e" % (dev, deve))
print("pressures (Pa):", [r["P"] for r in rows][:4], "...", rows[-1]["P"], "| loading at 1 bar: %.4f +/- %.4f mol/kg" % next((r["q"], r["dq"]) for r in rows if r["P"] == 1e5))
