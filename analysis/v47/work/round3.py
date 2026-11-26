"""Version 47, abstract shortened after round2.py (the files in /home/claude/x/v47/tex are the sources of record from here on)."""
import re
p = "/home/claude/x/v47/tex/b1_intro.tex"; s = open(p).read()
for a, b in (
 (r"One MPD gives the isotherm at any pressure by exact reweighting and, with the macrostate energies, at other temperatures,", r"One MPD gives the isotherm at any pressure and, with the macrostate energies, at other temperatures,"),
 (r"and a regression trained on reference MPDs of 1,653 MOFs supplies the shape in between.", r"and a regression (gradient-boosted trees) trained on reference MPDs of 1,653 MOFs supplies the shape in between."),
 (r"A quadratic polynomial in the four inputs gives similar median errors to the gradient-boosted trees used here and larger errors in the tail, and regressions on structure descriptors reach this accuracy only with the Henry coefficient as an input.",
  r"A quadratic polynomial in the four inputs gives similar median errors with a heavier tail, and structure descriptors reach this accuracy only with the Henry coefficient as an input."),
 (r"and one quarter of that of GCMC at eight pressures and three temperatures. The training MOFs cost", r"and one quarter of that at eight pressures and three temperatures. The training MOFs cost"),
):
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
a = s[s.index(r"\begin{abstract}") + len(r"\begin{abstract}"):s.index(r"\end{abstract}")]
t = re.sub(r"\\ce\{([^}]*)\}", r"\1", a); t = re.sub(r"\$[^$]*\$", "X", t); t = t.replace("~", " ").replace("\\%", "%").replace("--", "-"); t = re.sub(r"\\[a-zA-Z]+", "", t); n = len(t.split())
m = re.search(r"This abstract has (\d+) words", s); s = s.replace(m.group(0), f"This abstract has {n} words"); open(p, "w").write(s); print("abstract words:", n)
