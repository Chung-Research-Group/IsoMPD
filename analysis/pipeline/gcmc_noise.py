"""Statistical error that the benchmark GCMC simulations report, for the points in the evaluation window (0.05 to 100 bar, loading > 0)."""
import json, csv, collections, numpy as np
comp = json.load(open("/home/claude/repo_v48/gcmc_validation/validation_comparisons.json")); d = collections.defaultdict(list); seen = set()
for c in comp["curves"]:
    key = (c["MOF"], c["gas"], c["temperature_K"])
    if key in seen: continue
    seen.add(key); P = np.array(c["pressure_bar"], float); q = np.array(c["GCMC_mmolg"], float); e = np.array(c["GCMC_reported_error_mmolg"], float); w = (P >= 0.05) & (q > 0)
    d[c["gas"]] += list(100 * e[w] / q[w]); d["all"] += list(100 * e[w] / q[w])
rows = [dict(gas=g, n=len(v), median_pct=np.median(v), mean_pct=np.mean(v), p90_pct=np.percentile(v, 90), max_pct=np.max(v)) for g, v in d.items()]
with open("/home/claude/x/v14/c/tables/c_gcmc_noise.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(rows[-1] if rows[-1]["gas"] == "all" else [r for r in rows if r["gas"] == "all"][0])
