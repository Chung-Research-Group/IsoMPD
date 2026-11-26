"""Version 47, first pass over the SI parts (corrections that need no new calculation)."""
import re
P = "/home/claude/x/v14/c/si/parts/"
def edit(name, pairs, regex=()):
    s = open(P + name).read()
    for old, new in pairs:
        assert s.count(old) == 1, (name, s.count(old), old[:70]); s = s.replace(old, new)
    for pat, rep, n in regex:
        s, k = re.subn(pat, rep, s); assert k == n, (name, pat, k)
    open(P + name, "w").write(s)

# S1.4: the estimate of the uncounted trials is not a lower bound
edit("s01.tex", [(
 r"This estimate is a lower bound, because uncounted trials are not detected at macrostates with $\Pdown$ below 0.5. The estimated effect is small compared with the differences from GCMC simulations in Section~\ref{sec:gcmc}, and no correction was applied.",
 r"This estimate covers only the macrostates at which the uncounted trials can be detected. Where $\Pdown$ is below 0.5, $\phi_N$ is not known, so that the estimate does not bound the effect. The bound is that of the preceding paragraph: no ratio $\Pi(N)/\Pi(1)$ is wrong by more than a factor of two, and an isotherm is affected only as far as $2 - \phi_N$ varies over the macrostates that carry the probability at a given pressure. The comparison with GCMC simulations in Section~\ref{sec:gcmc} tests the net effect for four MOFs. No correction was applied. \fillin[SI11]{Print the number of counted trials, $n_{\mathrm{c}}$, in the TMMC output and rerun the benchmark MOFs, so that $\phi_N$ is known and the size of the effect can be stated.}")])

# S2.1: two derivations that the main text states without proof; S2.2: the product (N+1) a_ins(N) is called w(N), because g(N) is eq 8 of the main text
edit("s02.tex", [(
 r"The relations between the MPD, the function $K(N)$, and the isotherm are derived in the main text (eqs~1 to 8 of the main text).",
 r"The relations between the MPD, the function $K(N)$, and the isotherm are derived in the main text (eqs~1 to 8 of the main text). Two steps that the main text states without derivation are given here. For a lattice of $N_{\mathrm{s}}$ equal and independent sites, each of which is occupied with probability $p$, $\Pi(N) = \binom{N_{\mathrm{s}}}{N}\,p^N (1-p)^{N_{\mathrm{s}}-N}$, so that $K(N) = (N+1)\,\Pi(N+1)/\Pi(N) = (N_{\mathrm{s}} - N)\,p/(1-p) = K(0)\,(1 - N/N_{\mathrm{s}})$ with $K(0) = N_{\mathrm{s}}\,p/(1-p)$. With $p/(1-p) = bP$, the mean loading $N_{\mathrm{s}}\,p$ is the Langmuir isotherm $N_{\mathrm{s}}\,bP/(1 + bP)$, and $K(0) = N_{\mathrm{s}}\,bP$ is the loading that Henry's law gives. Equation~9 of the main text follows from detailed balance between neighboring macrostates. In a grand canonical simulation at the reference state in which insertions and deletions are attempted with equal probability, $\Pi(N)\,\ains(N) = \Pi(N+1)\,\adel(N+1)$, where $\ains(N)$ and $\adel(N)$ are the mean acceptance probabilities of an insertion and of a deletion in macrostate $N$. Hence $K(N) = (N+1)\,\Pi(N+1)/\Pi(N) = (N+1)\,\ains(N)/\adel(N+1)$.")],
 regex=[(r"\$g\(N\) = \(N\+1\)\\,\\ains\(N\)\$, \$\\ln g\$", r"$w(N) = (N+1)\\,\\ains(N)$, $\\ln w$", 1)])
s = open(P + "s02.tex").read(); n0 = len(re.findall(r"(?<![A-Za-z\\])g\(", s)) + len(re.findall(r"\\ln g(?![a-z])", s))
s = re.sub(r"(?<![A-Za-z\\])g\(", "w(", s); s = re.sub(r"\\ln g(?![a-z])", r"\\ln w", s); open(P + "s02.tex", "w").write(s); print("s02: further g -> w replacements:", n0)

# S5.1 Langmuir capacity is already defined as N_max/1.1; S5.9: statement on the distance corrected
edit("s05.tex", [(
 r"The errors grow with $d$ for both models and the three gases. The rank correlation between $d$ and the RMSRE is weak for the $K(x)$ model (\V{dm.rho.kx.min} to \V{dm.rho.kx.max}) and stronger for the extended $K(x)$ model (\V{dm.rho.ext.min} to \V{dm.rho.ext.max}).",
 r"For the $K(x)$ model, the errors grow from the nearest to the farthest quartile for the three gases. For the extended $K(x)$ model, they grow for \ce{CO2}, whereas for \ce{CH4} and \ce{N2} the farthest quartile has lower errors than the two middle quartiles. The rank correlation between $d$ and the RMSRE is weak: \V{dm.rho.kx.min} to \V{dm.rho.kx.max} for the $K(x)$ model and \V{dm.rho.ext.min} to \V{dm.rho.ext.max} for the extended $K(x)$ model.")])
print("SI parts edited")
