"""Version 49: replies of the student to the notes (M4, SI1, SI3, SI5) and the comments of the student on the text (15 of 42 apply to version 48)."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v49/tex/"; S = "/home/claude/x/v14/c/si/parts/"
# ---------------- main text
edit(T + "b1_intro.tex", [
 (r"A GCMC simulation fixes the pressure and temperature of a gas reservoir and lets the number of adsorbed molecules, $N$, fluctuate;",
  r"A GCMC simulation fixes the chemical potential, which is set by the pressure of a gas reservoir, the volume, and the temperature and lets the number of adsorbed molecules, $N$, fluctuate;"),
 (r"Four numbers from two short simulations, which describe the two ends of the isotherm, predict the rest of it", r"Four quantities from two short simulations, which describe the two ends of the isotherm, predict the rest of it")])
edit(T + "b3_results_b.tex", [(r"Four numbers from two short simulations, which describe the two ends of the isotherm, are sufficient", r"Four quantities from two short simulations, which describe the two ends of the isotherm, are sufficient")])
edit(T + "b4_methods.tex", [
 (r"Equations~\ref{eq:mpd} to \ref{eq:pn} are exact for a rigid framework in contact with an ideal-gas reservoir. The last term of eq~\ref{eq:reweight} is the first-order term of an expansion in the temperature. Assumptions about the adsorbed phase enter only through the closure in the last paragraph of the section.",
  r"The relations of this section between the MPD, the insertion factor, and the isotherm (eqs~\ref{eq:mpd} to \ref{eq:pn}) are exact for a rigid framework in contact with an ideal-gas reservoir. The temperature dependence is a first-order expansion (last term of eq~\ref{eq:reweight}). Assumptions about the adsorbed phase enter only through the closure in the last paragraph of the section."),
 (r"First, the MPD is recovered from $K$,", r"First, $K$ determines the MPD,"),
 (r"Second, at $N = 0$ the average in eq~\ref{eq:K} is that of a Widom insertion in the empty framework,", r"Second, the Henry coefficient fixes $K(0)$. At $N = 0$, the average in eq~\ref{eq:K} is that of a Widom insertion in the empty framework,"),
 (r"In terms of the function", r"The quantity that the regression predicts is the function"),
 (r"which is the change of the excess chemical potential with loading, the lattice gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework: one fixed function of $N/N_{\mathrm{s}}$.",
  r"the change of the excess chemical potential with loading in units of the thermal energy. The Langmuir form gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework: one fixed function of $N/N_{\mathrm{s}}$."),
 (r"Deviations of $g$ from the lattice form reflect", r"Deviations of $g$ from the Langmuir form reflect"),
 (r"Simulations were run at every fourth macrostate, approximately 119,000 in all. The product", r"Simulations were run at every fourth macrostate, approximately 119,000 in all. Equation~\ref{eq:db} needs the insertion probability at $N$ and the deletion probability at $N + 1$, and the two are not both available when only every fourth macrostate is simulated. The product"),
 (r"were removed to limit the number of macrostates \fillin[M4]{The metadata list 2,135 structures. The filters named in the reply of 19 Nov do not account for the 40 that were removed: 32 have a \ce{CO2} $\Nmax$ below 4 (27 of them have $\Nmax = 0$ for all gases), and 8 others. State the criterion.}, as were 31 structures",
  r"were removed to limit the number of macrostates, which left 2,135. Of these, 32 structures with a low \ce{CO2} uptake, fewer than four \ce{CO2} molecules per simulation cell at saturation, and eight structures that failed a second screening with the four validity checks were removed \fillin[M4]{Reply of 23 Nov: 32 structures were excluded for a low \ce{CO2} uptake and eight by the validity checks. Still open (asked on 23 Nov): the quantity and the threshold of the low uptake (the 32 structures have a \ce{CO2} $\Nmax$ below 4, and all others have 7 or more), and why the checks removed eight structures at this stage although they were applied at the start.}, as were 31 structures"),
 (r"(846; \fillin[M4]{40 of the 846 by the criterion that the note in the text asks for})", r"(846, of which 32 for a low \ce{CO2} uptake and eight in a second screening with the validity checks)")])
# after eq 8 the sentence must still read well: check the text around the equation
s = open(T + "b4_methods.tex").read(); i = s.index("The quantity that the regression predicts is the function"); print("G:", " ".join(s[i:i + 620].split()))
# ---------------- SI
edit(S + "s01.tex", [
 (r"\fillin[SI5]{State the Monte Carlo moves and their probabilities in the GCMC simulations (saturation runs and benchmark isotherms) and the version of RASPA~2 used for the GCMC and Widom simulations.}",
  r"The saturation simulations and the benchmark GCMC simulations used translation, rotation, reinsertion, and insertion or deletion moves, selected with equal probability. The saturation simulations and the Widom insertions used RASPA 2.0.50. The benchmark GCMC simulations used version 2.0.50, except those of UiO-66, ZIF-9, and ZIF-20 at 298~K, which used version 2.0.47; the isotherm of \ce{N2} in ZIF-9 at 298~K was repeated with version 2.0.50 (Section~\ref{sec:gcmc}).")])
edit(S + "s03.tex", [
 (r" \fillin[SI3]{Panel c is drawn from the published ZIF-20 structure distributed with RASPA, which has the composition, cell volume, and density of the database entry; replace it with a render of 2007[Zn][lta]3[ASR]1.cif.}}",
  r" Panel c shows the conventional cubic cell of the database entry, which is stored as its primitive cell, with the largest cavity at the center of the cell.}"),
 (r"\fillin[SI1]{Check the GCMC isotherm of \ce{N2} in ZIF-9 at 298~K.} Over the twelve cases of each gas,", r"Over the twelve cases of each gas,"),
 (r"Two cases stand out. For \ce{CO2} in MFU-5 the RMSRE is", r"One system has larger errors. For \ce{CO2} in MFU-5 the RMSRE is"),
 (r"For \ce{N2} in ZIF-9 at 298~K it is \V{bgi.ZIF9.N2.298.fo}\%; this case does not come from the sparse sampling, because the MPD from every macrostate gives \V{iv.ZIF9.N2.1.gcmc}\%, and the MPD of the data set agrees with GCMC at 278 and 318~K within \V{bgi.ZIF9.N2.278.fo}\% and \V{bgi.ZIF9.N2.318.fo}\%.",
  r"The GCMC isotherm of \ce{N2} in ZIF-9 at 298~K was computed a second time, because the first simulations had not read the framework charges. With the repeated isotherm, the RMSRE is \V{bgi.ZIF9.N2.298.fo}\%, against \V{bgi.ZIF9.N2.278.fo}\% and \V{bgi.ZIF9.N2.318.fo}\% at 278 and 318~K, and the MPD from every macrostate gives \V{iv.ZIF9.N2.1.gcmc}\%. \fillin[SI1]{Asked on 23 Nov: the setting of the framework charges in the other benchmark inputs. \ce{N2} in UiO-66 at 298~K has an RMSRE of \V{bgi.UiO66.N2.298.fo}\%, against \V{bgi.UiO66.N2.278.fo}\% and \V{bgi.UiO66.N2.318.fo}\% at 278 and 318~K.}")])
edit(S + "s04.tex", [
 (r"were then removed to limit the number of macrostates. \fillin[M4]{The released metadata list \V{m4.meta} structures. State the criteria that removed the \V{m4.n} others: \V{m4.co2lt4} of them have a \ce{CO2} $\Nmax$ below 4, of which \V{m4.allzero} have $\Nmax = 0$ for the three gases; the other \V{m4.nother} are \V{m4.others}.}",
  r"were then removed to limit the number of macrostates, which left \V{m4.meta} structures. Of these, \V{m4.co2lt4} were excluded for a low \ce{CO2} uptake: they have fewer than four \ce{CO2} molecules per simulation cell at saturation, and \V{m4.allzero} of them take up no molecule of any of the three gases. A second screening with the four validity checks removed \V{m4.nother} more (\V{m4.others}). \fillin[M4]{Still open (asked on 23 Nov): the quantity and the threshold of the low uptake, and why the validity checks removed structures at this stage although they were applied at the start.}")])
edit(S + "s09.tex", [
 (r"For each of the other temperatures, one factor that scales the pressure is fitted so that this model reproduces the isotherm, and the heat of adsorption is fitted to these factors. The parameters are then fitted again to the isotherms at the three temperatures on the scaled pressures.",
  r"For each of the other temperatures, one factor that scales the pressure is fitted so that the model fitted at 278~K reproduces the isotherm at that temperature, and the heat of adsorption is fitted to the temperature dependence of these factors. The parameters are then refined on the isotherms at the three temperatures, with the pressures scaled by this temperature dependence.")])
# SI figure of the process quantities: ideal selectivities named in the panel titles
p = "/home/claude/x/v14/c/figs/fig_process_si.py"; s = open(p).read(); L = s.split("\n"); n = 0
for i in (6, 7):
    for g in ("N$_2$", "CH$_4$"):
        a = f'"CO$_2$/{g} selectivity"'; n += L[i].count(a); L[i] = L[i].replace(a, f'"Ideal CO$_2$/{g} selectivity"')
assert n == 4; open(p, "w").write("\n".join(L)); print("edits applied; panel titles changed:", n)
