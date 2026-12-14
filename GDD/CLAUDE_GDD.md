# Consignes pour Claude : écrire le GDD avec l'éditeur

Ce fichier explique à Claude comment écrire et tenir le dossier de game design (GDD) de ce projet. Le GDD est fait pour être lu et modifié dans **l'éditeur du GDD**, un petit éditeur local qui écrit directement les fichiers.

## Où est quoi

| Chemin | Rôle |
|---|---|
| `GDD/Onglets/` | Le GDD : un fichier `.md` par onglet |
| `GDD/Onglets/_structure.json` | Qui est le sous-onglet de qui |
| `GDD/Onglets/_corbeille/` | Onglets supprimés depuis l'éditeur (n'y touche pas) |
| `GDD/Editeur/` | L'éditeur (serveur Node sans dépendance + page web). Il vient du kit « editeur-gdd » (plugin Claude Code) : ne modifie pas son code ici, il serait écrasé à la prochaine mise à jour du kit. Sa version est dans `GDD/Editeur/VERSION` |
| `GDD/Editeur/*.ico` | L'icône de l'éditeur et du raccourci du bureau : le premier `.ico` du dossier |
| `GDD/md2html.js` | Convertit un onglet en `.html` (pour le coller dans Google Docs) |

## Comment le GDD est rangé

- **Un onglet = un fichier** `NN_Nom.md` dans `GDD/Onglets/`.
  - `NN` est la place de l'onglet dans la liste (00, 01, 02…). L'éditeur trie les onglets par ce numéro.
  - `Nom` est un nom court sans accents ni espaces (`Ennemis_Boss`, `Direction_artistique`).
- **La première ligne `# Titre` est le titre de l'onglet** affiché dans l'éditeur.
- **Le premier onglet (`00_Sommaire.md`) porte le nom du jeu** dans son `# Titre`. L'éditeur et le raccourci du bureau prennent le nom du jeu à cet endroit.
- **Sous-onglets** : `_structure.json` donne le parent de chaque onglet, par son nom **sans le numéro** :

  ```json
  { "parents": { "Sommaire": null, "Ennemis": null, "Ennemis_Boss": "Ennemis" } }
  ```

  Un sous-onglet suit son parent dans la numérotation (`16_Ennemis`, `17_Ennemis_Betes`, `18_Ennemis_Boss`).
- **Ajouter un onglet** : crée le `.md`, puis ajoute son nom dans `_structure.json` (`null` pour un onglet principal). Pour l'insérer au milieu, renumérote les fichiers suivants (`.md` et `.html`) ; `_structure.json` ne change pas, car il n'utilise pas les numéros.
- **Après avoir modifié un `.md`**, régénère son `.html` depuis `GDD/Onglets/` : `node ../md2html.js NN_Nom.md`. L'éditeur le fait tout seul quand c'est lui qui enregistre.

## Le Markdown que l'éditeur sait lire

L'éditeur ne comprend que ce sous-ensemble. Tout le reste serait abîmé au premier enregistrement depuis l'éditeur.

- Titres `#` à `####` (un seul `#` par onglet, en première ligne).
- Paragraphes.
- Listes à puces `-` ou numérotées `1.`, imbriquées par **2 espaces**.
- Tableaux `| a | b |` avec la ligne `|---|---|` sous l'en-tête.
- Gras `**texte**`, italique `*texte*`, code `` `texte` ``.

Pas de liens, d'images, de citations `>`, de HTML ni de blocs de code dans les onglets.

## Travailler avec l'utilisateur

- **L'utilisateur modifie aussi le GDD dans l'éditeur.** Relis toujours un onglet juste avant de le modifier : il a pu changer depuis ta dernière lecture. Si l'onglet est ouvert dans l'éditeur avec des changements non enregistrés, l'éditeur signalera le conflit à l'utilisateur.
- **Demande avant d'écrire ce qui n'est pas décidé.** Quand une règle, un chiffre ou un choix de design n'a pas été tranché, pose la question sous forme de propositions au choix au lieu d'inventer. Note dans le GDD seulement ce qui est validé, ou marque clairement « À valider ».
- **Tiens à jour deux onglets** :
  - **Journal des décisions** : chaque décision tranchée, en haut du tableau, avec sa date, sa raison et l'onglet touché.
  - **Questions ouvertes** : ce qui reste à trancher. Une question tranchée part dans le Journal.
- **Une information à un seul endroit.** Si deux onglets en ont besoin, l'un renvoie vers l'autre (« voir l'onglet Combat ») au lieu de la répéter.
- **Style** : phrases courtes et claires, dans la langue de l'utilisateur ; tableaux pour les chiffres et les listes de contenus ; gras pour les mots-clés du jeu, définis dans le Glossaire.
- **Git** : le bouton de l'éditeur envoie sur GitHub seulement le dossier `GDD`. Ne commite ni ne pousse le GDD toi-même, sauf si l'utilisateur le demande.

## Plan d'onglets conseillé

À adapter au jeu : propose ce plan à l'utilisateur et fais-le valider avant de créer les onglets.

| Onglet | Contenu |
|---|---|
| Sommaire | Nom du jeu, pitch, fiche du jeu, table des onglets, légende |
| Glossaire | Les mots du jeu et leur sens exact |
| Journal des décisions | Chaque décision tranchée, avec sa date |
| Vision | Pitch, piliers de design, public, références |
| Boucles de jeu | Boucle d'une action, d'une partie, de la progression |
| Un onglet par système central | Par exemple Combat, Construction, Exploration, avec ses règles et ses chiffres |
| Contenus | Personnages, ennemis, niveaux, objets : un onglet par famille, un sous-onglet par fiche si besoin |
| Progression et économie | Récompenses, monnaies, déblocages |
| Multijoueur | Seulement si le jeu en a |
| Univers et narration | Ton, lore, personnages, histoire |
| Direction artistique | Style, résolution, palette, références |
| UI / UX | Principes, puis un sous-onglet par écran |
| Audio | Musiques et sons |
| Production | Vertical slice, roadmap, hors périmètre |
| Questions ouvertes | Ce qui reste à trancher |

## Première séance

1. Pose à l'utilisateur les questions de base, sous forme de propositions au choix : genre, plateforme, nombre de joueurs, moteur, inspirations, pitch.
2. Remplis `00_Sommaire.md` avec ses réponses (le `# Titre` = le nom du jeu).
3. Propose le plan d'onglets adapté au jeu, fais-le valider, puis crée les fichiers et `_structure.json`.
4. Écris le contenu onglet par onglet, en demandant à chaque fois ce qui n'est pas décidé.
5. Une fois le nom du jeu écrit, recrée le raccourci du bureau (sous Windows) : `powershell -NoProfile -ExecutionPolicy Bypass -File GDD/Editeur/raccourci.ps1`. Il prend le nom du jeu et l'icône. (Le `.bat` du même nom fait pareil pour l'utilisateur, mais attend une touche à la fin.)
