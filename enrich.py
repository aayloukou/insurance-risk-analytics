"""Generate descriptive tables and an accident-clustered interval for the zone gap."""
import pandas as pd
import numpy as np
from pathlib import Path
d=pd.read_pickle('local.pkl')
dep=pd.read_csv('v_departement_2025.csv',dtype=str)
reg=pd.read_csv('v_region_2025.csv',dtype=str)
lookup=dep.set_index('DEP').REG.map(reg.set_index('REG').LIBELLE)
d['region']=d.dep.str.zfill(2).map(lookup).fillna('Collectivités hors départements')
d['season']=d.mois.map(dict(enumerate('Hiver Hiver Printemps Printemps Printemps Été Été Été Automne Automne Automne Hiver'.split(),1)))
for col in ['region','season','year','mois','age','role','zone','light','weather','sex','vehicle']:
    base=d[d.role.ne('Piéton')] if col=='vehicle' else d
    base.groupby(col,observed=True,dropna=False).severe.agg(['size','sum','mean']).to_csv(col+'.csv')
assert len(d[(d.year==2025)&(d.grav==2)&(d.dep.str.len()<=2)])==3263
a=d.groupby(['zone','num_acc']).severe.agg(['sum','size'])
def estimate(x):
    p=x['sum'].sum()/x['size'].sum()
    return p,((x['sum']-p*x['size'])**2).sum()/x['size'].sum()**2*len(x)/(len(x)-1)
(p,v),(q,w)=[estimate(x) for k,x in a.groupby(level=0)]
delta=100*(q-p)
margin=196*np.sqrt(v+w)
print(delta,delta-margin,delta+margin)
print(pd.read_csv('season.csv'))
print(d.region.value_counts().tail())
