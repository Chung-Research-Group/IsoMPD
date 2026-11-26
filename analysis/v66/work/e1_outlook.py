"""Version 66: outlook of the corresponding author at the end of the Conclusions (mixtures; machine-learned interatomic potentials for the adsorbate-adsorbate and adsorbate-framework interactions, open metal sites)."""
f = "/home/claude/x/v66/tex/b3_results_b.tex"; s = open(f).read()
a = r" A predicted MPD does not replace the simulation of a selected MOF, and a new adsorbate needs reference MPDs of its own. The trained models and the fit of the isotherm models are provided in the package IsoMPD."
b = r""" The trained models and the fit of the isotherm models are provided in the package IsoMPD.

A predicted MPD does not replace the simulation of a selected MOF, and a new adsorbate needs reference MPDs of its own. The models are also limited to single components and to MOFs without open metal sites. Multicomponent MPDs may extend the approach to mixtures. Machine-learned interatomic potentials may describe the interactions between the adsorbed molecules and the interactions of these molecules with the framework, including those at open metal sites, more accurately than the force field used here."""
assert s.count(a) == 1; open(f, "w").write(s.replace(a, b))
