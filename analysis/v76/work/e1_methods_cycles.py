"""Version 76: simulation lengths and moves stated in Theory and Methods (definition of a cycle, moves, cycles of the GCMC comparisons)."""
f = "/home/claude/x/v76/tex/b4_methods.tex"; s = open(f).read()
for a, b in (
 (r"The fugacity coefficient was set to one, so that all pressures are fugacities, and all loadings are absolute.",
  r"The fugacity coefficient was set to one, so that all pressures are fugacities, and all loadings are absolute. A Monte Carlo cycle is $\max(20, N)$ moves, where $N$ is the number of adsorbed molecules. The GCMC simulations used translation, rotation, reinsertion, and insertion or deletion moves with equal probability (Section~\SIref{sec:sim})."),
 (r"Isotherms of 20 test MOFs were computed at 250, 298, and 350~K at eight pressures from 0.05 to 100~bar (Section~\SIref{sec:gcmc20}).",
  r"Isotherms of 20 test MOFs were computed at 250, 298, and 350~K at eight pressures from 0.05 to 100~bar (Section~\SIref{sec:gcmc20}). The GCMC simulations of both sets had 10,000 initialization and 20,000 production cycles."),
 (r"in which insertions and deletions of one molecule are attempted but never carried out.", r"in which insertions and deletions of one molecule are attempted but never carried out; translation, rotation, reinsertion, and these trial moves were selected with equal probability.")):
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
open(f, "w").write(s)
