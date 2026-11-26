"""Version 66: file names, source-code details (commit, function declaration, line number, compilers, random seeds, class names) removed from the SI and the main text."""
S = "/home/claude/x/v14/c/si/parts/"; M = "/home/claude/x/v66/tex/"
E = {
S + "s01.tex": [
 (r"The same two force-field files, \texttt{force\_field\_mixing\_rules.def} and \texttt{pseudo\_atoms.def}, were used for the grand canonical Monte Carlo (GCMC), Widom, and transition-matrix Monte Carlo (TMMC) simulations. The first file sets the Lennard-Jones (LJ) potentials: they are truncated at the cutoff without a shift, analytical tail corrections are applied, and the parameters of unlike atom types follow the Lorentz--Berthelot mixing rules. The second file sets the masses and the partial charges of the adsorbate sites.",
  r"The same force-field parameters were used for the grand canonical Monte Carlo (GCMC), Widom, and transition-matrix Monte Carlo (TMMC) simulations. The Lennard-Jones (LJ) potentials are truncated at the cutoff without a shift, analytical tail corrections are applied, and the parameters of unlike atom types follow the Lorentz--Berthelot mixing rules."),
 (r"The simulations used the code of Mazur et al.\cite{Mazur2024} (RASPA2\_GC-TMMC, commit fd65f23) with a change of one function declaration, to \texttt{REAL CFBiasingLambda(int system, int comp);}.", r"The simulations used the code of Mazur et al.\cite{Mazur2024}"),
 (r"The TMMC code reports version 2.0.47 and was compiled with gcc 15.1. The saturation simulations and the Widom insertions used RASPA 2.0.50, compiled with gcc 8.5.", r"The TMMC code is a modified RASPA 2.0.47, and the saturation simulations and the Widom insertions used RASPA 2.0.50."),
 (r"which used the installation of the TMMC code with the regular insertion and deletion moves", r"which used the TMMC code with the regular insertion and deletion moves"),
 (r" (line 6960 of \texttt{mc\_moves.c})", r"")],
S + "s04.tex": [
 (r"for which the force-field file has no Lennard-Jones parameters", r"for which the parameter set of this work has no Lennard-Jones parameters"),
 (r" (seed of 42)", r""), (r" (seed of 2025)", r"")],
S + "s05.tex": [
 (r"Each regressor is a HistGradientBoostingRegressor of scikit-learn\cite{Pedregosa2011} (version 1.9.1) with a squared-error loss, 300 iterations, a learning rate of 0.05, at most 31 leaves per tree, at least 20 samples per leaf, no early stopping, and a random state of 0.",
  r"Each regressor is a histogram-based gradient-boosting regressor of scikit-learn\cite{Pedregosa2011} (version 1.9.1) with a squared-error loss, 300 iterations, a learning rate of 0.05, at most 31 leaves per tree, at least 20 samples per leaf, and no early stopping."),
 (r" (RidgeCV of scikit-learn)", r" (scikit-learn)")],
S + "s09.tex": [
 (r"it runs the solver \texttt{lsqnonlin} with three algorithms", r"it runs a nonlinear least-squares solver with three algorithms"),
 (r"The fits of this work were made with a Python port, which runs", r"The fits of this work were made with an implementation in Python, which runs"),
 (r"The port was validated against", r"The Python implementation was validated against")],
S + "s10.tex": [
 (r"with two builds of the code (Section", r"with two versions of RASPA (Section"),
 (r"GCMC simulations with the same build and with loadings", r"GCMC simulations with the same version and with loadings")],
M + "b4_methods.tex": [
 (r"for which the force-field file has no parameters", r"for which the parameter set of this work has no LJ parameters"),
 (r"Each ensemble is a HistGradientBoostingRegressor of scikit-learn", r"Each ensemble is a histogram-based gradient-boosting regressor of scikit-learn")],
}
bad = 0
for f, pairs in E.items():
    s = open(f).read()
    for a, b in pairs:
        if s.count(a) != 1: print("NOT APPLIED", f.split("/")[-1], s.count(a), a[:70]); bad += 1; continue
        s = s.replace(a, b)
    open(f, "w").write(s)
print("edits not applied:", bad)
