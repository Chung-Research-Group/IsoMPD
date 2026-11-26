"""Version 49: the text states only what is established; the history of a correction and the open questions stay in the notes."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v49/tex/"; S = "/home/claude/x/v14/c/si/parts/"
edit(T + "b4_methods.tex", [
 (r"Of these, 32 structures with a low \ce{CO2} uptake, fewer than four \ce{CO2} molecules per simulation cell at saturation, and eight structures that failed a second screening with the four validity checks were removed \fillin[M4]{Reply of 23 Nov: 32 structures were excluded for a low \ce{CO2} uptake and eight by the validity checks. Still open (asked on 23 Nov): the quantity and the threshold of the low uptake (the 32 structures have a \ce{CO2} $\Nmax$ below 4, and all others have 7 or more), and why the checks removed eight structures at this stage although they were applied at the start.}",
  r"Of these, 32 structures with a low \ce{CO2} uptake and eight structures that failed a second screening with the four validity checks were removed \fillin[M4]{Reply of 23 Nov: 32 structures were excluded for a low \ce{CO2} uptake and eight by the validity checks. Still open (asked on 23 Nov): the quantity and the threshold of the low uptake (in the metadata, the 32 structures have a \ce{CO2} $\Nmax$ below 4, and all others have 7 or more), and why the checks removed eight structures at this stage although they were applied at the start.}"),
 (r"(846, of which 32 for a low \ce{CO2} uptake and eight in a second screening with the validity checks)", r"(846; this number includes 32 structures with a low \ce{CO2} uptake and eight that were removed in a second screening with the validity checks)")])
edit(S + "s04.tex", [
 (r"Of these, \V{m4.co2lt4} were excluded for a low \ce{CO2} uptake: they have fewer than four \ce{CO2} molecules per simulation cell at saturation, and \V{m4.allzero} of them take up no molecule of any of the three gases.",
  r"Of these, \V{m4.co2lt4} were excluded for a low \ce{CO2} uptake: in the released metadata, their $\Nmax$ of \ce{CO2} is below 4, and \V{m4.allzero} of them have $\Nmax = 0$ for the three gases.")])
edit(S + "s01.tex", [
 (r"The benchmark GCMC simulations used version 2.0.50, except those of UiO-66, ZIF-9, and ZIF-20 at 298~K, which used version 2.0.47; the isotherm of \ce{N2} in ZIF-9 at 298~K was repeated with version 2.0.50 (Section~\ref{sec:gcmc}).",
  r"The benchmark GCMC simulations (Section~\ref{sec:gcmc}) used version 2.0.50, except those at 298~K of UiO-66, of ZIF-20, and of \ce{CO2} and \ce{CH4} in ZIF-9, which used version 2.0.47.")])
edit(S + "s03.tex", [
 (r" The GCMC isotherm of \ce{N2} in ZIF-9 at 298~K was computed a second time, because the first simulations had not read the framework charges. With the repeated isotherm, the RMSRE is \V{bgi.ZIF9.N2.298.fo}\%, against \V{bgi.ZIF9.N2.278.fo}\% and \V{bgi.ZIF9.N2.318.fo}\% at 278 and 318~K, and the MPD from every macrostate gives \V{iv.ZIF9.N2.1.gcmc}\%. \fillin[SI1]{Asked on 23 Nov: the setting of the framework charges in the other benchmark inputs. \ce{N2} in UiO-66 at 298~K has an RMSRE of \V{bgi.UiO66.N2.298.fo}\%, against \V{bgi.UiO66.N2.278.fo}\% and \V{bgi.UiO66.N2.318.fo}\% at 278 and 318~K.}",
  r" \fillin[SI1]{The GCMC isotherm of \ce{N2} in ZIF-9 at 298~K is the one of 23 Nov, computed with the framework charges; the RMSRE changed from 7.7\% to \V{bgi.ZIF9.N2.298.fo}\%, and the MPD from every macrostate gives \V{iv.ZIF9.N2.1.gcmc}\%. Asked on 23 Nov: the setting of the framework charges in the other benchmark inputs. \ce{N2} in UiO-66 at 298~K has an RMSRE of \V{bgi.UiO66.N2.298.fo}\%, against \V{bgi.UiO66.N2.278.fo}\% and \V{bgi.UiO66.N2.318.fo}\% at 278 and 318~K.}")])
print("ok")
