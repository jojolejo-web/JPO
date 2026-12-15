# Version numérique

Jurassic Hunter existe en deux versions : le **prototype physique** (plateau imprimé, 4 joueurs) et la **version numérique**, développée avec Unity. La version numérique reprend les règles du jeu physique et les étend.

## Fiche

| Élément | Valeur |
|---|---|
| Moteur | Unity (projet du dépôt JPO, rendu URP) |
| Plateformes | Web (navigateur) pour la version 1 ; PC et Mobile plus tard (voir Production) |
| Joueurs | 4 à 6 chasseurs par partie |
| Modes | En ligne, par **salon avec code** ; des **bots** complètent la table s'il manque des joueurs humains |
| Réseau | Export web de Unity ; **Unity Netcode** pour la partie en ligne, avec **Relay**, qui fournit le code de salon et marche dans le navigateur |
| Modes de jeu | Équilibré, Chaotique, N'importe quoi (rythme des Évènements) ; la version 1 n'a que le mode Équilibré |

## Ce qui change par rapport au jeu physique

| Sujet | Jeu physique | Version numérique |
|---|---|---|
| Nombre de joueurs | 4 | 4 à 6, bots compris |
| Plateau | Boucle de 52 cases : 4 Départs et 48 cases de jeu, valeurs fixes | Une île par nombre de joueurs : un Départ par joueur, suivi de 12 cases de jeu aux valeurs tirées au hasard (voir plus bas) |
| Phases | 3 phases (5 / 3 / 3 tours), 1 éliminé par fin de phase | Mêmes phases ; à 5 ou 6 joueurs, certaines fins de phase éliminent 2 joueurs |
| Évènements | Rythme fixe de la frise | 3 modes de jeu au choix |
| Cartes | 38 Action, 38 Évènement, 6 Mort | 40 Action (2 pneus crevés en plus), 38 Évènement, 6 Mort ; de nouvelles cartes s'ajouteront |
| Comptage de la viande | Jetons Steak, Entrecôte, Méga Cuisse | Compteur automatique |
| Frise des tours | Imprimée sur le plateau | Écran du HUD, affiché en fin de tour de table (voir Interface et HUD) |
| Ordre de jeu | Sens horaire autour de la table, à partir du joueur de D1 | Dans l'ordre des Départs : D1, D2, D3… |

## Éliminations selon le nombre de joueurs

Une partie dure toujours 3 phases et 11 tours de table (5 / 3 / 3). Le nombre d'éliminés à chaque fin de phase dépend du nombre de joueurs, pour qu'il ne reste qu'un gagnant :

| Joueurs | Fin de phase 1 | Fin de phase 2 | Fin de partie |
|---|---|---|---|
| 4 | 1 | 1 | 1 |
| 5 | 1 | 1 | 2 |
| 6 | 1 | 2 | 2 |

Quand une fin de phase élimine 2 joueurs, ce sont les 2 joueurs qui ont le moins de viande. Le Steak en or départage les égalités (voir Phases et élimination).

## Modes de jeu

Le mode fixe le nombre d'Évènements retournés à chaque tour de table. Les tours 9 à 11 forment la dernière phase.

| Mode | Rythme | Tours avec Évènement | Évènements par partie |
|---|---|---|---|
| **Équilibré** | Un tour sur deux, puis à chaque tour dans la dernière phase (rythme du jeu physique) | 2, 4, 6, 8, 9, 10, 11 | 7 |
| **Chaotique** | Un Évènement à chaque tour de table | 1 à 11 | 11 |
| **N'importe quoi** | Un Évènement à chaque tour, plus un 2ᵉ Évènement un tour sur deux | 1 à 11, et un 2ᵉ aux tours 2, 4, 6, 8, 10 | 16 |

Le paquet compte 38 cartes Évènement : même en mode N'importe quoi, on n'en voit qu'une partie à chaque partie. Le jeu physique se joue seulement en mode Équilibré.

## Génération du plateau

Le plateau est une boucle découpée en autant de **tronçons** que de joueurs. Un tronçon = **1 case Départ + 12 cases de jeu**, soit 13 cases.

| Joueurs | Cases Départ | Cases de jeu | Cases du chemin |
|---|---|---|---|
| 4 | 4 | 4 × 12 = 48 | 52 |
| 5 | 5 | 5 × 12 = 60 | 65 |
| 6 | 6 | 6 × 12 = 72 | 78 |

La **forme** du chemin est fixe : chaque nombre de joueurs a sa version de l'île (voir Interface et HUD). Seules les **valeurs** des 12 cases de jeu de chaque tronçon sont tirées au hasard, à chaque partie.

Règles de tirage des 12 cases de jeu d'un tronçon :

1. Les cases de gain (+1, +2, +3) totalisent exactement **+12**.
2. Les cases de perte (-1, -2, Crâne) totalisent exactement **-6**. Pour ce calcul, une case Crâne compte **-2** : c'est sa perte moyenne (on perd 3 steaks sur un 1, 2, 3 ou 4 au dé, soit 4 chances sur 6).
3. **Un tronçon sur deux** (le 1ᵉʳ, le 3ᵉ, le 5ᵉ) a exactement **une case Crâne** ; les autres n'en ont pas.
4. **Au plus une case +3** par tronçon.
5. L'ordre des 12 cases est mélangé au hasard.

Ce que ces règles permettent : de 3 à 6 cases de perte et de 6 à 9 cases de gain par tronçon. Tous les tronçons valent donc autant en moyenne ; seul l'ordre des cases change.

Exemple de tronçon avec Crâne : Départ, +1, +1, +2, +1, +2, +2, Crâne, -2, -1, -1, +2, +1.

- Gains : 1 + 1 + 2 + 1 + 2 + 2 + 2 + 1 = **+12**
- Pertes : Crâne (-2) - 2 - 1 - 1 = **-6**

## Évènements de zone

Chaque Évènement de zone a une **taille** fixe : le nombre de cases qu'il touche.

| Évènement | Taille | Effet sur ces cases |
|---|---|---|
| Zone de raptor | 3 cases | -3 steaks |
| Coulée de lave | 4 cases | -4 steaks |
| Nid de tricératops | 5 cases | +3 steaks |
| Troupeau de stégosaures | 10 cases | Infranchissables |
| Nid de ptérodactyles | 4 cases | Recul de 5 cases |
| Pont effondré | 2 cases | Infranchissables |
| Geyser | 3 cases | Avance de 4 cases |
| Buffet de brachiosaure | 4 cases | +2 steaks |
| Cimetière de dinosaures | 3 cases | Pioche 1 carte au hasard |
| Œufs de dino | 2 cases | +4 steaks |
| Rivière en crue | 3 cases | Perte d'1 carte au hasard |

Le détail de chaque Évènement est dans Cartes Évènement.

1. Au début de la partie, le jeu tire les cartes Évènement de la partie et les place sur la frise, prêtes à être retournées.
2. Pendant ce tirage, chaque Évènement de zone reçoit ses cases : une suite de cases **côte à côte**, placée au hasard sur la boucle.
3. Une zone ne couvre **jamais une case Départ**. Comme il y a 12 cases de jeu entre deux Départs, toutes les zones y tiennent, même les 10 cases du troupeau.
4. Deux zones ne se **chevauchent jamais** : chaque case n'a qu'un effet de zone à la fois.

### Cases infranchissables (troupeau de stégosaures, pont effondré)

- Un joueur dont le déplacement traverserait la zone **s'arrête sur la case juste avant**. Cette case s'active normalement.
- Un joueur qui se trouve déjà dans la zone quand elle apparaît est **poussé jusqu'à la case libre la plus proche**. Ce déplacement n'active pas la case (il n'est pas fait avec les dés).

## Partie en ligne

1. Un joueur crée un **salon** et choisit le mode de jeu et le nombre de chasseurs (4, 5 ou 6).
2. Le jeu lui donne un **code**, qu'il partage à ses amis.
3. Les amis rejoignent le salon avec ce code.
4. Au lancement, les places qui ne sont pas prises par des joueurs humains deviennent des bots.
5. L'hôte règle le niveau de chaque bot, un par un (Facile ou Normal) : on peut mélanger les niveaux.

## Bots

| Niveau | Comportement |
|---|---|
| **Facile** | Joue au hasard. |
| **Normal** | Vise le joueur qui a le plus de viande et joue ses meilleures cartes. |

## Interface

Le HUD, l'île et la caméra sont décrits dans le sous-onglet Interface et HUD. Ce que le joueur choisit et voit pour chaque carte est dans le sous-onglet Cartes à l'écran.

