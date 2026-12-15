# Maquette de l'île : note de reprise

Note écrite le 15/12/2026 pour reprendre le travail sur un autre ordinateur, avec Claude Code.
Le dossier `LW/` est le dossier de travail de LW. Il est à part pour ne pas empiéter sur le travail des autres membres de l'équipe.

## À lire en premier (pour Claude)

- **L'utilisateur est LW**, chargé de la 3D de l'île dans l'équipe de Jurassic Hunter. Le reste de l'équipe : Albert (Unity), Jojo (cases et éléments de jeu), Luffy (pions).
- **Ne jamais modifier le GDD** (dossier `GDD/`), même pour noter une décision dans le Journal. On peut le lire, mais pas y écrire. Si une décision mérite d'y aller, dis-le à LW dans la conversation.
- **Pas de Unity pour l'instant.** La version de Unity du projet va changer. On travaille seulement la maquette dans Blender.
- **Avant de toucher à la maquette**, fais un `git pull` et relis dans le GDD :
  - l'onglet **Interface et HUD**, section L'île ;
  - l'onglet **Production**, sections Éléments 3D et Consignes 3D communes.
  
  Le GDD fait foi. Si ce qu'il dit a changé depuis cette note, c'est lui qui gagne.
- **Pose des questions à LW avant les gros changements.** Il préfère valider les choix avant que le travail commence.
- LW enverra plus tard la suite des modifications à faire. Attends ses consignes : ne prends pas d'initiative sur les îles à 5 et 6 joueurs.

## Ce qu'il y a dans ce dossier

| Chemin | Contenu |
|---|---|
| `Maquettes/Ile_maquette.blend` | La maquette (enregistrée avec Blender 5.3). Collection `Ile_4J_v3` = version actuelle ; `Ile_4J_v2` et `Ile_4J_v1` = anciennes versions, désactivées |
| `Maquettes/captures/v1/` | Captures de la v1 |
| `Maquettes/captures/v2/` | Captures de la v2 |
| `Maquettes/captures/v3/` | Captures de la v3 (la version actuelle) |
| `Maquettes/scripts/` | Scripts de la v3 : `ile_v3.py` (génère l'île) et `captures_v3.py` (captures) |
| `Maquettes/v3_conception.md`, `Maquettes/v3_plan.md` | Conception validée et plan de la v3 |
| `NOTE_REPRISE_MAQUETTE_ILE.md` | Cette note |

Le fichier `circuit.blend` de départ (3 circuits plats pour 4, 5 et 6 joueurs) n'est pas dans le dépôt. Il est resté dans les Téléchargements du premier ordinateur. La maquette n'en a plus besoin : les chemins ont été retracés.

## Ce que dit le GDD sur l'île (résumé, au 15/12/2026)

- Il y a **3 versions de l'île**, une pour 4, 5 et 6 joueurs, avec le même style et le même décor. Seules la taille de l'île et la longueur du chemin changent.
- Le **volcan** est au centre. La **jungle tropicale** va du volcan jusqu'à la plage, puis il y a la mer.
- Le **chemin** est une boucle fermée qui serpente autour du volcan. Il porte des **emplacements de case** numérotés dans le sens horaire : 52, 65 ou 78 selon le nombre de joueurs. Il y a un **Départ tous les 13 emplacements** (D1 sur le 1, D2 sur le 14, D3 sur le 27, etc.).
- Une **case** fait environ 2,3 m de large et 4 m de long. Au lancement d'une partie, le jeu pose une case de Jojo sur chaque emplacement.
- Il y a des **parties plates** le long du chemin, où l'on lance les dés en 3D.
- Une **petite île plate**, à côté de la grande, porte la pioche Action, les 4 cartes face visible, la défausse et la pile Mort.
- **Consignes 3D :**
  - style cartoon, sans dégradé, en low poly ;
  - format FBX, 1 unité = 1 m, pivot au centre de la base ;
  - textures PNG de 1024 px au maximum ;
  - les fichiers vont plus tard dans `Assets/Models/Ile`.

## Décisions prises avec LW (pas toutes dans le GDD)

| Sujet | Décision |
|---|---|
| Volcan | Au centre de l'île (c'est aussi dans le GDD) |
| Chemins | De nouvelles boucles, tracées pour l'île. Chacune a la taille qui lui faut pour son nombre de cases, avec du dénivelé par endroits |
| Espacement | v2 : cases collées. **v3 (15/12/2026) : les cases sont espacées**, avec environ 8 m de chemin entre deux cases, pour que le chemin parcoure l'île et que les Jeeps roulent davantage |
| Île v3 | Une île « à la Tahiti » : lagon turquoise et barrière de corail, motu, crêtes vertes, collines, falaise avec cascade, sable noir au nord. Voir `Maquettes/v3_conception.md` |
| Relief du chemin | Le chemin monte et descend doucement, avec une pente de 10 % au plus. Le sol est plat de chaque côté |
| Petite île | Au sud de la grande île, sans pont ni ponton |
| Rivière | Une rivière descend du volcan jusqu'à la mer et passe **sous un pont**, avec **une case sur le pont**. Le pont est plus large que la case pour qu'on le voie bien |
| Ordre de travail | L'île à 4 joueurs d'abord. Les îles à 5 et 6 joueurs ensuite, une fois le style validé |
| Ambiance (après la v1) | « Bien plus grandiose » : on doit sentir qu'on est sur une vraie île, et pas seulement sur un plateau de jeu. Plus de dénivelé, plus de vie. Les cases doivent paraître petites face à l'île |
| Taille des cases | Gardée à 2,3 × 4 m, comme dans le GDD. C'est le reste de l'île qui a grandi |

## État actuel : la v4 (île à 4 joueurs, plus de relief)

La v4 garde le plan de la v3, avec beaucoup plus de relief. Elle est générée par `Maquettes/scripts/ile_v4.py` dans la collection `Ile_4J_v4`. Les images de présentation se refont avec `scripts/presentation_v4.py` et vont dans `captures/v4/presentation/`. La v3 reste dans le fichier, désactivée. Ses emplacements ont le préfixe `v3_`.

| Élément | v4 |
|---|---|
| Volcan | 118 m (92 m en v3) |
| Collines | 7 collines, jusqu'à 55 m de haut |
| Crêtes | Jusqu'à 55 m |
| Basses terres | Ondulées par des collines |
| Plateau ouest | À 21 m |
| Chemin | 630 m, environ 8 m entre deux cases. Altitude de 2,5 à 19,3 m, pente de 9,5 % au plus. Le terrain est remodelé jusqu'à 27 m autour du chemin pour suivre ses montées et descentes |
| Pont | Sur l'emplacement 41, à 17 m d'altitude, au-dessus d'une gorge |
| Cascades | Ouest : environ 13 m de chute. Est : environ 28 m, de la falaise jusqu'à la mer |
| Zones de dés | `Zone_des_1` à `Zone_des_4`, près des emplacements 8, 22, 35 et 44 |

## Ancienne version : la v3 (île à 4 joueurs)

La v3 est faite **par script** : `Maquettes/scripts/ile_v3.py` reconstruit toute la collection `Ile_4J_v3` à chaque lancement. Pour retoucher l'île, modifie le script et relance-le, au lieu de modifier le `.blend` à la main. Les captures se refont avec `Maquettes/scripts/captures_v3.py` et vont dans `Maquettes/captures/v3/`.

Lancement, avec Blender en version Microsoft Store :

`%LOCALAPPDATA%\Microsoft\WindowsApps\BlenderFoundation.Blender_ppwjx1n5r4v9t\blender-launcher.exe -b Ile_maquette.blend --python scripts/ile_v3.py -- journal.txt`

| Élément | Détail |
|---|---|
| Île | Environ 330 × 270 m, centrée sur le volcan |
| Chemin | 52 emplacements sur une boucle de 625 m, soit 12 m d'un centre de case à l'autre et environ 8 m de chemin entre deux cases. Altitude de 1,7 à 13,4 m, pente de 9,5 % au plus |
| Parcours | Dans le sens horaire, depuis le Départ 1 au nord : basses terres au nord, col entre deux collines à l'est, vallée qui descend vers le sud-est, plage le long du lagon au sud, montée sur le plateau à l'ouest, bord de la falaise et pont sur la rivière juste avant la cascade (`Emplacement_41_Pont`), puis flanc du volcan au nord-ouest |
| Emplacements | `Emplacement_01_D1` à `Emplacement_52`. Départs sur les emplacements 1, 14, 27 et 40. Propriété `emplacement` |
| Zones de dés | `Zone_des_1` à `Zone_des_4`, des clairières plates à côté des emplacements 7, 20, 33 et 45 |
| Relief | Volcan de 92 m, large à la base, avec cratère de lave, 2 coulées et un panache de fumée. 3 crêtes vertes en lame. Collines à l'est. Plateau à l'ouest qui finit en falaise |
| Eau | Rivière du volcan avec une cascade d'environ 8 m au bord de la falaise ouest. Seconde cascade d'environ 15 m sur la falaise de la côte est. Lagon turquoise, barrière de corail avec 2 passes, mer profonde |
| Petite île | Un motu sur le récif, au sud-est, avec des cocotiers et le matériel de cartes provisoire |
| Végétation | Environ 1 800 éléments, répartis par zone : cocotiers penchés sur la côte, jungle par bosquets avec des clairières, herbes et fougères sur les crêtes, roche nue en haut du volcan |
| Anciennes versions | La v1 et la v2 sont toujours dans le fichier, désactivées. Leurs emplacements, zones et objets provisoires ont le préfixe `v1_` ou `v2_` |

## Limites connues de la v3

- La cascade ouest ne fait qu'environ 8 m. La pente de 10 % au plus limite la hauteur du plateau, que le chemin doit rejoindre depuis la plage.
- Au nord-ouest, le chemin passe dans une tranchée d'environ 6 m creusée dans le flanc du volcan.
- Les formes restent très simples : pas de vrais modèles d'arbres, pas d'export FBX.

## Ancienne version : la v2 (île à 4 joueurs)

Le style est très low poly, juste pour avoir une idée. Les couleurs sont en aplats.

| Élément | Détail |
|---|---|
| Île | Environ 340 à 480 m de large. Grille de sol de 480 × 480 m avec un point tous les 3 m (environ 26 000 sommets) |
| Plateau de jeu | Perché à environ **34 m** d'altitude, au pied du volcan, entouré de **falaises** |
| Chemin | 52 emplacements collés, sur une boucle de 208 m. Il monte de 3,5 m d'un côté et descend de 2 m de l'autre. Une bande de terre passe sous les cases |
| Emplacements | Objets `Emplacement_01_D1` à `Emplacement_52`, pivot au centre de la base, inclinés selon la pente. Départs bleus sur les emplacements 1, 14, 27 et 40. Le pont est sur l'emplacement 21 (`Emplacement_21_Pont`). Chaque objet porte une propriété `emplacement` (son numéro) |
| Zones de dés | 4 clairières plates, marquées par les objets vides `Zone_des_1` à `Zone_des_4` |
| Volcan | Un pic d'environ 56 m au-dessus du plateau (90 m au-dessus de la mer), avec cratère, 2 coulées de lave et un panache de fumée |
| Rivière | Part du pied du volcan, passe sous le pont de 6,5 m de large, tombe en **cascade** du haut de la falaise, puis traverse les basses terres jusqu'à la mer |
| Basses terres | Collines jusqu'à environ 25 m, jungle dense, plages tout autour, rochers dans la mer |
| Jungle | Environ 2 700 éléments : arbres de 8 à 15 m (3 formes), palmiers, fougères, rochers, fleurs rouges et jaunes. Ce sont des copies liées des prototypes de la collection `Prototypes_v2` (masquée) |
| Vie | 3 brachiosaures et 5 ptérodactyles, en formes **provisoires** (les dinosaures ne sont encore attribués à personne) |
| Petite île | Au sud, à environ 286 m du centre. Le matériel de cartes est en blocs provisoires (`Provisoire_...`) |
| Caméra | `Camera_maquette`, placée sur une vue d'ensemble. Le rendu se fait avec Workbench |

## Limites connues de la v2

- **Le volcan est fin, en forme de pic.** L'intérieur de la boucle de 52 cases collées ne laisse qu'environ 20 m de rayon à sa base. Pour l'élargir, il faudrait une boucle plus grande, donc de l'espace entre les cases. C'est à valider avec LW.
- **La fumée** est faite de grosses boules empilées, et ça se voit.
- **Sur la vue d'ensemble, le plateau de jeu paraît petit.** La vue de début de tour (au-dessus de l'île) devra être assez proche.
- Tout est provisoire : pas de vrais modèles d'arbres, pas d'export FBX, pas de shader d'eau.

## Pistes pour la suite (en attente des consignes de LW)

1. Faire les retours de LW sur la v2.
2. Faire les îles à **5 et 6 joueurs** (65 et 78 emplacements) sur le même modèle.
3. Plus tard : remplacer les formes simples par de vrais modèles low poly en licence CC0 (par exemple Quaternius Stylized Nature MegaKit ou Kenney Nature Kit). Demander à LW avant de télécharger quoi que ce soit.
4. Plus tard, une fois la version de Unity choisie :
   - exporter le sol, le volcan et le pont en FBX ;
   - exporter la liste des emplacements (position, rotation, numéro) pour qu'Albert y pose les cases ;
   - exporter la liste des positions du décor, pour le placer en préfabs dans Unity.

## Comment Claude a travaillé dans Blender

- Claude pilote Blender avec l'add-on **MCP** de Blender Lab. Pour l'installer :
  1. Préférences > Get Extensions : autoriser l'accès en ligne.
  2. Dans le menu Repositories, cliquer sur « + » puis « Add Remote Repository », et entrer `https://lab.blender.org/`.
  3. Chercher « MCP », puis cliquer sur Install. Le serveur démarre tout seul (port 9876).
- Côté Claude Code, il faut aussi l'extension « Blender » (Blender Lab).
- La maquette a été générée par des scripts Python lancés dans Blender. Les scripts ne sont pas enregistrés : tout est dans le `.blend`.
- Pour les captures, Claude règle `Camera_maquette` puis lance un rendu Workbench. Les captures doivent aller dans `Maquettes/captures/`.
