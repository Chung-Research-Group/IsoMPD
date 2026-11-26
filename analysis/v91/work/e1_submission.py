"""Version 91 (submission to J. Chem. Theory Comput.): main text. Removes the author notes, the sentences that rest on the removed SI sections, and the pending process evaluation;
equal contribution and author contributions; data availability; disclosure of the AI tool."""
from pathlib import Path
import re
T = "/home/claude/x/v91/tex/"
def sub(f, a, b, n=1):
    p = Path(T + f); s = p.read_text(); assert s.count(a) == n, (f, a[:70], s.count(a)); p.write_text(s.replace(a, b))
def drop_note(f, key):
    p = Path(T + f); s = p.read_text(); i = s.find("\\fillin[" + key + "]{"); assert i >= 0, (f, key); j = s.find("{", i) + 1; d = 1
    while d: d += (s[j] == "{") - (s[j] == "}"); j += 1
    a = i - 1 if s[i - 1] == " " else i      # one space before the note goes with it
    p.write_text(s[:a] + s[j:]); return s[i:j]
# --- notes of the introduction
for k in ("J1", "M31", "M2", "X1", "M26"): drop_note("b1_intro.tex", k)
sub("b1_intro.tex", "We then examine the contributions of the inputs and of the regression target, fit the isotherm models", "We then examine the contributions of the inputs, fit the isotherm models")
# --- Results
sub("b3_results_b.tex", " $\\Usat$ adds no cost, because the saturation simulation reports it, and it lowers the errors for the three gases in the cross-validation as well (Table~\\SIref{tab:cvtemp}).", " $\\Usat$ adds no cost, because the saturation simulation reports it.")
s = Path(T + "b3_results_b.tex").read_text(); a = s.find("The function $K$ is not the only target that reaches this accuracy."); b = s.find("An isotherm target gives one temperature.", a) + len("An isotherm target gives one temperature."); assert a > 0 and b > a and s[b:b + 2] == "\n\n" and s[a - 2:a] == "\n\n"
Path(T + "b3_results_b.tex").write_text(s[:a] + s[b + 2:])
sub("b3_results_b.tex", " A third simulated quantity at intermediate loading would lower the errors further. With $K$ at half of the largest loading as an additional input, taken here from the reference MPDs, the errors in a cross-validation fall to 3.7\\%, 2.7\\%, and 1.4\\% (Section~\\SIref{sec:third}); this input was not simulated separately.", "")
sub("b3_results_b.tex", "The models are specific to the adsorbate and were tested on one database. Trained on two of the gases, the $K(x)$ model predicts the third with 1.3 to 2.1 times the errors of the model trained on that gas, so that a new adsorbate needs reference MPDs of its own (Table~\\SIref{tab:transfer}). The distance of a MOF to the training MOFs in the space of the input quantities is a weak indicator of its error (Table~\\SIref{tab:domain}). TMMC simulations for a random sample of the structures therefore need to be run as a check before the models are applied to another database. The data set was not filtered by pore access (Section~\\SIref{sec:access}).",
    "The models were tested on one database. Each model is trained on the reference MPDs of one adsorbate, so that a new adsorbate needs reference MPDs of its own. TMMC simulations for a random sample of the structures need to be run as a check before the models are applied to another database. The data set was not filtered by pore access.")
drop_note("b3_results_b.tex", "P2"); drop_note("b3_results_b.tex", "Z1")
sub("b3_results_b.tex", "The accuracy comes from the simulated inputs and from a target that is scaled by the two limits of the isotherm.", "The accuracy comes from the simulated inputs.")
# --- Methods
drop_note("b4_methods.tex", "N1"); drop_note("b4_methods.tex", "C1")
sub("b4_methods.tex", " The isotherm files of the process evaluation were written before the insertions with 10,000 cycles were available, so that they come from the models trained with the inputs from the insertions with 100,000 cycles.", "")
sub("b4_methods.tex", " For a cell twice as large, the predicted isotherm changes by a median of 0.4\\%, 0.4\\%, and 0.3\\% (\\ce{CO2}, \\ce{CH4}, and \\ce{N2}), and this change comes from the number of macrostates alone (Section~\\SIref{sec:access}).", "")
sub("b4_methods.tex", " As a control for the target, GBT with the same inputs were also trained on the isotherm at 298~K itself, as the loading at fixed pressures relative to Henry's law and as the fractional loading at fixed reduced pressures (Section~\\SIref{sec:poly}).", "")
sub("b4_methods.tex", "adds a free-volume factor for the volume of the adsorbed molecules (Section~\\SIref{sec:models}).", "adds a free-volume factor for the volume of the adsorbed molecules.")
s = Path(T + "b4_methods.tex").read_text(); a = s.find("The package IsoMPD contains the three models, the reweighting, the fit, and the export of the parameters."); b = s.find("\n", a); para = s[a:b]
assert para.rstrip().endswith("."), para[-80:]
Path(T + "b4_methods.tex").write_text(s[:b] + " The analysis scripts and the package IsoMPD were written with the assistance of an AI tool (see Acknowledgments)." + s[b:])
# --- back matter
s = Path(T + "b5_back.tex").read_text(); a = s.find("The MPDs, macrostate energies and their variances,"); b = s.find("\\subsection{Supporting Information}"); assert 0 < a < b
new = ("The MPDs, macrostate energies and their variances, Widom results, saturation loadings and energies, transition probabilities of the sampled macrostates, descriptors, data split, trained models, predictions, timings, and GCMC benchmark data will be deposited on Zenodo upon publication. "
       "The analysis and figure scripts (\\url{https://github.com/siahthong/MPD_MLprediction}) and the package IsoMPD (\\url{https://github.com/mtap-research/IsoMPD}; version 0.5.0, with the models of this article, which were trained on the 1,470 training MOFs) will be made public at the same time. "
       "Until then, the data and the code are available from the corresponding author on request.\n\n")
s = s[:a] + new + s[b:]
a = s.find("Simulation details and force field;"); b = s.find("(PDF)", a) + 5
s = s[:a] + "Simulation details and force field; assembly of the MPDs, test of the sampling interval, and truncation at the largest macrostate; comparison with GCMC; data set, clusters of related structures, sets, and the test set as one draw; errors of the models and of the predicted MPDs, Widom-only model, extended model and its cross-validation, and length of the Widom insertions; temperature extrapolation; process-relevant quantities, isotherm-model fits, and the package IsoMPD; computational cost (PDF)" + s[b:]
Path(T + "b5_back.tex").write_text(s)
drop_note("b5_back.tex", "A2")
sub("b5_back.tex", "T.S.: methodology, formal analysis, investigation, data curation, writing (original draft), writing (review and editing), visualization. M.H.: methodology. Y.G.C.:", "$^{\\ddagger}$T.S. and M.H. contributed equally to this work. T.S.: formal analysis, investigation, data curation, writing (original draft), writing (review and editing). M.H.: methodology, investigation, formal analysis. Y.G.C.:")
note = drop_note("b5_back.tex", "A1")
sub("b5_back.tex", "(KSC-2025-CRE-0496).", "(KSC-2025-CRE-0496). The authors used Claude (Anthropic) in November 2026 to write and run the scripts for the data analysis, the training and evaluation of the regression models, and the figures, to develop the package IsoMPD, and to draft and revise the text of the manuscript and the Supporting Information. The simulations were run by the authors. The authors reviewed and edited all content and take full responsibility for it.")
left = [(f, m) for f in ("b1_intro.tex", "b2_results_a.tex", "b3_results_b.tex", "b4_methods.tex", "b5_back.tex") for m in re.findall(r"\\fillin\[([^\]]*)\]", Path(T + f).read_text())]
print("notes left in the main text:", left)
