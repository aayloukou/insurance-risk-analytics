import pandas as pd,numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
d=pd.read_pickle('local.pkl')
train=d.year.lt(2025)
assert not set(d.num_acc[train])&set(d.num_acc[~train])
cols='zone mois age vehicle role weather light speed_band'.split()
features=d[cols].astype('string').fillna('Inconnu')
enc=OneHotEncoder(handle_unknown='ignore',sparse_output=False,dtype=np.float32)
x=enc.fit_transform(features[train])
z=enc.transform(features[~train])
y=d.severe[train]
v=d.severe[~train]
rows=[]
predictions={}
def test(label,p):
    if label!="Référence": predictions[label]=p
    rows.append([label,roc_auc_score(v,p),average_precision_score(v,p),brier_score_loss(v,p)])
    print(rows[-1],flush=True)
test('Référence',np.full(len(v),y.mean()))
for name,model in [('Logistique',LogisticRegression(solver='liblinear',max_iter=400)),('Forêt aléatoire',RandomForestClassifier(n_estimators=80,max_depth=16,min_samples_leaf=40,max_samples=90000,n_jobs=3,random_state=2026))]:
    model.fit(x,y)
    test(name,model.predict_proba(z)[:,1])
pd.DataFrame(rows,columns=['Modèle','AUC ROC','Précision moyenne','Brier']).to_csv('scores.csv',index=False)
