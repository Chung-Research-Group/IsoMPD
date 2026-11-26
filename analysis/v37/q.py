import csv, sys, json
T = "/home/claude/x/v14/c/tables/"; G = ("CO2", "CH4", "N2")
R = lambda n: list(csv.DictReader(open(T + n)))
S = {(r["gas"], r["route"]): r for r in R("c_summary.csv")}
P = {(r["gas"], r["first"], r["second"], r["metric"]): r for r in R("c_paired.csv")}
f = lambda x, n=1: f"{float(x):.{n}f}"
def summ(rt, keys=("rmsre_median", "rmsre_lo", "rmsre_hi", "rmsre_p90", "mae_mean", "step_pct", "bias_median")):
    for k in keys: print(f"  {rt:12s} {k:13s}", " / ".join(f(S[(g, rt)][k], 2 if k in ("mae_mean",) else 1) for g in G))
def pair(a, b):
    print(f"  {a} - {b}:", " | ".join(f"{f(P[(g, a, b, 'rmsre')]['diff'])} ({f(P[(g, a, b, 'rmsre')]['lo'])} to {f(P[(g, a, b, 'rmsre')]['hi'])}) better {f(P[(g, a, b, 'rmsre')]['first_better_pct'], 0)}%" for g in G))
if __name__ == "__main__":
    for rt in ("langmuir", "kn2", "kn3_nousat", "kn3", "kn3x", "kn3_geow", "all", "all_kh"): summ(rt)
    for a, b in (("kn3", "langmuir"), ("kn3x", "kn3"), ("kn3_geow", "kn3"), ("kn3_geow", "langmuir"), ("kn3", "all_kh"), ("kn3", "kn3_nousat"), ("kn3x", "all_kh")):
        if (G[0], a, b, "rmsre") in P: pair(a, b)
    d = json.load(open("/home/claude/x/v37/numbers_diff.json"))["new"]
    for pre in sys.argv[1:]:
        for k in sorted(d):
            if k.startswith(pre): print(f"  {k} = {d[k][:140]}")
