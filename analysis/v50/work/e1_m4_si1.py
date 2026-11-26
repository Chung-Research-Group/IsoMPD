"""Version 50: reply of T. Siah of 23 Nov (17:13) to the three questions on M4 and SI1."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v50/tex/"; S = "/home/claude/x/v14/c/si/parts/"
s = open(T + "b4_methods.tex").read()
a = s.index(r"were removed, which left 2,910. Structures with $\Nsat \geq 200$"); b = s.index("The data set has 2,064 structures.")
new = (r"were removed, which left 2,910 \fillin[M4]{Reply of 23 Nov: MOFClassifier and the removal of the structures with open metal sites left 2,931 structures for the saturation simulations; the other three checks were applied later and removed eight of 2,103 structures. Confirm that 2,910 of the 8,856 entries pass the four checks and have no open metal sites. Confirm also the 8,856: the information file of CoRE-MOF-Tools lists 8,857 entries.}. "
       r"Structures were then removed when $\Nsat \geq 200$ molecules per simulation cell for any gas, to limit the number of macrostates, or when $\Nmax$ of \ce{CO2} is below 4, which left 2,095. Of these, 31 contain an element for which the force field has no parameters and were removed. ")
s = s[:a] + new + s[b:]
c = r"and when $\Nsat$ of a gas is 200 or more or an element has no force-field parameters (846; this number includes 32 structures with a low \ce{CO2} uptake and eight that were removed in a second screening with the validity checks);"
assert s.count(c) == 1; s = s.replace(c, r"and when $\Nsat$ of a gas is 200 or more, $\Nmax$ of \ce{CO2} is below 4, or an element has no force-field parameters (846);")
open(T + "b4_methods.tex", "w").write(s)
s = open(S + "s04.tex").read()
a = s.index("These filters left 2,910 structures."); b = s.index(r"Of the \V{br.before} structures that passed the selection,")
new = (r"These filters left 2,910 structures \fillin[M4]{Confirm that 2,910 of the 8,856 entries pass the four checks and have no open metal sites, and confirm the 8,856: the information file of CoRE-MOF-Tools lists 8,857 entries.}. "
       r"Structures were then removed when $\Nsat \geq 200$ molecules per simulation cell for any gas, to limit the number of macrostates, or when $\Nmax$ of \ce{CO2} is below 4. "
       r"The filters were applied in another order. MOFClassifier and the removal of the structures with open metal sites came first and left 2,931 structures for the saturation simulations. The criterion on $\Nsat$ then left \V{m4.meta} structures, and the criterion on $\Nmax$ of \ce{CO2} removed \V{m4.co2lt4} of them, of which \V{m4.allzero} have $\Nmax = 0$ for the three gases. The other three validity checks were applied last and removed eight structures (\V{m4.others}), which left \V{br.before}. ")
s = s[:a] + new + s[b:]; open(S + "s04.tex", "w").write(s)
s = open(S + "s03.tex").read()
a = s.index(r"\fillin[SI1]{"); b = s.index("}", s.index(r"at 278 and 318~K.", a)) + 1
new = (r"\fillin[SI1]{The GCMC isotherm of \ce{N2} in ZIF-9 at 298~K is the corrected one of 23 Nov (RMSRE 7.7\% before, \V{bgi.ZIF9.N2.298.fo}\% now). Reply of 23 Nov: the GCMC inputs at 298~K of \ce{N2} and \ce{CH4} in UiO-66 and of \ce{CH4} in ZIF-9 also did not read the framework charges. The \ce{CH4} model has no charges, so that these isotherms are not affected. "
       r"\ce{N2} in UiO-66 at 298~K is affected (RMSRE \V{bgi.UiO66.N2.298.fo}\%, against \V{bgi.UiO66.N2.278.fo}\% and \V{bgi.UiO66.N2.318.fo}\% at 278 and 318~K): replace this isotherm, its entries in Tables~\ref{tab:interval} and \ref{tab:gcmc}, and the RASPA version in Section~\ref{sec:sim} when the repeated simulations arrive.}")
print("old note:", s[a:b][:160], "…"); s = s[:a] + new + s[b:]; open(S + "s03.tex", "w").write(s)
q = "/home/claude/x/v14/c/si/si_v48.py"; t = open(q).read().rstrip("\n")
t += '\nassert (V["br.before"], V["br.n"], V["w.n"], V["m4.allzero"]) == ("2,095", "31", "2,064", "27"), ("version 50, Methods and SI S4: selection counts", V["br.before"], V["br.n"], V["w.n"], V["m4.allzero"])\n'
open(q, "w").write(t); print("ok")
