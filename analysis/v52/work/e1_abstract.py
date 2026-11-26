"""Version 52: abstract rewritten. Same claims; fewer numbers; the sentence on the polynomial and the structure descriptors is left to the Conclusions."""
import re
p = "/home/claude/x/v52/tex/b1_intro.tex"; L = open(p).read().split("\n"); assert L[0] == r"\begin{abstract}" and L[2] == r"\end{abstract}"
NEW = (r"The macrostate probability distribution (MPD) of an adsorbed gas gives the adsorption isotherm at any pressure and, with the macrostate energies, at other temperatures, as process models require. "
       r"Its computation by transition-matrix Monte Carlo (TMMC), however, cost 262 core-hours per metal--organic framework (MOF) for three gases. "
       r"We present IsoMPD, a model that predicts the MPD of \ce{CO2}, \ce{CH4}, and \ce{N2} in a MOF from two short simulations. "
       r"The MPD is expressed through $K(N)$, which is proportional to the Widom insertion factor at loading $N$. "
       r"The Henry coefficient from a Widom insertion fixes $K$ at zero loading, the saturation loading from one grand canonical Monte Carlo (GCMC) simulation sets the range over which $K$ falls toward zero, and gradient-boosted trees trained on reference MPDs supply the shape in between. "
       r"In a five-fold cross-validation over clusters of related structures (2,064 MOFs), the predicted isotherms between 0.05 and 100~bar at 298~K reproduce those of the reference MPDs with median root-mean-square relative errors of 7.9\% (\ce{CO2}), 5.5\% (\ce{CH4}), and 2.5\% (\ce{N2}). "
       r"A Langmuir model built from the same simulations has more than twice these errors. "
       r"For 201 test MOFs without related structures in the training set, the median errors stay within 7.4\%, 5.9\%, and 2.9\% from 250 to 350~K. "
       r"The two simulations cost 8.4 core-hours per MOF: 3\% of the cost of TMMC, approximately the estimated cost of GCMC at six pressures and one temperature, and one quarter of that at eight pressures and three temperatures. "
       r"Training required the reference MPDs of 1,470 MOFs (396,000 core-hours), and the predictions have not yet been compared with GCMC. "
       r"The models are available as a Python package.")
def words(ab):
    t = re.sub(r"\\ce\{([^}]*)\}", r"\1", ab); t = re.sub(r"\\[a-zA-Z]+|[{}$~]", " ", t); return len(t.split())
old_n, new_n = words(L[1]), words(NEW); print("abstract words: old", old_n, "new", new_n)
sent = re.split(r"(?<=[.])\s+(?=[A-Z])", re.sub(r"\\ce\{([^}]*)\}", r"\1", NEW)); print("sentences:", len(sent), "words per sentence:", [len(x.split()) for x in sent])
assert "—" not in NEW and not any(x[0].isdigit() for x in sent)
L[1] = NEW; s = "\n".join(L); a = "This abstract has 312 words"; assert s.count(a) == 1, s.count(a); s = s.replace(a, f"This abstract has {new_n} words"); open(p, "w").write(s)
print("written")
