"""Compute held-out diagnostics without exporting individual data."""
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_curve,precision_recall_curve,confusion_matrix,roc_auc_score,average_precision_score,brier_score_loss
from sklearn.base import clone
import train as t
import boost as b
assert np.array_equal(t.v,b.v)
v=t.v.to_numpy()
def sample(x,y):
    i=np.unique(np.linspace(0,len(x)-1,161).astype(int))
    return np.round(np.c_[x[i],y[i]],5).tolist()
def evaluate(p):
    f,h,_=roc_curve(v,p)
    pr,re,_=precision_recall_curve(v,p)
    masks=np.array_split(np.argsort(p),10)
    return dict(auc=roc_auc_score(v,p),ap=average_precision_score(v,p),brier=brier_score_loss(v,p),
     roc=sample(f,h),pr=sample(re,pr),cal=[[float(p[i].mean()),float(v[i].mean())] for i in masks],
     cm=[confusion_matrix(v,p>=i/100).ravel().tolist() for i in range(5,96,5)])
res={k:evaluate(p) for k,p in [*t.predictions.items(),('XGBoost',b.p)]}
groups={}
test=t.d[~t.train].reset_index(drop=True)
for k in ['age','zone','role','sex']:
    groups[k]={}
    for name,i in test.groupby(k,observed=True,dropna=False).indices.items():
        y=v[i]
        p=b.p[i]
        groups[k][str(name)]=[len(i),int(y.sum()),float(p.mean()),roc_auc_score(y,p) if min(y.sum(),len(i)-y.sum())>=30 else None]
sensitivity={}
for k,m in [('Logistique',t.LogisticRegression(solver='liblinear',max_iter=400)),('XGBoost',clone(b.m))]:
    a=t.features.copy()
    a['age']=a['age'].replace('Inconnu','25–44')
    enc=clone(t.enc)
    m.fit(enc.fit_transform(a[t.train]),t.y)
    pp=m.predict_proba(enc.transform(a[~t.train]))[:,1]
    sensitivity[k]=roc_auc_score(v,pp)
shap={}
for j,k in enumerate(b.cols):
    vals=test[k].astype('string').fillna('Inconnu').iloc[::10].to_numpy()
    shap[k]={str(val):[int((vals==val).sum()),float(b.effects[vals==val,j].mean())] for val in np.unique(vals) if (vals==val).sum()>=30}
Path('diagnostics.json').write_text(json.dumps(dict(metrics=res,groups=groups,sensitivity=sensitivity,shap=shap),ensure_ascii=False,allow_nan=False))
