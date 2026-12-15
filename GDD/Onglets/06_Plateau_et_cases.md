# Plateau et cases

## Le plateau physique

Cette partie décrit le plateau du jeu physique. L'île de la version numérique est décrite dans Interface et HUD.

- Une île entourée d'océan. Au centre, un **volcan** avec la pioche Action et les 4 emplacements des **cartes face visible**.
- Autour du volcan, une zone **Mort** (cartes Mort) et une zone **Défausse**.
- Un **parcours en boucle** de 52 cases fait le tour de l'île : 4 tronçons, chacun fait d'1 case Départ et de 12 cases de jeu. Les Jeeps y roulent dans les deux sens.
- En bas, dans l'océan, la **frise des tours**.

## Les cases du parcours

| Case | Effet quand un joueur s'y arrête |
|---|---|
| Steak (+1, +2, +3) | Le joueur gagne autant de Steaks |
| Steak (-1, -2) | Le joueur perd autant de Steaks |
| Départ (D1 à D4, jusqu'à D6 en numérique) | Le joueur gagne 5 points (seulement s'il s'y arrête, pas en passant dessus) |
| Crâne | Mini-jeu immédiat : le joueur lance 1 dé ; sous 5, il perd 3 Steaks (perte moyenne : 2) |
| Case touchée par un Évènement | L'effet de l'Évènement remplace le bonus ou le malus de la case. Si l'Évènement tombe sur la case d'un joueur, il s'applique aussi à lui. |
| Case occupée par un autre joueur | Les deux joueurs font un **Affrontement** (voir Viande et affrontements) |

Les couleurs aident à lire le parcours : rose pour les gains, jaune pour les pertes, bleu pour les Départs, noir pour les Crânes.

## Activation des cases

- Une case ne s'active que si le joueur s'y **arrête** après un déplacement fait **avec les dés**.
- Le joueur doit vraiment se déplacer pour activer une case.
- Les déplacements causés par une carte Action, qui ne font pas avancer le pion case par case, n'activent pas la case.
- Une case sur laquelle un joueur reste plusieurs tours ne se déclenche pas de nouveau.
- Exceptions écrites sur les cartes : la carte Action « jeep volée » (échange de position) et les Évènements « geyser » et « séisme » activent la case d'arrivée.

## La frise des tours

| Tour | Carte Évènement | Repère |
|---|---|---|
| 1 | Non | |
| 2 | Oui | |
| 3 | Non | |
| 4 | Oui | |
| 5 | Non | Fin de la phase 1 après ce tour |
| 6 | Oui | |
| 7 | Non | |
| 8 | Oui | Fin de la phase 2 après ce tour |
| 9 | Oui | |
| 10 | Oui | |
| 11 | Oui | Fin de partie après ce tour |

La frise a donc 7 emplacements de carte Évènement pour un paquet de 38 cartes : on ne voit qu'une partie des Évènements à chaque partie. Le jeu physique se joue toujours à ce rythme (mode Équilibré) ; les modes Chaotique et N'importe quoi sont réservés à la version numérique.

## Nouveau plateau physique

Le plateau physique sera **redessiné** avec les règles de la version numérique : 4 tronçons, chacun fait d'1 case Départ suivie de 12 cases de jeu, soit une boucle de 52 cases. Dans chaque tronçon, les gains font +12, les pertes -6 (une case Crâne compte -2), un tronçon sur deux a une case Crâne, et il y a au plus une case +3 (voir Version numérique).

Tronçons du nouveau plateau, tirés selon ces règles :

| Départ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | +1 | +1 | +2 | +1 | +2 | +2 | Crâne | -2 | -1 | -1 | +2 | +1 |
| D2 | +2 | +1 | -1 | +1 | +2 | +1 | +3 | -2 | -1 | +2 | -1 | -1 |
| D3 | +2 | +1 | +1 | +1 | Crâne | -1 | +2 | +1 | +1 | +3 | -2 | -1 |
| D4 | -2 | +1 | +2 | +1 | +3 | +1 | -2 | +1 | +1 | -1 | +2 | -1 |

Les cases se lisent dans le sens horaire, du Départ vers le Départ suivant.

Dans le jeu physique, ces valeurs sont fixes. Dans la version numérique, les valeurs sont tirées au hasard à chaque partie, selon les mêmes règles, et le rythme des Évènements dépend du mode de jeu : voir Version numérique.
