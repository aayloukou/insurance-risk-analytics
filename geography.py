from enrich import d,dep,delta,margin
import pandas as pd,numpy as np,json
from pathlib import Path
from scipy.stats import chi2_contingency
names=dep.set_index('DEP').LIBELLE.to_dict()
names.update({'975':'Saint-Pierre-et-Miquelon','977':'Saint-Barthélemy','978':'Saint-Martin','986':'Wallis-et-Futuna','987':'Polynésie française','988':'Nouvelle-Calédonie'})
d['dep']=d.dep.str.zfill(2)
regions={}
for k,g in d.groupby('dep'):
    data=g.groupby('year').severe.agg(['size','sum'])
    regions[k]=[names[k],data.reindex(range(2019,2026),fill_value=0).values.tolist()]
lat=d.lat.str.replace(',','.').astype(float)
lon=d.long.str.replace(',','.').astype(float)
mask=lat.between(41,51.5)&lon.between(-5.5,10)&d.dep.str.len().eq(2)
grid=d[mask].groupby(['dep',(lat[mask]*10).round().astype(int),(lon[mask]*10).round().astype(int)]).size()
tiles=[[depcode,la,lo] for depcode,la,lo in grid.index]
a=d.groupby('num_acc').agg(zone=('zone','first'),grave=('severe','max'))
chi,p,*_=chi2_contingency(pd.crosstab(a.zone,a.grave))
assert p<.001 and sum(x[0] for _,z in regions.values() for x in z)==len(d)
info=dict(regions=regions,tiles=tiles,chi=chi,V=(chi/len(a))**.5,delta=delta,margin=margin)
Path('territories.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')))
