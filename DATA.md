# Dictionnaire et périmètre

Une observation est un usager impliqué dans un accident corporel recensé. Les 28 empreintes dans audit.csv sont vérifiées avant reconstruction. La jointure usagers–véhicules porte sur num_acc et id_vehicule. Les lieux multiples sont agrégés avant rattachement.

| Champ | Calcul ou source | Usage |
|---|---|---|
| severe | grav dans {2,3} pour décès ou hospitalisation, {1,4} pour indemne ou blessure légère | Cible. Les autres codes sont exclus |
| age | Année du fichier moins année de naissance, de 0 à 110 ans puis six classes | Modèle et audit |
| zone | agg 1 hors agglomération, 2 en agglomération | Modèle |
| mois | Mois civil de l’accident | Modèle |
| vehicle | Regroupement de catv, véhicule associé au piéton le cas échéant | Modèle. Le tableau descriptif exclut les piétons |
| role | catu, conducteur, passager ou piéton | Modèle |
| weather | atm, conditions atmosphériques | Modèle |
| light | lum, éclairage | Modèle |
| speed_band | Maximum des limitations valides de 1 à 130 km/h par accident, puis classes | Modèle, sans mesure de la vitesse réelle |
| sex | Sexe renseigné | Audit uniquement |
| dep, region | Code département normalisé, rattachement COG 2025 | Description |
| lat, long | Coordonnées arrondies au dixième de degré | Localisation indicative |

Les modalités manquantes sont représentées séparément. L’audit de sensibilité regroupe les âges inconnus avec la classe modale sur les deux périodes et réentraîne deux modèles. Le choix du seuil ne constitue pas un réglage validé. Pour l’audit par groupe, les AUC de classes comptant moins de 30 cas sont masquées.

diagnostics.json contient les courbes, les matrices [VN, FP, FN, VP], la calibration et les contributions signées par modalité. territories.json contient les effectifs par département et année et les mailles de localisation. Seuls les comptes par département servent à la couleur. Les données individuelles ne sont pas incluses.
