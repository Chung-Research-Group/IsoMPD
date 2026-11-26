"""Version 90: three sets in Figure 2b (training, not used, test); text of the Methods, the caption, and SI Section S4."""
from pathlib import Path
def sub(p, a, b):
    s = Path(p).read_text(); assert s.count(a) == 1, (p, a[:60], s.count(a)); Path(p).write_text(s.replace(a, b))
M = "/home/claude/x/v90/tex/b4_methods.tex"
sub(M, "For the second measure, the structures were divided into a training set, a validation set, and a test set of 206 structures (Figure~\\ref{fig:dataset}). The 183 training and 23 validation structures that share a cluster with a test structure were not used, which left 1,470 training and 182 validation structures. Five test MOFs",
       "For the second measure, the structures were divided into a training set, a validation set, and a test set of 206 structures. The 183 training and 23 validation structures that share a cluster with a test structure were removed from their sets, so that no cluster has structures in both the training set and the test set. This left 1,470 training and 182 validation structures. The models of this work were trained without tuning of their settings and without early stopping, and the validation set was therefore not needed. The 388 structures that are not used are the 206 removed structures and the 182 validation structures (Figure~\\ref{fig:dataset}b). Five test MOFs")
sub(M, " This left 201 test MOFs in 165 clusters (Section~\\SIref{sec:data}). The validation set was not used by the models of this work.", " This left 201 test MOFs in 165 clusters (Section~\\SIref{sec:data}).")
sub(M, "and pale areas are clusters with one. The structures that share a cluster with a test structure are not used. Five test structures were excluded afterward, which left 201 structures in 165 clusters.}",
       "and pale areas are clusters with one. No cluster has structures in both the training set and the test set. The 388 structures that are not used comprise the 206 structures that share a cluster with a test structure and the 182 structures that were reserved for validation, which the models of this work do not need. Five test structures were excluded afterward, which left 201 structures in 165 clusters.}")
S = "/home/claude/x/v14/c/si/parts/s04.tex"
sub(S, "Structures of both of these sets occur together in \\V{ck.tvshared} clusters, which does not affect the models, because the validation set is not used.",
       "Structures of both of these sets occur together in \\V{ck.tvshared} clusters, which does not affect the models, because the validation set is not used. Figure~\\Mref{fig:dataset}b of the main text shows the \\V{ck.unused} removed structures and the \\V{sp.val} validation structures together as the \\V{ck.notused} structures that are not used.")
G = "/home/claude/x/v14/c/si/si_v48.py"
sub(G, 'put("ck.train0", I(CK["train"] + CK["unused_from_training"]));', 'put("ck.notused", I(CK["unused"] + CK["validation"])); assert V["ck.notused"] == "388", "Figure 2b: structures that are not used"\nput("ck.train0", I(CK["train"] + CK["unused_from_training"]));')
print("ok")
