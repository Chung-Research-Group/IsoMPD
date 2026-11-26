"""Version 91 (submission): Supporting Information. Removes seven subsections that the main text does not need (user: "더 과감하게"), the author notes, the Ruthven free-volume baseline
(its formula was not confirmed against the original article), and the mapping to named Aspen Adsorption forms (not confirmed against the reference guide)."""
from pathlib import Path
import re, pickle
D = "/home/claude/x/v14/c/si/parts/"
def sub(f, a, b, n=1):
    p = Path(D + f); s = p.read_text(); assert s.count(a) == n, (f, a[:70], s.count(a)); p.write_text(s.replace(a, b))
def drop_note(f, key):
    p = Path(D + f); s = p.read_text(); i = s.find("\\fillin[" + key + "]{"); assert i >= 0, (f, key); j = s.find("{", i) + 1; d = 1
    while d: d += (s[j] == "{") - (s[j] == "}"); j += 1
    a = i - 1 if s[i - 1] == " " else i; p.write_text(s[:a] + s[j:])
def drop_section(f, label=None, title=None):
    p = Path(D + f); s = p.read_text(); it = [(m.start(), m.group(2)) for m in re.finditer(r"\\(section|subsection)\{((?:[^{}]|\{[^{}]*\})*)\}", s)]
    for k, (pos, t) in enumerate(it):
        end = it[k + 1][0] if k + 1 < len(it) else len(s); seg = s[pos:end]; head = seg[:len(t) + 90]
        if (label and "\\label{" + label + "}" in head) or (title and " ".join(t.split()).startswith(title)):
            Path(f"/home/claude/x/v91/backup/removed_{f[:-4]}_{(label or title).replace(':', '_').replace(' ', '_')}.tex").write_text(seg); p.write_text(s[:pos] + s[end:]); return len(seg)
    raise SystemExit(("not found", f, label, title))
n = 0
n += drop_section("s02.tex", "sec:k0gcmc")
for lab in ("sec:poly", "sec:third", "sec:usat", "sec:domain", "sec:access"): n += drop_section("s05.tex", lab)
n += drop_section("s05.tex", title="Transfer between Adsorbates")
print("removed characters:", n)
# references of kept text to removed sections
sub("s05.tex", "so that no input depends on the size of the simulation cell (Section~\\ref{sec:access}).", "so that no input depends on the size of the simulation cell.")
sub("s05.tex", "the same model without the saturation energies among its inputs (Section~\\ref{sec:usat});", "the same model without the saturation energies among its inputs;")
sub("s05.tex", "and the extended $K(x)$ model with 14 (Section~\\ref{sec:usat}).}", "and the extended $K(x)$ model with 14.}")
sub("s08.tex", "The rows without $\\Usat$ are the models of Section~\\ref{sec:usat}.", "The rows without $\\Usat$ are the same models trained without the saturation energies among their inputs.")
sub("s09.tex", "in the space of the input quantities (Section~\\ref{sec:domain}).", "in the space of the input quantities.")
# notes
drop_note("s01.tex", "SI11"); drop_note("s02.tex", "M17"); drop_note("s02.tex", "M23"); drop_note("s03.tex", "SI1"); drop_note("s04.tex", "M4"); drop_note("s05.tex", "SI4"); drop_note("s05.tex", "W2"); drop_note("s09.tex", "P1"); drop_note("s09.tex", "SI10"); drop_note("s10.tex", "Z1"); drop_note("s10.tex", "M28")
# processors: only the models that are known
sub("s10.tex", "on nodes with different processors: Intel Xeon E5-2650 v4, Xeon Silver 4116, and Xeon Silver 4214 on nodes SG01 to SG10, and AMD EPYC 7662 on nodes SG12 to SG14.", "on nodes with different processors, among them Intel Xeon E5-2650 v4, Xeon Silver 4116, and Xeon Silver 4214 (nodes SG01 to SG10) and AMD EPYC 7662 (nodes SG12 to SG14).")
# exported forms: without the mapping to named forms of Aspen Adsorption
s = Path(D + "s09.tex").read_text(); a = s.find(" For Aspen Adsorption, the dual-site fit is written in the form of the model"); b = s.find(" Each file states the equation to which its parameters belong.", a); assert 0 < a < b
Path(D + "s09.tex").write_text(s[:a] + s[b:])
# equal contribution in the title block of the SI
sub("s00.tex", "\\author[1]{Thong Siah}\n\\author[1]{Muhammad Hassan}", "\\author[1,$\\ddagger$]{Thong Siah}\n\\author[1,$\\ddagger$]{Muhammad Hassan}")
sub("s00.tex", "\\date{*Email: drygchung@gmail.com}", "\\affil[$\\ddagger$]{These authors contributed equally to this work.}\n\\date{*Email: drygchung@gmail.com}")
# generator: Ruthven free-volume baseline out of the sentence
G = Path("/home/claude/x/v14/c/si/si_tables.py"); g = G.read_text()
a = g.find('    rf"The free-volume form of the statistical model of Ruthven,'); b = g.find("# truncation at N_max (../truncation.py)", a); assert 0 < a < b
old = g[a:b]; assert old.count("\n") == 2 and old.rstrip().endswith('.")'), old[-60:]
i = g.rfind('). "', 0, a); assert g[i:a].strip() == '). "', repr(g[i:a])
g = g[:i] + ').")\n' + g[b:]; G.write_text(g)
left = [(f.name, m) for f in sorted(Path(D).glob("s*.tex")) if f.name not in ("s06.tex", "s07.tex") for m in re.findall(r"\\fillin\[([^\]]*)\]", f.read_text())]
print("notes left in the SI parts:", left)
