"""Error of the predicted MPDs themselves (not of the isotherms): root-mean-square difference of ln K over the macrostates,
and total variation distance at the reference state, for the test MOFs. Median over the parent-group means."""
import csv, sys
import numpy as np
sys.path.insert(0, "/home/claude/x/v14/c"); import routes as R
EXCL = {"2014[Zn][nan]3[ASR]37", "2013[Ni][sit]3[ASR]2", "2016[Cd][nan]3[ASR]11", "2017[Fe][kag]3[ASR]1", "2018[Cd][tfz]3[ASR]1"}
lnK = lambda l: np.diff(l) + np.log(np.arange(1, len(l)))
rows = []
for g in R.GASES:
    b = R.build(g); test = [m for m in b["test"] if m not in EXCL]; grp = {}
    for m in test: grp.setdefault(b["grp"][m], []).append(m)
    for route in ("kn3", "langmuir"):
        rk, rw, tv = {}, {}, {}
        for m in test:
            ref = b["ref"][m][0]; l = b["routes"][route][m][0]; n = min(len(ref), len(l))
            q100 = R.loading(ref[:n], b["ref"][m][1][:n] - b["ref"][m][1][0], 298.0, 100.0)[0]; top = max(1, int(np.ceil(q100)))    # macrostates populated up to 100 bar at 298 K
            a, c = lnK(l[:n]), lnK(ref[:n]); ok = np.isfinite(a) & (a > -20); win = ok & (np.arange(n - 1) < top)                 # the Langmuir K is zero above its capacity
            rk[m] = np.sqrt(np.mean((a[ok] - c[ok]) ** 2)) if ok.any() else np.nan; rw[m] = np.sqrt(np.mean((a[win] - c[win]) ** 2)) if win.any() else np.nan
            tv[m] = 0.5 * np.abs(np.exp(l[:n]) - np.exp(ref[:n])).sum()
        G = sorted(grp); gk = np.array([np.nanmean([rk[m] for m in grp[x]]) for x in G]); gw = np.array([np.nanmean([rw[m] for m in grp[x]]) for x in G]); gt = np.array([np.mean([tv[m] for m in grp[x]]) for x in G])
        rows.append(dict(gas=g, route=route, n_mof=len(test), n_group=len(G), rms_lnK_median=np.nanmedian(gk), rms_lnK_p90=np.nanpercentile(gk, 90), rms_lnK_window_median=np.nanmedian(gw), rms_lnK_window_p90=np.nanpercentile(gw, 90), tv_median=np.median(gt), tv_mean=gt.mean()))
        print(g, route, " ".join(f"{k}={v:.3f}" for k, v in list(rows[-1].items())[4:]))
with open(R.TAB / "c_mpd_error.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
