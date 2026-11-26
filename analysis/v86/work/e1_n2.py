"""Version 86: source of the N2 charges. Methods and SI S1 name the bond length of TraPPE and cite Makrodimitris et al. (2001) and Murthy et al. (1980) for the charges;
red note N1 asks for confirmation in the full texts, which could not be opened. Two entries added to refs.bib."""
T = "/home/claude/x/v86/tex/b4_methods.tex"; S1 = "/home/claude/x/v14/c/si/parts/s01.tex"; BIB = "/home/claude/paper/refs.bib"
old_m = r"\ce{N2} was a rigid three-site model with the LJ parameters of TraPPE\cite{Potoff2001} and point charges of $-0.4048\,e$ on the atoms and $+0.8096\,e$ at the center of mass."
new_m = (r"\ce{N2} was a rigid three-site model with the LJ parameters and the bond length of TraPPE\cite{Potoff2001} and point charges of $-0.4048\,e$ on the atoms and $+0.8096\,e$ at the center of mass. "
         r"These are the charges that Makrodimitris et al.\cite{Makrodimitris2001} used with the nitrogen model of Murthy et al.,\cite{Murthy1980} and they are 16\% smaller in magnitude than the charges of TraPPE ($-0.482\,e$ and $+0.964\,e$). "
         r"\fillin[N1]{The two articles could not be opened. The attribution rests on articles that cite them: one gives $-0.40484\,e$ with ref~\citenum{Makrodimitris2001} as its source, and one lists the three-charge scheme of Murthy et al. apart from that of TraPPE. "
         r"Confirm in the full texts that they give $-0.40484\,e$ on the atoms and $+0.80968\,e$ at the center, and state where the combination in the input files (these charges with the LJ parameters and bond length of TraPPE) came from. "
         r"The example force fields distributed with RASPA have charges of $-0.405\,e$ and $+0.810\,e$ for \ce{N2}, with other LJ parameters.}")
old_s = r"\ce{N2} has LJ sites on the two atoms with the parameters of TraPPE\cite{Potoff2001} and point charges of $-0.4048\,e$ on the atoms and $+0.8096\,e$ at the center of mass."
new_s = (old_s + r" These are the charges that Makrodimitris et al.\cite{Makrodimitris2001} used with the nitrogen model of Murthy et al.;\cite{Murthy1980} the charges of TraPPE are $-0.482\,e$ and $+0.964\,e$.")
for f, a, b in ((T, old_m, new_m), (S1, old_s, new_s)):
    s = open(f).read(); assert s.count(a) == 1, f; open(f, "w").write(s.replace(a, b))
bib = open(BIB).read(); assert "Murthy1980" not in bib and "Makrodimitris2001" not in bib
bib = bib.rstrip("\n") + r"""
@article{Murthy1980,
  author  = {Murthy, C. S. and Singer, K. and Klein, M. L. and McDonald, I. R.},
  title   = {Pairwise Additive Effective Potentials for Nitrogen},
  journal = {Mol. Phys.},
  year    = {1980}, volume = {41}, number = {6}, pages = {1387--1399},
  doi     = {10.1080/00268978000103611}
}
@article{Makrodimitris2001,
  author  = {Makrodimitris, K. and Papadopoulos, G. K. and Theodorou, D. N.},
  title   = {Prediction of Permeation Properties of {CO2} and {N2} through Silicalite via Molecular Simulations},
  journal = {J. Phys. Chem. B},
  year    = {2001}, volume = {105}, number = {4}, pages = {777--788},
  doi     = {10.1021/jp002866x}
}
"""
open(BIB, "w").write(bib); print("edited")
