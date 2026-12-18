# Maquette de l'île v3 : conception

Validée par LW le 15/12/2026.

## Pourquoi

La v2 ressemble à un plateau de jeu posé au milieu d'un bloc de forêt. LW veut qu'on se croie sur une vraie île à la Tahiti, avec un monde crédible. Il veut aussi que les Jeeps roulent davantage entre deux cases, pour des déplacements plus agréables.

## Objectifs

- **Chemin** : toujours 52 emplacements, mais espacés. Environ **6 m de chemin entre deux cases**, soit une boucle d'environ 520 m qui couvre les deux tiers de l'île.
  - **Construit** : environ 8 m entre deux cases, pour une boucle de 625 m. Avec 6 m, la boucle restait un anneau autour du volcan.
- **Parcours** : il passe sur les flancs du volcan, au bord d'une falaise face à une grande cascade, dans un col entre deux collines, puis par une vallée qui descend jusqu'à la plage et longe le lagon sur environ 100 m.
- **Relief du chemin** : des montées et des descentes visibles, avec une pente de 10 % au plus. Le chemin reste bien visible.
- **Relief de l'île** :
  - un volcan large (environ 70 m de rayon à la base) ;
  - des crêtes vertes en lame, à la façon de Tahiti ;
  - 2 ou 3 collines ;
  - des vallées profondes ;
  - 2 cascades.
- **Côte** :
  - un lagon turquoise fermé par une barrière de corail, avec une ligne de vagues ;
  - la mer profonde au-delà ;
  - du sable blanc, et du sable noir près du volcan ;
  - des cocotiers penchés vers la mer.
- **Petite île** : un motu, un îlot de sable dans le lagon, avec quelques cocotiers et le matériel de cartes.
- **Végétation par zone** :
  - cocotiers sur la côte ;
  - jungle dense dans les vallées ;
  - fougères et herbes sur les crêtes ;
  - roche nue en haut du volcan.
  
  Elle est moins dense qu'en v2, pour qu'on lise le relief.
- **On garde** :
  - les 4 Départs (emplacements 1, 14, 27 et 40) ;
  - une case sur un pont au-dessus d'une rivière ;
  - les 4 clairières plates pour les dés.

## Hors sujet

- Les îles à 5 et 6 joueurs : on attend les consignes de LW.
- Unity, l'export FBX et les vrais modèles CC0.
- Le GDD : on n'y touche pas.

## À éviter

- Une simple bosse au milieu de l'île.
- Un chemin qui grimpe fort ou qui disparaît dans le décor.
- Une forêt uniforme qui cache le relief.
- Des cases qui ne tombent pas pile sur le chemin.

## Contraintes

- Style low poly, couleurs en aplats, rendu Workbench comme en v2.
- Case de 2,3 × 4 m. Emplacements `Emplacement_01_D1` à `Emplacement_52`, avec le pivot au centre de la base, inclinés selon la pente, et la propriété `emplacement`. Zones de dés `Zone_des_1` à `Zone_des_4`.
- Le travail est fait dans Blender 5.3 (version Microsoft Store), en arrière-plan avec des scripts Python.

## Façons de faire envisagées

1. **Reconstruire l'île par script dans une nouvelle collection `Ile_4J_v3`.** C'est le choix retenu. La v2 est gardée, masquée, dans le même fichier. On réutilise ses matériaux et ses prototypes. Le script est enregistré dans `LW/Maquettes/scripts/` pour qu'on puisse refaire l'île et la retoucher. En v2, les scripts n'avaient pas été enregistrés.
2. **Retoucher la v2.** C'est écarté : le chemin, le relief et la répartition de la jungle changent entièrement.
3. **Sculpter à la main par le MCP.** C'est écarté : ce n'est pas reproductible, et le résultat est trop dur à régler.

## Laissé au constructeur

La forme exacte de la boucle et la position des collines, des cascades et des clairières. Il faut seulement respecter les passages décrits plus haut.
