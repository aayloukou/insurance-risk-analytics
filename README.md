# Insurance Risk Analytics • BAAC 2019–2025

[Rapport français](https://aayloukou.github.io/insurance-risk-analytics/) · [English report](https://aayloukou.github.io/insurance-risk-analytics/en.html) · [Notebook exécuté](analysis.ipynb) · [Dictionnaire](DATA.md)

Sur 871 115 usagers à gravité connue, 18,07 % sont hospitalisés ou tués. L’écart brut entre hors agglomération et agglomération atteint 12,61 points. La base couvre les accidents corporels recensés. Elle ne permet pas de mesurer la fréquence par trajet, le coût des sinistres ou la prime pure.

**Décision à étudier** — Tester une campagne de prévention auprès des usagers de deux-roues motorisés, en comparant des profils d’âge et de saison similaires. Aucun lien causal ne découle des écarts bruts.

| Test sur 2025 | AUC ROC | Précision moyenne | Brier |
|---|---:|---:|---:|
| Logistique | 0,7621 | 0,4224 | 0,1282 |
| Forêt aléatoire | 0,7749 | 0,4431 | 0,1258 |
| XGBoost | 0,7787 | 0,4557 | 0,1246 |

Le modèle XGBoost signale 10 661 vrais positifs et 13 351 faux positifs au seuil exploratoire de 30 %. Les 2 467 âges indisponibles du test n’ont aucun cas grave. La sensibilité à leur codage est présentée dans le rapport. Le bouton PDF ouvre l’impression du navigateur pour enregistrer la vue choisie.

## Reproduction

Depuis la racine dans un environnement isolé Python 3.12. Exécuter uniquement les scripts du dépôt et charger le pickle local issu de build.py. Sous macOS, XGBoost peut nécessiter OpenMP.

    python -m pip install -r requirements.txt
    python download.py
    python build.py raw
    python evaluate.py
    python geography.py
    python render.py
    python notebook.py

Les deux dernières commandes seules reconstruisent les livrables à partir des agrégats. Les courbes affichées sont échantillonnées après le calcul des scores. Les seuils de 5 à 95 % ont un pas de 5 points. Le notebook lit les résultats agrégés. Les scripts train.py et boost.py sont exécutés par evaluate.py. La carte agrège les lieux métropolitains sur une grille, sans reproduire les limites administratives.

## English summary

The study compares reported road injury outcomes in France. Models trained on 2019–2024 are evaluated on 2025. XGBoost reaches 0.779 ROC AUC. The report includes threshold trade-offs, subgroup calibration, missing-age sensitivity and TreeSHAP. No individual records are published. Use the English report for the full interactive analysis.

## Sources

[ONISR, BAAC](https://www.data.gouv.fr/datasets/bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025) · [INSEE, COG 2025](https://www.insee.fr/fr/information/8377162) · [Bilan ONISR 2025](https://www.onisr.securite-routiere.gouv.fr/sites/default/files/2026-06/Accidentalit%C3%A9_Routi%C3%A8re_2025_v7.pdf)

Axel Loukou
