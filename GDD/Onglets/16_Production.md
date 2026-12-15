# Production

Le plan de travail de la version numérique jusqu'au rendu.

## Cadre

| Élément | Valeur |
|---|---|
| Rendu | Fin janvier 2027 (31/01/2027), soit environ 7 semaines à partir du 15/12/2026, vacances comprises |
| Équipe | 4 personnes |
| Outil | Unity (dépôt GitHub JPO), GDD dans le dossier GDD du dépôt |
| Plateforme du rendu | Web (navigateur) |

## Contenu de la version 1

La version 1 est une partie **en ligne** complète, jouable dans un navigateur.

| Inclus | Détail |
|---|---|
| Partie en ligne | Salon avec code, 4 à 6 chasseurs, places vides prises par des bots |
| Bots | Niveaux Facile et Normal, réglés par l'hôte |
| Plateau | Généré selon le nombre de joueurs (tronçons de 12 cases) |
| Règles | Toutes : tour de jeu, cases, affrontements, phases, élimination, Steak en or, cartes Mort |
| Cartes | 38 Action, 38 Évènement, 6 Mort |
| Mode de jeu | Équilibré |
| Interface | HUD, plateau explorable, caméra qui suit les Jeeps |

| Hors version 1 (plus tard) | Raison |
|---|---|
| Mobile (contrôles tactiles) | Le rendu se fait sur le web |
| Version PC installable | Le web suffit pour le rendu |
| Modes Chaotique et N'importe quoi | À ajouter si le temps le permet : ils ne changent que le rythme des Évènements |
| Animations avancées des Évènements | Une animation simple par Évènement d'abord |

## Rôles

Proposition **à valider** : répartir les 4 personnes ainsi.

| Rôle | Travail |
|---|---|
| Game design et tests | Tenir le GDD, écrire les cartes, organiser les tests, équilibrer les chiffres |
| Développement gameplay | Plateau généré, déplacement, cases, cartes, phases, élimination, bots |
| Développement réseau et interface | Salon, synchronisation de la partie, HUD, caméra |
| Graphismes | Plateau 3D, Jeeps, cartes, tuiles, icônes ; plateau physique redessiné |

## Planning

Proposition semaine par semaine, **à valider**.

| Semaine | Dates | Objectif | Terminé quand… |
|---|---|---|---|
| 1 | 15 au 21/12 | Socle : plateau généré, Jeeps, lancer de dés, déplacement, effets des cases | Une Jeep fait le tour du plateau et gagne ou perd de la viande |
| 2 | 22/12 au 03/01 (vacances) | Cartes Action, main du joueur, pioche et cartes face visible, affrontements | On peut jouer une carte Action et faire un affrontement |
| 3 | 04 au 10/01 | Frise, Évènements, phases, élimination, Steak en or, cartes Mort | Une partie complète se joue en local, du tour 1 à la fin |
| 4 | 11 au 17/01 | Réseau : salon avec code, synchronisation de la partie | 2 joueurs sur 2 navigateurs jouent la même partie |
| 5 | 18 au 24/01 | Bots Facile et Normal, build web, premiers tests complets | Une partie en ligne à 4 (humains et bots) va jusqu'au bout |
| 6 | 25 au 31/01 | Corrections, équilibrage, animations, rendu | La version rendue tourne sans blocage |

Les graphismes avancent en parallèle : éléments provisoires d'abord (formes simples), remplacés au fil des semaines.

## Risques

| Risque | Ce qu'on fait |
|---|---|
| Le réseau prend plus de temps que prévu | Garder une partie locale jouable (semaine 3) comme version de secours |
| Les vacances ralentissent la semaine 2 | Objectif réduit sur cette période |
| Trop de cartes à coder | Coder d'abord les effets communs (gagner ou perdre des steaks, déplacer, piocher), puis les cartes particulières |
| Le build web est lent ou instable | Faire un premier build web dès la semaine 1 pour vérifier |
