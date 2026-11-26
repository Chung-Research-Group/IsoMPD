"""Version 99: Data and Software Availability names the repository directory that holds the analysis scripts (asked by the
corresponding author on 26 Nov). The scripts that produced the numbers of this version are in mtap-research/IsoMPD, directory analysis."""
import pathlib
p = pathlib.Path("/home/claude/x/v99/tex/b5_back.tex"); s = p.read_text()
a = ("The analysis and figure scripts (\\url{https://github.com/siahthong/MPD_MLprediction}) and the package IsoMPD (\\url{https://github.com/mtap-research/IsoMPD}; version 0.5.0, with the models of this article, which were trained on the 1,470 training MOFs) will be made public at the same time.")
b = ("The package IsoMPD (\\url{https://github.com/mtap-research/IsoMPD}; version 0.5.0, with the models of this article, which were trained on the 1,470 training MOFs) will be made public at the same time. "
     "The same repository holds, in its directory analysis, the scripts that train and evaluate the models and produce the tables and figures of this article and of the Supporting Information.")
assert s.count(a) == 1, s.count(a)
p.write_text(s.replace(a, b)); print("ok")
