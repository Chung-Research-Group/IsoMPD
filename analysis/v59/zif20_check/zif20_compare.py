"""Compare the values in the ZIF-20 example outputs with the values of the data set used in the manuscript."""
import re, sys, glob, os, json
import numpy as np
sys.path.insert(0, "/home/claude/paper/scripts"); sys.path.insert(0, "/home/claude/x/v14/c")
import routes as R
root = sys.argv[1]; cid = "2007[Zn][lta]3[ASR]1"
def out(rel): 
    f = glob.glob(os.path.join(root, rel, "Output", "System_0", "*.data")); assert len(f) == 1; return open(f[0], errors="replace").read()
def last(pat, s): 
    m = re.findall(pat, s); return m[-1] if m else None
b = {g: R.build(g) for g in R.GASES}; print("keys of the data-set record:", sorted(k for k in b["CO2"].keys())[:40])
for g, d in (("CO2", "CO2"), ("CH4", "CH4"), ("N2", "N2")):
    s = out("saturation_GCMC/" + d); n = last(r"Average loading absolute \[molecules/unit cell\]\s+(\S+) \+/-\s+(\S+)", s); print(g, "saturation N", n, "| floor(1.1 N) =", int(np.floor(1.1 * float(n[0]))))
    l, e, v = b[g]["ref"][cid]; print("   reference MPD of the data set: length", len(l), "-> N from 0 to", len(l) - 1)
    for k in ("nsat", "Nsat", "nmax", "usat", "uw", "k0", "kh", "M", "factor"):
        if k in b[g] and cid in b[g][k]: print("   data set", k, b[g][k][cid])
print()
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json"))
curves = {(c["MOF"], c["gas"], c["temperature_K"]): c for c in comp["curves"] if c["method"] == "full_dN1"}
for g, d, nmax in (("CO2", "CO2", 160), ("CH4", "CH4", 120), ("N2", "N2", 92)):
    bb = b[g]; ids = list(bb["ids"]); i = ids.index(cid) if cid in ids else None
    def val(k):
        x = bb[k]; return x[cid] if isinstance(x, dict) else (x[i] if i is not None and hasattr(x, "__len__") and len(x) == len(ids) else x)
    s = out("saturation_GCMC/" + d); n = float(last(r"Average loading absolute \[molecules/unit cell\]\s+(\S+)", s))
    def avg(block, s_):
        m = re.search(re.escape(block) + r"\n=+\n(?:.*\n)*?\s*Average\s+(-?\d+\.\d+)", s_); return float(m.group(1)) if m else None
    hg = avg("Average Host-Adsorbate energy:", s); aa = avg("Average Adsorbate-Adsorbate energy:", s)
    tot = re.search(r"Total energy:\n=+\n(?:.*\n)*?\s*Average\s+(-?\d+\.\d+)", s[s.rindex("Average Host-Adsorbate energy:"):]); tot = float(tot.group(1)) if tot else None
    print(g, "| data set Nmax", val("Nmax"), "| us", val("us"), "| Mc", val("Mc"), "| split", val("split") if "split" in bb else "-")
    print("    saturation output: N", n, "host-ads", hg, "ads-ads", aa, "total", tot, "| (host+ads)/N", None if hg is None else round((hg + aa) / n, 2), "| total/N", None if tot is None else round(tot / n, 2))
    t = out(f"NVTW_TMMC/{d}/N_{nmax}"); l, e, v = bb["ref"][cid]
    tt = re.search(r"Total energy:\n=+\n(?:.*\n)*?\s*Average\s+(-?\d+\.\d+)\s+\+/-\s+(\S+)", t[t.rindex("Average Host-Adsorbate energy:"):])
    print("    TMMC N =", nmax, ": average total energy", tt.group(1) if tt else None, "+/-", tt.group(2) if tt else None, "| data set energy at this N", float(e[nmax]), "| variance", float(v[nmax]) if v is not None else None)
    for T in (278, 298, 318):
        c = curves[("ZIF20", g, T)]; P = np.array(c["pressure_bar"]); q = np.array(c["GCMC_mmolg"])
        for pb, lab in ((1.0, "1bar"), (100.0, "100bar")):
            sb = out(f"benchmark_GCMC/{'methane' if g == 'CH4' else g}/{T}K/{lab}"); m = last(r"Average loading absolute \[mol/kg framework\]\s+(\S+) \+/-\s+(\S+)", sb); k = int(np.argmin(np.abs(np.log(P / pb))))
            print(f"    GCMC {T} K {lab}: output {float(m[0]):.5f} +/- {float(m[1]):.5f} mol/kg | data used in the comparison at {P[k]:g} bar: {q[k]:.5f}")
