# Production

Le plan de travail de la version numérique jusqu'au rendu.

## Cadre

| Élément | Valeur |
|---|---|
| Rendu | Fin janvier 2027 (31/01/2027), soit environ 7 semaines à partir du 15/12/2026, vacances comprises |
| Équipe | 4 personnes : Albert, Jojo, LW, Luffy |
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

| Personne | Rôle |
|---|---|
| **Albert** | Unity : intégration, programmation du jeu (règles, réseau, bots, caméra, interface) |
| **Jojo** | 3D : les cases et les éléments de jeu posés sur le plateau |
| **LW** | 3D : l'île et les 3 formes de chemin |
| **Luffy** | 3D : les pions |

## Éléments 3D

| Élément | Détail | Qui |
|---|---|---|
| **Cases** | Modulables : une case de base, avec ses variantes gain (rose, plus foncé pour +3), perte (jaune), Crâne (noir, crâne rouge) et Départ (bleu, flèche de sens) ; symboles de valeur | Jojo |
| **Dés** | 2 dés | Jojo |
| **Carte 3D** | Un plan avec la texture de la carte, pour les cartes jouées ou retournées | Jojo |
| **Pioches** | Pioche Action et emplacement des 4 cartes face visible, pile Évènement, pile Mort | Jojo |
| **3 formes de chemin** | Une boucle qui serpente pour 4, 5 et 6 joueurs (52, 65 et 78 cases), et le sol qui s'élargit pour les accueillir | LW |
| **Petite île** | Une petite île plate à côté de la grande, où sont posés les 3 paquets de cartes | LW |
| **Volcan** | En fond de l'île | LW |
| **Décor** | Arbres, palmiers, fougères, rochers, lianes, ossements | LW |
| **Sol** | Le sol de l'île, avec les parties plates autour du circuit où l'on lance les dés ; un seul milieu, la jungle, qui change avec les Évènements | LW |
| **Eau** | La mer autour de l'île, les rivières | LW |
| **Jeep** | Un modèle, en 6 couleurs | Luffy |
| **Marqueurs J1 à J6** | Au-dessus de chaque Jeep | Luffy |
| **Pion blocage** | Un tronc couché sur le chemin | Luffy |
| Tuiles des Évènements de zone | 11 tuiles : lave, raptor, stégosaures, nid de tricératops, ptérodactyles, pont effondré, geyser, brachiosaure, cimetière, œufs, rivière en crue | Pas encore attribué |
| Viande | Steak, Entrecôte, Méga Cuisse de Dino | Pas encore attribué |
| Dinosaures | Vélociraptor, stégosaure, ptérodactyle, brachiosaure, tricératops, T-rex, dodo | Pas encore attribué |
| Objets d'Évènements | Avion écrasé, hélicoptère, radio, caisse de ravitaillement, étal du marchand | Pas encore attribué |

La frise des tours et l'indicateur de tour ne sont plus en 3D : ils sont dans le HUD (voir Interface et HUD).

Ordre conseillé : cases, chemin, Jeep, marqueurs, dés et pioches d'abord, pour tester une partie dès la semaine 1, même avec des formes simples.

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
