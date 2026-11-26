"""Version 53: opening of the abstract (no absolute cost of TMMC; the need of process models as the first sentence)."""
import re
p = "/home/claude/x/v53/tex/b1_intro.tex"; s = open(p).read()
OLD = (r"The macrostate probability distribution (MPD) of an adsorbed gas gives the adsorption isotherm at any pressure and, with the macrostate energies, at other temperatures, as process models require. "
       r"Its computation by transition-matrix Monte Carlo (TMMC), however, cost 262 core-hours per metal--organic framework (MOF) for three gases. "
       r"We present IsoMPD, a model that predicts the MPD of \ce{CO2}, \ce{CH4}, and \ce{N2} in a MOF from two short simulations. ")
NEW = (r"Process models of adsorption-based separations require isotherms over a range of pressures and temperatures. "
       r"A single macrostate probability distribution (MPD) of the adsorbed gas provides them: it gives the isotherm at any pressure and, with the macrostate energies, at other temperatures. "
       r"Because the computation of an MPD by transition-matrix Monte Carlo (TMMC) is costly, we developed IsoMPD, a model that predicts the MPD of \ce{CO2}, \ce{CH4}, and \ce{N2} in a metal--organic framework (MOF) from two short simulations. ")
assert s.count(OLD) == 1; s = s.replace(OLD, NEW)
ab = s.split("\n")[1]; t = re.sub(r"\\ce\{([^}]*)\}", r"\1", ab); t = re.sub(r"\\[a-zA-Z]+|[{}$~]", " ", t); n = len(t.split()); print("abstract words:", n)
a = "This abstract has 275 words"; assert s.count(a) == 1; s = s.replace(a, f"This abstract has {n} words"); assert "262" not in ab; open(p, "w").write(s)
