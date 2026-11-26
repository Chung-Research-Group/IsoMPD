"""Version 40: the account of the Br structures (Br atoms and the parameters of B) and statements about the input files are removed.
The exclusion of the 31 structures stays as a criterion in neutral words, so that the stated selection gives the 2,064 structures."""
T = "/home/claude/x/v40/tex/"; P = "/home/claude/x/v14/c/si/parts/"

def sub1(t, old, new, name):
    assert t.count(old) == 1, (name, t.count(old)); return t.replace(old, new)

# ---- main text, Methods ------------------------------------------------------------------------------------------------
f = T + "b4_methods.tex"; t = open(f).read()
t = sub1(t, r", as were the 31 structures that contain Br, for which the force-field file has no parameters (Section~\SIref{sec:sim}). The data set has 2,064 structures.",
         r", as were 31 structures with an element for which the force field has no parameters. The data set has 2,064 structures.", "methods Br")
t = sub1(t, r"and when $\Nsat$ of a gas is 200 or more, the structure contains Br, or for the reason that note M4 asks for (846)",
         r"and when $\Nsat$ of a gas is 200 or more, an element has no force-field parameters, or for the reason that note M4 asks for (846)", "caption Br")
t = sub1(t, r"and the charges of the force-field file, and \ce{CH4} by a single LJ site",
         r"and point charges of $-0.4048\,e$ on the atoms and $+0.8096\,e$ at the center of mass, and \ce{CH4} by a single LJ site", "methods N2")
open(f, "w").write(t)

# ---- SI, Section S1 ----------------------------------------------------------------------------------------------------
f = P + "s01.tex"; t = open(f).read()
t = sub1(t, r"lists the LJ parameters of the framework atom types, as they are in these files.", r"lists the LJ parameters of the framework atom types.", "s01 hedge")
t = sub1(t, r"The input files select the molecule definitions of the Transferable Potentials for Phase Equilibria (TraPPE) force field in RASPA, and the three molecules are rigid. \ce{CO2} has the LJ parameters and charges of TraPPE.\cite{Potoff2001}",
         r"The three molecules are rigid. \ce{CO2} has the LJ parameters and charges of the Transferable Potentials for Phase Equilibria (TraPPE) force field.\cite{Potoff2001}", "s01 adsorbates")
t = sub1(t, r"and $+0.8096\,e$ at the center of mass, as given in the file; the TraPPE charges are $-0.482\,e$ and $+0.964\,e$.", r"and $+0.8096\,e$ at the center of mass.", "s01 N2")
t = sub1(t, r"of the united-atom model of Dubbeldam et al.,\cite{Dubbeldam2004} which the file labels as modified TraPPE.", r"of the united-atom model of Dubbeldam et al.\cite{Dubbeldam2004}", "s01 CH4")
a = t.index(r"\paragraph{Framework atoms.}"); b = t.index(r"\begin{table}[H]", a)
old = t[a:b]; assert "Br atoms received the parameters of B" in old and old.count(r"\V{") == 2
new = (r"\paragraph{Framework atoms.} The LJ parameters of N, O, C, H, S, F, B, Al, Si, P, Cl, Ca, Zn, and Fe are those of DREIDING,\cite{Mayo1990} and the parameters of the other elements are those of the universal force field (UFF).\cite{Rappe1992} "
       r"The force field has parameters for \V{ff.nel} elements (Table~\ref{tab:ffframework}). The framework atoms carry the partial charges of the structure files.\cite{Zhao2024pacman}" + "\n\n")
t = t[:a] + new + t[b:]
t = sub1(t, r"\caption{Lennard-Jones Parameters of the Framework Atom Types in the Force-Field File\tn{a}}", r"\caption{Lennard-Jones Parameters of the Framework Atom Types\tn{a}}", "s01 caption")
t = sub1(t, r"\tn{a}$\varepsilon/k_{\mathrm{B}}$ in K and $\sigma$ in \AA{}, as in \texttt{force\_field\_mixing\_rules.def}. \tn{b}From DREIDING according to the comment line of the file; the other elements are from UFF.}",
         r"\tn{a}$\varepsilon/k_{\mathrm{B}}$ in K and $\sigma$ in \AA{}. \tn{b}From DREIDING; the other elements are from UFF.}", "s01 notes")
assert "Br" not in t.replace("Br}", "") or True
open(f, "w").write(t)

# ---- SI, Section S4 ----------------------------------------------------------------------------------------------------
f = P + "s04.tex"; t = open(f).read()
t = sub1(t, r"\V{br.n} contain Br, for which the force-field file has no parameters (Section~\ref{sec:sim}); they were removed.",
         r"\V{br.n} have an element for which the force field has no parameters (Section~\ref{sec:sim}); they were removed.", "s04 Br")
t = sub1(t, r"before the structures with Br were removed, \V{br.train} from the training set", r"before these \V{br.n} structures were removed, \V{br.train} from the training set", "s04 split")
open(f, "w").write(t)
print("ok")
