"""Version 65: the longest sentences of the SI split after the style guide (no number, citation, or label changes)."""
D = "/home/claude/x/v14/c/si/parts/"
E = {
"s01.tex": [(r"for a deletion, where $V$ is the volume", r"for a deletion. Here $V$ is the volume")],
"s04.tex": [
 (r"1\%); tolerances of 0.2~\AA{} and 5\% link", r"1\%). Tolerances of 0.2~\AA{} and 5\% link"),
 (r"The change comes from the \V{ck.testhas} MOFs: their errors are", r"The change comes from the \V{ck.testhas} MOFs. Their errors are"),
 (r"without them, whereas the errors of the other \V{ck.testno} MOFs are", r"without them. The errors of the other \V{ck.testno} MOFs are"),
 (r"trained on the other four, so that every one of the \V{w.n} structures is predicted once", r"trained on the other four. Every one of the \V{w.n} structures is thus predicted once"),
 (r"for the same structures; the median paired differences of the $K(x)$ model to it are", r"for the same structures. The median paired differences of the $K(x)$ model to it are"),
 (r"percentage points, and the $K(x)$ model is the more accurate of the two for \V{cvl.CO2.frac}", r"percentage points. The $K(x)$ model is the more accurate of the two for \V{cvl.CO2.frac}")],
"s05.tex": [
 (r"none for \ce{CO2}); it is then passed to the regressors", r"none for \ce{CO2}). It is then passed to the regressors"),
 (r"and N of \ce{N2}), computed with the energy-grid procedure", r"and N of \ce{N2}). The histograms were computed with the energy-grid procedure"),
 (r"independent sites; for the noninteger", r"independent sites. For the noninteger"),
 (r"input combinations, Table~\ref{tab:routes} adds", r"input combinations. Table~\ref{tab:routes} adds"),
 (r"with a step, Table~\ref{tab:paired} gives", r"with a step. Table~\ref{tab:paired} gives"),
 (r"with its own $K(0)$ and $\Nmax$, and the energy per molecule was taken as", r"with its own $K(0)$ and $\Nmax$. The energy per molecule was taken as"),
 (r"and $\Usat$; a $\Usat$ that is not defined was replaced by $\UW$", r"and $\Usat$. A $\Usat$ that is not defined was replaced by $\UW$"),
 (r"percentage points: the polynomial is the more accurate for \ce{CO2}", r"percentage points. The polynomial is the more accurate for \ce{CO2}"),
 (r"of the reference MPDs of the 2,064 MOFs and for \V{mo.CO2.kn3}, \V{mo.CH4.kn3}, and \V{mo.N2.kn3} of the 201 MPDs predicted by the $K(x)$ model (extended", r"of the reference MPDs of the 2,064 MOFs. Of the 201 MPDs predicted by the $K(x)$ model, the numbers are \V{mo.CO2.kn3}, \V{mo.CH4.kn3}, and \V{mo.N2.kn3} (extended"),
 (r"is the variance of $N$; the steps that some of these MPDs give", r"is the variance of $N$. The steps that some of these MPDs give"),
 (r"and not on simulated ones: for the training MOFs, the predictions", r"and not on simulated ones. For the training MOFs, the predictions"),
 (r"are different statistics: the values of the test set are medians", r"are different statistics. The values of the test set are medians"),
 (r"of the other two gases, with $K(0)$ and $\Nmax$ per mass of the simulation cell as in the $K(x)$ model.", r"of the other two gases. $K(0)$ and $\Nmax$ enter per mass of the simulation cell, as in the $K(x)$ model."),
 (r"of the third gas, and one model was trained on the three gases together", r"of the third gas. One model was also trained on the three gases together"),
 (r"from quartile to quartile, and the rank correlation between", r"from quartile to quartile. The rank correlation between")],
"s08.tex": [
 (r"with the first-order extrapolation; Figure~\Mref{fig:temperature} of the main text shows", r"with the first-order extrapolation. Figure~\Mref{fig:temperature} of the main text shows"),
 (r"of the reference MPDs of the data set; at 30~bar the values are", r"of the reference MPDs of the data set. At 30~bar the values are")],
"s09.tex": [
 (r"selectivities, defined as the ratio of the single-component uptakes at the same pressure, at 1~bar and at 0.1~bar.", r"selectivities at 1~bar and at 0.1~bar. Each selectivity is the ratio of the single-component uptakes at the same pressure."),
 (r"to 100~bar and fitted with the isotherm-fitting procedure of our process simulations", r"to 100~bar. They were fitted with the isotherm-fitting procedure of the process simulations of this group"),
 (r"~mol/kg, and the model with the smaller root-mean-square error, $[\mathrm{SSE}/(50 - 2n)]^{1/2}$ with the sum of squared residuals SSE and the number of sites $n$, is kept.", r"~mol/kg. The model with the smaller root-mean-square error is kept; this error is $[\mathrm{SSE}/(50 - 2n)]^{1/2}$ with the sum of squared residuals SSE and the number of sites $n$."),
 (r"for the affinity $b_0$; the dual-site fit starts from", r"for the affinity $b_0$. The dual-site fit starts from"),
 (r"less closely: the working capacities between", r"less closely. The working capacities between"),
 (r"their variances, reweights it to isotherms at requested temperatures and pressures, and reports the probability", r"their variances and reweights it to isotherms at requested temperatures and pressures. It also reports the probability")],
"s10.tex": [
 (r"to the cost of the saturation GCMC simulation, taken as the geometric mean over the four benchmark structures.", r"to the cost of the saturation GCMC simulation. This ratio is the geometric mean over the four benchmark structures."),
 (r"belong to this protocol: with the 30,000 cycles", r"belong to this protocol. With the 30,000 cycles"),
 (r"core-hours per MOF, and whether MPDs from such simulations", r"core-hours per MOF. Whether MPDs from such simulations"),
 (r"for the extended $K(x)$ model, and the prediction of the MPDs and of the isotherms at three temperatures takes", r"for the extended $K(x)$ model. The prediction of the MPDs and of the isotherms at three temperatures takes"),
 (r"with the full training set 1.6 million; GCMC at one temperature would cost", r"with the full training set 1.6 million. GCMC at one temperature would cost")],
}
bad = 0
for f, pairs in E.items():
    s = open(D + f).read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT APPLIED", f, s.count(a), a[:70]); bad += 1; continue
        s = s.replace(a, b)
    open(D + f, "w").write(s)
print("edits not applied:", bad)
