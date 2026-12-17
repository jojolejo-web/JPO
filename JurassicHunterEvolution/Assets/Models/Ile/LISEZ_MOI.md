# Export Unity des îles (version jeu)

Préparé par LW le 16/12/2026, à partir des maquettes Blender v5 (`LW/Maquettes`). Rien n'est encore dans le projet Unity : on attend que la version de Unity soit choisie. Ce dossier est généré par `LW/Maquettes/scripts/export_unity.py` : ne pas le retoucher à la main, relancer le script.

## Contenu

| Dossier | Contenu |
|---|---|
| `4J/`, `5J/`, `6J/` | Une île par nombre de joueurs |
| `Decor/` | Les modèles de décor, communs aux 3 îles |
| `controle_*J.png` | Images de contrôle : l'export rechargé dans Blender, décor replacé d'après le JSON |

Dans chaque dossier d'île :
- `Sol_X_Y.fbx` : le sol (relief, plage, fond du lagon, volcan), découpé en morceaux de 100 × 100 m pour que Unity n'affiche que ce que la caméra voit. X et Y donnent la place du morceau.
- `Chemin.fbx` (bande de terre sous les cases), `Pont.fbx`, `Volcan_effets.fbx` (coulées de lave, lave du cratère, fumée), `Motu.fbx` (la petite île des cartes).
- `Eau.fbx` : les formes de la mer, du lagon, de la rivière, des cascades et de l'écume, avec une couleur simple. Le shader d'eau animée est à faire dans Unity.
- `ile_NJ.json` : tout ce qui se place par script (voir plus bas).

Dans `Decor/` : un FBX par modèle (Arbre_rond, Arbre_haut, Arbre_parasol, Palmier, Fougere, Rocher, Fleurs_rouges, Fleurs_jaunes, Touffe). Chaque FBX a 3 niveaux de détail nommés `_LOD0`, `_LOD1`, `_LOD2` : Unity crée le LOD Group tout seul à l'import.

## Le fichier JSON

- `emplacements` : les 52, 65 ou 78 emplacements de cases, dans l'ordre du parcours (`numero`), avec `depart` (une case Départ tous les 13) et `pont` (la case sur le pont). Une case fait 2,3 × 4 m ; la position est le centre de sa base.
- `zones_des` : les zones plates pour lancer les dés (une par joueur).
- `cartes_motu` : les emplacements du matériel de cartes sur le motu (pioche, 4 cartes face visible, défausse, pile Mort).
- `decor` : chaque arbre, palmier, rocher… avec `modele` (nom du FBX dans `Decor/`), `position`, `rotation`, `echelle`, et `zone` (`ile` ou `motu`).
- `couleurs` : la couleur de chaque matériau en hexadécimal (sRGB), si les couleurs des FBX ne passent pas bien.

Repères : **1 unité = 1 m**, positions déjà en coordonnées Unity (Y vers le haut), rotations en quaternion dans l'ordre **x, y, z, w** (`new Quaternion(x, y, z, w)`). La conversion depuis Blender est (x, y, z) → (-x, z, -y). **À vérifier à la première importation** : le sol et un arbre placé par le JSON doivent tomber au même endroit que sur l'image de contrôle.

Les FBX sont exportés en mètres, axe Y vers le haut, transformations appliquées (« Apply Transform »), sans animation. Les morceaux de sol et les autres objets sont déjà à leur place : on les importe à la position (0, 0, 0).

## Poids (faces)

| Île | Sol, chemin, eau, volcan | Décor (niveau moyen LOD1) | Éléments de décor |
|---|---|---|---|
| 4 joueurs | ~76 000 | ~464 000 | 2 639 |
| 5 joueurs | ~93 000 | ~707 000 | 4 096 |
| 6 joueurs | ~111 000 | ~970 000 | 5 570 |

Le sol est en quadrilatères : compter environ deux fois plus de triangles dans Unity. Avec les LOD, la plupart des arbres seront au niveau moyen ou bas : le total affiché sera plus faible. Pour le web, penser à l'instanciation GPU (« Enable GPU Instancing » sur les matériaux du décor) : les mêmes modèles reviennent des milliers de fois.

## Ce qui n'est pas exporté

- L'herbe au sol détaillée de la maquette (plus d'un million de faces) : dans le jeu, la couleur du sol et les touffes du décor la remplacent.
- Les dinosaures provisoires (les vrais sont à faire).
- Les cases elles-mêmes : c'est le jeu qui les pose sur les emplacements du JSON.
- L'animation des arbres (vent) : LW a choisi d'en décider plus tard.

## Points connus

- Le fond du lagon est très proche de la surface de l'eau (environ 10 cm). Une caméra avec un « Near clip plane » trop petit (0,01) peut faire clignoter le sable à travers l'eau : garder au moins 0,5.
- Le sol est re-mesuré sur une grille de 1,5 à 1,8 m : les bords de falaise sont un peu en escalier vus de près.
