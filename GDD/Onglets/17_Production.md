# Production

Le plan de travail de la version numérique jusqu'au rendu.

## Cadre

| Élément | Valeur |
|---|---|
| Rendu | Fin janvier 2027 (31/01/2027), soit environ 7 semaines à partir du 15/12/2026, vacances comprises |
| Équipe | 4 personnes : Albert, Jojo, LW, Luffy |
| Outil | Unity (dépôt GitHub JPO), GDD dans le dossier GDD du dépôt ; Unity Netcode et Relay pour le jeu en ligne |
| Projet Unity | **Repart de zéro** : LW supprime le projet actuel (projet vide d'exemple) et en crée un nouveau dans le dépôt JPO |
| Plateforme du rendu | Web (navigateur) |

## Nouveau projet Unity

LW supprime le projet actuel et crée le nouveau. Consignes à suivre :

1. **Version de Unity** : **6000.4.4f1**, la même pour toute l'équipe.
2. **Modèle** : projet **3D (URP)** dans Unity Hub.
3. **Module Web** : installer « Web Build Support » pour cette version dans Unity Hub (chez tout le monde), puis choisir la plateforme **Web** dans Build Profiles.
4. **Emplacement** : à la racine du dépôt JPO, à côté du dossier GDD. Ne pas toucher aux dossiers GDD et EQUIPE.
5. **Fichiers à ne pas envoyer sur GitHub** : garder un .gitignore Unity (Library, Temp, Obj, Logs, Build, UserSettings ne partent pas sur GitHub).
6. **Dossiers** dans Assets : Models (avec Cases, Ile, Pions), Scenes, Scripts, Prefabs, Materials, Textures, UI, Audio.
7. **Scène de départ** : une scène Ile_4_joueurs avec la maquette de l'île.
8. **Envoi** : prévenir Albert avant d'envoyer le nouveau projet sur la branche main, pour que personne ne travaille dans l'ancien en même temps.

Albert ajoute ensuite les paquets réseau (Netcode for GameObjects, Unity Transport, Multiplayer Services pour Relay).

## Contenu de la version 1

La version 1 est une partie **en ligne** complète, jouable dans un navigateur.

| Inclus | Détail |
|---|---|
| Partie en ligne | Salon avec code, 4 à 6 chasseurs, places vides prises par des bots |
| Bots | Niveaux Facile et Normal, réglés par l'hôte |
| Plateau | Une île par nombre de joueurs ; un Départ par joueur suivi de 12 cases de jeu, valeurs tirées au hasard |
| Règles | Toutes : tour de jeu, cases, affrontements, phases, élimination, Steak en or, cartes Mort |
| Cartes | 40 Action, 38 Évènement, 6 Mort |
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
| **Albert** | Unity : intégration, programmation du jeu (règles, réseau, bots, caméra, interface) ; choix et intégration des sons |
| **Jojo** | 3D : les cases (dont les 11 cases d'Évènement), les éléments de jeu posés sur le plateau, les grandes tuiles d'Évènements et la viande |
| **LW** | 3D : les 3 versions de l'île et leur chemin, les objets d'Évènements |
| **Luffy** | 3D : les pions et les dinosaures ; 2D : tout pour les cartes (dos, faces, icônes) |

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
| Grandes tuiles et cases d'Évènement | Pour chacun des 11 Évènements de zone : une grande tuile pour l'animation d'arrivée (modélisée droite, courbée par Unity le long du chemin) et une case d'Évènement qui remplace les cases touchées : coulée de lave (4 cases), zone de raptor (3), troupeau de stégosaures (10), nid de tricératops (5), nid de ptérodactyles (4), pont effondré (2), geyser (3), buffet de brachiosaure (4), cimetière de dinosaures (3), œufs de dino (2), rivière en crue (3) | Jojo |
| Viande | Steak, Entrecôte, Méga Cuisse de Dino, pour les animations de gain et de perte | Jojo |
| Dinosaures | Vélociraptor, stégosaure, ptérodactyle, brachiosaure, tricératops, T-rex, dodo, bébés dinos | Luffy |
| Objets d'Évènements et de cartes | Avion écrasé, hélicoptère, radio, caisse avec parachute, bateau et étal du marchand, squelettes et caisses du cimetière, trophée (voir Évènements sur l'île) | LW |

La frise des tours et son pion ne sont pas en 3D : ils sont dans le HUD (voir Interface et HUD).

Ordre conseillé : cases, chemin, Jeep, marqueurs, dés et matériel de cartes d'abord, pour tester une partie dès l'étape 1 de l'ordre de travail, même avec des formes simples.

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

## Éléments 2D

L'équipe refait une grande partie des visuels 2D, et améliore ceux qu'elle garde. « Fait » : déjà réalisé. « Plus tard » : HUD, écrans et annonces seront répartis plus tard.

| Élément | Détail | Qui |
|---|---|---|
| Dos des cartes | Action, Évènement, Mort : à reprendre à partir des dos du prototype | Luffy |
| Faces Action | 21 cartes différentes (20 existent déjà, plus le pneu crevé) | Luffy |
| Faces Évènement | 23 cartes différentes (9 existent déjà, 14 nouvelles) | Luffy |
| Faces Mort | 6 cartes | Luffy |
| Icônes des familles Action | Steak, empreintes de pas, cartes | Luffy |
| Textures des cases | Symboles de valeur (+1, +2, +3, -1, -2), crâne, flèche du Départ, numéros D1 à D6 | Fait |
| HUD | Cadre de la main, compteur de viande, effets en cours, sens de jeu, classement, pioche et cartes face visible | Plus tard |
| Icônes de viande | Steak, Entrecôte, Méga Cuisse de Dino | Fait |
| Frise des tours | Tours 1 à 11, 3 phases, fins de phase, emplacements des cartes Évènement, pion du tour en cours | Fait |
| Marqueurs J1 à J6 | Les numéros et les couleurs des joueurs, sur les marqueurs des Jeeps | Fait |
| Écrans | Titre avec le logo, créer ou rejoindre un salon avec code, réglage des bots, fin de partie | Plus tard |
| Annonces | Fin de phase, élimination, Steak en or, affrontement, victoire | Plus tard |

## Son

Les musiques et les bruitages viennent de **banques gratuites et libres de droits**. **Albert** les choisit, les range dans le projet et les branche dans Unity.

| Son | Moments |
|---|---|
| Musiques | Menu, partie, fin de partie |
| Bruitages de jeu | Dés, moteur de Jeep, carte piochée ou jouée, gain et perte de viande, affrontement |
| Évènements | Un son par Évènement : lave, rugissement, geyser, orage… |
| Annonces | Fin de phase, élimination, victoire |

## Modèles provisoires

Tant qu'un modèle 3D n'est pas fait, Unity utilise une **forme provisoire de couleur** (cube, cylindre…) à sa place. Elle est remplacée quand le modèle arrive, sans changer le code.

## Ordre de travail

Pas de planning semaine par semaine : l'équipe suit cet ordre, jusqu'au rendu du 31/01/2027.

1. **Socle** : l'île et son chemin, les cases posées par le jeu avec leurs valeurs, les Jeeps, les dés 3D, le déplacement et l'effet des cases. Premier export web pour vérifier.
2. **Cartes Action** : main du joueur, pioche et cartes face visible, effets des cartes, affrontements.
3. **Tour de table** : frise, Évènements et leurs zones, phases, élimination, Steak en or, cartes Mort. Une partie complète se joue alors sur un seul ordinateur.
4. **En ligne** : salon avec code, la même partie sur plusieurs navigateurs.
5. **Bots** Facile et Normal.
6. **Finitions** : visuels définitifs, animations, sons, corrections et équilibrage.

Les graphismes avancent en parallèle : éléments provisoires d'abord (formes simples), remplacés au fur et à mesure.

## Risques

| Risque | Ce qu'on fait |
|---|---|
| Le jeu en ligne (Netcode et Relay) prend plus de temps que prévu | Garder une partie jouable sur un seul ordinateur (étape 3) comme version de secours |
| Les vacances ralentissent le travail | Avancer d'abord sur le socle et les formes simples |
| Trop de cartes à coder | Coder d'abord les effets communs (gagner ou perdre des steaks, déplacer, piocher), puis les cartes particulières |
| L'export web est lent ou instable | Faire un premier export web dès l'étape 1 pour vérifier |
