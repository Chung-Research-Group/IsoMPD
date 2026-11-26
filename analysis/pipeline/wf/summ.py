import csv, sys
T='/home/claude/x/v14/c/tables/'
def load(tag): return list(csv.DictReader(open(T+f'c_extfitwf_{tag}_metrics.csv')))
def cur(): return list(csv.DictReader(open(T+'c_extfit_metrics.csv')))
K=("wc","wc_psa","s_n2","s_n2_01","s_ch4","s_ch4_01")
def show(name,rows):
    print('==',name)
    for s in ("kn3","kn3_geow","langmuir","pcamlp"):
        d={r['quantity']:r for r in rows if r['set']==s}
        print('  %-9s'%s,'  '.join('%.2f (%2.0f) r%3.0f'%(float(d[k]['spearman']),float(d[k]['median_abs_rel_err_pct']),100*float(d[k]['recall_top10_in_top20'])) for k in K), ' dH CO2 |d|=%s'%(d['dH_CO2_kJ'].get('extra',d['dH_CO2_kJ'].get('median_abs_diff',''))[:5]), ' same model: %s'%d.get('same_model_as_reference',{}).get('extra','')[:5])
    for s in ("reference","kn3","langmuir","pcamlp"):
        d={r['quantity']:r for r in rows if r['set']==s}
        if 'single_site_count' in d:
            print('  [%s] SS count %s; same order N2/CH4 %s; fit dev 0.1-10 bar 298 K (median, p90): '%(s,d['single_site_count']['extra'],d['same_site_order_n2_ch4']['extra'])+'; '.join('%s %.1f, %.1f'%(g,float(d[f'fit_dev_0.1_10bar_298K_{g}']['median_abs_rel_err_pct']),float(d[f'fit_dev_0.1_10bar_298K_{g}']['extra'])) for g in ('CO2','N2','CH4'))+'; fit vs isotherm WC: %.1f%%, WC5-1: %.1f%%'%(float(d['fit_vs_isotherm_wc']['median_abs_rel_err_pct']),float(d['fit_vs_isotherm_wc_psa']['median_abs_rel_err_pct'])))
print('columns: WC 1-0.1 | WC 5-1 | S CO2/N2 1 bar | 0.1 bar | S CO2/CH4 1 bar | 0.1 bar ; rho (median err %) recall')
show('current paper: relative residuals, 1e-4..10 bar, same order, dual-site',cur())
for tag,name in (('A','A: absolute, 1e-5..100 bar, same order, SS/DS'),('B','B: absolute, 1e-5..100 bar, free order, SS/DS'),('D','D: absolute, 1e-4..10 bar, same order, SS/DS'),('E','E: relative, 1e-5..100 bar, same order, dual-site')):
    try: show(name,load(tag))
    except Exception as e: print(tag,'missing',e)
