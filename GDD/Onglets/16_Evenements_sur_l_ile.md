# Évènements sur l'île

Pour chacun des 23 Évènements : ce qui arrive dans l'histoire, la règle, et ce que l'on voit sur l'île. Les textes des cartes et le nombre d'exemplaires sont dans Cartes Évènement ; ce que le joueur choisit est dans Cartes à l'écran.

## Comment un Évènement se joue

1. En fin de tour de table, la caméra fait un plan orbital autour de l'île et la frise s'affiche (voir Interface et HUD).
2. Le pion de la frise avance. S'il arrive sur une carte Évènement, elle **se retourne** et s'agrandit au centre de l'écran, le temps de lire son texte.
3. La frise disparaît et la caméra va sur l'endroit touché : la zone pour un Évènement de zone, une vue large de l'île pour un Évènement ponctuel.
4. L'**animation d'arrivée** se joue, puis l'effet s'applique.
5. Le tour de table suivant commence par le joueur de D1.

| Type | Ce qui reste visible | Quand ça s'arrête |
|---|---|---|
| **Évènement de zone** | Les cases d'Évènement, à la place des cases de jeu touchées | À la fin de la phase : courte animation de départ, puis les cases de jeu reviennent |
| **Évènement ponctuel** | Rien, sauf pour ceux qui durent un tour de table : une ambiance et une icône dans le HUD | Au prochain tour de table, l'ambiance disparaît |

Quand une Jeep **s'arrête** sur une case de zone, une petite animation montre l'effet sur elle (voir chaque Évènement).

## Les zones sur le chemin

### Les cases d'une zone

- Une zone compte un nombre fixe de **cases d'Évènement** : 4 pour la lave, 10 pour le troupeau… (voir Version numérique).
- Ces cases se suivent sur le chemin. Le jeu les tire au hasard en début de partie ; elles restent **cachées** jusqu'au retournement de la carte : c'est une surprise.
- Les cases **Départ** et **Crâne** sont **immunisées** : une zone peut passer par-dessus, mais elles gardent leur effet et ne comptent pas dans la taille de la zone. Exemple : une coulée de lave qui tombe sur un Crâne couvre 4 cases de lave, plus le Crâne au milieu, qui reste un Crâne.
- Exception : les zones **infranchissables** (troupeau de stégosaures, pont effondré) ne contiennent jamais de Départ ni de Crâne, pour qu'aucune Jeep ne reste coincée au milieu.
- Deux zones ne se chevauchent jamais.

### L'arrivée d'une zone

1. La caméra va sur la zone.
2. La **grande tuile** de l'Évènement joue son animation le long du chemin : la lave coule, le troupeau arrive, l'eau monte…
3. L'animation disparaît, et **toutes les cases de la zone changent en même temps** : elles deviennent des cases d'Évènement.
4. Une Jeep déjà sur une case de la zone subit l'effet tout de suite ; sur une zone infranchissable, elle est poussée à la case libre la plus proche.

### La case d'Évènement

- Elle **remplace** la case de jeu (sa valeur ne compte plus) jusqu'à la fin de la phase.
- Chaque Évènement de zone a sa case : la couleur et l'icône de l'Évènement, et un bord qui dit l'effet : **rouge** pour une perte, **vert** pour un gain, **gris** pour une case infranchissable, **bleu** pour un déplacement ou une carte.
- Quand une Jeep s'y arrête, une petite animation montre l'effet (voir chaque Évènement plus bas).
- **À la fin de la phase**, les cases d'Évènement redeviennent les cases de jeu d'origine, avec une courte animation de départ.

### La grande tuile

- C'est un modèle 3D par Évènement, qui sert **seulement à l'animation d'arrivée**.
- Elle est modélisée **droite**, puis Unity la **courbe et l'étire** pour suivre le chemin, de la première à la dernière case de la zone.
## Évènements de zone

### Coulée de lave

- **Histoire** : le volcan se réveille et une coulée de lave descend sur le chemin.
- **Règle** : 4 cases ; qui s'y arrête perd 4 Steaks.
- **Arrivée** : le volcan gronde et crache de la fumée, puis la lave descend ses flancs jusqu'aux 4 cases, qui deviennent rouges et fumantes.
- **Arrêt d'une Jeep** : les steaks de la Jeep prennent feu et partent en fumée.
- **Fin** : la lave refroidit en roche noire, puis disparaît.

### Zone de raptor

- **Histoire** : des vélociraptors rôdent dans les buissons, prêts à voler la viande.
- **Règle** : 3 cases ; qui s'y arrête perd 3 Steaks.
- **Arrivée** : les buissons au bord des 3 cases s'agitent, des yeux brillent, des traces de griffes apparaissent sur le chemin.
- **Arrêt d'une Jeep** : un raptor bondit hors des buissons, attrape le sac de viande et repart en courant.
- **Fin** : les raptors s'enfuient dans la jungle.

### Troupeau de stégosaures

- **Histoire** : un troupeau traverse et bloque le chemin.
- **Règle** : 10 cases infranchissables ; on s'arrête juste avant. Une Jeep déjà dans la zone est poussée à la case libre la plus proche.
- **Arrivée** : le sol tremble, le troupeau sort de la jungle et s'installe sur les 10 cases. Les Jeeps prises dedans sont poussées hors de la zone.
- **Arrêt d'une Jeep** : la Jeep pile devant le troupeau et klaxonne ; un stégosaure tourne la tête.
- **Fin** : le troupeau repart dans la jungle.

### Nid de tricératops

- **Histoire** : un nid de tricératops est repéré, la chasse sera bonne.
- **Règle** : 5 cases ; qui s'y arrête gagne 3 Steaks.
- **Arrivée** : des tricératops arrivent et broutent au bord des 5 cases ; de la viande apparaît sur le chemin.
- **Arrêt d'une Jeep** : le chasseur charge 3 steaks dans la Jeep.
- **Fin** : les tricératops s'éloignent.

### Nid de ptérodactyles

- **Histoire** : des ptérodactyles nichent au-dessus du chemin et enlèvent les Jeeps.
- **Règle** : 4 cases ; qui s'y arrête recule de 5 cases, sans activer la case d'arrivée.
- **Arrivée** : des ptérodactyles tournent dans le ciel et se posent sur un nid perché au-dessus des 4 cases.
- **Arrêt d'une Jeep** : un ptérodactyle attrape la Jeep, s'envole et la lâche 5 cases en arrière.
- **Fin** : les ptérodactyles s'envolent au loin.

### Pont effondré

- **Histoire** : le vieux pont de lianes cède.
- **Règle** : 2 cases infranchissables, comme le troupeau.
- **Arrivée** : les lianes craquent et le chemin s'effondre sur 2 cases, laissant un trou. Les Jeeps prises dedans sont poussées hors de la zone.
- **Arrêt d'une Jeep** : la Jeep pile au bord du trou.
- **Fin** : des planches neuves réparent le passage.

### Geyser

- **Histoire** : des geysers jaillissent sous le chemin.
- **Règle** : 3 cases ; qui s'y arrête avance de 4 cases, et la case d'arrivée **s'active**. Si c'est encore un geyser, la Jeep repart. Une zone infranchissable sur le trajet arrête la Jeep juste avant.
- **Arrivée** : le sol se fend, des jets de vapeur sortent des 3 cases.
- **Arrêt d'une Jeep** : un jet d'eau propulse la Jeep 4 cases plus loin ; elle retombe et la case s'active.
- **Fin** : les fissures se referment.

### Buffet de brachiosaure

- **Histoire** : un brachiosaure s'est endormi au bord du chemin.
- **Règle** : 4 cases ; qui s'y arrête gagne 2 Steaks.
- **Arrivée** : un brachiosaure se couche le long des 4 cases et s'endort (bulles de sommeil).
- **Arrêt d'une Jeep** : le chasseur se sert discrètement ; le brachiosaure ronfle.
- **Fin** : le brachiosaure se réveille et s'en va.

### Cimetière de dinosaures

- **Histoire** : d'anciens chasseurs ont laissé leur matériel parmi les squelettes.
- **Règle** : 3 cases ; qui s'y arrête pioche 1 carte Action au hasard.
- **Arrivée** : des squelettes de dinosaures et des caisses abandonnées sortent du sol le long des 3 cases.
- **Arrêt d'une Jeep** : le chasseur fouille une caisse ; une carte vole jusqu'à sa main.
- **Fin** : les squelettes s'enfoncent dans le sol.

### Œufs de dino

- **Histoire** : une couvée laissée sans surveillance.
- **Règle** : 2 cases ; qui s'y arrête gagne 4 Steaks.
- **Arrivée** : un nid d'œufs géants apparaît sur les 2 cases.
- **Arrêt d'une Jeep** : le chasseur ramasse un œuf, transformé en 4 steaks.
- **Fin** : les œufs éclosent et les bébés dinos partent en courant.

### Rivière en crue

- **Histoire** : la rivière déborde sur le chemin.
- **Règle** : 3 cases ; qui s'y arrête perd 1 carte au hasard.
- **Arrivée** : l'eau monte et recouvre les 3 cases.
- **Arrêt d'une Jeep** : la Jeep s'enfonce dans l'eau, une carte s'échappe et part avec le courant.
- **Fin** : l'eau redescend.

## Évènements ponctuels

### Tempête

- **Histoire** : une tempête balaie l'île.
- **Règle** : toutes les Jeeps reculent de 7 cases.
- **Sur l'île** : le ciel s'assombrit, le vent courbe les palmiers, la pluie tombe ; les Jeeps glissent en arrière de 7 cases, en même temps. Puis le ciel se dégage, et la case de chaque Jeep s'active, une Jeep après l'autre dans l'ordre des Départs.

### Invasion de dinosaures

- **Histoire** : les dinosaures envahissent l'île ; la chasse est intense mais dangereuse.
- **Règle** : tous les gains et toutes les pertes de Steaks sont doublés pendant le tour de table.
- **Sur l'île** : des dinosaures de toutes sortes courent à travers la jungle. Pendant le tour de table, on en voit passer au loin, et une icône « x2 » s'affiche dans le HUD.

### Attaque de dinos

- **Histoire** : une attaque oblige les chasseurs à réagir tout de suite.
- **Règle** : chaque joueur doit jouer 1 carte de sa main, dans l'ordre des Départs. Un joueur sans carte, ou pendant une panne de radio, perd 2 steaks à la place.
- **Sur l'île** : des dinosaures chargent vers les Jeeps ; la caméra passe d'une Jeep à l'autre pendant que chacun joue sa carte. Les dinosaures repartent ensuite.

### Apéro

- **Histoire** : c'est l'heure de l'apéro, il est temps de décompresser.
- **Règle** : chaque joueur pioche 1 carte.
- **Sur l'île** : les chasseurs sortent de leurs Jeeps et trinquent ; une carte vole de la pioche, sur la petite île, jusqu'à chaque joueur.

### Avion écrasé

- **Histoire** : un avion s'écrase au centre de l'île, avec du nouvel équipement.
- **Règle** : les 4 cartes face visible sont défaussées et remplacées.
- **Sur l'île** : un avion traverse le ciel en fumant et s'écrase près du volcan. Sur la petite île, les 4 cartes face visible s'envolent et 4 nouvelles se posent.

### Panne de radio

- **Histoire** : plus aucun contact avec le camp.
- **Règle** : personne ne peut jouer de carte Action pendant le tour de table.
- **Sur l'île** : une radio grésille puis s'éteint. Pendant le tour de table, les mains de tous les joueurs sont grisées, avec une icône de radio coupée.

### Ravitaillement

- **Histoire** : les organisateurs aident le plus faible… pour le spectacle.
- **Règle** : le joueur qui a le moins de viande gagne 5 Steaks ; en cas d'égalité, tous les ex-aequo les gagnent.
- **Sur l'île** : une caisse descend en parachute et atterrit à côté de la Jeep du dernier ; elle s'ouvre sur 5 steaks.

### Marché noir

- **Histoire** : un marchand louche passe sur l'île.
- **Règle** : chaque joueur peut échanger 1 carte de sa main contre 1 carte face visible, ou passer.
- **Sur l'île** : un bateau accoste la petite île et le marchand installe son étal à côté des cartes face visible. Les joueurs échangent l'un après l'autre, puis le marchand repart.

### Nuit noire

- **Histoire** : la nuit tombe, on n'y voit rien, on roule au pas.
- **Règle** : tous les lancers de dés ont -2 pendant le tour de table ; le résultat peut tomber à 0 (la Jeep reste sur place).
- **Sur l'île** : la lumière baisse jusqu'à la nuit ; les phares des Jeeps s'allument. Une icône « -2 » s'affiche sur les dés. Le jour revient au tour de table suivant.

### Rugissement du T-rex

- **Histoire** : un rugissement fait trembler l'île.
- **Règle** : chaque joueur lance 1 dé ; le plus petit résultat perd 3 Steaks, et tous les ex-aequo aussi.
- **Sur l'île** : un T-rex apparaît derrière le volcan et rugit ; l'île tremble. Chaque joueur lance son dé ; le T-rex se tourne vers le perdant, qui perd 3 steaks, puis disparaît.

### Séisme

- **Histoire** : la terre tremble.
- **Règle** : chaque joueur avance ou recule de 2 cases, au choix ; la case d'arrivée **s'active**.
- **Sur l'île** : l'île tremble et des fissures parcourent le sol. Chaque joueur choisit son sens, sa Jeep bouge de 2 cases, et sa case s'active.

### Grande chasse

- **Histoire** : le gibier abonde.
- **Règle** : à la fin du tour de table, le joueur qui a gagné le plus de Steaks pendant ce tour de table en gagne 2 de plus ; en cas d'égalité, tous les ex-aequo.
- **Sur l'île** : des dodos et du petit gibier courent partout pendant le tour de table, avec une icône de grande chasse dans le HUD. À la fin, un trophée apparaît au-dessus de la Jeep du meilleur chasseur, qui gagne 2 steaks.

## Modèles 3D utilisés

| Évènement | Modèles (en plus de la grande tuile et de la case d'Évènement de chaque zone) |
|---|---|
| Coulée de lave | Volcan (déjà sur l'île) |
| Zone de raptor | Vélociraptor |
| Troupeau de stégosaures | Stégosaure |
| Nid de tricératops | Tricératops, viande |
| Nid de ptérodactyles | Ptérodactyle, nid perché |
| Buffet de brachiosaure | Brachiosaure |
| Cimetière de dinosaures | Squelettes, caisses |
| Œufs de dino | Bébés dinos |
| Invasion, attaque | Les dinosaures ci-dessus |
| Avion écrasé | Avion écrasé |
| Panne de radio | Radio |
| Ravitaillement | Caisse avec parachute, viande |
| Marché noir | Bateau, étal du marchand |
| Rugissement du T-rex | T-rex |
| Grande chasse | Dodo, trophée |
| Tempête, nuit noire, séisme | Effets de lumière, de pluie et de tremblement, faits dans Unity |
