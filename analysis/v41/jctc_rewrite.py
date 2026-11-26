"""Version 41: the manuscript is prepared for J. Chem. Theory Comput. New title, abstract, opening and aim of the Introduction,
"Theory and Methods", order of the Results (inputs and cost before the application to process-relevant quantities), Conclusions.
No number changes."""
import re
T = "/home/claude/x/v41/tex/"

def sub1(t, old, new, name):
    assert t.count(old) == 1, (name, t.count(old)); return t.replace(old, new)

# ======================================================================================================== abstract and Introduction
f = T + "b1_intro.tex"; t = open(f).read()
a = t.index(r"\begin{abstract}"); b = t.index(r"\section{Introduction}")
ABSTRACT = r"""\begin{abstract}
The macrostate probability distribution (MPD) of an adsorbate in a porous framework gives the adsorption isotherm at any pressure by exact reweighting and, with the macrostate energies, at other temperatures. Its computation by flat-histogram Monte Carlo is expensive: transition-matrix Monte Carlo cost 262 core-hours per metal--organic framework (MOF) for \ce{CO2}, \ce{CH4}, and \ce{N2} in this work. Here we write the MPD through the ratio of successive macrostate probabilities, $K(N)$, which is the Widom insertion factor at loading $N$, and predict it from four numbers per gas. The Henry coefficient from a Widom insertion fixes $K(0)$, the loading at saturation from one grand canonical Monte Carlo (GCMC) simulation sets the range over which $K$ falls toward zero, and gradient-boosted trees trained on reference MPDs of 1,653 MOFs supply the shape of $K$ in between; the adsorption energies at the two limits are the other two inputs. $K(0)$ and the saturation loading enter per mass, so that the prediction does not depend on the size of the simulation cell. For 201 test MOFs, the isotherms between 0.05 and 100~bar from one predicted MPD have median root-mean-square relative errors, relative to the reference MPDs, of 6.7\% (\ce{CO2}), 4.7\% (\ce{CH4}), and 2.3\% (\ce{N2}) at 298~K, against 17.6\%, 12.2\%, and 6.4\% for the lattice (Langmuir) form of $K$ with the same limits, and at most 6.7\%, 4.8\%, and 2.5\% from 250 to 350~K. A regression on 20 to 34 structure descriptors reaches this accuracy only with the Henry coefficient among its inputs. With saturation inputs predicted from the Widom insertions of the three gases and the pore geometry, the errors are 9.9\%, 8.1\%, and 4.0\%. The inputs cost 8.4 core-hours per MOF, as much as GCMC at approximately six pressures and one temperature; the accuracy of an isotherm fitted to a few GCMC pressures was not determined.
\end{abstract}

\fillin[J1]{Target journal: \emph{J. Chem. Theory Comput.} The current author guidelines of the journal could not be opened when this version was prepared. Confirm the limit of the abstract (this abstract has NWORDS words), that the journal asks for no keywords (they were removed), and the size of the TOC graphic (prepared at 3.25~in by 1.75~in, the size of the other ACS journals).}

"""
t = t[:a] + ABSTRACT + t[b:]
# opening: the simulation problem first, the process motivation second
p1 = t.index("Adsorption-based separations such as postcombustion"); p2 = t.index("In computational screening, isotherms are usually obtained"); p3 = t.index("MPD-based isotherms have been validated")
old1, old2 = t[p1:p2], t[p2:p3]
new_first = sub1(old2, r"In computational screening, isotherms are usually obtained from grand canonical Monte Carlo (GCMC) simulations.\cite{Ercakir2023,Sung2023}",
                 r"In computational screening of metal--organic frameworks (MOFs), adsorption isotherms are usually obtained from grand canonical Monte Carlo (GCMC) simulations.\cite{Ercakir2023,Sung2023}", "intro gcmc")
new_second = "This property matters where isotherms are needed at many state points. " + sub1(old1, r"The pore geometry and chemistry of metal--organic frameworks (MOFs) can be varied widely,", r"The pore geometry and chemistry of MOFs can be varied widely,", "intro mofs")
t = t[:p1] + new_first + new_second + t[p3:]
# aim
t = sub1(t, r"The Henry coefficient gives $K(0)$ exactly, and $K$ falls toward zero as the loading approaches saturation; the Langmuir model is one fixed shape between these two limits.",
         r"The Henry coefficient gives $K(0)$ exactly, and $K$ falls toward zero as the loading approaches saturation. A constant $K$ gives a Poisson distribution and Henry's law at all pressures, and a linear decrease to zero gives the binomial distribution of a lattice of independent sites, whose mean is the Langmuir isotherm; the Langmuir model is thus one fixed shape between these two limits.", "aim limits")
t = sub1(t, r"are learned in the same way between the adsorption energy at infinite dilution and the energy per molecule at saturation. For 201 MOFs outside the training set, we report the errors of the isotherms from 250 to 350~K, the isotherm models fitted for process simulators, the inputs that can be omitted, and the cost relative to TMMC and to GCMC.",
         r"are learned in the same way between the adsorption energy at infinite dilution and the energy per molecule at saturation. $K(0)$ and the saturation loading enter the regression per mass, so that the prediction does not depend on the size of the simulation cell. For 201 MOFs outside the training set, we report the errors of the isotherms from 250 to 350~K, the inputs that carry the information and those that can be omitted, the cost relative to TMMC and to GCMC, and, as an application, the isotherm models fitted for process simulators.", "aim report")
open(f, "w").write(t)

# ======================================================================================================== Theory and Methods
f = T + "b4_methods.tex"; t = open(f).read()
t = sub1(t, r"\section{Methods}", r"\section{Theory and Methods}", "methods head")
t = sub1(t, r"which depends on the interactions between the adsorbed molecules and on the heterogeneity of the sites. For a lattice of $N_{\mathrm{s}}$ equal and independent sites,",
         r"which depends on the interactions between the adsorbed molecules and on the heterogeneity of the sites. If $K(N)$ equaled $K(0)$ at all loadings, $\Pi(N)$ would be a Poisson distribution, and Henry's law would hold at all pressures. For a lattice of $N_{\mathrm{s}}$ equal and independent sites,", "poisson")
t = sub1(t, r"the models depend on this rule, because $K(0)$ and $\Nmax$ are quantities of the simulation cell.",
         r"$K(0)$ and $\Nmax$ are quantities of this cell and enter the models per mass (see Models).", "cell rule")
open(f, "w").write(t)

# ======================================================================================================== Results: order of the sections
f = T + "b3_results_b.tex"; t = open(f).read()
i_proc = t.index(r"\subsection{Isotherm Models for Process Simulators}"); i_inp = t.index(r"\subsection{Which Inputs Are Needed}")
i_cost = t.index(r"\subsection{Cost Relative to TMMC and to GCMC}"); i_scope = t.index(r"\subsection{Scope and Limitations}")
assert i_proc == 0 and i_proc < i_inp < i_cost < i_scope
proc, inp, cost, rest = t[i_proc:i_inp], t[i_inp:i_cost], t[i_cost:i_scope], t[i_scope:]
proc = sub1(proc, r"\subsection{Isotherm Models for Process Simulators}", r"\subsection{Application to Process-Relevant Quantities and Isotherm-Model Fits}", "proc head")
# two sentences on the Widom-only model that need the fitted models move from the inputs section to the application section
mv = (r" Accordingly, the working capacity between 1 and 0.1~bar and the competitive selectivities of the fitted models are nearly as accurate as with the $K(x)$ model (10\% against 8\% for the working capacity), whereas the error of the working capacity between 5 and 1~bar rises from 13\% to 17\% (Figure~\ref{fig:fits}d)."
      r" The Widom-only model ranks the six process-relevant quantities with Spearman coefficients of 0.91 to 0.98, and the top 20\% by predicted value contain all of the top 10\% by reference value (Table~\SIref{tab:process}).")
inp = sub1(inp, mv, "", "widom sentences")
proc = sub1(proc, r"which sets the selectivities at low pressure, and the gain of the $K(x)$ model lies in the working capacities.",
            r"which sets the selectivities at low pressure, and the gain of the $K(x)$ model lies in the working capacities. With the Widom-only model, the working capacity between 1 and 0.1~bar and the competitive selectivities of the fitted models are nearly as accurate as with the $K(x)$ model (10\% against 8\% for the working capacity), whereas the error of the working capacity between 5 and 1~bar rises from 13\% to 17\% (Figure~\ref{fig:fits}d), in line with the loss of this model at high pressure. It ranks the six process-relevant quantities with Spearman coefficients of 0.91 to 0.98, and the top 20\% by predicted value contain all of the top 10\% by reference value (Table~\SIref{tab:process}).", "widom in proc")
cost = sub1(cost, r"ranks the test MOFs by the six process-relevant quantities with Spearman coefficients of 0.91 to 0.98, so that it can select",
            r"ranks the test MOFs by the six process-relevant quantities with Spearman coefficients of 0.91 to 0.98 (next section), so that it can select", "cost ref")
# Conclusions
rest = sub1(rest, r"against 17.6\%, 12.2\%, and 6.4\% for the Langmuir model with the same limits. From 250 to 350~K,",
            r"against 17.6\%, 12.2\%, and 6.4\% for the Langmuir model with the same limits. A regression on 20 to 34 structure descriptors is as accurate only with the Henry coefficient among its inputs (7.0\%, 4.8\%, and 2.1\%, against 14.2\%, 12.4\%, and 11.3\% without it), so that the Henry coefficient is the input that carries this accuracy, and four inputs suffice. From 250 to 350~K,", "concl henry")
t = inp + cost + proc + rest
open(f, "w").write(t)
print("ok")
