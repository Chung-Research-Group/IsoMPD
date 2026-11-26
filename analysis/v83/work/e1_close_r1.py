"""Version 83: note R1 removed; the author confirmed Chem. Mater. 2023, 35 (3), 900-916 for Burner et al."""
f = "/home/claude/x/v83/tex/b3_results_b.tex"; t = open(f).read(); j = t.index(r"\fillin[R1]"); k = t.index("]{", j) + 2; d = 1
while d: d += {"{": 1, "}": -1}.get(t[k], 0); k += 1
open(f, "w").write(t[:j].rstrip(" ") + t[k:])
