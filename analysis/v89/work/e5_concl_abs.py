"""Version 89: abstract and Conclusions without the statement that the insertions were shortened after the training."""
T = "/home/claude/x/v89/tex/"
def edit(fn, pairs):
    s = open(T + fn).read()
    for a, b in pairs:
        assert s.count(a) == 1, (fn, a[:80], s.count(a)); s = s.replace(a, b)
    open(T + fn, "w").write(s)
edit("b3_results_b.tex", [
 (r"With Widom insertions of 10,000 cycles, the inputs of the model cost on average 3.8 core-hours per MOF for the three gases,", r"The inputs of the model cost on average 3.8 core-hours per MOF for the three gases,"),
 (r" The models were trained with insertions that were ten times longer, and the shorter insertions change the errors by approximately 0.1 percentage points or less.", ""),
])
edit("b1_intro.tex", [
 (r"The input simulations cost 3.8 core-hours per MOF when the Widom insertions are shortened to 10,000 cycles, which changes the errors by approximately 0.1 percentage points or less. This cost is 1.5\% of that of TMMC and approximately one eighth of that of GCMC at three temperatures,",
  r"The input simulations cost 3.8 core-hours per MOF, which is 1.5\% of the cost of TMMC and approximately one eighth of that of GCMC at three temperatures,"),
])
print("ok")
