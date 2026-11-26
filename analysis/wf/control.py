"""Control: the reference isotherms with 3% log-normal noise are refitted; the quantities are compared with the fit to the noise-free reference isotherms."""
import csv, sys, numpy as np
from scipy.stats import spearmanr
T='/home/claude/x/v14/c/tables/'; ctl, ref = sys.argv[1:3]
c={r['mof']:r for r in csv.DictReader(open(T+f'c_extfitwf_{ctl}_by_mof.csv'))}; r0={r['mof']:r for r in csv.DictReader(open(T+f'c_extfitwf_{ref}_by_mof.csv')) if r['set']=='reference'}
ms=list(c); out=[]
for k in ("wc","wc_psa","s_n2","s_n2_01","s_ch4","s_ch4_01"):
    p=np.array([float(c[m][k]) for m in ms]); t=np.array([float(r0[m][k]) for m in ms]); out.append(dict(set=f'reference with 3% noise ({ref})',quantity=k,spearman=spearmanr(p,t)[0],median_abs_rel_err_pct=100*np.median(np.abs(p/t-1))))
out.append(dict(set=f'reference with 3% noise ({ref})',quantity='same_model',spearman='',median_abs_rel_err_pct=100*np.mean([c[m]['model']==r0[m]['model'] for m in ms])))
with open(T+f'c_extfitwf_{ref}_control.csv','w',newline='') as fh: w=csv.DictWriter(fh,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(ref,'  '.join('%s %.3f (%.1f)'%(o['quantity'],o['spearman'],o['median_abs_rel_err_pct']) if o['spearman']!='' else 'same model %.1f%%'%o['median_abs_rel_err_pct'] for o in out))
