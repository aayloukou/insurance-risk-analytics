# Insurance Risk Analytics • France 2019–2025

[Consulter l’étude interactive](https://aayloukou.github.io/insurance-risk-analytics/) · [Rapport hors ligne](docs/index.html) · [Notebook](analysis.ipynb)

Parmi les personnes impliquées dans un accident corporel enregistré, lesquelles sont hospitalisées ou tuées ? Cette analyse distingue la gravité conditionnelle de la probabilité d’avoir un accident.

Sur 871 115 fiches exploitables, 18,07 % correspondent à une hospitalisation ou à un décès. L’écart brut entre les deux zones atteint 12,61 points. Le regroupement des usagers par accident donne un intervalle approximatif à 95 % de 12,41 à 12,80 points.

| Test 2025 | AUC ROC | Précision moyenne | Brier |
|---|---:|---:|---:|
| Fréquence historique | 0,500 | 0,183 | 0,1495 |
| Régression logistique | 0,762 | 0,422 | 0,1282 |
| Forêt aléatoire | 0,775 | 0,443 | 0,1258 |
| XGBoost | 0,779 | 0,456 | 0,1246 |

XGBoost devance légèrement la forêt. Le véhicule associé, la zone et la vitesse maximale autorisée ont les plus grandes contributions TreeSHAP moyennes. Ces associations ne permettent pas de fixer une prime. Il manque notamment le kilométrage, les sinistres matériels et les coûts.

## Reproduire depuis la racine

Utiliser un environnement Python 3.12 isolé. Sur macOS, XGBoost peut nécessiter la bibliothèque OpenMP. Les deux premières estimations ont été exécutées sur Python 3.14 avec scikit-learn 1.9.1, le calcul XGBoost sur Linux avec Python 3.12. De légères différences numériques sont possibles.

    python -m pip install -r requirements.txt
    python download.py
    python build.py raw
    python train.py
    python boost.py
    python render.py

Le téléchargement vérifie les empreintes des 28 fichiers avant la reconstruction. Conserver uniquement un fichier local.pkl produit par son propre traitement. Les exports CSV sont agrégés. Le rapport autonome s’ouvre hors ligne. Le workflow BAAC vérifie les sources et réexécute le volet XGBoost.

## Sources et limites

- [ONISR, BAAC, millésimes 2019–2025](https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025), Licence Ouverte. L’audit conserve les empreintes par fichier. Les usagers de gravité inconnue sont exclus. Les 164 répétitions potentielles sont conservées.
- [INSEE, Code officiel géographique 2025](https://www.insee.fr/fr/information/8377162), tables des régions et départements. Les codes à un chiffre sont complétés à gauche.
- Les scores concernent les accidents corporels recensés. La gravité hospitalière déclarée peut varier selon les pratiques de collecte. Les analyses par âge et par zone sont descriptives.

Axel Loukou
