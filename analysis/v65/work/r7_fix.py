"""Version 65: corrections after a reading of the rewritten text against version 64 (claims that the rewrite had changed in strength or precision)."""
import re
D = "/home/claude/x/v65/tex/"
def sub(f, pairs):
    s = open(D + f).read()
    for a, b in pairs: assert s.count(a) == 1, (f, a[:60], s.count(a)); s = s.replace(a, b)
    open(D + f, "w").write(s); return s
s = sub("b1_intro.tex", [
 (r"Against GCMC simulations of 20 of these MOFs, the errors are 7.7\%, 6.0\%, and 4.1\%.", r"Against GCMC simulations of 20 of these MOFs at 250, 298, and 350~K, the median errors are 7.7\%, 6.0\%, and 4.1\%."),
 (r"Distributions have also been predicted, but not the MPD. One model predicts", r"Spatial distributions have also been predicted. One model predicts")])
ab = s[s.index(r"\begin{abstract}") + 16:s.index(r"\end{abstract}")]; nw = len(re.sub(r"\\ce\{[^}]*\}", "X", ab).split())
m = re.search(r"This abstract has (\d+) words", s); s = s.replace(m.group(0), "This abstract has %d words" % nw); open(D + "b1_intro.tex", "w").write(s); print("abstract words", m.group(1), "->", nw)
sub("b4_methods.tex", [(r"For the test MOFs with GCMC isotherms, the RMSRE was also computed relative to the GCMC loadings.", r"For the 20 test MOFs with GCMC isotherms, the RMSRE was also computed relative to the GCMC loadings at their eight pressures.")])
