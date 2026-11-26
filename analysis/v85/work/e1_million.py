"""Version 85: the closing sentences of the abstract and of the Conclusions name the non-isothermal process model and the scale of one million structures
(the example of the Cost section: 4.2 million core-hours with the prediction, 32 million with GCMC at three temperatures)."""
import re
T = "/home/claude/x/v85/tex/"
rep = {
 "b1_intro.tex": [(
  "At this cost, isotherm models for process simulation become available for thousands of structures, and process-level evaluation can begin earlier in a screening.",
  "At this cost, the temperature-dependent isotherms that a non-isothermal process model needs can be computed for one million structures with approximately 4 million core-hours, so that process-level evaluation can begin earlier in a screening.")],
 "b3_results_b.tex": [(
  "the isotherm models that process simulators need become available for thousands of structures, and the process-level evaluation of porous materials can begin earlier in a screening.",
  "the isotherm models that non-isothermal process simulators need become available for databases of up to one million structures, and the process-level evaluation of porous materials can begin earlier in a screening.")],
}
for f, pairs in rep.items():
    s = open(T + f).read()
    for a, b in pairs:
        assert s.count(a) == 1, a[:50]; s = s.replace(a, b)
    open(T + f, "w").write(s)
s = open(T + "b1_intro.tex").read(); ab = s[s.index(r"\begin{abstract}") + 16:s.index(r"\end{abstract}")]; nw = len(re.sub(r"\\ce\{[^}]*\}", "X", ab).split())
m = re.search(r"This abstract has (\d+) words", s); open(T + "b1_intro.tex", "w").write(s.replace(m.group(0), "This abstract has %d words" % nw)); print("abstract words", m.group(1), "->", nw)
