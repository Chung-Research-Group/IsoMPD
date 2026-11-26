"""Version 97: abstract in seven sentences, TMMC in front, first sentence short (asked by the corresponding author). Values unchanged."""
import pathlib, re
p = pathlib.Path("/home/claude/x/v97/tex/b1_intro.tex"); L = p.read_text().split("\n")
i = [k for k, l in enumerate(L) if l.startswith("Transition-matrix Monte Carlo (TMMC) gives the macrostate probability distribution (MPD) of an adsorbed gas,")]
assert len(i) == 1 and L[i[0] - 1].strip() == "\\begin{abstract}" and L[i[0] + 1].strip() == "\\end{abstract}"
old = L[i[0]]
new = ("Transition-matrix Monte Carlo (TMMC) gives the macrostate probability distribution (MPD) of an adsorbed gas, the probability of each number of adsorbed molecules at one reference state. "
       "One MPD, with its macrostate energies, gives the isotherms over a range of pressures and temperatures that process models need, but TMMC needed on average 262 core-hours per metal--organic framework (MOF) for \\ce{CO2}, \\ce{CH4}, and \\ce{N2}. "
       "We present IsoMPD, a model that predicts the MPD in place of TMMC from two short simulations per gas and five geometric descriptors. "
       "A Widom insertion and one grand canonical Monte Carlo (GCMC) simulation give the Henry coefficient and the saturation loading, the two limits of the isotherm, and gradient-boosted trees trained on TMMC results for 2,064 MOFs without open metal sites supply the shape between them. "
       "In a cross-validation that keeps related structures out of the training set, the predicted isotherms at 298~K reproduce the TMMC isotherms with median root-mean-square relative errors of 6.4\\% (\\ce{CO2}), 4.8\\% (\\ce{CH4}), and 2.3\\% (\\ce{N2}). "
       "Against GCMC simulations of 20 MOFs outside the training set at 250, 298, and 350~K, the errors for the three gases are 6.2\\%, 5.7\\%, and 3.1\\%. "
       "The input simulations need 3.8 core-hours per MOF, which is 1.5\\% of the computational cost of TMMC, so that the temperature-dependent isotherms that a non-isothermal process model needs can be computed for one million structures with approximately 4 million core-hours.")
num = lambda s: sorted(re.findall(r"(?<![A-Za-z{_^])\d[\d,]*(?:\.\d+)?", s.replace(",", " , ")))
assert num(old) == num(new), (num(old), num(new))
L[i[0]] = new; p.write_text("\n".join(L))
t = re.sub(r"\\ce\{(\w+)\}", r"\1", new)
S = re.split(r"(?<=[.])\s+(?=[A-Z])", t)
print("words:", len(t.split()), "| sentences:", len(S), "| words per sentence:", [len(x.split()) for x in S])
