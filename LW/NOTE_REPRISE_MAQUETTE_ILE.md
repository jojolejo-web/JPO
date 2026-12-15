# Maquette de l'île : note de reprise

Note mise à jour le 15/12/2026 au soir, pour reprendre le travail le lendemain sur un autre ordinateur, avec Claude Code.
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

   La réponse doit annoncer la version actuelle v4, 52 emplacements, les Départs 1, 14, 27 et 40, le pont sur l'emplacement 41 et 4 zones de dés.
4. **Ouvrir la maquette pour LW** : ouvrir `LW\Maquettes\Ile_maquette.blend` dans Blender. La vue est réglée sur `Camera_maquette`.

Pas besoin de l'add-on MCP de Blender : Claude lance Blender en arrière-plan avec des scripts Python (voir plus bas).

## Où on en est

| Version | Collection | Statut |
|---|---|---|
| v1 | `Ile_4J_v1` | Première maquette. Désactivée |
| v2 | `Ile_4J_v2` | Cases collées sur un petit plateau autour du volcan. Désactivée |
| v3 | `Ile_4J_v3` | Chemin espacé dans toute l'île, ambiance Tahiti. Désactivée |
| **v4** | **`Ile_4J_v4`** | **Version actuelle** : le plan de la v3 avec beaucoup plus de relief |

Les objets des anciennes versions ont un préfixe (`v1_`, `v2_`, `v3_`). Seule la version actuelle garde les noms propres `Emplacement_01_D1`, etc.

**Dernière étape faite** : la v4 a été générée, présentée en 10 images (`captures/v4/presentation/`) et envoyée sur GitHub. **On attend les retours de LW sur la v4.**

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
| Volcan | Au centre de l'île (c'est aussi dans le GDD). Large à la base |
| Espacement des cases | **Les cases sont espacées** (décision du 15/12/2026) : environ 8 m de chemin entre deux cases, pour que le chemin parcoure l'île et que les Jeeps roulent davantage. Le premier objectif était de 6 m, mais la boucle restait alors un anneau autour du volcan |
| Relief | Pas juste une bosse au milieu : de vraies collines, des crêtes, des falaises. La v4 en a beaucoup plus que la v3, à la demande de LW |
| Relief du chemin | Le chemin monte et descend, mais doucement : une pente de 10 % au plus, pour qu'il reste visible et réaliste. Il passe au bord d'une falaise près d'une cascade et dans des collines |
| Ambiance | Une vraie île à la Tahiti, avec une géographie qui se tient : lagon et récif, motu, crêtes vertes, cocotiers penchés, sable noir au nord. Pas un bloc de forêt |
| Petite île | Un motu sur le récif, au sud-est, sans pont ni ponton |
| Rivière | Elle descend du volcan jusqu'à la mer et passe **sous un pont**, avec **une case sur le pont**. Le pont est plus large que la case pour qu'on le voie bien |
| Taille des cases | 2,3 × 4 m, comme dans le GDD. C'est le reste de l'île qui a grandi |
| Ordre de travail | L'île à 4 joueurs d'abord. Les îles à 5 et 6 joueurs ensuite, une fois le style validé |
| Style | Low poly, couleurs en aplats, rendu Workbench |

## Comment Claude travaille sur la maquette

- **Tout est généré par script.** `ile_v4.py` reconstruit entièrement la collection `Ile_4J_v4` à chaque lancement, puis enregistre le `.blend`. Pour changer l'île, modifie le script et relance-le. Une retouche faite à la main dans Blender serait effacée au lancement suivant.
- **Les réglages principaux sont en haut de `ile_v4.py`** :
  - `RK` : rayon de la côte tous les 30° ;
  - `h_volcano` : forme du volcan ;
  - `CONES` : collines (x, y, hauteur, rayon, forme) ;
  - `RIDGES` : crêtes (départ, arrivée, hauteurs, largeur) ;
  - `tableland` et `xc` : plateau et falaise ouest ;
  - `CP` : points de passage du chemin, dans le sens horaire, en commençant par le Départ 1 ;
  - `GRADE` : pente maximale ;
  - `target` : endroit visé pour le pont.
- **Le journal du script** donne :
  - la longueur du chemin et l'écart entre les cases ;
  - la pente maximale et les tranchées et remblais ;
  - le pont et la hauteur de la cascade ;
  - les zones de dés et le nombre d'éléments de végétation.

  Vérifie-le après chaque lancement.
- **Pour une nouvelle version** (v5…), copie `ile_v4.py` en `ile_v5.py` et remplace partout `_v4` par `_v5`. Ajoute aussi `("v4", "Ile_4J_v4")` dans la liste des anciennes versions à préfixer et à désactiver. Fais de même avec `presentation_v4.py`.
- **Les scripts**, tous dans `LW/Maquettes/scripts/`, se lancent avec `lancer_blender.ps1` :

| Script | Rôle | Commande |
|---|---|---|
| `verifier.py` | Résumé de la maquette, sans la modifier | `...\lancer_blender.ps1 verifier.py` |
| `ile_v4.py` | Génère la v4 et enregistre le `.blend` | `...\lancer_blender.ps1 ile_v4.py` |
| `presentation_v4.py` | 10 images en 1920 × 1080 | `...\lancer_blender.ps1 presentation_v4.py -Dossier captures\v4\presentation` |
| `ile_v3.py`, `captures_v3.py`, `presentation_v3.py` | Anciens scripts de la v3 | (pour mémoire) |

  La commande complète commence par `powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1`. Le `-ExecutionPolicy Bypass` est nécessaire : sur le premier PC, Windows bloquait les scripts PowerShell.
- **Ferme le `.blend` dans Blender** avant de relancer un script qui l'enregistre (`ile_v4.py`), sinon Blender ouvert pourrait écraser le résultat. Rouvre-le ensuite pour LW.
- **Pièges déjà rencontrés** :
  - Si l'on aplatit le terrain autour du chemin sans limite de distance, le volcan et les collines se font raboter. C'est pour ça que cet aplatissement est plafonné.
  - Si deux surfaces d'eau sont trop proches en hauteur, elles clignotent dans les vues lointaines. C'est pour ça que le lagon (0,12 m) et le récif (0,4 m) sont un peu au-dessus de la mer, et que la caméra commence à 0,5 m (`clip_start`).
  - Les vues à hauteur de Jeep peuvent être bouchées par un arbre au premier plan : il faut vérifier chaque image.

## Pistes pour la suite (en attente des consignes de LW)

1. Faire les retours de LW sur la v4.
2. Faire les îles à **5 et 6 joueurs** (65 et 78 emplacements) sur le même modèle.
3. Plus tard : remplacer les formes simples par de vrais modèles low poly en licence CC0 (par exemple Quaternius Stylized Nature MegaKit ou Kenney Nature Kit). Demander à LW avant de télécharger quoi que ce soit.
4. Plus tard, une fois la version de Unity choisie :
   - exporter le sol, le volcan et le pont en FBX ;
   - exporter la liste des emplacements (position, rotation, numéro) pour qu'Albert y pose les cases ;
   - exporter la liste des positions du décor, pour le placer en préfabs dans Unity.
5. Prévenir Albert : le chemin est étalé dans toute l'île. La vue de début de tour, prévue « au-dessus de l'île », devra être assez haute pour voir tout le chemin.

## Ce qu'il y a dans ce dossier

| Chemin | Contenu |
|---|---|
| `Maquettes/Ile_maquette.blend` | La maquette, enregistrée avec Blender 5.3, avec toutes les versions (v1 à v4) |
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
