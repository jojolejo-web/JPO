# Boîte aux lettres de l'équipe

Le manager envoie les tâches par des tickets GitHub ; chacun les fait avec son propre Claude.

## À faire une seule fois

1. Être collaborateur du dépôt `jojolejo-web/JPO` sur GitHub.
2. Avoir le projet sur son ordinateur (`git clone https://github.com/jojolejo-web/JPO.git`) et Claude Code.
3. Installer GitHub CLI : `winget install --id GitHub.cli -e`
4. Se connecter à GitHub : `gh auth login`, puis suivre les étapes (GitHub.com, HTTPS, connexion par le navigateur).

## Au quotidien

Ouvrez Claude Code dans le dossier du projet et dites :

| Vous dites | Claude fait |
|---|---|
| « mes tâches » | Il liste vos tickets, vous explique celui que vous choisissez, et le fait avec vous **après votre oui** |
| « envoie à Jojo : … » | Il prépare un ticket pour Jojo, vous le montre, puis le crée |
| « point d'équipe » | Il fait le tableau de qui fait quoi, et de ce qui est bloqué |
| « vérifie le ticket 12 » | (manager) Il vérifie le travail rendu et ferme le ticket si c'est bon |

Sans Claude Code, vous pouvez lire vos tickets directement sur GitHub, dans l'onglet Issues du dépôt.
