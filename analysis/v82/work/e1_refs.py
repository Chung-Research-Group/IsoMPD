"""Version 82: note M25 replaced by a reference (Farmahini et al., Chem. Rev. 2021, 121, 10666-10741; evacuation pressures read in the arXiv version 2009.12289, Sections 6.3.3 and 7);
entry of Burner et al. 2023 with volume and pages from memory (not confirmed online), note R1 shortened to that check."""
import re
bib = "/home/claude/paper/refs.bib"; s = open(bib).read()
if "Farmahini2021" not in s:
    s = s.rstrip("\n") + "\n\n@article{Farmahini2021,\n  author = {Farmahini, Amir H. and Krishnamurthy, Shreenath and Friedrich, Daniel and Brandani, Stefano and Sarkisov, Lev},\n  title = {Performance-Based Screening of Porous Materials for Carbon Capture},\n  journal = {Chem. Rev.},\n  year = {2021},\n  volume = {121},\n  pages = {10666--10741},\n  doi = {10.1021/acs.chemrev.0c01266}\n}\n"
i = s.index("{Burner2023,"); j = s.index("\n}", i); e = s[i:j]; assert "volume" not in e and "pages" not in e, e
s = s[:j].rstrip().rstrip(",") + ",\n  volume = {35},\n  pages = {900--916}" + s[j:]; open(bib, "w").write(s); print(s[s.index("{Burner2023,") - 9:s.index("\n}", s.index("{Burner2023,")) + 2][:420])
f = "/home/claude/x/v82/tex/b4_methods.tex"; t = open(f).read(); a = t.index("The lower limit is at the low end of the evacuation pressures"); end = "below it the uptake approaches the Henry regime."; b = t.index(end, a) + len(end); assert r"\fillin[M25]" in t[a:b]
t = t[:a] + r"The lower limit of 0.05~bar lies within the evacuation pressures that process simulations of vacuum swing adsorption have used (0.01 to 0.1~bar) and below those of practical vacuum pumps (0.13 to 0.3~bar);\cite{Farmahini2021} below it the uptake approaches the Henry regime." + t[b:]; open(f, "w").write(t)
f = "/home/claude/x/v82/tex/b3_results_b.tex"; t = open(f).read(); j = t.index(r"\fillin[R1]"); k = t.index("]{", j) + 2; d = 1
while d: d += {"{": 1, "}": -1}.get(t[k], 0); k += 1
open(f, "w").write(t[:j] + r"\fillin[R1]{Confirm volume 35 and pages 900--916 of ref~\citenum{Burner2023} on the page of the journal.}" + t[k:])
