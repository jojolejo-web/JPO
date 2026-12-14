# Installer l'éditeur du GDD sur un autre PC

Le GDD vit dans le dépôt GitHub du projet. Chaque PC en a une copie, et le bouton de l'éditeur les garde à jour.

## Une seule fois par PC

**1. Installer les deux outils** (options par défaut, « Suivant » partout) :

- **Git** : https://git-scm.com (Git LFS est inclus).
- **Node**, version LTS : https://nodejs.org

**2. Récupérer le dépôt.** Sur la page GitHub du projet, le bouton vert **Code** donne son adresse. Ouvre PowerShell dans le dossier où tu veux le mettre (par exemple `D:\Projets`), puis colle cette commande avec l'adresse du projet :

```powershell
git clone https://github.com/jojolejo-web/JPO.git
```

Si le projet range de gros fichiers avec Git LFS (sprites, sons…) et que ce PC ne sert qu'au GDD, cette version est plus légère :

```powershell
$env:GIT_LFS_SKIP_SMUDGE = "1"; git clone https://github.com/jojolejo-web/JPO.git
```

Si le dépôt est privé, une fenêtre GitHub s'ouvre pour te connecter : c'est normal, une seule fois.

**3. Dire à Git qui tu es** (pour signer tes envois). Mets ton nom et l'e-mail de ton compte GitHub :

```powershell
git config --global user.name "Ton nom"
```

```powershell
git config --global user.email "ton-email@exemple.com"
```

**4. Créer le raccourci** : dans le dossier `GDD\Editeur` du dépôt, double-clique sur **Créer le raccourci sur le bureau.bat**. Le raccourci « GDD - nom du jeu » apparaît sur le bureau, avec l'icône du dossier `GDD\Editeur`.

## Au quotidien

- **Ouvrir** : double-clic sur le raccourci. L'éditeur s'ouvre dans sa propre fenêtre (Brave s'il est installé, sinon Edge ou Chrome) et récupère d'abord la dernière version sur GitHub. Pas de fenêtre noire : le serveur tourne en arrière-plan.
- **Fermer** : ferme simplement la fenêtre de l'éditeur. Le serveur s'arrête tout seul quelques secondes après (jamais au milieu d'un envoi sur GitHub).
- **Le bouton en haut à droite** dit où tu en es :
  - **✓ À jour** : ce PC a la même version que GitHub.
  - **↑ Envoyer sur GitHub (n)** : tu as modifié n onglets. Clique pour les envoyer.
  - **↓ Récupérer (n)** : un autre PC a envoyé des changements. Clique pour les récupérer.
- **Avant de quitter**, clique sur **Envoyer** pour que les autres PC aient ta version.
- La première fois que tu envoies depuis un PC, une fenêtre GitHub peut s'ouvrir pour te connecter.

## Sur Mac ou Linux

Pas de raccourci automatique : ouvre un terminal dans `GDD/Editeur` et lance `node serveur.js --app`. L'éditeur s'ouvre dans Brave, Edge ou Chrome s'il en trouve un, sinon dans le navigateur par défaut.

## Si quelque chose bloque

- **« Conflit »** : le même onglet a été modifié sur deux PC sans synchroniser entre les deux. Rien n'est perdu. Demande à Claude de régler le conflit, ou fais-le à la main avec Git.
- **« Git ne connaît pas ton nom »** : refais l'étape 3.
- **Un message dit que Node n'est pas installé** : refais l'étape 1.
- **L'éditeur ne s'ouvre pas, ou se comporte bizarrement** : lance plutôt **Ouvrir l'éditeur.bat** (dans `GDD\Editeur`), qui montre la fenêtre noire du serveur et ce qui s'y passe. Les messages du raccourci, eux, sont dans le fichier `gdd-editeur (nom du projet).log` du dossier temporaire de Windows (tape `%TEMP%` dans la barre de l'explorateur).
- **Après une mise à jour de l'éditeur, ou un changement du nom du jeu ou de l'icône** : relance **Créer le raccourci sur le bureau.bat**.
- **Pour éviter les conflits** : n'écris pas dans le GDD sur deux PC en même temps, et clique sur Envoyer avant de changer de PC.
