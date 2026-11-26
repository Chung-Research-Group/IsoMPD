"""Read the RASPA outputs of the ZIF-20 example archive (data only; nothing in the archive is executed)."""
import re, sys, glob, os
root = sys.argv[1]
def first(pat, s, g=1, flags=0):
    m = re.search(pat, s, flags); return m.group(g).strip() if m else None
rows = []
for inp in sorted(glob.glob(os.path.join(root, "**", "simulation.input"), recursive=True)):
    d = os.path.dirname(inp); out = glob.glob(os.path.join(d, "Output", "System_0", "*.data")); assert len(out) == 1, (d, out)
    s = open(out[0], errors="replace").read(); i = open(inp, errors="replace").read()
    r = {"run": os.path.relpath(d, root)}
    r["version"] = first(r"^RASPA (\S+)", s, flags=re.M); r["T"] = first(r"External temperature: (\S+)", s); r["P"] = first(r"External Pressure: (\S+)", s)
    r["cyc"] = first(r"Number of cycles: (\d+)", s); r["init"] = first(r"Number of initializing cycles: (\d+)", s); r["equil"] = first(r"Number of equilibration cycles: (\d+)", s)
    r["charges_cif"] = first(r"UseChargesFromCIFFile\s+(\S+)", i); r["fug"] = ",".join(re.findall(r"FugacityCoefficient\s+(\S+)", i)); r["cutoff"] = first(r"CutOff VDW : (\S+)", s)
    r["tail"] = "yes" if "TailCorrections are used" in s else "no"; r["shift"] = first(r"All potentials are (\w+)", s); r["ewald"] = first(r"Alpha convergence parameter\s+: (\S+)", s) ; r["kvec"] = first(r"kvec \(x,y,z\)\s+: ([\d ]+)", s)
    r["unitcells"] = first(r"Number of unitcells \[a\]: (\d+)", s), first(r"Number of unitcells \[b\]: (\d+)", s), first(r"Number of unitcells \[c\]: (\d+)", s)
    r["finished"] = "Simulation finished" in s; r["warn"] = len(re.findall(r"WARNING", s)); r["cpu"] = first(r"total time:\s+(\S+)", s) or first(r"Total CPU timings.*?total time:\s+(\S+)", s, flags=re.S)
    r["moves"] = "; ".join(f"{k}={v}" for k, v in re.findall(r"(\w+Probability)\s+(\S+)", i)); r["create"] = ",".join(re.findall(r"CreateNumberOfMolecules\s+(\S+)", i)); r["comps"] = ",".join(re.findall(r"MoleculeName\s+(\S+)", i))
    rows.append((r, s))
for r, s in rows:
    print(r["run"], "| v", r["version"], "| T", r["T"], "P", r["P"], "| cycles", r["init"], "+", r["cyc"], "| cif charges", r["charges_cif"], "| fug", r["fug"] or "-", "| cut", r["cutoff"], "tail", r["tail"], r["shift"], "| ewald", r["ewald"], r["kvec"], "| cells", "x".join(map(str, r["unitcells"])), "| finished", r["finished"], "| warnings", r["warn"], "| create", r["create"] or "-", "|", r["comps"])
    print("     moves:", r["moves"])
