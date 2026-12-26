"""Rebuild from four annual BAAC extracts. No intermediate tables required."""
from pathlib import Path
import sys, hashlib
import pandas as pd
import numpy as np
root=Path(sys.argv[1])
audit=[]
def read(name,cols):
    path=root/str(year)/f'{name}_{year}.csv'
    df=pd.read_csv(path,sep=';',dtype=str,keep_default_na=False)
    df.columns=df.columns.str.lower()
    df=df.rename(columns={'accident_id':'num_acc'})
    audit.append([path.name,len(df),df.duplicated().sum(),hashlib.sha256(path.read_bytes()).hexdigest()])
    out=df[['num_acc']+cols.split()].copy()
    if 'id_vehicule' in out:
        out.id_vehicule=out.id_vehicule.str.replace(r'\s','',regex=True)
    return out
frames=[]
for year in range(2019,2026):
    a=read('caracteristiques','agg mois atm lum lat long dep')
    l=read('lieux','vma')
    v=read('vehicules','id_vehicule catv')
    u=read('usagers','id_vehicule grav sexe an_nais catu')
    assert a.num_acc.is_unique and set(a.num_acc)==set(l.num_acc)==set(u.num_acc)==set(v.num_acc)
    speed=pd.to_numeric(l.vma,errors='coerce')
    a['speed']=a.num_acc.map(speed.where(speed.between(1,130)).groupby(l.num_acc).max())
    b=u.merge(v,on=['num_acc','id_vehicule'],validate='m:1').merge(a,on='num_acc',validate='m:1')
    assert len(b)==len(u)
    b['year']=year
    frames.append(b)
    print(year,len(b),flush=True)
pd.DataFrame(audit,columns=['file','rows','identical_rows','sha256']).to_csv('audit.csv',index=False)
d=pd.concat(frames,ignore_index=True)
del frames
for col in ['grav','an_nais','mois','catv','agg','atm','lum','catu','sexe']:
    d[col]=pd.to_numeric(d[col],errors='coerce')
d['age']=pd.cut(d.year-d.an_nais,[-1,17,24,44,64,74,110],labels=['0–17','18–24','25–44','45–64','65–74','75+'])
d['zone']=d['agg'].map({1:'Hors agglomération',2:'En agglomération'})
d['vehicle']=np.select([d.catv.eq(7),d.catv.isin([1,80]),d.catv.isin([2,30,31,32,33,34]),d.catv.eq(10)],['Voiture','Vélo','Deux-roues motorisé','Utilitaire'],'Autre ou inconnu')
d['role']=d.catu.map({1:'Conducteur',2:'Passager',3:'Piéton'})
d['weather']=d.atm.map({1:'Normale',2:'Pluie légère',3:'Pluie forte',4:'Neige ou grêle',5:'Brouillard ou fumée',6:'Vent fort',7:'Éblouissement',8:'Temps couvert',9:'Autre'})
d['light']=d.lum.map({1:'Jour',2:'Aube ou crépuscule',3:'Nuit sans éclairage public',4:'Nuit, éclairage éteint',5:'Nuit, éclairage allumé'})
n=len(d)
d=d[d.grav.isin([1,2,3,4])].copy()
d['severe']=d.grav.isin([2,3]).astype(int)
d['speed_band']=pd.cut(d.speed,[0,30,50,80,90,110,130]).astype(str)
d['sex']=d.sexe.map({1:'Homme',2:'Femme'})
d.to_pickle('local.pkl')
print(n,len(d),d.severe.sum())
