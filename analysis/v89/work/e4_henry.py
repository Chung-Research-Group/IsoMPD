"""Version 89: the reference MPD and the prediction no longer take K(0) from the same Widom insertion."""
p = "/home/claude/x/v89/tex/b2_results_a.tex"; s = open(p).read()
a = r"A reference MPD and its prediction take $K(0)$ from the same Widom insertion. Their isotherms therefore agree in the Henry regime by construction, and an error of the Henry coefficient does not appear in the errors relative to the reference MPDs."
b = (r"A reference MPD takes $K(0)$ from the Widom insertion with 100,000 cycles, and its prediction takes $K(0)$ from the insertion with 10,000 cycles. The statistical error of the short insertion is therefore part of the errors reported below; "
     r"$\ln K(0)$ of the two insertions differs by a median of 0.003 to 0.007. An error of the force field in the Henry coefficient is common to both MPDs and does not appear in the errors relative to the reference MPDs.")
assert s.count(a) == 1; open(p, "w").write(s.replace(a, b)); print("ok")
