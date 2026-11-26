"""Version 95, step 2: sentences longer than 45 words that step 1 introduced are split. No value changes."""
import pathlib
T = pathlib.Path("/home/claude/x/v95/tex")
E = {
"b4_methods.tex": [
 ("are attempted but never carried out, so that the simulation stays at $N$ molecules and records only how often such a move would be accepted; translation, rotation, reinsertion, and these trial moves were selected with equal probability.",
  "are attempted but never carried out. The simulation thus stays at $N$ molecules and records only how often such a move would be accepted. Translation, rotation, reinsertion, and these trial moves were selected with equal probability."),
],
"b2_results_a.tex": [
 ("for 84\\% to 88\\% of the 1,315 clusters, and the median paired differences are $-12.0$", "for 84\\% to 88\\% of the 1,315 clusters. The median paired differences are $-12.0$"),
 ("and 2.0\\% to 2.7\\% for \\ce{N2}, and those of the $K(x)$ model 7.1\\% to 9.2\\%,", "and 2.0\\% to 2.7\\% for \\ce{N2}. Those of the $K(x)$ model span 7.1\\% to 9.2\\%,"),
 ("When the 183 structures that share a cluster with a test MOF are added to the training set, the errors of the 53 test MOFs that have such a structure in their cluster fall from 5.1\\%, 4.7\\%, and 1.5\\% to 2.9\\%, 2.5\\%, and 0.9\\% with the extended $K(x)$ model and from 8.0\\%, 5.2\\%, and 2.6\\% to 5.5\\%, 3.6\\%, and 1.5\\% with the $K(x)$ model.",
  "When the 183 structures that share a cluster with a test MOF are added to the training set, the errors of the 53 test MOFs that have such a structure in their cluster fall from 5.1\\%, 4.7\\%, and 1.5\\% to 2.9\\%, 2.5\\%, and 0.9\\% with the extended $K(x)$ model. With the $K(x)$ model, they fall from 8.0\\%, 5.2\\%, and 2.6\\% to 5.5\\%, 3.6\\%, and 1.5\\%."),
 ("and 6.0\\%, 4.9\\%, and 2.3\\% with them, and those of the $K(x)$ model are 6.7\\%,", "and 6.0\\%, 4.9\\%, and 2.3\\% with them. Those of the $K(x)$ model are 6.7\\%,"),
 ("and 2.0\\% to 2.5\\% for \\ce{N2}, and those of the $K(x)$ model are 6.3\\% to 7.1\\%,", "and 2.0\\% to 2.5\\% for \\ce{N2}. Those of the $K(x)$ model are 6.3\\% to 7.1\\%,"),
],
"b3_results_b.tex": [
 ("with those from the reference MPDs, and those from the $K(x)$ model of 0.94 and 0.95. For the ideal \\ce{CO2}/\\ce{N2} and \\ce{CO2}/\\ce{CH4} selectivities at 1 and 0.1~bar, the coefficients are 0.96 to 0.98 and 0.91 to 0.97",
  "with those from the reference MPDs. The coefficients of the $K(x)$ model are 0.94 and 0.95. For the ideal \\ce{CO2}/\\ce{N2} and \\ce{CO2}/\\ce{CH4} selectivities at 1 and 0.1~bar, the coefficients of the two models are 0.96 to 0.98 and 0.91 to 0.97"),
 ("agree with median errors of 8\\% and 12\\%, and the competitive selectivities for 15\\% \\ce{CO2} in \\ce{N2}", "agree with median errors of 8\\% and 12\\%. The competitive selectivities for 15\\% \\ce{CO2} in \\ce{N2}"),
 ("those of the reference MPDs (2.2\\% and 2.7\\%), so that a prediction does not replace the simulation of a selected MOF.", "those of the reference MPDs (2.2\\% and 2.7\\%). A prediction therefore does not replace the simulation of a selected MOF."),
],
}
n = 0
for f, pairs in E.items():
    s = (T / f).read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (f, s.count(a), a[:70])
        s = s.replace(a, b); n += 1
    (T / f).write_text(s)
print("splits:", n)
