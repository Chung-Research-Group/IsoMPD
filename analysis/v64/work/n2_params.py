"""N2 parameters as the RASPA outputs report them: charges of N_n2 and N_com and the LJ parameters of N_n2, in all outputs received on 23 Nov (data only)."""
import re, sys, glob, tarfile, collections
def params(s):
    q = {}
    for name in ("N_n2", "N_com", "C_co2", "O_co2", "CH4_sp3"):
        m = re.search(r"Name %s\s.*\n\s*Charge=(\S+)" % name, s); q[name] = m.group(1) if m else None
    lj = re.search(r"^\s*N_n2\s+-\s+N_n2\s+\[LENNARD_JONES\] p_0/k_B:\s+(\S+) \[K\], p_1:\s+(\S+)", s, re.M)
    return (q["N_n2"], q["N_com"], lj.group(1) if lj else None, lj.group(2) if lj else None, q["C_co2"], q["O_co2"])
C = collections.Counter()
for d, kind in ((sys.argv[1], "ZIF-20 examples"), (sys.argv[2], "UiO-66 rerun")):
    for f in glob.glob(d + "/**/*.data", recursive=True):
        s = open(f, errors="replace").read(); typ = f.split(d)[-1].strip("/").split("/")[0] if kind.startswith("ZIF") else "benchmark_GCMC"; C[(kind, typ, re.search(r"^RASPA (\S+)", s, re.M).group(1)) + params(s)] += 1
with tarfile.open(sys.argv[3], "r:gz") as tf:
    for m in tf:
        if m.isfile() and m.name.endswith(".data"):
            s = tf.extractfile(m).read().decode("utf-8", "replace"); C[("Item 1, GCMC of 20 MOFs", "GCMC", re.search(r"^RASPA (\S+)", s, re.M).group(1)) + params(s)] += 1
print("source | type | version | q(N_n2) | q(N_com) | eps(N_n2) K | sigma(N_n2) A | q(C_co2) | q(O_co2) | outputs")
for k, v in sorted(C.items()): print(" | ".join(str(x) for x in k), "|", v)
