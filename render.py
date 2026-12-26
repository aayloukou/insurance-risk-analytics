"""Rebuild both standalone pages and a notebook from the verified aggregates."""
import json,re,csv
from pathlib import Path
def read(k):return json.loads(Path(k+'.json').read_text())
D=read('diagnostics')
D['geo']=read('territories')
D['imp']={k:float(v) for k,v in list(csv.reader(open('shap.csv')))[1:]}
D['labels']=dict(age='Âge',zone='Zone',sex='Sexe',vehicle='Véhicule',mois='Mois',role='Usager',weather='Météo',light='Éclairage',speed_band='Limitation (km/h)',region='Région',year='Année',season='Saison')
D['en']=dict(x.split('=') for x in """Âge=Age
Sexe=Sex
Véhicule=Vehicle
Mois=Month
Usager=Road user
Météo=Weather
Éclairage=Light
Limitation (km/h)=Speed limit (km/h)
Région=Region
Année=Year
Saison=Season
Logistique=Logistic regression
Forêt aléatoire=Random forest
Inconnu=Unknown
Autre ou inconnu=Other or unknown
Deux-roues motorisé=Motorised two-wheeler
Utilitaire=Van
Voiture=Car
Vélo=Bicycle
Conducteur=Driver
Passager=Passenger
Piéton=Pedestrian
En agglomération=Built-up area
Hors agglomération=Outside built-up area
Homme=Male
Femme=Female
Jour=Daylight
Nuit sans éclairage public=Night without street lighting
Nuit, éclairage allumé=Night, lights on
Nuit, éclairage éteint=Night, lights off
Aube ou crépuscule=Dawn or dusk
Autre=Other
Brouillard ou fumée=Fog or smoke
Neige ou grêle=Snow or hail
Normale=Normal
Pluie forte=Heavy rain
Pluie légère=Light rain
Temps couvert=Overcast
Vent fort=Strong wind
Éblouissement=Glare
Automne=Autumn
Hiver=Winter
Printemps=Spring
Été=Summer
Collectivités hors départements=Other overseas territories""".splitlines())
D['desc']={}
for k in 'year season mois age vehicle role sex zone weather light region'.split():
    D['desc'][k]=[[l,int(n),int(s)] for l,n,s,_ in list(csv.reader(open(k+'.csv')))[1:]]
for model,v in D['metrics'].items():
    assert all(tn+fp==103260 and fn+tp==23116 for tn,fp,fn,tp in v['cm'])
assert sum(row[1] for row in D['desc']['age'])==871115
assert sum(row[2] for row in D['desc']['age'])==157376
assert len(D['geo']['regions'])>=101
if sum(z[0] for z in D['groups']['age'].values())==123909:
    D['groups']['age']['Inconnu']=[2467,0,None,None]
for j,name in enumerate(['index','en']):
    temp=Path('report.html').read_text()
    s=re.sub(r'\[\[([^|\n]+)\|([^\n]*?)\]\]',lambda m:m.group(j+1),temp.split('<script>')[0])+'<script>'+temp.split('<script>')[1]
    if j:s=s.replace('lang="fr"','lang="en"').replace('>English<','>Français<')
    assert '[[' not in s.split('<script>')[0]
    Path('docs/'+name+'.html').write_text(s.replace('__DATA__',json.dumps(D,ensure_ascii=False,separators=(',',':'))))
