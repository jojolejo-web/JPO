# Interface et HUD

Version numérique : ce que le joueur voit à l'écran pendant une partie. Le plateau est un monde en 3D que l'on explore ; les informations du joueur sont autour, dans le HUD.

## Le HUD

| Zone de l'écran | Contenu |
|---|---|
| En bas, au centre | La **main** du joueur, à moitié cachée. Au survol de la souris, les cartes s'affichent en entier. |
| En bas à gauche | La **viande** du joueur, et les autres informations dont il a besoin (effets en cours, sens de jeu…). |
| En haut à droite | Le **classement** de la partie : chaque joueur, sa viande, et s'il est éliminé. |
| En haut, au milieu ou à gauche | La **pioche** Action et les **4 cartes face visible**, en petit pour ne pas gêner. On peut les agrandir pour mieux les voir. |

Sur mobile, il n'y a pas de survol : un **appui sur la main** la déplie, et un appui sur une carte l'agrandit avec un bouton **Jouer**.

## Le plateau

- Le plateau est le **monde** : le joueur peut s'y déplacer librement.
- Chaque Jeep porte un **marqueur** au-dessus d'elle (J1 à J6) pour la retrouver.
- **Éléments diégétiques**, posés dans le monde : la pioche, les cartes Évènement et Mort, une zone plate pour lancer les dés.
- Les **Évènements** se jouent en animation sur le plateau (coulée de lave, troupeau de stégosaures…).

## Caméra et animations

| Moment | Ce que fait la caméra |
|---|---|
| Déplacement d'une Jeep | Elle suit la Jeep case par case |
| Carte Action jouée | Elle zoome sur l'élément touché par la carte |
| Évènement retourné | Elle zoome sur l'Évènement et son animation |
| Le reste du temps | Le joueur la déplace librement |
