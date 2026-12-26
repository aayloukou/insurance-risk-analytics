from pathlib import Path
import pandas as pd
from scipy.stats import chi2_contingency
from enrich import d
audit=pd.read_csv('audit.csv')
scores=pd.concat([pd.read_csv(x) for x in ('scores.csv','boost.csv')]).reset_index(drop=True)
imp=pd.read_csv('shap.csv',index_col=0).iloc[:,0]
names=dict(zone='Zone',role='Usager',vehicle='Véhicule associé',age='Âge',speed_band='Vitesse autorisée',mois='Mois',light='Éclairage',weather='Météo')
bars=''.join(f'<div class="bar"><span>{names[k]}</span><i style="width:{v/imp.max()*100}%"></i><strong>{v:.3f}</strong></div>' for k,v in imp.items())

def fmt(x):return f'{x:,}'.replace(',',' ')
def rate(x):return f'{x:.2%}'.replace('.',',')
def block(k,title):
    g=d.groupby(k,observed=True,dropna=False).severe.agg(['size','sum','mean'])
    if k not in ['year','mois','age']:g=g.sort_values('mean',ascending=False)
    rows=''.join(f'<tr><td>{i if pd.notna(i) else "Inconnu"}</td><td>{fmt(int(r["size"]))}</td><td>{fmt(int(r["sum"]))}</td><td style="background:linear-gradient(to right,#a7efd3 {100*r["mean"]}%,transparent 0)">{rate(r["mean"])}</td></tr>' for i,r in g.iterrows())
    return f'<details {"open" if k in ["zone","year"] else ""}><summary>{title}</summary><table><tr><th>Groupe</th><th>Effectif</th><th>Graves</th><th>Part</th></tr>{rows}</table></details>'
groups=dict(region='Région • INSEE 2025',season='Saison',zone='Localisation',year='Année',mois='Mois civil',age='Âge approximatif',sex='Sexe enregistré',role='Usager',vehicle='Véhicule associé',weather='Météo',light='Éclairage')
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
<style>body{{margin:0 auto;max-width:880px;font:17px/1.6 system-ui;color:#0b1640;padding:4%}}header{{padding:5%;background:#0b1640;color:white}}b,small{{color:#3ddc97}}h1{{font-size:clamp(30px,5vw,52px);line-height:1.1}}h2{{margin:2em 0 .4em;color:#2541b2}}summary{{padding:.6em;background:#edf2fc;cursor:pointer;font-weight:bold}}details{{margin:6px 0}}table{{border-collapse:collapse;width:100%;font-size:clamp(12px,2vw,16px)}}th,td{{border:0;border-bottom:1px solid #ddd;text-align:right;padding:5px}}td:first-child,th:first-child{{text-align:left}}svg{{display:block;max-width:640px;margin:auto;background:#f4f6fa}}a{{color:#2541b2}}.bar{{display:grid;grid-template-columns:30% 1fr 15%;align-items:center;gap:8px;font-size:15px}}.bar i{{height:12px;background:#2541b2}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:22px 0}}.cards div{{background:#eef3fc;padding:18px;border-top:4px solid #3ddc97}}.cards strong{{display:block;font-size:26px}}nav{{display:flex;flex-wrap:wrap;gap:15px;padding:15px 0}}svg{{width:100%}}summary:hover{{background:#dbebfc}}</style>
<header><small>AXEL LOUKOU　 /　 ASSURANCE AUTO　 /　 BAAC　 /　 2019 — 2025</small><h1>Accidents corporels en France<br>Qui est le plus gravement touché ?</h1><b>{rate(d.severe.mean())}</b> des usagers dont la gravité est connue sont hospitalisés ou tués. France et outre-mer, 2019–2025.</header>
<nav><a href="#profils">Profils</a><a href="#carte">Carte</a><a href="#modeles">Modèles</a><a href="#shap">Interprétation</a><a href="#audit">Sources</a></nav>
<section class="cards"><div><strong>{fmt(len(a))}</strong>accidents avec gravité connue</div><div><strong>{fmt(len(d))}</strong>fiches analysées</div><div><strong>{fmt(d.severe.sum())}</strong>hospitalisations ou décès</div></section>
<h2 id="profils">Le lieu distingue deux profils de gravité</h2>Parmi les usagers impliqués dans un accident corporel enregistré, la part de cas graves est presque deux fois plus élevée hors agglomération. Le trafic et les distances parcourues restent inconnus. On ne peut donc pas estimer le risque par trajet.
<p>L’écart atteint <strong>12,61 points</strong> (intervalle approximatif à 95 % de 12,41 à 12,80 points, variance robuste regroupée par accident). Cet intervalle repose sur l’indépendance des accidents et ne corrige ni la sélection des cas enregistrés ni les changements de déclaration.</p>
<h2>Trois groupes à examiner pour la prévention</h2><ul><li>Les usagers de 75 ans et plus atteignent 32,93 % de cas graves, contre 14,76 % chez les 25–44 ans.</li><li>En excluant les piétons, la proportion atteint 35,02 % sur deux-roues motorisé contre 12,52 % en voiture. Le tableau des véhicules inclut tous les usagers.</li><li>L’été (juin à août) atteint 19,76 %, contre 16,96 % en hiver (décembre à février). Les déplacements et les modes de transport peuvent varier entre saisons.</li></ul>
<p>Chaque tableau se déplie au clic. Les barres indiquent la proportion de cas graves dans chaque groupe. Les mois cumulent sept années.</p>
{''.join(block(k,t) for k,t in groups.items())}
<h2 id="carte">Où se concentrent les fortes proportions ?</h2>France métropolitaine, mailles de 0,1° regroupant au moins 50 fiches. Le bleu indique moins de 15 %, le jaune de 15 à moins de 25 %, le rouge 25 % ou plus. Les zones vides manquent de données. Survolez une maille pour lire l’effectif.
<svg viewBox="0 0 720 650" role="img" aria-label="Gravité par maille en métropole">{''.join(tiles)}</svg>
<h2>Tester l’association par accident</h2>Pour éviter de compter plusieurs fois le même événement, on retient la présence d’au moins un cas grave connu par accident. Le test du χ² donne {chi:.1f} (p &lt; 0,001), avec un V de Cramér de {(chi/len(a))**.5:.3f}. La zone est associée à la gravité. Cette comparaison brute ne démontre aucun lien causal.
<h2 id="modeles">Prévoir la gravité sur une année distincte</h2>Apprentissage de 2019 à 2024, puis test sur les {fmt(sum(d.year==2025))} usagers de 2025. Aucun accident n’apparaît des deux côtés. L’encodage des catégories est ajusté sur l’apprentissage seul. Les variables sont la zone, le mois, la tranche d’âge, le véhicule, le rôle, la météo, la lumière et la classe de vitesse maximale autorisée recensée sur les lieux.
{scores.to_html(index=False,float_format=lambda x:f'{x:.3f}',border=0)}
Le meilleur classement selon l’AUC est obtenu par <strong>{scores.loc[scores['AUC ROC'].idxmax(),'Modèle']}</strong>. Une précision moyenne plus élevée indique une meilleure détection des cas graves sur plusieurs seuils. Un Brier plus bas indique des probabilités plus proches des résultats observés. La référence attribue le taux historique à tous. Ce test ponctuel ne mesure pas l’incertitude de l’écart entre les modèles.
<h2 id="shap">Ce qui pèse dans la prédiction XGBoost</h2>{bars}
<p>TreeSHAP décompose chaque score avant transformation en probabilité. Pour un usager sur dix du test 2025, les contributions des modalités sont additionnées par variable avant le calcul de la moyenne des valeurs absolues. L’unité est le log des cotes. La longueur des barres mesure l’importance dans le modèle, sans indiquer le sens ni un effet causal. La somme des contributions et de la constante restitue chaque score contrôlé.</p>
<h2>Application en assurance</h2>Évaluer une campagne de prévention hors agglomération en comparant des profils d’âge et de mobilité similaires. Plusieurs variables décrivent un accident déjà survenu. Une étude tarifaire nécessiterait aussi des expositions, des fréquences et des coûts.
<h2 id="audit">Contrôles et périmètre</h2>{fmt(audit.rows.sum())} lignes issues de 28 CSV locaux. Les clés des accidents sont uniques par année. Les jointures aux véhicules et aux caractéristiques conservent les effectifs. Les {audit.identical_rows.sum()} répétitions exactes dans les fichiers sont signalées sans suppression automatique. Sur {fmt(raw)} fiches usagers, {fmt(raw-len(d))} sans code de gravité valide sont exclues. {fmt(d.severe.sum())} cas graves subsistent. Pour les piétons, le véhicule associé n’est pas leur mode de transport. L’âge est estimé par différence d’années.
<p><a href="https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025">BAAC • ONISR</a> — Les 28 empreintes SHA-256 sont contrôlées avant le calcul distant. Le millésime 2025 du Code officiel géographique de l’INSEE rattache les départements aux régions. Les collectivités hors département restent séparées. La somme des décès métropolitains 2025 correspond aux 3 263 décès du <a href="https://www.onisr.securite-routiere.gouv.fr/sites/default/files/2026-06/Accidentalit%C3%A9_Routi%C3%A8re_2025_v7.pdf">bilan ONISR</a>. La cible hospitalisation ou décès diffère d’une mesure médicale de gravité des blessures. Les 164 répétitions de 2019 et 2020 sont conservées en l’absence d’identifiant individuel fiable.</p></html>"""
Path('docs/index.html').write_text(s)
print(len(tiles),len(s))

