# Plateau et cases

## Le plateau

Le plateau est un **chemin en boucle** sur une île en 3D, avec un tronçon par joueur : 1 case Départ suivie de 12 cases de jeu. Les Jeeps y roulent dans les deux sens. L'île est décrite dans Interface et HUD, et le tirage des cases dans Version numérique.

## Les cases du parcours

| Case | Effet quand un joueur s'y arrête |
|---|---|
| Steak (+1, +2, +3) | Le joueur gagne autant de Steaks |
| Steak (-1, -2) | Le joueur perd autant de Steaks |
| Départ (D1 à D6) | Le joueur gagne 5 Steaks (seulement s'il s'y arrête, pas en passant dessus) |
| Crâne | Mini-jeu immédiat : le joueur lance 1 dé ; sous 5, il perd 3 Steaks (perte moyenne : 2) |
| Case d'Évènement | Une case de jeu touchée par un Évènement de zone devient une case d'Évènement : son effet remplace celui de la case. Si l'Évènement tombe sur la case d'un joueur, il s'applique aussi à lui. Les Départs et les Crânes ne sont jamais remplacés. |
| Case occupée par un autre joueur | Les deux joueurs font un **Affrontement** (voir Viande et affrontements) |

Les couleurs aident à lire le parcours : rose pour les gains (plus foncé pour +3), jaune pour les pertes, bleu pour les Départs, noir pour les Crânes.

## Activation des cases

- **Tout déplacement active la case où la Jeep s'arrête** : avec les dés, avec une carte Action, une carte Mort ou un Évènement.
- Seule exception : un déplacement dont le texte dit qu'il **n'active pas** la case. C'est le cas de munitions oubliées, concurrent repéré, nid de ptérodactyles, et de la Jeep poussée hors d'une zone infranchissable.
- Le joueur doit vraiment se déplacer pour activer une case. Une case sur laquelle un joueur reste plusieurs tours ne se déclenche pas de nouveau.
- Les effets **s'enchaînent** : une Jeep envoyée sur une case qui la déplace encore (geyser) repart, et la case suivante s'active à son tour, et ainsi de suite.

## La frise des tours

La frise est un écran du HUD (voir Interface et HUD). Voici les tours qui reçoivent une carte Évènement en mode **Équilibré**, le seul mode de la version 1 :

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

La frise a donc 7 cartes Évènement pour un paquet de 38 : on ne voit qu'une partie des Évènements à chaque partie. Les modes Chaotique et N'importe quoi changent ce rythme (voir Version numérique).
