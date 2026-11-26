import pickle, numpy as np, pandas as pd
O='/home/claude/audit/D4/'
L=pickle.load(open(O+'loadings.pkl','rb')); F=pickle.load(open(O+'isofits.pkl','rb'))
print(type(L), list(L.keys())); 
for k,v in L.items():
    print(k, len(v), type(v[0]), [type(x) for x in v[0]], np.asarray(v[0][1]).shape, v[0][2], v[0][3] if len(v[0])>3 else None, v[0][0])
for k,v in F.items():
    print(k, v.shape, v.model.value_counts().to_dict(), v.refT.unique(), v.dH.apply(len).unique())
    print(v.head(2).to_string())
q=pd.read_csv(O+'isotherm_fit_quality.csv'); q['ratio']=q.stored_RMSE/q.recomputed_RMSE
print(q.groupby(['workflow','gas','model']).ratio.describe().to_string())
p=pd.read_csv(O+'isotherm_provenance_check.csv'); print(p.columns.tolist()); print(p.head(3).to_string())
