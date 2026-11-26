"""Which settings of the group's MATLAB workflow can be recovered from its stored inputs and outputs (100 MOFs, CO2 and N2, two isotherm sets)."""
import pickle, numpy as np, pandas as pd
from scipy.optimize import least_squares
O='/home/claude/audit/D4/'
L=pickle.load(open(O+'loadings.pkl','rb')); F=pickle.load(open(O+'isofits.pkl','rb')); prov=pd.read_csv(O+'isotherm_provenance_check.csv')
P=np.logspace(-5,2,50)*1e5; T=np.array([278.,298.,318.]); R=8.314462618; PP=np.tile(P,3); TT=np.repeat(T,50); REF=278.0
def q_model(par,dH,name,PP=PP,TT=TT):
    pe=PP*np.exp(-dH/R*(1/TT-1/REF))
    if name.startswith('DS'): return par[0]*par[1]*pe/(1+par[1]*pe)+par[2]*par[3]*pe/(1+par[3]*pe)
    return par[0]*par[1]*pe/(1+par[1]*pe)
rows=[]
for wf,key in [('ref','best_ref'),('pred','best_pca')]:
    for g in ['CO2','N2']:
        pv=prov[(prov.gas==g)&(prov.workflow==wf)].reset_index(drop=True); f=F[(wf,g)].set_index('struc')
        for j,(k,a,mname,sg) in enumerate(L[(wf,g)]):
            mof=pv.loc[j,key]; fr=f.loc[mof]; par=np.asarray(fr.params,float); dH=float(fr.dH[0]); nm=fr.model
            sse0=np.sum((q_model(par,dH,nm)-a)**2)
            # (1) is the stored dH optimal for absolute residuals with the stored parameters fixed?
            r1=least_squares(lambda x:q_model(par,x[0]*1e4,nm)-a,[dH/1e4],x_scale=1.0)
            # (2) joint absolute optimum from the stored solution (log parameters)
            def fj(x): return q_model(np.exp(x[:-1]),x[-1]*1e4,nm)-a
            x0=np.r_[np.log(np.maximum(par,1e-300)),dH/1e4]; r2=least_squares(fj,x0,xtol=1e-14,ftol=1e-14,gtol=1e-14)
            # (3) relative residuals from the stored solution
            w=np.maximum(a,1e-12*a.max()); r3=least_squares(lambda x:fj(x)/w,x0,xtol=1e-14,ftol=1e-14,gtol=1e-14)
            # Clausius-Clapeyron enthalpy from the lowest pressure (Henry region), 278 and 318 K
            a3=a.reshape(3,50); dH_cc=R*np.log(a3[2,0]/a3[0,0])/(1/318-1/278)*(-1) if a3[0,0]>0 and a3[2,0]>0 else np.nan
            rows.append(dict(wf=wf,gas=g,mof=mof,model=nm,dH=dH,dH_fixpar_opt=r1.x[0]*1e4,sse0=sse0,sse_joint_abs=2*r2.cost,dH_joint_abs=r2.x[-1]*1e4,
                             dH_rel=r3.x[-1]*1e4,sse_abs_at_rel=np.sum(fj(r3.x)**2),dH_cc=dH_cc,
                             dpar_joint=np.max(np.abs(np.exp(r2.x[:-1])/np.maximum(par,1e-300)-1)),dpar_rel=np.max(np.abs(np.exp(r3.x[:-1])/np.maximum(par,1e-300)-1))))
d=pd.DataFrame(rows); d.to_csv('rev1.csv',index=False)
d['gain_abs']=1-d.sse_joint_abs/d.sse0; d['ddH_fix']=np.abs(d.dH_fixpar_opt/d.dH-1); d['ddH_joint']=np.abs(d.dH_joint_abs/d.dH-1); d['ddH_rel']=np.abs(d.dH_rel/d.dH-1); d['ddH_cc']=np.abs(d.dH_cc/d.dH-1)
pd.set_option('display.width',250)
print(d.groupby(['wf','gas'])[['gain_abs','ddH_fix','ddH_joint','dpar_joint','ddH_rel','dpar_rel','ddH_cc']].median().to_string())
print(d.groupby(['wf','gas'])[['gain_abs','ddH_fix','ddH_joint','dpar_joint','ddH_cc']].quantile(0.9).to_string())
print('share with SSE gain < 1e-6 (stored point is the absolute least-squares optimum):',d.groupby(['wf','gas']).gain_abs.apply(lambda s:(s<1e-6).mean()).to_dict())
print('share with |dH/dH_stored-1| < 1e-4 for joint absolute fit:',d.groupby(['wf','gas']).ddH_joint.apply(lambda s:(s<1e-4).mean()).to_dict())
