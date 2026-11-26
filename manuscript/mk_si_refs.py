"""Write si_refs.tex: the numbers of the labelled sections, figures, and tables of the Supporting Information, read from si.aux.
The main text cites them with \\SIref{label}. usage: mk_si_refs.py build14si/si.aux si_refs.tex"""
import re, sys
aux, out = sys.argv[1:3]; rows = []
for line in open(aux, encoding="utf-8", errors="replace"):
    m = re.match(r"\\newlabel\{((?:sec|fig|tab|eq):[^}]+)\}\{\{([^}]*)\}", line)
    if m and not m.group(1).endswith("@cref"): rows.append((m.group(1), m.group(2)))
with open(out, "w") as fh:
    fh.write("% written by mk_si_refs.py from the auxiliary file of the Supporting Information; do not edit\n")
    for lab, num in rows: fh.write("\\expandafter\\gdef\\csname siref@%s\\endcsname{%s}\n" % (lab, num))
print(len(rows), "labels")
