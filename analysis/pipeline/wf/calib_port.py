"""Which SciPy settings of the port give the site labels of the fits stored by the MATLAB wrapper (the wrapper has no rule for the order of the two sites)."""
import pickle, sys, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/claude/x/v14/c/wf'); import wrapper_port as W
O='/home/claude/audit/D4/'
L=pickle.load(open(O+'loadings.pkl','rb')); F=pickle.load(open(O+'isofits.pkl','rb')); prov=pd.read_csv(O+'isotherm_provenance_check.csv')
P=np.logspace(-5,2,50)*1e5; Ts=np.array([278.,298.,318.])
for methods,xs in ((("trf","dogbox"),"jac"),(("trf",),"jac"),(("trf",),1.0),(("dogbox",),"jac"),(("dogbox",),1.0),(("trf","dogbox"),1.0)):
    W.METHODS=methods; W.XSCALE=xs; n=0; same_model=0; lab=0; nds=0; par=0; n2ord=0; n2n=0; port_first=0; n2par=0
    for wf,key in [('ref','best_ref'),('pred','best_pca')]:
        pvc=prov[(prov.gas=='CO2')&(prov.workflow==wf)].reset_index(drop=True); pvn=prov[(prov.gas=='N2')&(prov.workflow==wf)].reset_index(drop=True)
        fc=F[(wf,'CO2')].set_index('struc'); fn=F[(wf,'N2')].set_index('struc'); Ln={pvn.loc[j,key]:v[1] for j,v in enumerate(L[(wf,'N2')])}
        for j,(k,a,mname,sg) in enumerate(L[(wf,'CO2')]):
            mof=pvc.loc[j,key]; st=fc.loc[mof]; sm='SS' if st.model.startswith('SS') else 'DS'; sp=np.asarray(st.params,float); r=W.fit_gas(P,a.reshape(3,50).T,Ts); n+=1; same_model+=(r['model']==sm)
            if r['model']==sm=='DS':
                nds+=1; lab+=((r['params'][1]>=r['params'][3])==(sp[1]>=sp[3])); port_first+=(r['params'][1]>=r['params'][3]); par+=(np.max(np.abs(r['params']/np.maximum(sp,1e-300)-1))<0.01)
            if sm=='DS' and mof in Ln and mof in fn.index:
                pn=np.asarray(fn.loc[mof].params,float); rn=W.fit_gas(P,Ln[mof].reshape(3,50).T,Ts,model='DS',qs_fixed=(sp[0],sp[2])); n2n+=1; n2ord+=((rn['params'][1]>=rn['params'][3])==(pn[1]>=pn[3])); n2par+=(np.max(np.abs(rn['params']/np.maximum(pn,1e-300)-1))<0.01)
    print(methods,xs,'| same model %d/%d | CO2 DS: same labels %d/%d, parameters within 1%% (labels as stored) %d, strong site first %d | N2 (stored CO2 labels): same order %d/%d, parameters within 1%% %d'%(same_model,n,lab,nds,par,port_first,n2ord,n2n,n2par)); sys.stdout.flush()
