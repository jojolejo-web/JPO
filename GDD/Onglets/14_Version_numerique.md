# Version numérique

Jurassic Hunter existe en deux versions : le **prototype physique** (plateau imprimé, 4 joueurs) et la **version numérique**, développée avec Unity. La version numérique reprend les règles du jeu physique et les étend.

## Fiche

| Élément | Valeur |
|---|---|
| Moteur | Unity (projet du dépôt JPO, rendu URP) |
| Plateformes | Web (navigateur), PC, Mobile |
| Joueurs | 3 à 6 |
| Modes | En ligne ; contre des IA, qui complètent la table |

## Ce qui change par rapport au jeu physique

| Sujet | Jeu physique | Version numérique |
|---|---|---|
| Nombre de joueurs | 4 | 3 à 6 |
| Plateau | Boucle fixe avec 4 Départs | Plateau adapté au nombre de joueurs : un Départ par joueur |
| Phases | 3 phases, 11 tours de table | Nombre et longueur des phases selon le nombre de joueurs : il en faut une de moins que de joueurs, pour qu'il n'en reste qu'un |
| Cartes | 38 Action, 16 Évènement, 6 Mort | Même base, de nouvelles cartes s'ajouteront |
| Comptage de la viande | Jetons Steak, Entrecôte, Méga Cuisse | Compteur automatique |

## À définir

- Nombre de tours par phase pour 3, 5 et 6 joueurs (voir Questions ouvertes).
- Forme du plateau pour chaque nombre de joueurs.
- Comportement et niveaux des IA.
- Lancement d'une partie en ligne : salon, invitation, matchmaking.
- Contrôles tactiles sur mobile.
