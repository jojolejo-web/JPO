# Maquette de l'île v3 : plan de travail

**But :** construire la v3 de l'île à 4 joueurs dans `Ile_maquette.blend`, d'après `v3_conception.md`.

**Méthode :** un script Python lancé dans Blender en arrière-plan (`scripts/ile_v3.py`). Il reconstruit entièrement la collection `Ile_4J_v3` à chaque lancement : on le relance après chaque réglage. Un second script (`scripts/captures_v3.py`) fait les captures.

**Outil :** Blender 5.3, version Microsoft Store, lancé par `blender-launcher.exe -b`.

## Règles communes

- 52 emplacements `Emplacement_01_D1` à `Emplacement_52`, propriété `emplacement`, case de 2,3 × 4 × 0,25 m, pivot au centre de la base.
- Départs sur les emplacements 1, 14, 27 et 40, numérotés dans le sens horaire vu de dessus.
- Pente du chemin de 10 % au plus.
- Zones de dés `Zone_des_1` à `Zone_des_4`.
- La v1 et la v2 restent dans le fichier, masquées. Leurs emplacements, zones et objets provisoires prennent le préfixe `v1_` ou `v2_`, pour laisser les noms propres à la v3.

## Tâches

1. **Script `ile_v3.py`** : le relief (côte, volcan, collines, crêtes, plateau à falaise), le chemin, les cases, le pont, la rivière et les 2 cascades, les clairières à dés, l'eau (lagon, récif, mer), le motu, la végétation par zone, la fumée et la lave, les dinosaures provisoires, la caméra et la vue.
   - **Vérifié quand** : le journal du script indique 52 emplacements, une pente maximale de 10 % au plus, un pont sur un emplacement qui n'est pas un Départ, 4 zones de dés et un chemin hors de l'eau.
2. **Script `captures_v3.py`** : les vues d'ensemble, de dessus, à hauteur de Jeep, de la falaise et de la cascade, du col, du lagon et du motu, et du volcan, rangées dans `captures/v3/`.
   - **Vérifié quand** : en regardant les images, le chemin est lisible, le relief se voit, et on n'a pas de cases flottantes ni d'arbres sur le chemin.
3. **Mettre à jour `NOTE_REPRISE_MAQUETTE_ILE.md`** avec l'état de la v3, puis **ouvrir le fichier dans Blender** pour LW.
