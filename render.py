from pathlib import Path
import pandas as pd
from scipy.stats import chi2_contingency
d=pd.read_pickle('local.pkl')
audit=pd.read_csv('audit.csv')
scores=pd.read_csv('scores.csv')
def fmt(x):return f'{x:,}'.replace(',',' ')
def rate(x):return f'{x:.2%}'.replace('.',',')
def block(k,title):
    g=d.groupby(k,observed=True,dropna=False).severe.agg(['size','sum','mean'])
    if k not in ['year','mois','age']:g=g.sort_values('mean',ascending=False)
    rows=''.join(f'<tr><td>{i if pd.notna(i) else "Inconnu"}</td><td>{fmt(int(r["size"]))}</td><td>{fmt(int(r["sum"]))}</td><td style="background:linear-gradient(to right,#a7efd3 {100*r["mean"]}%,transparent 0)">{rate(r["mean"])}</td></tr>' for i,r in g.iterrows())
    return f'<details {"open" if k in ["zone","year"] else ""}><summary>{title}</summary><table><tr><th>Groupe</th><th>Effectif</th><th>Graves</th><th>Part</th></tr>{rows}</table></details>'
groups=dict(zone='Localisation',year='Année',mois='Mois civil',age='Âge approximatif',sex='Sexe enregistré',role='Usager',vehicle='Véhicule associé',weather='Météo',light='Éclairage')
a=d.groupby('num_acc').agg(zone=('zone','first'),grave=('severe','max'))
chi,p,*_=chi2_contingency(pd.crosstab(a.zone,a.grave))
lat=d.lat.str.replace(',','.').astype(float)
lon=d.long.str.replace(',','.').astype(float)
grid=d.groupby([lat.round(1),lon.round(1)]).severe.agg(['size','mean'])
tiles=[]
for (x,y),(n,r) in grid.iterrows():
    if 41<x<51.6 and -5.5<y<10 and n>=50:
        color='#2541b2' if r<.15 else '#ebac39' if r<.25 else '#ba3345'
        tiles.append(f'<rect x="{(y+5.6)*45:.1f}" y="{(51.6-x)*60:.1f}" width="4.5" height="6" fill="{color}"><title>{x}° N / {y}° E • {int(n)} fiches • {rate(r)}</title></rect>')
assert tiles and p<.001
raw=audit[audit.file.str.startswith('usagers')].rows.sum()
s=f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Accidents corporels en France | Axel Loukou</title>
<style>body{{margin:0 auto;max-width:880px;font:17px/1.6 system-ui;color:#0b1640;padding:4%}}header{{padding:5%;background:#0b1640;color:white}}b,small{{color:#3ddc97}}h1{{font-size:clamp(30px,5vw,52px);line-height:1.1}}h2{{margin:2em 0 .4em;color:#2541b2}}summary{{padding:.6em;background:#edf2fc;cursor:pointer;font-weight:bold}}details{{margin:6px 0}}table{{border-collapse:collapse;width:100%;font-size:clamp(12px,2vw,16px)}}th,td{{border:0;border-bottom:1px solid #ddd;text-align:right;padding:5px}}td:first-child,th:first-child{{text-align:left}}svg{{display:block;max-width:640px;margin:auto;background:#f4f6fa}}a{{color:#2541b2}}</style>
<header><small>AXEL LOUKOU　 /　 ASSURANCE AUTO　 /　 ÉTUDE EN COURS</small><h1>Accidents corporels en France<br>Qui est le plus gravement touché ?</h1><b>{rate(d.severe.mean())}</b> des usagers dont la gravité est connue sont hospitalisés ou tués. France et outre-mer, 2019–2025.</header>
<h2>Le lieu distingue deux profils de gravité</h2>Parmi les usagers impliqués dans un accident corporel enregistré, la part de cas graves est presque deux fois plus élevée hors agglomération. Le trafic et les distances parcourues restent inconnus. On ne peut donc pas estimer le risque par trajet.
<p>Chaque tableau se déplie au clic. Les barres indiquent la proportion de cas graves dans chaque groupe. Les mois cumulent sept années.</p>
{''.join(block(k,t) for k,t in groups.items())}
<h2>Où se concentrent les fortes proportions ?</h2>France métropolitaine, mailles de 0,1° regroupant au moins 50 fiches. Le bleu indique moins de 15 %, le jaune de 15 à moins de 25 %, le rouge 25 % ou plus. Les zones vides manquent de données. Survolez une maille pour lire l’effectif.
<svg viewBox="0 0 720 650" role="img" aria-label="Gravité par maille en métropole">{''.join(tiles)}</svg>
<h2>Tester l’association par accident</h2>Pour éviter de compter plusieurs fois le même événement, on retient la présence d’au moins un cas grave connu par accident. Le test du χ² donne {chi:.1f} (p &lt; 0,001), avec un V de Cramér de {(chi/len(a))**.5:.3f}. La zone est associée à la gravité. Cette comparaison brute ne démontre aucun lien causal.
<h2>Prévoir la gravité sur une année distincte</h2>Apprentissage de 2019 à 2024, puis test sur les {fmt(sum(d.year==2025))} usagers de 2025. Aucun accident n’apparaît des deux côtés. L’encodage des catégories est ajusté sur l’apprentissage seul. Les variables sont la zone, le mois, la tranche d’âge, le véhicule, le rôle, la météo, la lumière et la classe de vitesse maximale autorisée recensée sur les lieux.
{scores.to_html(index=False,float_format=lambda x:f'{x:.3f}',border=0)}
La forêt classe mieux les cas graves (AUC et précision moyenne plus élevées) et réduit l’erreur quadratique des probabilités (Brier plus faible). La référence attribue le taux historique à tous. Ce test ponctuel ne mesure pas l’incertitude de l’écart entre les modèles.
<h2>Application en assurance</h2>Évaluer une campagne de prévention hors agglomération en comparant des profils d’âge et de mobilité similaires. Plusieurs variables décrivent un accident déjà survenu. Une étude tarifaire nécessiterait aussi des expositions, des fréquences et des coûts.
<h2>Contrôles et périmètre</h2>{fmt(audit.rows.sum())} lignes issues de 28 CSV locaux. Les clés des accidents sont uniques par année. Les jointures aux véhicules et aux caractéristiques conservent les effectifs. Les {audit.identical_rows.sum()} répétitions exactes dans les fichiers sont signalées sans suppression automatique. Sur {fmt(raw)} fiches usagers, {fmt(raw-len(d))} sans code de gravité valide sont exclues. {fmt(d.severe.sum())} cas graves subsistent. Pour les piétons, le véhicule associé n’est pas leur mode de transport. L’âge est estimé par différence d’années.
<p><a href="https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025">BAAC • ONISR</a> — La concordance des copies locales avec la version officielle, l’enrichissement INSEE, XGBoost et SHAP restent à vérifier ou à réaliser.</p></html>"""
Path('docs/index.html').write_text(s)
print(len(tiles),len(s))
