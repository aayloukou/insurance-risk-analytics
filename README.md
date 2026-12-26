# Insurance Risk Analytics
Version intermédiaire. Les résultats portent sur les usagers impliqués dans les accidents corporels recensés en France, 2019–2025.
Consulter docs/index.html. Utiliser Python 3.14 dans un environnement isolé.

    python -m pip install -r requirements.txt
    python build.py /chemin/vers/raw
    python train.py
    python render.py

Chaque dossier annuel raw/AAAA contient caracteristiques_AAAA.csv, usagers_AAAA.csv, lieux_AAAA.csv et vehicules_AAAA.csv séparés par des points-virgules. Source ONISR sur data.gouv.fr, lien dans le rapport. audit.csv consigne les empreintes des copies locales. Ne charger que le local.pkl produit par build.py.
