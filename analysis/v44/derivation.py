"""Version 44: the derivation of K(N) and of the K(x) model in the main text is given step by step, as in version 35
(MPD, the function K(N), reweighting, closed forms and the empirical closure). The SI section on the relations is reduced to what the main text does not contain."""
T = "/home/claude/x/v44/tex/"; P = "/home/claude/x/v14/c/si/parts/"

def sub1(t, old, new, name):
    assert t.count(old) == 1, (name, t.count(old)); return t.replace(old, new)

f = T + "b4_methods.tex"; t = open(f).read()
a = t.index(r"\subsection{The MPD between the Henry Limit and Saturation}"); b = t.index(r"\begin{figure}[H]", a)
assert "fig_workflow.pdf" in t[b:b + 80]
NEW = r"""\subsection{MPD, Insertion Factor, and Isotherm}

This section collects the relations between the MPD, the Widom insertion, and the isotherm on which the rest of the work rests. Equations~\ref{eq:mpd} to \ref{eq:pn} are exact for a rigid framework in contact with an ideal-gas reservoir. The last term of eq~\ref{eq:reweight} is the first-order term of an expansion in the temperature. Assumptions about the adsorbed phase enter only through the closure in the last paragraph of the section.

\paragraph{MPD.} Consider a rigid framework in a simulation cell of volume $V$ in contact with a gas reservoir at temperature $T$ and pressure $P$. A macrostate is the set of all configurations with the same number of adsorbed molecules $N$ in the cell, and the MPD, $\Pi_N(T,P)$, is the probability of macrostate $N$ in the grand canonical ensemble. For rigid adsorbate molecules,\cite{Frenkel2002}
\begin{equation}
\Pi_N(T,P) = \frac{1}{\Xi}\,\frac{(\beta P)^N}{N!}\,Z_N , \qquad Z_N = \int \mathrm{e}^{-\beta\,\mathcal{U}(\mathbf{s}^N)}\,\mathrm{d}\mathbf{s}^N ,
\label{eq:mpd}
\end{equation}
where $\beta = 1/k_{\mathrm{B}}T$, $\Xi$ normalizes the distribution, and $Z_N$ is the configuration integral over the positions and orientations $\mathbf{s}^N$ of the $N$ molecules in the cell, with $Z_0 = 1$. The potential energy $\mathcal{U}$ contains the interactions of the molecules with the framework and with each other. The MPD was computed once for each gas and framework, at the reference state $T_0 = 298$~K and $P_0 = 0.1$~bar, for $N = 0$ to a largest macrostate $\Nmax$. Unless another state is given, $\Pi(N)$ and the function $K(N)$ defined below are those of the reference state.

\paragraph{The function $K(N)$.} The ratio of successive probabilities at a state $(T,P)$ defines
\begin{equation}
K(N) \equiv (N+1)\,\frac{\Pi(N+1)}{\Pi(N)} = \beta P\,\frac{Z_{N+1}}{Z_N} = \beta P V\left\langle \mathrm{e}^{-\beta\,\Delta\mathcal{U}} \right\rangle_N .
\label{eq:K}
\end{equation}
The last equality is the test-particle relation of Widom.\cite{Widom1963,Frenkel2002} Here $\Delta\mathcal{U}$ is the energy of one additional molecule, placed at a random position and with a random orientation in the cell, with the framework and with the $N$ adsorbed molecules, and the average runs over these insertions and over the canonical ensemble of the $N$ molecules. $K(N)$ is therefore the Widom insertion factor at loading $N$, multiplied by the number of ideal-gas molecules that the volume $V$ holds at the reservoir pressure, $\beta P V$. With the excess chemical potential of the adsorbed phase at loading $N$, $\mu^{\mathrm{ex}}(N) = -k_{\mathrm{B}}T\ln\langle \mathrm{e}^{-\beta\,\Delta\mathcal{U}}\rangle_N$, it reads $\ln K(N) = \ln(\beta P V) - \beta\mu^{\mathrm{ex}}(N)$. Four results follow from eq~\ref{eq:K}. First, the MPD is recovered from $K$,
\begin{equation}
\lnPi(N) = \lnPi(0) + \sum_{n=0}^{N-1}\left[\ln K(n) - \ln(n+1)\right] ,
\label{eq:fromK}
\end{equation}
with $\lnPi(0)$ set by normalization. Second, at $N = 0$ the average in eq~\ref{eq:K} is that of a Widom insertion in the empty framework, which defines the Henry coefficient, so that
\begin{equation}
K(0) = \KH\,P_0\,M ,
\label{eq:K0}
\end{equation}
where $\KH$ is the Henry coefficient in mol/(kg\,Pa) and $M$ is the mass of the framework atoms in one mole of simulation cells (the cell mass). $K(0)$ is the loading that Henry's law gives at the reference state. Third, $K(N)$ is proportional to $P$ and depends on the pressure in no other way, so that the MPD at one pressure gives the MPD at every pressure. Fourth, macrostates $N$ and $N+1$ are equally probable at the pressure
\begin{equation}
P_N = P_0\,\frac{N+1}{K(N)} .
\label{eq:pn}
\end{equation}
This is the isotherm of the most probable loading at $T_0$, written as the pressure at a given loading, the form that canonical simulations with Widom insertions give directly.\cite{Li2023} A model of $K(N)$ is therefore a model of the isotherm. The Henry coefficient fixes its first value, $K(0)$, and $K$ falls steeply as the loading approaches saturation.

\paragraph{Reweighting to other states.} The MPD at another state $(T,P)$ is obtained from that at the reference state by reweighting,\cite{Witman2018,Mahynski2017}
\begin{equation}
\ln\widetilde{\Pi}_N(T,P) = \lnPi_N(T_0,P_0) + N\ln\frac{P}{P_0} + N\ln\frac{T_0}{T} - \varepsilon_N\left(\frac{1}{T} - \frac{1}{T_0}\right) ,
\label{eq:reweight}
\end{equation}
where $\varepsilon_N = \langle\mathcal{U}\rangle_N/k_{\mathrm{B}}$ is the mean potential energy of the configurations in macrostate $N$, in kelvin, and the tilde marks a distribution that is not yet normalized. The second and third terms on the right follow from the factor $(\beta P)^N$ in eq~\ref{eq:mpd} and are exact: each of the $N$ adsorbed molecules contributes a factor $P/P_0$ and a factor $T_0/T$. A change of pressure at $T_0$ therefore needs the MPD only. The last term is the first-order term of the expansion of $\ln Z_N$ in $1/T - 1/T_0$, which follows from $\partial\ln Z_N/\partial\beta = -\langle\mathcal{U}\rangle_N$, and only this term needs the macrostate energies (the first-order form). The second-order term is $\tfrac{1}{2}\sigma_N^2\,(1/T - 1/T_0)^2$, where $\sigma_N^2$ is the variance of the potential energy in macrostate $N$ in K$^2$; it sets the temperature range over which the first-order form suffices, and with it eq~\ref{eq:reweight} is the second-order form. The loading at $(T,P)$ is the mean of the reweighted distribution,
\begin{equation}
\langle N \rangle_{T,P} = \frac{\sum_{N=0}^{\Nmax} N\,\widetilde{\Pi}_N(T,P)}{\sum_{N=0}^{\Nmax} \widetilde{\Pi}_N(T,P)} ,
\label{eq:loading}
\end{equation}
which was converted to the uptake $q$ in mol/kg with the cell mass. Figure~\SIref{fig:concept} shows the two operations, reweighting and averaging: increasing the pressure tilts $\lnPi(N)$ and moves the peak of $\Pi(N)$ to higher $N$, and the mean of each distribution is one point of the isotherm. The isotherm is valid only at pressures at which the reweighted distribution has no appreciable weight at $\Nmax$, because macrostates above $\Nmax$ were not sampled.

\paragraph{Closed forms and the empirical closure.} The relations above do not give $K(N)$ for $N > 0$, which depends on the interactions between the adsorbed molecules and on the heterogeneity of the sites. It must be simulated, as described below, or modeled. Classical isotherm models correspond to closed forms of $K(N)$. If the adsorbed molecules did not interact with each other, $K(N)$ would equal $K(0)$ for all $N$, $\Pi(N)$ would be a Poisson distribution, and Henry's law would hold at all pressures. For a lattice of $N_{\mathrm{s}}$ equal and independent sites, $K(N) = K(0)\,(1 - N/N_{\mathrm{s}})$, $\Pi(N)$ is a binomial distribution, and its mean is the Langmuir isotherm.\cite{Hill1960} The statistical model of Ruthven for zeolite cages\cite{Ruthven1971} adds a free-volume factor for the volume of the adsorbed molecules (Section~\SIref{sec:models}). In terms of the function
\begin{equation}
g(N) = \ln K(N) - \ln K(0) = -\beta\left[\mu^{\mathrm{ex}}(N) - \mu^{\mathrm{ex}}(0)\right] ,
\label{eq:g}
\end{equation}
which is the change of the excess chemical potential with loading, the lattice gives $g = \ln(1 - N/N_{\mathrm{s}})$ for every framework: one fixed function of the fractional loading. The free-volume form gives another fixed function. Deviations of $g$ from the lattice form reflect the heterogeneity of the sites and the interactions between the adsorbed molecules.

The $K(x)$ model of this work keeps eqs~\ref{eq:mpd} to \ref{eq:loading} and the two ends, $K(0)$ and the capacity, and replaces the fixed function by a regression (Figure~\ref{fig:route}). It has four input quantities: $K(0)$ and the adsorption energy at infinite dilution, $\UW$, from the Widom insertion, and the saturation loading, $\Nsat$, and the energy per molecule at saturation, $\Usat$, from one GCMC simulation at 273~K and 100~bar (the saturation simulation). Gradient-boosted regression trees (GBT)\cite{Friedman2001} predict $g$ at 13 fractional loadings (nodes), $x = N/(\Nmax - 1)$, where $\Nmax = \lfloor 1.1\,\Nsat \rfloor$ is the largest macrostate of the MPD; the node at $x = 0$ is $K(0)$ itself. Both terms of eq~\ref{eq:g} are intensive, so that $g$ at a given fractional loading does not depend on the size of the simulation cell, apart from finite-size effects, whereas $K(0)$ and $\Nmax$ are proportional to it; these two quantities therefore enter the regression per mass (see Models). The energy per molecule, from which $\varepsilon_N$ follows, is predicted in the same way between its two ends, $\UW$ and $\Usat$. This is an empirical closure. The model is physics-informed in the sense of an inductive bias:\cite{Karniadakis2021} the Henry limit and the range of loadings are imposed through $K(0)$ and $\Nmax$, and only the shape of $K$ between them is learned. No physical law enters the loss function. Nothing in eqs~\ref{eq:mpd} to \ref{eq:loading} implies that the four quantities determine $g$; the errors for the test set measure to what extent they do. Two further models are compared with the $K(x)$ model below: an extended $K(x)$ model, which also takes the inputs of the other two gases and geometric descriptors, and a Widom-only model, in which $\Nsat$ and $\Usat$ are predicted and not simulated.

"""
t = t[:a] + NEW + t[b:]
# the Reference MPDs subsection repeats the reference state; keep its first sentence in step with the derivation
t = sub1(t, r"The MPD of each gas and structure was computed at $T_0 = 298$~K and $P_0 = 0.1$~bar for $N = 0$ to $\Nmax = \lfloor 1.1\,\Nsat \rfloor$, and at least 4, by TMMC",
         r"The MPD of each gas and structure was computed at the reference state for $N = 0$ to $\Nmax = \lfloor 1.1\,\Nsat \rfloor$, and at least 4, by TMMC", "reference state")
open(f, "w").write(t)

# ---- SI: Section S2.1 keeps the figure and points to the main text; numbers of the main-text equations
f = P + "s02.tex"; s = open(f).read()
a = s.index("This section completes the relations of the main text."); b = s.index(r"\begin{figure}[H]", a); assert "figS_concept.pdf" in s[b:b + 80]
s = s[:a] + (r"The relations between the MPD, the function $K(N)$, and the isotherm are derived in the main text (eqs~1 to 8 of the main text). Figure~\ref{fig:concept} illustrates the two operations of eqs~6 and 7 of the main text, "
             r"reweighting in the pressure and averaging, for one MPD of the data set. The truncation of the MPD at $\Nmax$ is examined in Section~\ref{sec:trunc}, and the terms of the temperature expansion beyond first order in Section~\ref{sec:temp}." + "\n\n") + s[b:]
assert s.count("eq~4 of the main text") == 2; s = s.replace("eq~4 of the main text", "eq~9 of the main text")
assert "eq:mpdsi" not in s and "eq~1 of the main text" not in s and "eq~3 of the main text" not in s
open(f, "w").write(s)
f = P + "s09.tex"; s = open(f).read(); assert s.count("eq~6 of the main text") == 1; open(f, "w").write(s.replace("eq~6 of the main text", "eq~11 of the main text"))
print("ok")
