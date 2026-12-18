# Cartes à l'écran

Version numérique : pour chaque carte, ce que le joueur doit choisir à l'écran, et ce que l'on voit. Les textes et les effets complets sont dans les onglets Cartes Action, Cartes Évènement et Cartes Mort.

## Comment on joue une carte

1. Le joueur choisit une carte dans sa main : elle se lève (voir Interface et HUD).
2. Si la carte demande un choix, le jeu **met en surbrillance** ce que l'on peut choisir : les Jeeps des joueurs, les cases, ou les cartes d'une main.
3. Le joueur clique sur sa cible. Un bouton **Annuler** remet la carte dans la main tant que le choix n'est pas fait.
4. La carte s'envole vers la cible, l'effet s'applique avec son animation, puis la carte part dans la défausse, sur la petite île.

## Les types de choix

| Type | Ce que le joueur fait | Ce que l'écran montre |
|---|---|---|
| **Aucun** | Rien : l'effet s'applique à lui ou à tout le monde | La carte s'applique tout de suite |
| **Un joueur** | Clique sur une Jeep, ou sur un nom dans le classement | Les Jeeps des joueurs en jeu sont en surbrillance |
| **Deux joueurs** | Clique sur deux Jeeps, l'une après l'autre ; il peut se choisir lui-même | La 1re Jeep choisie reste marquée |
| **Une case** | Clique sur une case du chemin | Les cases autorisées sont en surbrillance |
| **Une carte cachée** | Clique sur une carte de dos dans la main d'un joueur | La main du joueur visé s'affiche de dos |

## Cartes Action

| Carte | Choix | Effet à l'écran |
|---|---|---|
| Dodo (+1) | Aucun | +1 sur le compteur de viande du joueur |
| Tricératops (+2) | Aucun | +2 sur son compteur |
| Trou dans le sac (-1) | Un joueur | -1 sur le compteur du joueur visé |
| Régime (prochain gain x2) | Aucun | Icône « x2 » dans les effets en cours, jusqu'au prochain gain |
| Voleur (vole 1) | Un joueur | Un steak passe de la Jeep visée à celle du joueur |
| Moteur explose | Un joueur | Fumée sur la Jeep visée ; elle ne bouge pas à son prochain tour |
| Pneu crevé (-2 au lancer) | Un joueur | Icône « -2 » sur le joueur visé, jusqu'à son prochain lancer |
| Mauvais chemin | Un joueur | La Jeep visée fait demi-tour ; flèche de sens mise à jour |
| Munitions oubliées | Aucun | Toutes les Jeeps filent au Départ le plus proche, sans s'arrêter |
| Tronc (pion blocage) | Une case | Un tronc tombe sur la case ; il reste jusqu'au début du prochain tour du joueur qui l'a posé |
| Marche arrière | Un joueur | Icône « marche arrière » sur le joueur visé : à son prochain lancer, il recule |
| Concurrent repéré | Aucun | La Jeep fonce jusqu'au joueur le plus proche **devant elle, dans son sens de jeu**, puis affrontement |
| Boussoles contrefaites | Aucun | Toutes les Jeeps font demi-tour |
| 6ᵉ vitesse (x2 au lancer) | Aucun | Icône « x2 » sur le joueur, pour son lancer de ce tour |
| Terrain dégagé (+3 au lancer) | Aucun | Icône « +3 » sur le joueur, pour son lancer de ce tour |
| Jeep volée | Deux joueurs | Les deux Jeeps échangent leur place, puis les deux cases s'activent |
| Camp abandonné (pioche 2) | Aucun | 2 cartes arrivent dans la main depuis la pioche |
| Sac trop lourd | Un joueur, puis une carte cachée | La carte choisie part de sa main à la défausse |
| Tempête dans les camps | Aucun | Toutes les mains sont ramassées, mélangées et redistribuées |
| Hélicoptère | Aucun, puis la carte piochée | Les 4 cartes face visible sont remplacées ; la carte piochée doit être jouée tout de suite |
| C'est pas mon sac | Deux joueurs | Les deux mains s'échangent |

## Cartes Évènement

Les Évènements sont retournés en fin de tour de table (voir Interface et HUD). La plupart ne demandent aucun choix ; quand chaque joueur doit choisir, les joueurs choisissent l'un après l'autre, dans l'ordre des Départs, et les bots choisissent seuls.

| Évènement | Choix | Effet à l'écran |
|---|---|---|
| Évènements de zone (lave, raptor, stégosaures, tricératops, ptérodactyles, pont, geyser, brachiosaure, cimetière, œufs, rivière) | Aucun | La caméra va sur la zone, la grande tuile joue son animation, puis les cases deviennent des cases d'Évènement |
| Tempête | Aucun | Toutes les Jeeps reculent de 7 cases, puis leurs cases s'activent dans l'ordre des Départs |
| Invasion de dinosaures | Aucun | Icône « x2 » pour tous jusqu'au prochain tour de table |
| Attaque de dinos | Chaque joueur joue 1 carte de sa main | Chacun joue une carte, comme à son tour ; un joueur sans carte perd 2 steaks |
| Apéro | Aucun | Chaque joueur reçoit 1 carte |
| Avion écrasé | Aucun | Les 4 cartes face visible sont remplacées |
| Panne de radio | Aucun | Les mains sont grisées jusqu'au prochain tour de table |
| Ravitaillement | Aucun | +5 pour le joueur qui a le moins de viande |
| Marché noir | Chaque joueur peut échanger 1 carte de sa main contre 1 carte face visible, ou passer | Les cartes échangées changent de place |
| Nuit noire | Aucun | L'île s'assombrit ; icône « -2 » sur les dés jusqu'au prochain tour de table |
| Rugissement du T-rex | Aucun | Chaque joueur lance 1 dé en 3D ; le plus petit perd 3 |
| Séisme | Chaque joueur choisit : avancer ou reculer de 2 cases | Les Jeeps bougent, puis leurs cases s'activent |
| Grande chasse | Aucun | En fin de tour de table, +2 pour le joueur qui a gagné le plus de viande |

## Cartes Mort

Le joueur éliminé pioche sa carte Mort sur la petite île, puis fait son choix ; un bot éliminé choisit seul.

| Carte | Choix | Effet à l'écran |
|---|---|---|
| Piège (pneu crevé) | Un joueur | Il ne bouge pas à son prochain tour |
| Trésor | Un joueur, puis une case | Sa Jeep va sur la case, qui s'active |
| Sabotage du camp | Un joueur | Sa main est grisée pendant son prochain tour |
| Querelle | Deux joueurs | Affrontement entre eux, sans bouger |
| Sac emporté | Un joueur | Il défausse 2 cartes au hasard |
| Équipement donné | Un joueur | Il pioche 2 cartes |

## Choix laissés au hasard

- **Sac emporté** (carte Mort) : les 2 cartes défaussées sont tirées au hasard.
- **Cimetière** et **rivière en crue** : la carte piochée ou perdue est tirée au hasard.
- Si un choix est impossible (aucun joueur ou aucune case possible), la carte est défaussée sans effet.
