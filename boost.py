import pandas as pd,numpy as np
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss
from xgboost import XGBClassifier,DMatrix
d=pd.read_pickle('local.pkl')
train=d.year.lt(2025)
cols='zone mois age vehicle role weather light speed_band'.split()
features=d[cols].astype('string').fillna('Inconnu')
enc=OneHotEncoder(handle_unknown='ignore',sparse_output=False,dtype=np.float32)
x=enc.fit_transform(features[train])
z=enc.transform(features[~train])
m=XGBClassifier(n_estimators=180,learning_rate=.07,max_depth=6,n_jobs=2,random_state=2026,tree_method='hist')
m.fit(x,d.severe[train])
v=d.severe[~train]
p=m.predict_proba(z)[:,1]
pd.DataFrame([['XGBoost',roc_auc_score(v,p),average_precision_score(v,p),brier_score_loss(v,p)]],columns=['Modèle','AUC ROC','Précision moyenne','Brier']).to_csv('boost.csv',index=False)
sample=DMatrix(z[::10])
b=m.get_booster()
s=b.predict(sample,pred_contribs=True)
np.testing.assert_allclose(s.sum(1),b.predict(sample,output_margin=True),atol=.0001)
effects=np.add.reduceat(s[:,:-1],np.cumsum([0]+[len(c) for c in enc.categories_[:-1]]),axis=1)
pd.Series(abs(effects).mean(0),index=cols,name='mean_abs_shap').sort_values(ascending=False).to_csv('shap.csv')

