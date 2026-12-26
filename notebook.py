"""Generate an executed read-only walkthrough with inline plots."""
import nbformat as nb,contextlib,io,base64
from pathlib import Path
book=nb.v4.new_notebook(metadata={'kernelspec':{'name':'python3','language':'python','display_name':'Python 3'}})
ns={}
def md(s):book.cells.append(nb.v4.new_markdown_cell(s))
def run(src):
    cell=nb.v4.new_code_cell(src)
    cell.execution_count=1+sum(c.cell_type=='code' for c in book.cells)
    log=io.StringIO()
    with contextlib.redirect_stdout(log):exec(src,ns)
    if log.getvalue():cell.outputs.append(nb.v4.new_output('stream',name='stdout',text=log.getvalue()))
    if 'plt' in ns and ns['plt'].get_fignums():
        buf=io.BytesIO()
        ns['plt'].savefig(buf,bbox_inches='tight',dpi=105)
        ns['plt'].close()
        cell.outputs.append(nb.v4.new_output('display_data',data={'image/png':base64.b64encode(buf.getvalue()).decode()}))
    book.cells.append(cell)
md('''# Accidents corporels en France • 2019–2025
Axel Loukou | Insurance Risk Analytics

**Question.** Parmi les usagers déjà impliqués dans un accident recensé, lesquels sont hospitalisés ou tués ? La probabilité par trajet nécessiterait aussi des données d’exposition.

Exécuter depuis la racine du dépôt. Les cellules utilisent les agrégats publiés. Les scripts de reconstruction sont indiqués à la fin.''')
run("""import pandas as pd, json
from pathlib import Path
import matplotlib.pyplot as plt
diag = json.loads(Path('diagnostics.json').read_text())
audit = pd.read_csv('audit.csv')
assert len(audit)==28
print(audit.groupby(audit.file.str.split('_').str[0])[['rows','identical_rows']].sum())
print('Lignes sources :',audit.rows.sum())""")
md('''## 1. Distinguer une répétition de ligne d’un doublon certain
Avant 2021, deux occupants peuvent partager les mêmes attributs. Les 164 répétitions potentielles sont conservées. Les jointures aux véhicules sont contrôlées plusieurs-vers-un avec les clés accident et véhicule.''')
run("""age=pd.read_csv('age.csv').fillna({'age':'Inconnu'})
n=age['size'].sum()
print('Fiches analysées :',n,'/ exclues :',871534-n)
print('Part de cas graves :',round(100*age['sum'].sum()/n,2),'%')
print(age.to_string(index=False))
age.plot.barh(x='age',y='mean',color='#2541b2',legend=False,figsize=(7,3),xlabel='Part grave',ylabel='Âge')
plt.title('Gravité par tranche d’âge')""")
md('''## 2. Interpréter le contraste géographique
L’incertitude tient compte des usagers d’un même accident. Le test du khi-deux utilise une ligne par accident. La zone ne suffit pas à expliquer les écarts de gravité.''')
run("""geo=json.loads(Path('territories.json').read_text())
print(pd.read_csv('zone.csv').to_string(index=False))
print('Écart et bornes à 95 % en points :', [round(geo['delta']+k*geo['margin'],2) for k in (-1,0,1)])
print('V de Cramér :',round(geo['V'],3))""")
md('''## 3. Comparer les modèles sur une année ultérieure
Les transformateurs sont ajustés sur 2019–2024. Les cas de 2025 ne sont pas utilisés pour l’ajustement. Les groupes d’âge, la zone, le mois, le véhicule, le rôle, la météo, la lumière et la limitation entrent dans les trois modèles.''')
run("""m=diag['metrics']
print(pd.DataFrame({k:{a:v[a] for a in ('auc','ap','brier')} for k,v in m.items()}).T.round(4))
fig,ax=plt.subplots(1,2,figsize=(10,4))
for k,v in m.items():
    for a,key in zip(ax,['roc','pr']):
        a.plot(*zip(*v[key]),label=k)
ax[0].plot([0,1],[0,1],'k--')
ax[1].axhline(23116/126376,ls='--',color='gray')
ax[0].set(xlabel='Taux de faux positifs',ylabel='Rappel',title='ROC')
ax[1].set(xlabel='Rappel',ylabel='Précision',title='Précision–rappel')
ax[0].legend()
plt.tight_layout()""")
md('''## 4. Explorer les erreurs
Le seuil de 30 % illustre un arbitrage. Il n’a pas été optimisé pour une décision métier. Les 19 seuils sont pré-calculés sur 2025.''')
run("""for threshold in [15,30,50]:
    tn,fp,fn,tp=m['XGBoost']['cm'][threshold//5-1]
    assert tn+fp+fn+tp==126376
    print(f'{threshold}% : VP {tp}, FP {fp}, FN {fn}, VN {tn}, précision {tp/(tp+fp):.1%}, rappel {tp/(tp+fn):.1%}')""")
md('''## 5. Contrôler le rôle des âges inconnus
Une absence d’âge peut refléter la collecte de données. Le scénario de sensibilité remplace la catégorie inconnue par la tranche modale avant réentraînement et prédiction. Il ne valide pas l’imputation individuelle.''')
run("""for k,v in diag['sensitivity'].items():
    print(k, 'AUC initiale',round(m[k]['auc'],4),'après imputation',round(v,4))
shap=pd.read_csv('shap.csv',index_col=0)
shap.sort_values('mean_abs_shap').plot.barh(legend=False,color='#00745b',figsize=(7,3))
plt.xlabel('Contribution absolue moyenne en log-cotes')
plt.title('TreeSHAP • XGBoost')""")
md('''Le véhicule associé est le premier facteur de classement en contribution absolue. Pour un piéton, ce véhicule ne décrit pas son mode de déplacement. Les effets ne sont pas causaux.

## 6. Reproduire les calculs complets
Exécuter les commandes ci-dessous dans un terminal après installation des dépendances. Les données individuelles restent locales.

```bash
python download.py
python build.py raw
python evaluate.py
python geography.py
python render.py
python notebook.py
```
Sources : ONISR, BAAC 2019–2025 et Code officiel géographique INSEE 2025. Voir le README pour le dictionnaire et les limites.''')
nb.validate(book)
nb.write(book,'analysis.ipynb')
