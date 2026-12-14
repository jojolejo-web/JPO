# Version numérique

Jurassic Hunter existe en deux versions : le **prototype physique** (plateau imprimé, 4 joueurs) et la **version numérique**, développée avec Unity. La version numérique reprend les règles du jeu physique et les étend.

## Fiche

| Élément | Valeur |
|---|---|
| Moteur | Unity (projet du dépôt JPO, rendu URP) |
| Plateformes | Web (navigateur), PC, Mobile |
| Joueurs | 4 à 6 chasseurs par partie |
| Modes | En ligne ; des **bots** complètent la table s'il manque des joueurs humains |
| Modes de jeu | Équilibré, Chaotique, N'importe quoi (rythme des Évènements) |

## Ce qui change par rapport au jeu physique

| Sujet | Jeu physique | Version numérique |
|---|---|---|
| Nombre de joueurs | 4 | 4 à 6, bots compris |
| Plateau | Boucle fixe avec 4 Départs | Boucle générée : un tronçon de 12 cases par joueur (voir plus bas) |
| Phases | 3 phases (5 / 3 / 3 tours), 1 éliminé par fin de phase | Mêmes phases ; à 5 ou 6 joueurs, certaines fins de phase éliminent 2 joueurs |
| Évènements | Rythme fixe de la frise | 3 modes de jeu au choix |
| Cartes | 38 Action, 16 Évènement, 6 Mort | Même base, de nouvelles cartes s'ajouteront |
| Comptage de la viande | Jetons Steak, Entrecôte, Méga Cuisse | Compteur automatique |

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

En mode N'importe quoi, la partie utilise tout le paquet de base de 16 cartes Évènement.

## Génération du plateau

Le plateau est une boucle découpée en autant de **tronçons** que de joueurs. Chaque tronçon commence par une case **Départ**, suivie de 12 cases tirées au hasard. La boucle compte donc 13 cases par joueur : 52 à 4 joueurs, 65 à 5, 78 à 6.

Règles de tirage d'un tronçon de 12 cases :

1. Les cases de gain (+1, +2, +3) totalisent exactement **+12**.
2. Les cases de perte (-1, -2, Crâne) totalisent exactement **-5**. Pour ce calcul, une case Crâne compte **-2** : c'est sa perte moyenne (on perd 3 steaks sur un 1, 2, 3 ou 4 au dé, soit 4 chances sur 6).
3. **Au plus une case +3** par tronçon.
4. L'ordre des 12 cases est mélangé au hasard.

Ce que ces règles permettent : de 3 à 5 cases de perte et de 7 à 9 cases de gain par tronçon. Tous les tronçons valent donc autant ; seul l'ordre des cases change.

Exemple de tronçon : Départ, +1, -1, +2, +1, Crâne, +3, +1, +1, -1, +2, +1, -1.

- Gains : 1 + 2 + 1 + 3 + 1 + 1 + 2 + 1 = **+12**
- Pertes : -1 + Crâne (-2) - 1 - 1 = **-5**

## À définir

- Comportement et niveaux des bots.
- Lancement d'une partie en ligne : salon, invitation, matchmaking.
- Contrôles tactiles sur mobile.
- Place des zones centrales (pioche, défausse, cartes face visible) sur une boucle plus grande.
