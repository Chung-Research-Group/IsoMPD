"""Replaces the route 'nearest' in the stored route files by the definition of version 37 (nodes of ln K per mass of the nearest training MOF), without retraining the other routes."""
import sys, pickle
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); sys.path.insert(0, "/home/claude/paper/scripts")
import routes as R, kcurve_model as km
for g in R.GASES:
    f = R.TAB / f"routes_{g}.pkl"; b = pickle.load(open(f, "rb"))
    X, names, ln, n, ids, split = km.load_gas(R.D, g); c = {k: names.index(k) for k in names}; assert [str(x) for x in ids] == b["ids"]
    Mc = np.array([R.cell_mass(m) for m in ids]); lnM = np.log(Mc); Nmax = X[:, c["Nmax"]]; tr = split == "train"; te = np.where(split == "test")[0]
    en = np.load(R.D / f"ml_package/data/reweighting_energy_{g}.npz")["energy_K"]; Y = np.array([km.lnk_nodes(ln[i], n[i]) for i in range(len(ids))])
    Xm = X.copy(); Xm[:, c["Nmax"]] = Nmax / Mc; mu, sd = Xm[tr].mean(0), Xm[tr].std(0); sd[sd == 0] = 1; Zs = (Xm - mu) / sd; itr = np.where(tr)[0]
    for i in te:
        m = str(ids[i]); nn = n[i]; e_sim = en[i, :nn] - en[i, 0]; j = itr[int(np.argmin(((Zs[itr] - Zs[i]) ** 2).sum(1)))]
        assert np.allclose(b["routes"]["nearest"][m][1], e_sim)
        b["routes"]["nearest"][m] = (km.lnpi_from_nodes(Y[j] - lnM[j] + lnM[i], nn), e_sim)
    pickle.dump(b, open(f, "wb")); print(g, "nearest route replaced for", len(te), "test MOFs")
