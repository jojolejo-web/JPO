# Interface et HUD

Version numérique : ce que le joueur voit à l'écran pendant une partie. Le plateau est une île en 3D que l'on explore ; les informations du joueur sont autour, dans le HUD.

## Le HUD

| Zone de l'écran | Contenu |
|---|---|
| En bas, au centre | La **main** du joueur, à moitié cachée. Au survol de la souris, les cartes s'affichent en entier. |
| En bas à gauche | La **viande** du joueur, et les autres informations dont il a besoin (effets en cours, sens de jeu…). |
| En bas à droite | Les **dés**, qui tournent au moment du lancer |
| En haut à droite | Le **classement** de la partie : chaque joueur, sa viande, et s'il est éliminé. |
| En haut, au milieu ou à gauche | La **pioche** Action et les **4 cartes face visible**. En grand au début du tour, en tout petit ensuite. |
| En haut | La **frise des tours** : tours 1 à 11, emplacements des cartes Évènement, fins de phase et indicateur du tour en cours |

Sur mobile, il n'y a pas de survol : un **appui sur la main** la déplie, et un appui sur une carte l'agrandit avec un bouton **Jouer**.

## L'île

| Élément | Description |
|---|---|
| **La grande île** | Le plateau de jeu. Le chemin des Jeeps est une **boucle qui serpente** à travers l'île. |
| **Le chemin** | 3 formes prédéfinies, une pour 4, 5 et 6 joueurs (52, 65 et 78 cases). Le sol de l'île s'élargit pour accueillir les cases. Les valeurs des cases restent tirées au hasard à chaque partie (voir Version numérique). |
| **Le milieu** | Un seul milieu, la jungle, qui **change avec les Évènements** : le sol brûle sous une coulée de lave, l'eau monte avec la rivière en crue, des stégosaures envahissent le chemin… |
| **Les parties plates** | Le sol plat autour du circuit, où l'on lance les dés |
| **La petite île** | Une petite île plate à côté de la grande, avec les 3 paquets de cartes en 3D : Action, Évènement et Mort |
| **La mer** | Autour des deux îles |

- Le joueur peut se déplacer librement sur l'île quand ce n'est pas son tour.
- Chaque Jeep porte un **marqueur** au-dessus d'elle (J1 à J6) pour la retrouver.
- Les **Évènements** se jouent en animation sur l'île (coulée de lave, troupeau de stégosaures…).

## Le tour d'un joueur à l'écran

1. **Début du tour** : la caméra se place au-dessus de l'île. Le joueur voit sa main en bas, et la pioche en grand en haut, dans le HUD.
2. **Action** :
   - **Piocher** : la caméra va jusqu'à la pioche en 3D, sur la petite île, et la carte est piochée avec une animation.
   - **Jouer une carte** : la pioche du HUD redevient toute petite. La carte choisie se lève, et le jeu montre ce qu'on peut faire avec : par exemple les cases ou les joueurs sur lesquels cliquer.
3. **Déplacement** : la caméra revient sur la Jeep du joueur, et les dés tournent en bas à droite de l'écran. Les dés sont lancés sur une partie plate de l'île, à côté du circuit. Puis la caméra suit la Jeep sur le côté, **sur un rail**, pendant qu'elle avance case par case.

## Caméra

| Moment | Ce que fait la caméra |
|---|---|
| Début du tour | Vue au-dessus de l'île |
| Pioche | Elle va jusqu'à la pioche, sur la petite île |
| Carte Action jouée | Elle montre ce que la carte touche (case, joueur) |
| Lancer des dés | Elle revient sur la Jeep du joueur |
| Déplacement d'une Jeep | Elle la suit sur le côté, sur un rail |
| Évènement retourné | Elle zoome sur l'Évènement et son animation |
| Hors de son tour | Le joueur la déplace librement |
