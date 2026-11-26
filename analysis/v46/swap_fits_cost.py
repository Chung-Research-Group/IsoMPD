"""Version 46: the application to process-relevant quantities and fits (figure of the fits) comes before the cost section, so that the figure of the fits is Figure 5
and the figure of the cost Figure 6; caption of the figure of the fits for its new legends."""
T = "/home/claude/x/v46/tex/"
def sub1(t, old, new, name):
    assert t.count(old) == 1, (name, t.count(old)); return t.replace(old, new)
f = T + "b3_results_b.tex"; t = open(f).read()
i_inp = t.index(r"\subsection{Which Inputs Are Needed}"); i_cost = t.index(r"\subsection{Cost Relative to TMMC and to GCMC}")
i_proc = t.index(r"\subsection{Application to Process-Relevant Quantities and Isotherm-Model Fits}"); i_scope = t.index(r"\subsection{Scope and Limitations}")
assert i_inp == 0 and i_inp < i_cost < i_proc < i_scope
inp, cost, proc, rest = t[i_inp:i_cost], t[i_cost:i_proc], t[i_proc:i_scope], t[i_scope:]
cost = sub1(cost, "with Spearman coefficients of 0.91 to 0.98 (next section), so that it can select", "with Spearman coefficients of 0.91 to 0.98, so that it can select", "cost ref")
proc = sub1(proc, r"(a) \ce{CO2} working capacity. (b, c) Competitive selectivities at a total pressure of 1~bar. The legends give the median errors, and values outside the plotted ranges are drawn at the frame. (d) Median errors of the six quantities for the four models.}",
            r"(a) \ce{CO2} working capacity. (b, c) Competitive selectivities at a total pressure of 1~bar. In panels a to c, circles are the $K(x)$ model and open squares the Langmuir model, the numbers are their median errors, and values outside the plotted ranges are drawn at the frame. (d) Median errors of the six quantities for the four models. The colors of the models are the same in all panels.}", "caption")
open(f, "w").write(inp + proc + cost + rest)
f = T + "b1_intro.tex"; t = open(f).read()
t = sub1(t, r"the inputs that carry the information and those that can be omitted, the cost relative to TMMC and to GCMC, and, as an application, the isotherm models fitted for process simulators.",
         r"the inputs that carry the information and those that can be omitted, the isotherm models fitted for process simulators as an application, and the cost relative to TMMC and to GCMC.", "intro order")
open(f, "w").write(t); print("ok")
