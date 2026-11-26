"""Version 94, step 4: follow-up of the flow edits after reading the rebuilt text.
The paragraph on GCMC at one temperature opens with the route and its computational cost (the comparison that the paragraph makes), then gives its accuracy."""
import pathlib
p = pathlib.Path("/home/claude/x/v94/tex/b3_results_b.tex"); s = p.read_text()
a = ("The fit at 298~K, moved to other temperatures with the heat of adsorption from the Widom insertion, gives 6.9\\%, 4.7\\%, and 2.8\\% at 250~K and 4.5\\%, 3.4\\%, and 2.2\\% at 350~K. At these two temperatures, the extended $K(x)$ model gives 6.9\\%, 5.4\\%, and 3.3\\% and 5.5\\%, 5.4\\%, and 3.1\\%. "
     "GCMC at one temperature with the heat of adsorption from a Widom insertion needs approximately 11 core-hours per MOF, which is 2.9 times the computational cost of the inputs of the two models. ")
b = ("GCMC at one temperature with the heat of adsorption from a Widom insertion needs approximately 11 core-hours per MOF, which is 2.9 times the computational cost of the inputs of the two models. "
     "The fit at 298~K, moved to other temperatures with this heat of adsorption, gives 6.9\\%, 4.7\\%, and 2.8\\% at 250~K and 4.5\\%, 3.4\\%, and 2.2\\% at 350~K. At these two temperatures, the extended $K(x)$ model gives 6.9\\%, 5.4\\%, and 3.3\\% and 5.5\\%, 5.4\\%, and 3.1\\%. ")
assert s.count(a) == 1
p.write_text(s.replace(a, b)); print("ok")
