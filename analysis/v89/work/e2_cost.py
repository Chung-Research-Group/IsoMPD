"""Version 89, Cost section: the short insertions are the inputs of record; the long insertions are described as the first set."""
p = "/home/claude/x/v89/tex/b3_results_b.tex"; s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
rep(r"cost on average 3.8 core-hours when the Widom insertions have 10,000 cycles, which is 1.5\% of the mean cost of the TMMC simulations.", r"cost on average 3.8 core-hours, which is 1.5\% of the mean cost of the TMMC simulations.")
a0 = s.index("The models of this work were trained with inputs from Widom insertions of 100,000 cycles"); a1 = s.index("In practice, the alternative to the model is GCMC at a few pressures")
new = (r"The Widom insertions of the inputs have 10,000 cycles, with the three gases in one simulation, and cost 0.5 core-hours per MOF. The insertions with 100,000 cycles, which give $K(0)$ of the reference MPDs, cost 5.1 core-hours per MOF; "
       r"inputs with these insertions would cost 8.4 core-hours. The $K(x)$ and extended $K(x)$ models were first trained with the inputs from the long insertions. In the cross-validation, the errors of the extended $K(x)$ model were then 6.4\%, 4.7\%, and 2.2\%, "
       r"against 6.4\%, 4.8\%, and 2.3\% with the short insertions, and the median paired differences are at most 0.07 percentage points for both models (Table~\SIref{tab:shortwidomall}). "
       r"The cost of the inputs is 12\% of the estimated cost of GCMC at eight pressures and three temperatures." "\n\n")
s = s[:a0] + new + s[a1:]; open(p, "w").write(s); print("ok")
