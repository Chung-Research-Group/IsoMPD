"""CPU time against loading for the GCMC runs of the ZIF-20 example archive, by host and build (data only)."""
import re, sys, glob, os
root = sys.argv[1]; rows = []
for f in sorted(glob.glob(os.path.join(root, "**", "*.data"), recursive=True)):
    s = open(f, errors="replace").read(); rel = os.path.relpath(f, root).split("/Output/")[0]
    if not (rel.startswith("benchmark") or rel.startswith("saturation")): continue
    host = re.search(r"Hostname:\s+(\S+)", s).group(1); comp = re.search(r"Compiler: (gcc \S+)", s).group(1); cd = re.search(r"Compile Date = ([^,]+)", s).group(1); ver = re.search(r"^RASPA (\S+)", s, re.M).group(1)
    n = float(re.findall(r"Average loading absolute \[molecules/unit cell\]\s+(\S+)", s)[-1]); t = float(re.findall(r"total time:\s+(\S+)", s)[-1]); date = s.split("\n")[6].strip()
    rows.append((rel, host, ver, comp, cd, n, t, date))
for r in rows: print(f"{r[0]:36s} {r[1]:5s} {r[2]:7s} {r[3]:11s} {r[4]:12s} N {r[5]:7.2f}  {r[6]:8.0f} s  {r[7]}")
print()
sat = {r[0].split("/")[1]: r for r in rows if r[0].startswith("saturation")}
for g, d in (("CO2", "CO2"), ("N2", "N2"), ("CH4", "methane")):
    s_ = sat[g]
    for T in ("278K", "298K", "318K"):
        b = next(r for r in rows if r[0] == f"benchmark_GCMC/{d}/{T}/100bar")
        print(f"{g} {T} 100 bar on {b[1]} ({b[2]}, {b[3]}): N {b[5]:.1f}, {b[6]:.0f} s | saturation on {s_[1]} ({s_[2]}, {s_[3]}): N {s_[5]:.1f}, {s_[6]:.0f} s | time ratio {b[6] / s_[6]:.2f} | per N^1.5 {(b[6] / b[5] ** 1.5) / (s_[6] / s_[5] ** 1.5):.2f} | per N^2 {(b[6] / b[5] ** 2) / (s_[6] / s_[5] ** 2):.2f}")
