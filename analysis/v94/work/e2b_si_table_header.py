"""Version 94: header of the Widom table of the SI (Table S on the two sets of insertions) in two rows, so that the wider header "Mean computational cost" fits."""
import pathlib
p = pathlib.Path("/home/claude/x/v14/c/si/parts/s01.tex"); s = p.read_text()
for a, b in ((" & \\multicolumn{2}{c}{Structures above} & & \\\\", " & \\multicolumn{2}{c}{Structures above} & & {Mean computational} \\\\"),
             ("{Mean computational cost (core-h)\\tn{a}} \\\\", "{cost (core-h)\\tn{a}} \\\\")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
p.write_text(s)
