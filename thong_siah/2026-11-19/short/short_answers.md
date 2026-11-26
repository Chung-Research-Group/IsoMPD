# Short answers to the manuscript notes

M2: Desgranges and Delhommelle (2018) studied bulk Ar, CO2, and water and learned partition functions across thermodynamic conditions, without demonstrating prediction for unsimulated MOFs (pp. 044118-2–044118-3, Fig. 1). Their 2020 study learned adsorbed-fluid partition functions from framework-specific simulation data and predicted additional operating conditions; it did not demonstrate transfer to a framework excluded from the simulation training data (pp. 1908–1909, Computational Methods and Models).

M3: Section 2.2 of the version sent on 16 November cites Garcia-Sanchez et al. (2009), DOI 10.1021/jp810871f, for CO2; Martin et al. (2001), DOI 10.1063/1.1360256, and Dubbeldam et al. (2004), DOI 10.1021/jp0376727, for CH4; and Martin-Calvo et al. (2011), DOI 10.1039/c1cp20168a, for N2. 

M4: The 2,135 count refers to an older dataset. Previously, NCR structures were filtered out using MOFClassifier only. But later on in this work I further included MOFClassifier, MOSAEC, MOFChecker, and Chen–Manz for NCR filtering, resulting in 2095 structures retained after that. 

M5: Each database NVT+W simulation used 100,000 initialization cycles followed by 100,000 production cycles at 298 K.

SI3: RASPA2_GC-TMMC was based on commit fd65f2394ac936e5609d84adc1b157ca16894fa0 with the CFBiasingLambda declaration patch already included in the repository.

P_up/P_down: Confirmed. Overlap-rejected ghost insertion trials return before updating either acceptance or rejection accumulators. The printed denominator excludes those attempts, allowing P_down to exceed 0.5 despite equal insertion/deletion selection probabilities.

SI11/SI12: Training used my local NVIDIA GeForce GTX 1660 Ti. The Table S5 settings were fixed in advance.

M17/M18: I will create a new Zenodo record after we finalize the manuscript and add its public DOI to the manuscript and SI. The final record will follow your requested contents, units, license, and folder cleanup.

