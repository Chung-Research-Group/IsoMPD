"""Write main_refs.tex: the numbers of the labelled figures, tables, and equations of the main text, read from main.aux.
The Supporting Information cites them with \\Mref{label}. usage: mk_main_refs.py build14/main.aux main_refs.tex"""
import re, sys
aux, out = sys.argv[1:3]; rows = []
for line in open(aux, encoding="utf-8", errors="replace"):
    m = re.match(r"\\newlabel\{((?:fig|tab|eq):[^}]+)\}\{\{([^}]*)\}", line)
    if m and not m.group(1).endswith("@cref"): rows.append((m.group(1), m.group(2)))
with open(out, "w") as fh:
    fh.write("% written by mk_main_refs.py from the auxiliary file of the main text; do not edit\n")
    for lab, num in rows: fh.write("\\expandafter\\gdef\\csname mainref@%s\\endcsname{%s}\n" % (lab, num))
print(len(rows), "labels")
