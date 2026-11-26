"""Compare the framework Lennard-Jones parameters of SI Table S2 and the adsorbate parameters of Table S1 with the force field that a RASPA output of the archive lists (data only)."""
import re, sys
out = open(sys.argv[1], errors="replace").read(); tab = open(sys.argv[2]).read(); ff = open(sys.argv[3]).read()
self_ = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r"^\s*(\S+)\s+-\s+(?=\1\s)\S+\s+\[LENNARD_JONES\] p_0/k_B:\s+(\S+) \[K\], p_1:\s+(\S+) \[A\]", out, re.M)}
bad, n = [], 0
for el, e, s in re.findall(r"([A-Z][a-z]?)(?:\\tn\{b\})?\s*&\s*([\d.]+)\s*&\s*([\d.]+)", tab):
    key = el + "_" if el + "_" in self_ else el; n += 1
    if key not in self_: bad.append((el, "not in the output")); continue
    if abs(self_[key][0] - float(e)) > 0.006 or abs(self_[key][1] - float(s)) > 0.006: bad.append((el, e, s, self_[key]))
print("elements in SI Table S2:", n, "| self-interactions in the output:", len(self_), "| mismatches:", bad)
for k in ("C_co2", "O_co2", "N_n2", "N_com", "CH4_sp3"): print(k, self_.get(k))
print(" ".join(ff.split())[:700])
