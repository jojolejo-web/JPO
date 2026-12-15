# Interface et HUD

Version numérique : ce que le joueur voit à l'écran pendant une partie. Le plateau est une île en 3D que l'on explore ; les informations du joueur sont autour, dans le HUD.

## Le HUD

| Zone de l'écran | Contenu |
|---|---|
| En bas, au centre | La **main** du joueur, à moitié cachée. Au survol de la souris, les cartes s'affichent en entier. |
| En bas à gauche | La **viande** du joueur, et les autres informations dont il a besoin (effets en cours, sens de jeu…). |
| En haut à droite | Le **classement** de la partie : chaque joueur, sa viande, et s'il est éliminé. |
| En haut | La **pioche** Action et les **4 cartes face visible**. En grand au début du tour du joueur, en tout petit ensuite. |
| Plein écran, en fin de tour de table | La **frise des tours** (voir plus bas) |

Les dés ne sont pas dans le HUD : ils sont lancés en 3D sur l'île.

Sur mobile, il n'y a pas de survol : un **appui sur la main** la déplie, et un appui sur une carte l'agrandit avec un bouton **Jouer**.

## La frise des tours

La frise n'est pas en 3D : c'est un écran du HUD, affiché à la fin de chaque tour de table.

- Elle montre les tours 1 à 11, les 3 phases et les fins de phase, et les cartes Évènement **face cachée** sur leurs tours.
- Un **pion** marque le tour en cours.
- Au début de la partie, le jeu tire les cartes Évènement et les pose face cachée sur la frise.

## L'île

Il y a **3 versions de l'île**, une par nombre de joueurs. Elles ont le même style et le même décor ; seules la taille de l'île et la longueur du chemin changent.

| Joueurs | Cases Départ | Cases de jeu | Cases du chemin |
|---|---|---|---|
| 4 | 4 | 4 × 12 = 48 | 52 |
| 5 | 5 | 5 × 12 = 60 | 65 |
| 6 | 6 | 6 × 12 = 72 | 78 |

| Élément | Description |
|---|---|
| **Le volcan** | Au **centre** de l'île |
| **La jungle tropicale** | Tout autour du volcan, jusqu'à la plage. C'est le seul milieu de l'île. Elle **change avec les Évènements** : le sol brûle sous une coulée de lave, l'eau monte avec la rivière en crue… |
| **La plage** | Le tour de l'île, entre la jungle et la mer |
| **Le chemin** | Une **boucle fermée qui serpente** dans la jungle, autour du volcan. Les Jeeps y roulent dans les deux sens. |
| **Les parties plates** | Le sol plat autour du chemin, où l'on lance les dés en 3D |
| **La petite île** | Une petite île plate à côté de la grande, avec le matériel de cartes en 3D : la pioche Action, les 4 cartes face visible, la défausse et la pile Mort |
| **La mer** | Autour des deux îles |

## Le chemin et les cases

- Le chemin de chaque île porte des **emplacements de case** numérotés dans l'ordre, dans le sens horaire : 52, 65 ou 78 emplacements.
- Les **Départs** sont tous les 13 emplacements : D1 sur l'emplacement 1, D2 sur le 14, D3 sur le 27, D4 sur le 40, D5 sur le 53, D6 sur le 66. Entre deux Départs, il y a toujours 12 cases de jeu.
- **LW** fait le chemin et marque les emplacements. **Au lancement de la partie**, le jeu pose sur chaque emplacement une case de Jojo, avec sa valeur tirée au hasard (voir Version numérique).
- Une case est **rectangulaire**, d'environ **2,3 m de large sur 4 m de long** (dans le sens du chemin).
- Plusieurs Jeeps peuvent être sur la même case (affrontement, retour au Départ…). Elles **s'entassent** sur la case autant que possible ; s'il n'y a pas assez de place, elles se mettent **à moitié sur la case**.

## Ce qui est posé sur l'île

- Chaque Jeep porte un **marqueur** au-dessus d'elle (J1 à J6) pour la retrouver. Le numéro est celui de son Départ.
- Les **Évènements** se jouent en animation sur l'île (coulée de lave, troupeau de stégosaures…).
- Le joueur peut se déplacer librement sur l'île quand ce n'est pas son tour.

## Le tour d'un joueur à l'écran

Les joueurs jouent dans l'ordre de leurs Départs : D1, D2, D3…

1. **Début du tour** : la caméra se place au-dessus de l'île. Le joueur voit sa main en bas, et la pioche en grand en haut, dans le HUD.
2. **Action** :
   - **Piocher** : la caméra va jusqu'à la pioche en 3D, sur la petite île, et la carte est piochée avec une animation.
   - **Jouer une carte** : la pioche du HUD redevient toute petite. La carte choisie se lève, et le jeu montre ce qu'on peut faire avec : par exemple les cases ou les joueurs sur lesquels cliquer.
3. **Déplacement** : la caméra revient sur la Jeep du joueur. Le joueur lance les **dés en 3D** sur une partie plate de l'île, à côté du chemin. Puis la caméra suit la Jeep sur le côté, **sur un rail**, pendant qu'elle avance case par case.

## La fin d'un tour de table à l'écran

1. Quand tous les joueurs ont joué, la caméra fait un **plan orbital** autour de l'île.
2. La **frise des tours** s'affiche à l'écran, et son pion avance d'un tour.
3. Si le pion arrive sur une carte Évènement, la carte **se retourne** pour montrer l'Évènement, qui s'applique.
4. L'**animation de l'Évènement** se joue sur l'île.
5. Si c'est une fin de phase, l'élimination a lieu (voir Phases et élimination).
6. Le tour de table suivant commence par le joueur de **D1**.

## Caméra

| Moment | Ce que fait la caméra |
|---|---|
| Début du tour | Vue au-dessus de l'île |
| Pioche | Elle va jusqu'à la pioche, sur la petite île |
| Carte Action jouée | Elle montre ce que la carte touche (case, joueur) |
| Lancer des dés | Elle revient sur la Jeep du joueur et les dés |
| Déplacement d'une Jeep | Elle la suit sur le côté, sur un rail |
| Fin du tour de table | Plan orbital autour de l'île, avec la frise à l'écran |
| Évènement retourné | Elle va sur la zone touchée et montre l'animation |
| Hors de son tour | Le joueur la déplace librement |
