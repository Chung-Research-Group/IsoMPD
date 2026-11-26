"""N2 with the CO2 capacities fixed; global optimum against the stored solution; rule for single-site against dual-site."""
import pickle, numpy as np, pandas as pd, warnings
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
O='/home/claude/audit/D4/'
L=pickle.load(open(O+'loadings.pkl','rb')); F=pickle.load(open(O+'isofits.pkl','rb')); prov=pd.read_csv(O+'isotherm_provenance_check.csv')
P=np.logspace(-5,2,50)*1e5; T=np.array([278.,298.,318.]); R=8.314462618; PP=np.tile(P,3); TT=np.repeat(T,50); REF=278.0
def pe(dH): return PP*np.exp(-dH/R*(1/TT-1/REF))
def ds(q1,b1,q2,b2,dH): x=pe(dH); return q1*b1*x/(1+b1*x)+q2*b2*x/(1+b2*x)
def ss(q1,b1,dH): x=pe(dH); return q1*b1*x/(1+b1*x)
def fit_ds(a,starts):
    best=None
    for s in starts:
        r=least_squares(lambda x:ds(x[0],np.exp(x[1]),x[2],np.exp(x[3]),x[4]*1e4)-a,s,bounds=([0,-60,0,-60,-8],[50,np.log(10),50,np.log(10),0]),xtol=1e-12,ftol=1e-12,gtol=1e-12)
        if best is None or r.cost<best.cost: best=r
    return best
def fit_ss(a,starts):
    best=None
    for s in starts:
        r=least_squares(lambda x:ss(x[0],np.exp(x[1]),x[2]*1e4)-a,s,bounds=([0,-60,-8],[50,np.log(10),0]),xtol=1e-12,ftol=1e-12,gtol=1e-12)
        if best is None or r.cost<best.cost: best=r
    return best
rows=[]
for wf,key in [('ref','best_ref'),('pred','best_pca')]:
    pvc=prov[(prov.gas=='CO2')&(prov.workflow==wf)].reset_index(drop=True); pvn=prov[(prov.gas=='N2')&(prov.workflow==wf)].reset_index(drop=True)
    fc=F[(wf,'CO2')].set_index('struc'); fn=F[(wf,'N2')].set_index('struc'); Ln={pvn.loc[j,key]:v[1] for j,v in enumerate(L[(wf,'N2')])}
    for j,(k,a,mname,sg) in enumerate(L[(wf,'CO2')]):
        mof=pvc.loc[j,key]; fr=fc.loc[mof]; par=np.asarray(fr.params,float); dH=float(fr.dH[0]); nm=fr.model; qm=a.max(); a3=a.reshape(3,50)
        kh=a3[0,:4].sum()/P[:4].sum()
        st=[[0.9*qm,np.log(kh/qm),0.1*qm,np.log(kh/qm)-3,-3.0],[0.5*qm,np.log(kh/qm)+1,0.7*qm,np.log(kh/qm)-4,-2.5],[1.2*qm,np.log(kh/qm)-1,0.3*qm,np.log(kh/qm)+2,-3.5],[qm,-9.0,qm,-13.0,-3.0],[0.3*qm,-6.0,1.5*qm,-11.0,-2.0]]
        rd=fit_ds(a,st); rs=fit_ss(a,[[qm,np.log(kh/qm),-3.0],[1.2*qm,np.log(kh/qm)-1,-2.5],[qm,-10.0,-3.5]])
        sse_st=np.sum(((ds(*par,dH) if nm.startswith('DS') else ss(*par,dH))-a)**2)
        xd=rd.x; q1,b1,q2,b2=xd[0],np.exp(xd[1]),xd[2],np.exp(xd[3])
        row=dict(wf=wf,mof=mof,model=nm,sse_stored=sse_st,sse_ds=2*rd.cost,sse_ss=2*rs.cost,rmse_ds=np.sqrt(2*rd.cost/146),rmse_ss=np.sqrt(2*rs.cost/148),q1=q1,b1=b1,q2=q2,b2=b2,dH_ds=xd[4]*1e4,dH_ss=rs.x[2]*1e4,
                 st_q1=par[0],st_b1=par[1],st_q2=(par[2] if len(par)>2 else np.nan),st_b2=(par[3] if len(par)>3 else np.nan),dH=dH,qmax=qm,stored_rmse=fr.RMSE)
        # N2: capacities of CO2 fixed (stored values), b1, b2 and dH free, absolute residuals
        if mof in Ln and mof in fn.index:
            an=Ln[mof]; pn=np.asarray(fn.loc[mof].params,float); dHn=float(fn.loc[mof].dH[0]); khn=an.reshape(3,50)[0,:4].sum()/P[:4].sum(); best=None
            if nm.startswith('DS'):
                fN=lambda x:ds(par[0],np.exp(x[0]),par[2],np.exp(x[1]),x[2]*1e4)-an; x0=[np.log(max(pn[1],1e-300)),np.log(max(pn[3],1e-300)),dHn/1e4]
                sts=[x0,[np.log(khn/(par[0]+par[2])),np.log(khn/(par[0]+par[2])),-1.5],[np.log(khn/par[0]),-30.0,-1.5],[-30.0,np.log(khn/max(par[2],1e-9)),-1.5]]
                lo,hi=[-700,-700,-8],[np.log(10),np.log(10),0]
            else:
                fN=lambda x:ss(par[0],np.exp(x[0]),x[1]*1e4)-an; x0=[np.log(max(pn[1],1e-300)),dHn/1e4]; sts=[x0,[np.log(khn/par[0]),-1.5]]; lo,hi=[-700,-8],[np.log(10),0]
            sse_n_st=np.sum(fN(x0)**2)
            for i,s in enumerate(sts):
                r=least_squares(fN,np.clip(s,np.array(lo)+1e-9,np.array(hi)-1e-9),bounds=(lo,hi),xtol=1e-12,ftol=1e-12,gtol=1e-12)
                if i==0: row.update(n_gain_local=1-2*r.cost/sse_n_st,n_ddH_local=abs(r.x[-1]*1e4/dHn-1))
                if best is None or r.cost<best.cost: best=r
            row.update(n_sse_stored=sse_n_st,n_sse_best=2*best.cost,n_b1=pn[1],n_b2=(pn[3] if len(pn)>3 else np.nan),n_dH=dHn,n_same_qs=bool(np.allclose(pn[0::2],par[0::2],rtol=1e-12)))
        rows.append(row)
d=pd.DataFrame(rows); d.to_csv('rev2.csv',index=False); pd.set_option('display.width',250)
d['gain_ds']=1-d.sse_ds/d.sse_stored
for wf in ['ref','pred']:
    s=d[d.wf==wf]; D=s[s.model=='DS-Langmuir']; S=s[s.model=='SS-Langmuir']
    print(f'--- {wf}: {len(D)} dual-site, {len(S)} single-site')
    print('CO2 dual-site: my best absolute SSE lower than stored by >1%%: %d; stored lower than mine by >1%%: %d; median |gain| %.2e'%((D.gain_ds>0.01).sum(),(D.gain_ds<-0.01).sum(),D.gain_ds.abs().median()))
    print('N2: capacities identical to CO2: %.2f; stored point locally optimal (gain<1e-3): %.2f; median local gain %.1e; best multi-start lower than stored by >1%%: %d of %d'%(s.n_same_qs.mean(),(s.n_gain_local<1e-3).mean(),s.n_gain_local.median(),((1-s.n_sse_best/s.n_sse_stored)>0.01).sum(),len(s)))
    print('site order: CO2 b1>b2 in %.2f of dual-site; N2 b1>b2 in %.2f; same order for both gases in %.2f'%((D.st_b1>D.st_b2).mean(),(D.n_b1>D.n_b2).mean(),((D.st_b1>D.st_b2)==(D.n_b1>D.n_b2)).mean()))
    print('single-site cases: ratio rmse_ds/rmse_ss:',np.round((S.rmse_ds/S.rmse_ss).values,3),' min(q1,q2)/qmax of my dual-site fit:',np.round((S[['q1','q2']].min(axis=1)/S.qmax).values,3),' b ratio:',np.round((S[['b1','b2']].max(axis=1)/S[['b1','b2']].min(axis=1)).values,1))
    print('dual-site cases: rmse_ds/rmse_ss quantiles',np.round((D.rmse_ds/D.rmse_ss).quantile([0,.1,.5,.9,1]).values,3),'; cases with rmse_ds>=rmse_ss:',(D.rmse_ds>=D.rmse_ss).sum())
    print('upper bound hit (q=50) stored dual-site:',((D.st_q1>49.99)|(D.st_q2>49.99)).sum(),'; stored q1+q2 over qmax quantiles',np.round(((D.st_q1+D.st_q2)/D.qmax).quantile([0,.5,.9,1]).values,2))
