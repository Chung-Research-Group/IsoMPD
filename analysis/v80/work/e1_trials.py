"""Version 80: number of trial insertions and deletions of the TMMC simulations in Theory and Methods, with the value of Witman et al. (2018) for comparison.
Ours: four move types with equal probability, 100,000 production cycles of max(20, N) moves: 2.5e4 max(20, N) trials. Witman et al. (preprint, Simulation details): at least 3.2e4 N."""
f = "/home/claude/x/v80/tex/b4_methods.tex"; s = open(f).read(); a = r"these trial moves were selected with equal probability."; assert s.count(a) == 1
b = a + r" The production of each simulation thus has $2.5 \times 10^{4}\max(20, N)$ trial insertions and deletions, which is close to the number in the NVT+W simulations of Witman et al.\cite{Witman2018} (at least $3.2 \times 10^{4}N$). \fillin[C1]{Confirm the number of Witman et al. in the published article (it was read from the preprint, section ``Simulation details'') and that a cycle of the TMMC code has $\max(20, N)$ moves.}"
open(f, "w").write(s.replace(a, b))
