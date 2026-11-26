"""The Python port of the fitting wrapper against the fits stored by the MATLAB wrapper (100 MOFs, two isotherm sets, CO2 and N2)."""
import pickle, sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/x/v14/c/wf'); import wrapper_port as W
O='/home/claude/audit/D4/'
L=pickle.load(open(O+'loadings.pkl','rb')); F=pickle.load(open(O+'isofits.pkl','rb')); prov=pd.read_csv(O+'isotherm_provenance_check.csv')
P=np.logspace(-5,2,50)*1e5; Ts=np.array([278.,298.,318.]); rows=[]
for wf,key in [('ref','best_ref'),('pred','best_pca')]:
    pvc=prov[(prov.gas=='CO2')&(prov.workflow==wf)].reset_index(drop=True); pvn=prov[(prov.gas=='N2')&(prov.workflow==wf)].reset_index(drop=True)
    fc=F[(wf,'CO2')].set_index('struc'); fn=F[(wf,'N2')].set_index('struc'); Ln={pvn.loc[j,key]:v[1] for j,v in enumerate(L[(wf,'N2')])}
    for j,(k,a,mname,sg) in enumerate(L[(wf,'CO2')]):
        mof=pvc.loc[j,key]; st=fc.loc[mof]; Q=a.reshape(3,50).T; r=W.fit_gas(P,Q,Ts)
        sm='SS' if st.model.startswith('SS') else 'DS'; sp=np.asarray(st.params,float); same=(r['model']==sm)
        dpar=np.max(np.abs(r['params']/np.maximum(sp,1e-300)-1)) if same else np.nan
        dperm=min(dpar,np.max(np.abs(r['params'][[2,3,0,1]]/np.maximum(sp,1e-300)-1))) if (same and sm=='DS') else dpar
        lab=bool((r['params'][1]>=r['params'][3])==(sp[1]>=sp[3])) if (same and sm=='DS') else None
        row=dict(wf=wf,mof=mof,stored=sm,port=r['model'],same_model=same,dpar_co2=dpar,dperm_co2=dperm,strong_site_first_port=bool(r['params'][1]>=r['params'][3]) if r['model']=='DS' else None,strong_site_first_stored=bool(sp[1]>=sp[3]) if sm=='DS' else None,same_label=(dperm==dpar) if (same and sm=='DS') else None,ddH_co2=abs(r['dH']/float(st.dH[0])-1),rmse_ratio_co2=r['rmse']/st.RMSE)
        if mof in Ln and mof in fn.index:
            sn=fn.loc[mof]; pn=np.asarray(sn.params,float); Qn=Ln[mof].reshape(3,50).T
            # N2 with the stored CO2 model and capacities (as the wrapper does), so that this test is independent of the CO2 comparison
            rn=W.fit_gas(P,Qn,Ts,model=sm,qs_fixed=(sp[0],) if sm=='SS' else (sp[0],sp[2]))
            row.update(dpar_n2=np.max(np.abs(rn['params']/np.maximum(pn,1e-300)-1)),ddH_n2=abs(rn['dH']/float(sn.dH[0])-1),rmse_ratio_n2=rn['rmse']/sn.RMSE,
                       order_same=bool(sm=='SS' or ((rn['params'][1]>=rn['params'][3])==(pn[1]>=pn[3]))))
        rows.append(row)
d=pd.DataFrame(rows); d.to_csv('validate_port.csv',index=False)
print('CO2: same model type %d of %d'%(d.same_model.sum(),len(d)),'| stored SS %d, port SS %d'%((d.stored=='SS').sum(),(d.port=='SS').sum()))
s=d[d.same_model]
for lab,c in (('CO2 parameters',s.dpar_co2),('CO2, sites matched',s.dperm_co2),('CO2 dH',d.ddH_co2),('N2 parameters',d.dpar_n2),('N2 dH',d.ddH_n2)):
    c=c.dropna(); print('%-16s max relative difference: median %.1e, within 1%%: %d of %d, within 5%%: %d'%(lab,c.median(),(c<0.01).sum(),len(c),(c<0.05).sum()))
print('RMSE port/stored: CO2 median %.4f (within 1%%: %d of %d); N2 median %.4f (within 1%%: %d of %d)'%(s.rmse_ratio_co2.median(),(abs(s.rmse_ratio_co2-1)<0.01).sum(),len(s),d.rmse_ratio_n2.median(),(abs(d.rmse_ratio_n2-1)<0.01).sum(),d.rmse_ratio_n2.notna().sum()))
print('N2 site order as stored: %d of %d'%(d.order_same.sum(),d.order_same.notna().sum()))

q=d[d.same_model&(d.stored=='DS')]; print('dual-site CO2 fits: same site labels as stored %d of %d; strong site first: port %d, stored %d'%(q.same_label.sum(),len(q),q.strong_site_first_port.sum(),q.strong_site_first_stored.sum()))
