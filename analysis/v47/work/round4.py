"""Version 47, literature (report of the reference check, /home/claude/x/v47/calc_E/report_from_agent.txt; bibliographic data from Crossref and
publisher pages as opened by the checking agent on 23 Nov 2026). Patches refs.bib and the Introduction and Methods in /home/claude/x/v47/tex."""
T = "/home/claude/x/v47/tex/"
def patch(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, s.count(a), a[:90]); s = s.replace(a, b)
    open(path, "w").write(s)

# ---------------------------------------------------------------- bibliography
B = "/home/claude/paper/refs.bib"
patch(B, [
 ("  journal = {Mol. Phys.},\n  year    = {2019}, volume = {117}, number = {23--24}\n}",
  "  journal = {Mol. Phys.},\n  year    = {2019}, volume = {117}, number = {23--24}, pages = {3683--3694},\n  doi     = {10.1080/00268976.2019.1658910}\n}"),
 ("  journal = {ChemSusChem},\n  year    = {2018},\n  volume  = {11},\n  doi     = {10.1002/cssc.201702289}",
  "  journal = {ChemSusChem},\n  year    = {2018},\n  volume  = {11}, number = {9}, pages = {1567--1575},\n  doi     = {10.1002/cssc.201702289}"),
 ("  journal = {J. Chem. Theory Comput.},\n  year    = {2023},\n  volume  = {19}\n}",
  "  journal = {J. Chem. Theory Comput.},\n  year    = {2023},\n  volume  = {19}, number = {18}, pages = {6313--6325},\n  doi     = {10.1021/acs.jctc.3c00495}\n}"),
])
s = open(B).read(); assert "Yu2023" not in s
s += r"""
@article{Yu2023,
  author  = {Yu, X. and Tang, D. and Chng, J. Y. and Sholl, D. S.},
  title   = {Efficient Exploration of Adsorption Space for Separations in Metal--Organic Frameworks Combining the Use of Molecular Simulations, Machine Learning, and Ideal Adsorbed Solution Theory},
  journal = {J. Phys. Chem. C},
  year    = {2023}, volume = {127}, number = {38}, pages = {19229--19239},
  doi     = {10.1021/acs.jpcc.3c04533}
}

@article{GercinadeVilas2026,
  author  = {{Gercina de Vilas}, T. and Fajardo-Rojas, F. and Mansurov, O. and Devaisher, R. and Toberer, E. S. and G{\'o}mez-Gualdr{\'o}n, D. A.},
  title   = {Two-Dimensional Interaction Parameter Histograms as a Simple and Versatile Nanoporous Material Representation for Machine Learning Prediction of Adsorption Properties},
  journal = {Mol. Syst. Des. Eng.},
  year    = {2026}, volume = {11}, number = {8}, pages = {722--737},
  doi     = {10.1039/D6ME00034G}
}

@article{Lin2025,
  author  = {Lin, E. and Zhong, Y. and Chen, G. and Deng, S.},
  title   = {Unified Physio-Thermodynamic Descriptors via Learned {CO2} Adsorption Properties in Metal--Organic Frameworks},
  journal = {npj Comput. Mater.},
  year    = {2025}, volume = {11}, pages = {225},
  doi     = {10.1038/s41524-025-01700-8}
}

@article{Burner2026,
  author  = {Burner, J. and Marchand, O. and Cicciarella, R. and Gibaldi, M. and Woo, T. K.},
  title   = {Rapid Prediction of Single-Site Adsorbate Probability Distributions in Metal--Organic Frameworks Using Graph Neural Networks},
  journal = {Digital Discovery},
  year    = {2026}, volume = {5}, number = {6}, pages = {2650--2668},
  doi     = {10.1039/D6DD00027D}
}
"""
open(B, "w").write(s)

# ---------------------------------------------------------------- Introduction
p = T + "b1_intro.tex"; s = open(p).read()
def sub1(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub1(r"and models that take the pressure as an input trace an isotherm point by point.\cite{Anderson2020}",
     r"and models that take the pressure as an input trace an isotherm point by point.\cite{Anderson2020,GercinadeVilas2026} Models trained on GCMC isotherms have also predicted the single-component isotherms of many molecules in libraries of MOFs\cite{Yu2023} and the \ce{CO2} uptake of MOFs at 19 pressures together with the heat of adsorption.\cite{Lin2025}")
i0 = s.index("For hydrogen, a meta-learning model predicted the loading over temperature and pressure"); i1 = s.index("A related model predicts where the molecules adsorb in a zeolite")
s = s[:i0] + r"For hydrogen, a meta-learning model predicted the loading of many materials jointly over wide ranges of temperature and pressure, more accurately than models fitted to each material separately.\cite{Sun2021} \fillin[M31]{Earlier versions said that this model predicts a material outside its training set from its loadings at eight state points, more accurately than isotherm models fitted to the same points. The abstract does not state these details; confirm them against the full text and restore them if they are correct. The Cost section refers to this model as one that takes the loadings at a few state points as its inputs.} " + s[i1:]
sub1(r"given the loading of the whole cell.\cite{Sun2024}",
     r"given the loading of the whole cell.\cite{Sun2024} A graph neural network predicts the spatial probability distribution of an adsorbate site in a MOF at a fixed state point;\cite{Burner2026} this distribution over positions is not the MPD, which is a distribution over the number of adsorbed molecules.")
i0 = s.index(r"\fillin[M30]{"); i1 = s.index("}", s.index("issue 23--24", i0)) + 1
assert s[i1] == "." or s[i1] in " \n", repr(s[i1:i1 + 3])
s = s[:i0].rstrip() + s[i1:]
sub1(r"Models have also been trained on partition functions from flat-histogram simulations of adsorption in MOFs and covalent organic frameworks.\cite{Desgranges2018,Desgranges2020}",
     r"Models have also been trained on partition functions from flat-histogram simulations, for bulk fluids\cite{Desgranges2018} and for adsorption in MOFs and covalent organic frameworks.\cite{Desgranges2020}")
i0 = s.index(r"\fillin[M2]{"); i1 = s.index("which was not checked}", i0) + len("which was not checked}")
s = s[:i0] + r"\fillin[M2]{Confirm against the full text of ref~\citenum{Desgranges2020} which adsorbates and frameworks it covers and whether frameworks outside the training set were predicted; the full text could not be opened. The sentences of this paragraph on refs~\citenum{GercinadeVilas2026}, \citenum{Yu2023}, \citenum{Lin2025}, and \citenum{Burner2026} were written from abstracts and web pages on 23 Nov; confirm them against the full texts, and confirm volume and pages of ref~\citenum{GercinadeVilas2026} on the page of the journal. A search on the same day found no model that predicts the MPD of a framework outside its training set; the nearest item is Burger et al., ``Grand Canonical Generators'', arXiv:2610.00683 (a learned distribution of the particle number for methane in one zeolite, according to its abstract), which needs to be read and, if appropriate, cited here}" + s[i1:]
i0 = s.index(r"\fillin[M26]{"); i1 = s.index("of Sriram et al. (2026).}", i0) + len("of Sriram et al. (2026).}")
s = s[:i0] + r"\fillin[M26]{Confirm from the full text how ref~\citenum{Tang2018} obtained the saturation loading; a later article describes it as calculated by simulation. Ref~\citenum{Garcia2013} covers \ce{CO2} and \ce{CH4} in all-silica zeolites according to its abstract. Replace ``et al.'' in the entry of Sriram et al. (2026) by its 16 authors and add volume and pages when they exist (online 27 Oct 2026).}" + s[i1:]
open(p, "w").write(s)
# ---------------------------------------------------------------- Methods: lower limit of the evaluation window
patch(T + "b4_methods.tex", [
 (r"The lower limit is the evacuation pressure that vacuum pumps reach in practice, approximately 0.05~bar \fillin[M25]{add a reference for the practical lower limit of the evacuation pressure}; below it the uptake approaches the Henry regime.",
  r"The lower limit is at the low end of the evacuation pressures considered for vacuum swing adsorption, approximately 0.05~bar \fillin[M25]{Add a reference. Candidates found on 23 Nov, to be checked: a book chapter of Webley and Danaci (Royal Society of Chemistry, 2019, Section 5.6.1.1) names 0.05~bar as the low end of the practicable range; Farmahini et al. (\emph{Chem. Rev.} 2021) and Pai et al. (2021) give 0.1~bar or more for industrial practice}; below it the uptake approaches the Henry regime."),
])
print("round 4 applied")
