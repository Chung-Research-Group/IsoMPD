"""Version 48, Methods: clusters, cross-validation, and the test set."""
p = "/home/claude/x/v48/tex/b4_methods.tex"; s = open(p).read()
a0 = s.index("To keep closely related structures in the same subset,"); a1 = s.index("The validation set was used only for the early stopping of the neural networks of Section~\\SIref{sec:networks}.")
new = (r"Closely related structures were joined into clusters, so that no structure is predicted by a model that was trained on a related structure. Two structures were linked when they belong to the same parent group, "
       r"which is defined by the metal composition, the linker composition, and the topology of their MOFid\cite{Bucior2019mofid} entries, or when their pore-limiting diameters and their largest-cavity diameters agree within 0.1~\AA{} "
       r"and their void fractions and their densities within 2\%. The clusters are the connected sets of these links. The 2,064 structures form 1,315 clusters, of which 1,072 hold one structure (Section~\SIref{sec:twins}). "
       r"The accuracy was measured in two ways. In the five-fold cross-validation, the clusters were divided at random into five folds, and every structure was predicted by models that were trained on the four folds without its cluster. "
       r"In addition, 206 structures were set aside as a test set (Figure~\ref{fig:dataset}). The 183 training and 23 validation structures that share a cluster with a test structure were not used, which left 1,470 training and 182 validation structures. "
       r"Five test MOFs with a counterpart of the same density, unit-cell mass, and empty-framework energy among the other structures were excluded, which left 201 test MOFs in 165 clusters (Section~\SIref{sec:data}). "
       r"All medians are taken over the means of the clusters, and the confidence intervals (CIs) are 95\% percentile intervals of a bootstrap over the clusters. ")
s = s[:a0] + new + s[a1:]; open(p, "w").write(s); print("methods paragraph replaced;", len(new), "characters")
