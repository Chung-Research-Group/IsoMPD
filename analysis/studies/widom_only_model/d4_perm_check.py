"""D4, check: where the first stage differs after a row permutation (seed 3) from the stored first stage. Prints only; no file is written."""
import pickle, numpy as np
import dlib as L
SP0 = pickle.load(open("stage_stored.pkl", "rb"))["SP"]; SP = L.first_stage("stored", perm_seed=3); tr = SP0["split"] == "train"; te = SP0["split"] == "test"
for h in L.GASES:
    for k in ("NH", "UH"):
        d = np.abs(SP[k][h] - SP0[k][h]); print(h, k, "max |difference|: training rows %.3g, other rows %.3g; rows with |difference| > 1e-6: training %d, validation %d, test %d" % (d[tr].max(), d[~tr].max(), int((d[tr] > 1e-6).sum()), int((d[~tr & ~te] > 1e-6).sum()), int((d[te] > 1e-6).sum())))
