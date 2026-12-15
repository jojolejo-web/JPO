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
| Plateau | Une île par nombre de joueurs ; un Départ par joueur suivi de 12 cases de jeu, valeurs tirées au hasard |
| Règles | Toutes : tour de jeu, cases, affrontements, phases, élimination, Steak en or, cartes Mort |
| Cartes | 40 Action (les 38 du physique et 2 pneus crevés), 38 Évènement, 6 Mort |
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
| **LW** | 3D : les 3 versions de l'île et leur chemin |
| **Luffy** | 3D : les pions |

## Éléments 3D

| Élément | Détail | Qui |
|---|---|---|
| **Cases** | Modulables, rectangulaires, environ 2,3 m de large sur 4 m de long : une case de base, avec ses variantes gain (rose, plus foncé pour +3), perte (jaune), Crâne (noir, crâne rouge) et Départ (bleu, flèche de sens) ; symboles de valeur. Le jeu les pose lui-même sur les emplacements du chemin. | Jojo |
| **Dés** | 2 dés à 6 faces, lancés en 3D sur l'île | Jojo |
| **Carte 3D** | Un plan avec la texture de la carte, pour les cartes jouées ou piochées | Jojo |
| **Matériel de cartes** | Posé sur la petite île : la pioche Action, les 4 cartes face visible, la défausse et la pile Mort | Jojo |
| **3 versions de l'île** | Une île pour 4, 5 et 6 joueurs, même style, taille adaptée au chemin (voir Interface et HUD, section L'île) | LW |
| **Chemin** | Dans chaque île, une boucle fermée qui serpente autour du volcan, avec les emplacements de case numérotés dans l'ordre : 52, 65 ou 78 emplacements, Départ tous les 13 | LW |
| **Petite île** | Une petite île plate à côté de la grande, où est posé le matériel de cartes | LW |
| **Volcan** | Au centre de l'île | LW |
| **Jungle tropicale** | Du volcan jusqu'à la plage : arbres, palmiers, fougères, rochers, lianes, ossements ; elle change avec les Évènements | LW |
| **Sol et plage** | Le sol de l'île, avec les parties plates le long du chemin où l'on lance les dés, et la plage tout autour | LW |
| **Eau** | La mer autour des deux îles, les rivières | LW |
| **Jeep** | Un modèle, en 6 couleurs, à la taille d'une case : plusieurs Jeeps s'entassent sur une case, ou s'y mettent à moitié | Luffy |
| **Marqueurs J1 à J6** | Au-dessus de chaque Jeep | Luffy |
| **Pion blocage** | Un tronc couché sur le chemin | Luffy |
| Tuiles des Évènements de zone | 11 tuiles : lave, raptor, stégosaures, nid de tricératops, ptérodactyles, pont effondré, geyser, brachiosaure, cimetière, œufs, rivière en crue | Pas encore attribué |
| Viande | Steak, Entrecôte, Méga Cuisse de Dino | Pas encore attribué |
| Dinosaures | Vélociraptor, stégosaure, ptérodactyle, brachiosaure, tricératops, T-rex, dodo | Pas encore attribué |
| Objets d'Évènements | Avion écrasé, hélicoptère, radio, caisse de ravitaillement, étal du marchand | Pas encore attribué |

La frise des tours et son pion ne sont pas en 3D : ils sont dans le HUD (voir Interface et HUD).

Ordre conseillé : cases, chemin, Jeep, marqueurs, dés et matériel de cartes d'abord, pour tester une partie dès la semaine 1, même avec des formes simples.

## Consignes 3D communes

| Sujet | Consigne |
|---|---|
| Style | Cartoon, couleurs franches, **pas de dégradé** : ombres en aplats plus foncés, reflets en aplats plus clairs. Couleur principale : vert foncé jungle (voir Direction artistique). |
| Poids | **Low poly** : le jeu tourne dans un navigateur. Le décor est dupliqué partout : garder ses modèles légers. |
| Format | FBX |
| Échelle | 1 unité Unity = 1 mètre ; une case fait environ 2,3 × 4 m |
| Pivot | Au centre de la base de l'objet |
| Textures | PNG, 1024 px au maximum |
| Rangement | Dans le projet Unity, dossier Assets/Models, avec un dossier par personne : Cases (Jojo), Ile (LW), Pions (Luffy) |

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
