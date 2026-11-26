import csv, sys, collections
for f in sys.argv[1:]:
    rows = list(csv.reader(open(f, newline="", encoding="utf-8", errors="replace")))
    print("==", f.split("/")[-1], "rows", len(rows), "cols", len(rows[0]))
    print("header:", rows[0])
    for r in rows[1:4]: print("  ", [x[:22] for x in r])
    for j, h in enumerate(rows[0]):
        vals = [r[j] for r in rows[1:] if j < len(r)]; u = collections.Counter(vals)
        try: x = [float(v) for v in vals if v not in ("", "NaN", "nan")]; print(f"  {h[:34]:34s} n={len(x):4d} min={min(x):.4g} max={max(x):.4g} empty/NaN={len(vals) - len(x)} unique={len(u)}")
        except ValueError: print(f"  {h[:34]:34s} text unique={len(u)} e.g. {list(u)[:3]}")
