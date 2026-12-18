# Maquette de l'île : note de reprise

Note mise à jour le 16/12/2026 (v5), pour reprendre le travail sur un autre ordinateur, avec Claude Code.
Le dossier `LW/` est le dossier de travail de LW. Il est à part pour ne pas empiéter sur le travail des autres membres de l'équipe. Tout se fait sur la branche `lw/maquette-ile`.

## À lire en premier (pour Claude)

- **L'utilisateur est LW**, chargé de la 3D de l'île dans l'équipe de Jurassic Hunter. Le reste de l'équipe : Albert (Unity), Jojo (cases et éléments de jeu), Luffy (pions).
- **Parle en français simple.** LW n'est pas forcément développeur.
- **Ne jamais modifier le GDD** (dossier `GDD/`), même pour noter une décision dans le Journal. On peut le lire, mais pas y écrire. Si une décision mérite d'y aller, dis-le à LW dans la conversation.
- **Pas de Unity pour l'instant.** La version de Unity du projet va changer. On travaille seulement la maquette dans Blender.
- **Avant de toucher à la maquette**, fais un `git pull` et relis dans le GDD :
  - l'onglet **Interface et HUD**, section L'île ;
  - l'onglet **Production**, sections Éléments 3D et Consignes 3D communes.

  Le GDD fait foi. Si ce qu'il dit a changé depuis cette note, c'est lui qui gagne.
- **Pose des questions à LW avant les gros changements.** Il préfère valider les choix avant que le travail commence. Pour une simple retouche qu'il demande clairement, fais-la directement.
- **Ne prends pas d'initiative sur les îles à 5 et 6 joueurs** : attends ses consignes.
- **N'envoie rien sur GitHub sans son accord.** Ne mets jamais `Ile_maquette.blend1` dans un commit : c'est une copie de sauvegarde automatique de Blender.
- **Quand LW demande « des images »**, envoie seulement les images, sans long texte.

## Reprendre sur un autre ordinateur

1. **Récupérer le dépôt et la branche** :
   - si le dépôt n'est pas encore sur ce PC : `git clone https://github.com/jojolejo-web/JPO.git`, puis `git switch lw/maquette-ile` ;
   - s'il y est déjà : `git switch lw/maquette-ile` puis `git pull`.
2. **Installer Blender si besoin.** Sur le premier PC, c'était la version Microsoft Store (Blender 5.3). Celle de blender.org marche aussi. Le fichier a été enregistré avec Blender 5.3 : il faut une version 5.3 ou plus récente.
3. **Vérifier que tout marche** :

   `powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 verifier.py`

   La réponse doit annoncer la version actuelle v5, 52 emplacements, les Départs 1, 14, 27 et 40, le pont sur l'emplacement 16 et 4 zones de dés.
4. **Ouvrir la maquette pour LW** : ouvrir `LW\Maquettes\Ile_maquette.blend` dans Blender. La vue est réglée sur `Camera_maquette`.

Pas besoin de l'add-on MCP de Blender : Claude lance Blender en arrière-plan avec des scripts Python (voir plus bas).

## Où on en est

| Version | Collection | Statut |
|---|---|---|
| v1 | `Ile_4J_v1` | Première maquette. Désactivée |
| v2 | `Ile_4J_v2` | Cases collées sur un petit plateau autour du volcan. Désactivée |
| v3 | `Ile_4J_v3` | Chemin espacé dans toute l'île, ambiance Tahiti. Désactivée |
| v4 | `Ile_4J_v4` | Le plan de la v3 avec plus de relief, encore construit autour du volcan. Désactivée |
| **v5** | **`Ile_4J_v5`** (dans `Ile_maquette.blend`), **`Ile_5J_v5`** (dans `Ile_maquette_5J.blend`), **`Ile_6J_v5`** (dans `Ile_maquette_6J.blend`) | **Version actuelle** : île refaite, plus grande, hautes terres partout, volcan décalé au nord-est. Existe pour 4, 5 et 6 joueurs |

Les objets des anciennes versions ont un préfixe (`v1_` à `v4_`). Seule la version actuelle garde les noms propres `Emplacement_01_D1`, etc.

**Dernière étape faite** (16/12/2026) : LW a demandé de recommencer la maquette avec du vrai relief, une île plus grande et moins construite autour du volcan : c'est la v5. Puis LW a demandé les îles à 5 et 6 joueurs, le motu (petite île des cartes) agrandi ×2 et un décor plus détaillé : fait le même jour, pour les 3 îles. Images dans `captures/v5/presentation/` (4 joueurs), `captures/v5_5J/presentation/` et `captures/v5_6J/presentation/`. **On attend les retours de LW.** Rien de la v5 n'est encore envoyé sur GitHub tant que LW ne l'a pas demandé.

### La v5 en détail

| Élément | Détail |
|---|---|
| Île | Environ 440 × 345 m (la v4 faisait 330 × 270 m), en ovale, entourée du lagon et de la barrière de corail avec 2 passes |
| Volcan | 120 m, **décalé au nord-est** (le GDD dit « au centre » : écart à faire valider par l'équipe). Cratère de lave, 2 coulées, panache de fumée |
| Relief | **Des hautes terres partout** : un plateau ondulé de 20 à 50 m, des crêtes, et 16 sommets regroupés en massifs, de 40 à 87 m, tous plus bas que le volcan. Le plus gros massif est au centre-ouest (87 m). Falaises sur une partie de la côte (est, nord-ouest, sud-ouest). Le terrain est plus bas près du chemin, pour qu'il passe dans des vallées |
| Chemin | 52 emplacements sur une boucle de 832 m, soit **12 m de chemin entre deux cases**. Il fait le **tour de l'île entière** : le volcan est dans la boucle, mais pas au milieu. Il monte et descend entre 6 et 29 m d'altitude, avec une pente de 9,5 % au plus. Tranchées jusqu'à 7,5 m et remblais jusqu'à 6 m par endroits |
| Parcours | Dans le sens horaire, depuis le Départ 1 au nord : hautes terres au nord, pied du volcan au nord-est et à l'est, pont sur l'emplacement 16, vallée qui descend vers le sud, plage le long du lagon au sud (à environ 22 m de l'eau), montée dans les hautes terres du sud-ouest et de l'ouest, puis retour au nord |
| Emplacements | `Emplacement_01_D1` à `Emplacement_52`, comme en v4. Départs sur les emplacements 1, 14, 27 et 40. Pont : `Emplacement_16_Pont` |
| Zones de dés | `Zone_des_1` à `Zone_des_4` : clairières plates près des emplacements 5, 20, 34 et 44 |
| Eau | La rivière naît au pied du volcan, descend en torrent, passe dans une gorge 6 m sous le pont, serpente jusqu'à la côte est et tombe dans la mer par une cascade d'environ 12 m. Une seconde cascade d'environ 47 m tombe de la falaise du nord-ouest |
| Petite île | Le motu sur le récif, au sud-est, **agrandi ×2** à la demande de LW (environ 72 × 40 m sur le dessus), avec 18 cocotiers et le matériel de cartes provisoire (`Provisoire_..._v5`, taille inchangée) |
| Végétation | Environ 2 700 éléments, mêmes règles qu'en v4. **Modèles plus détaillés** (`Proto6_...`, créés par le script) : 220 à 450 faces par arbre au lieu de 30 à 50, palmes en lanières pliées, rochers bosselés. Le sol a aussi une grille plus fine (1,8 m au lieu de 2,5 m). Répartition : cocotiers sur la côte, jungle par bosquets, herbes et fougères sur les flancs des montagnes, roche nue sur les sommets au-dessus de 62 m et en haut du volcan |
| Vie | 3 brachiosaures dans le sud et 5 ptérodactyles autour du volcan et des montagnes, en formes provisoires |

### Île à 4 joueurs détaillée (16/12/2026)

À la demande de LW, les 3 îles sont passées en version détaillée, avec le même relief (réglage `DETAIL`, actif par défaut ; images des îles à 5 et 6 dans `captures/v5_5J_detail/` et `captures/v5_6J_detail/`). Environ 3,5 millions de faces à 4 joueurs, 5,5 millions à 5, 7,5 millions à 6 :
- sol en grille de 1,1 m (environ 260 000 faces) ;
- arbres d'environ 1 650 faces, palmiers et fougères plus fins, rochers plus ronds ;
- couvert au sol : herbes en deux teintes, herbes hautes, buissons et fougères, fusionnés en 4 objets `Sol_herbe_v5`, `Sol_herbe_haute_v5`, `Sol_buisson_v5`, `Sol_fougere_v5` (environ 1,3 million de faces).

Retouches du même jour (demande de LW) :
- **volcan irrégulier** (`h_volc`) : base déformée, cratère ébréché du côté de la grande coulée (`BRECHE`), ravines et arêtes, 4 langues de lave figée (`lave_figee`, matériau `Ile5_Lave_figee`) ;
- **couleurs « tropical vif »** : dictionnaire `PALETTE` (remplace les couleurs des matériaux partagés), ciel bleu, gestion des couleurs en « Standard » au lieu d'AgX qui grisait tout ;
- **arbres refaits d'après l'image de référence de LW** (fonction `canopy`) : une grosse forme de feuillage à grandes facettes par arbre (boule, goutte, plateaux), palmes plus larges.
- **Animation des arbres dans Unity** : LW a choisi d'en décider plus tard. Rien n'est préparé pour ça.

La scène fait environ 3,5 millions de faces. **Les ombres du rendu Workbench font planter Blender** sur cette île : pour les images, mettre `$env:OMBRES="0"` et `$env:AA="8"` avant `presentation_v5.py`. Images dans `captures/v5_detail/presentation/`.

### Les îles à 5 et 6 joueurs (v5)

Même plan que l'île à 4 joueurs, agrandi pour que le chemin garde 12 m entre deux cases. Les hauteurs grandissent moitié moins vite que la taille (sinon le relief deviendrait trop plat ou trop écrasant). Il y a une zone de dés par joueur (une par tronçon de 13 cases).

| | 4 joueurs | 5 joueurs | 6 joueurs |
|---|---|---|---|
| Fichier | `Ile_maquette.blend` | `Ile_maquette_5J.blend` | `Ile_maquette_6J.blend` |
| Emplacements | 52 | 65 | 78 |
| Départs | 1, 14, 27, 40 | 1, 14, 27, 40, 53 | 1, 14, 27, 40, 53, 66 |
| Boucle | 832 m | 1 040 m | 1 248 m |
| Île | 440 × 345 m | 550 × 430 m | 655 × 515 m |
| Volcan | 120 m | 135 m | 150 m |
| Plus haute montagne | 89 m | 90 m | 102 m |
| Altitude du chemin | 6 à 29 m | 10 à 33 m | 12 à 36 m |
| Tranchée / remblai max | 7,5 / 6 m | 12,6 / 8 m | 12,4 / 9,5 m |
| Pont | emplacement 16 | emplacement 20 | emplacement 24 |
| Zones de dés | 4 | 5 | 6 |
| Végétation | environ 2 700 | environ 4 100 | environ 5 700 |

Les fichiers à 5 et 6 joueurs ne contiennent que leur île (plus la v2 désactivée, qui garde les formes provisoires des dinosaures et des cartes).

### La v4 en détail

| Élément | Détail |
|---|---|
| Île | Environ 330 × 270 m, centrée sur le volcan, entourée d'un lagon turquoise et d'une barrière de corail avec 2 passes |
| Volcan | 118 m, large à la base, avec un cratère de lave, 2 coulées et un panache de fumée |
| Relief | 7 collines, jusqu'à 55 m de haut ; 3 crêtes vertes en lame, jusqu'à 55 m ; des basses terres ondulées ; un plateau à 21 m à l'ouest, qui finit en falaise |
| Chemin | 52 emplacements sur une boucle de 630 m, soit environ 8 m de chemin entre deux cases. Il monte et descend entre 2,5 et 19,3 m d'altitude, avec une pente de 9,5 % au plus. Le terrain est remodelé jusqu'à 27 m autour du chemin |
| Parcours | Dans le sens horaire, depuis le Départ 1 au nord : basses terres au nord, col entre deux collines à l'est, vallée qui descend vers le sud-est, plage le long du lagon au sud, montée sur le plateau ouest, bord de la falaise, pont sur l'emplacement 41, puis flanc du volcan au nord-ouest |
| Emplacements | `Emplacement_01_D1` à `Emplacement_52`, avec la propriété `emplacement`. Case de 2,3 × 4 × 0,25 m, pivot au centre de la base, inclinée selon la pente. Départs (bleus) sur les emplacements 1, 14, 27 et 40. Pont : `Emplacement_41_Pont` |
| Zones de dés | `Zone_des_1` à `Zone_des_4` : des clairières plates près des emplacements 8, 22, 35 et 44 |
| Eau | La rivière part du volcan, passe dans une gorge sous le pont (17 m), puis fait une cascade d'environ 13 m à l'ouest. Une seconde cascade d'environ 28 m tombe dans la mer à l'est |
| Petite île | Un motu sur le récif, au sud-est, avec des cocotiers et le matériel de cartes provisoire (`Provisoire_..._v4`) |
| Végétation | Environ 1 600 éléments, par zone : cocotiers penchés sur la côte, jungle par bosquets avec des clairières, herbes et fougères sur les crêtes, rien sur les pentes fortes, roche nue en haut du volcan |
| Vie | 3 brachiosaures et 5 ptérodactyles, en formes provisoires |

### Limites connues

- **Une pente de 10 % au plus** limite la hauteur que le chemin peut prendre entre la plage et le plateau. Pour des cascades plus hautes, il faudrait une pente plus forte ou un chemin plus long.
- **Les tranchées et remblais** : par endroits, le chemin passe dans une tranchée ou sur un remblai qui peut atteindre 9,5 m.
- **Le volcan domine beaucoup** les vues d'ensemble.
- **Tout est provisoire** : pas de vrais modèles d'arbres, pas d'export FBX, pas de shader d'eau.

## Décisions prises avec LW (pas toutes dans le GDD)

| Sujet | Décision |
|---|---|
| Volcan | **Décalé** (décision du 16/12/2026, v5) : l'île ne doit plus être construite seulement autour du volcan. Il reste le point le plus haut (120 m). Le GDD dit encore « au centre » : LW doit le faire valider par l'équipe, Claude ne touche pas au GDD |
| Taille de l'île | **Un peu plus grande** (v5) : environ 440 × 345 m, pour avoir la place de vraies montagnes |
| Espacement des cases | **Les cases sont espacées** : environ 8 m en v3 et v4, puis **12 m en v5** (décision du 16/12/2026) pour que le chemin fasse le tour de la grande île |
| Relief | **Des hautes terres partout** (v5) : plateaux, crêtes, massifs de montagnes plus bas que le volcan, gorges et vallées, peu de plaines |
| Relief du chemin | Le chemin monte et descend, mais doucement : **une pente de 10 % au plus**, gardée en v5 à la demande de LW. Le chemin passe donc par les vallées et les cols, et les montagnes s'élèvent autour de lui |
| Tracé du chemin | En v5, il fait le tour de l'île entière : au pied du volcan d'un côté, dans les hautes terres de l'autre, et le long de la plage au sud |
| Ambiance | Une vraie île à la Tahiti, avec une géographie qui se tient : lagon et récif, motu, crêtes vertes, cocotiers penchés, sable noir au nord. Pas un bloc de forêt |
| Petite île | Un motu sur le récif, au sud-est, sans pont ni ponton |
| Rivière | Elle descend du volcan jusqu'à la mer et passe **sous un pont**, avec **une case sur le pont**. Le pont est plus large que la case pour qu'on le voie bien |
| Taille des cases | 2,3 × 4 m, comme dans le GDD. C'est le reste de l'île qui a grandi |
| Ordre de travail | L'île à 4 joueurs d'abord. Les îles à 5 et 6 joueurs ensuite, une fois le style validé |
| Style | Low poly, couleurs en aplats, rendu Workbench |

## Comment Claude travaille sur la maquette

- **Tout est généré par script.** `ile_v5.py` reconstruit entièrement la collection `Ile_4J_v5` à chaque lancement, puis enregistre le `.blend`. Pour changer l'île, modifie le script et relance-le. Une retouche faite à la main dans Blender serait effacée au lancement suivant.
- **Les réglages principaux sont en haut de `ile_v5.py`**, dans la partie « plan ». Les positions y sont écrites en unités de dessin, puis le script les multiplie toutes par `K` pour que la boucle mesure exactement 52 × (12 + 4) m :
  - `ECART` : chemin entre deux cases (12 m) ;
  - `CP_D` : points de passage du chemin, dans le sens horaire, en commençant par le Départ 1 ;
  - `VOLC_D` : position du volcan ;
  - `COAST_A`, `COAST_B` : demi-axes de la côte ;
  - `MTN_D` : sommets des massifs (x, y, hauteur, rayon, forme) ;
  - `RIDGE_D` : crêtes (départ, arrivée, hauteurs, demi-largeur) ;
  - `CLIFFS` : falaises de la côte (angle, largeur, hauteur) ;
  - `BRIDGE_D` : endroit visé pour le pont ; `CASC2_D` : haut de la cascade nord-ouest ;
  - `GRADE` : pente maximale ;
  - dans `h_nat`, le plateau des hautes terres (`hl`) et le creusement des vallées près du chemin (`val`).
- `ile_v4.py` reste pour mémoire : il ne doit plus être relancé, car il recréerait la v4 comme version active.
- **Le journal du script** donne :
  - la longueur du chemin et l'écart entre les cases ;
  - la pente maximale et les tranchées et remblais ;
  - le pont et la hauteur de la cascade ;
  - les zones de dés et le nombre d'éléments de végétation.

  Vérifie-le après chaque lancement.
- **Pour une nouvelle version** (v6…), copie `ile_v5.py` en `ile_v6.py` et remplace partout `_v5` par `_v6` (et `V = "v5"`). Ajoute aussi `("v5", "Ile_4J_v5")` dans la liste `OLD` des anciennes versions à préfixer et à désactiver. Fais de même avec `presentation_v5.py`, et ajoute `"v6"` en tête de la liste dans `verifier.py`.
- **Les scripts**, tous dans `LW/Maquettes/scripts/`, se lancent avec `lancer_blender.ps1` :

| Script | Rôle | Commande |
|---|---|---|
| `verifier.py` | Résumé de la maquette, sans la modifier | `...\lancer_blender.ps1 verifier.py` |
| `ile_v5.py` | Génère la v5 et enregistre le `.blend`. Le nombre de joueurs se choisit avec `$env:JOUEURS` (4 par défaut). À 5 ou 6 joueurs, il part de `Ile_maquette.blend` sans le modifier et enregistre `Ile_maquette_5J.blend` ou `Ile_maquette_6J.blend` | `$env:JOUEURS="5"; ...\lancer_blender.ps1 ile_v5.py` |
| `presentation_v5.py` | 10 images en 1920 × 1080, pour l'île du fichier ouvert (`-Fichier`). Pour n'en refaire que certaines, mettre avant `$env:SEULES="06,10"` | `...\lancer_blender.ps1 presentation_v5.py -Fichier Ile_maquette_5J.blend -Dossier captures\v5_5J\presentation` |
| `ile_v4.py`, `presentation_v4.py`, `ile_v3.py`, `captures_v3.py`, `presentation_v3.py` | Anciens scripts | (pour mémoire) |

  La commande complète commence par `powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1`. Le `-ExecutionPolicy Bypass` est nécessaire : sur le premier PC, Windows bloquait les scripts PowerShell.
- **Ferme les `.blend` dans Blender** avant de relancer un script qui les enregistre (`ile_v5.py`), sinon Blender ouvert pourrait écraser le résultat. Rouvre-le ensuite pour LW.
- **Pièges déjà rencontrés** :
  - Si l'on aplatit le terrain autour du chemin sans limite de distance, le volcan et les collines se font raboter. C'est pour ça que cet aplatissement est plafonné.
  - Si deux surfaces d'eau sont trop proches en hauteur, elles clignotent dans les vues lointaines. C'est pour ça que le lagon (0,12 m) et le récif (0,4 m) sont un peu au-dessus de la mer, et que la caméra commence à 0,5 m (`clip_start`).
  - Les vues à hauteur de Jeep peuvent être bouchées par un arbre au premier plan : il faut vérifier chaque image.

## Pistes pour la suite (en attente des consignes de LW)

1. Faire les retours de LW sur la v5. Pistes déjà repérées : le chemin dessine encore une boucle assez régulière (on peut le faire serpenter davantage) ; le chemin passe par endroits dans des tranchées aux parois brunes ; le torrent sur le flanc du volcan forme une bande droite.
2. Les îles à 5 et 6 joueurs sont faites (v5). Après un changement de `ile_v5.py`, relancer le script pour les 3 îles (JOUEURS = 4, 5 et 6).
3. Plus tard : remplacer les formes simples par de vrais modèles low poly en licence CC0 (par exemple Quaternius Stylized Nature MegaKit ou Kenney Nature Kit). Demander à LW avant de télécharger quoi que ce soit.
4. Plus tard, une fois la version de Unity choisie :
   - exporter le sol, le volcan et le pont en FBX ;
   - exporter la liste des emplacements (position, rotation, numéro) pour qu'Albert y pose les cases ;
   - exporter la liste des positions du décor, pour le placer en préfabs dans Unity.
5. Prévenir Albert : le chemin est étalé dans toute l'île. La vue de début de tour, prévue « au-dessus de l'île », devra être assez haute pour voir tout le chemin.

## Ce qu'il y a dans ce dossier

| Chemin | Contenu |
|---|---|
| `Maquettes/Ile_maquette.blend` | La maquette à 4 joueurs, enregistrée avec Blender 5.3, avec toutes les versions (v1 à v5) |
| `Maquettes/Ile_maquette_5J.blend`, `Maquettes/Ile_maquette_6J.blend` | Les îles à 5 et 6 joueurs (v5) |
| `Maquettes/scripts/` | Les scripts (voir plus haut) |
| `Maquettes/captures/v1/`, `v2/`, `v3/` | Captures des anciennes versions |
| `Maquettes/captures/v3/presentation/`, `v4/presentation/` | Images de présentation (1920 × 1080) |
| `Maquettes/v3_conception.md`, `Maquettes/v3_plan.md` | Conception validée et plan de la v3. La v4 en reprend tout, avec plus de relief |
| `NOTE_REPRISE_MAQUETTE_ILE.md` | Cette note |

Le fichier `circuit.blend` de départ (3 circuits plats pour 4, 5 et 6 joueurs) n'est pas dans le dépôt. La maquette n'en a plus besoin : les chemins ont été retracés.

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

## Export vers Unity (fait le 16/12/2026)

Choix de LW :
- **Version jeu allégée** : la maquette détaillée reste pour les images ; l'export est une version légère (sol simplifié, herbe au sol remplacée par la couleur du sol et quelques touffes, arbres en 2 ou 3 niveaux de détail).
- **Découpage « décor + positions »** : sol, volcan et formes d'eau en FBX ; chaque modèle de décor en FBX à part ; un fichier JSON avec les positions du décor et des emplacements de cases. Unity place tout par script.
- **Eau** : les formes viennent de Blender, le shader d'eau animée sera fait dans Unity.
- **Dossier** : `LW/Export_Unity/`, hors du projet Unity, tant que la version de Unity n'est pas choisie.

Fait le 16/12/2026 : `LW/Export_Unity/` contient les 3 îles exportées et une fiche pour Albert (`LISEZ_MOI.md`).
- Script `export_unity.py` (une île par lancement, avec `-Fichier` pour 5 et 6 joueurs, `-Dossier ..\Export_Unity`). Il n'enregistre pas le .blend.
- Le sol n'est pas simplifié par Decimate (ça créait de longs triangles qui traversaient l'eau du lagon) : il est re-mesuré sur une grille régulière (`SOL_CIBLE` faces visées à 4 joueurs).
- Les modèles de décor (dossier `Decor/`) ne sont réécrits qu'à l'export de l'île à 4 joueurs.
- `verifier_export.py` (avec `$env:JOUEURS`) recharge l'export dans une scène vide et fait `controle_NJ.png`.
- Poids : environ 76 000 / 93 000 / 111 000 faces pour le sol et le reste, plus le décor en LOD.

## Maquettes envoyées sans l'herbe au sol (16/12/2026)

Avec l'herbe au sol détaillée, la maquette à 6 joueurs faisait 107 Mo, au-dessus de la limite de GitHub (100 Mo par fichier). À la demande de LW, les 3 `.blend` sont enregistrés sans les objets `Sol_herbe_v5`, `Sol_herbe_haute_v5`, `Sol_buisson_v5` et `Sol_fougere_v5` (script `alleger_pour_git.py`) : 8,6 / 9,9 / 13,1 Mo.
- **Pour retrouver l'herbe** (images détaillées) : relancer `ile_v5.py` pour l'île voulue (`$env:JOUEURS="4"`, `"5"` ou `"6"`), environ 2 minutes.
- **Avant de commiter un .blend**, relancer `alleger_pour_git.py` sur ce fichier.
- L'export Unity n'utilise pas l'herbe au sol : il marche avec ou sans.

## Rendu optimisé pour le web (18/12/2026)

- `export_unity.py` met les couleurs dans les sommets (attribut « Col ») : RVB = couleur x ombrage des creux (lancer de rayons sur l'île et les arbres), A = poids du vent. Un seul matériau `Ile_Couleurs` pour le sol et le décor ; la lave et l'eau ont les leurs.
- Unity (`JurassicHunterEvolution/`) : shaders `LW/Ile` (vent, lave lumineuse) et `LW/Eau` (vagues, reflets, courant, écume) dans `Assets/Materials/Ile/Shaders` ; décor dessiné par lots (GPU instancing) par `Assets/Scripts/LW/DecorInstancie.cs`, rempli par LW > Construire les îles.
- Réglages (LW > Régler le rendu) : Web au niveau de qualité « PC », Forward, MSAA 4x, ombres 700 m, SSAO coupé.
- Test Web (île à 6 joueurs, menu LW > Version Web de test) : environ 4 à 5 ms de travail par image sur le PC de LW ; Unity Web se limite à 30 images/s par défaut (réglage du jeu, à voir avec Albert).
