' Lance l'éditeur du GDD sans fenêtre noire : le serveur tourne en arrière-plan et l'éditeur
' s'ouvre dans sa propre fenêtre de Brave (ou d'Edge). Fermer cette fenêtre arrête le serveur.
' C'est ce que lance le raccourci du bureau. Pour dépanner (voir les messages du serveur),
' utiliser plutôt « Ouvrir l'éditeur.bat ».
' Fichier enregistré en Windows-1252 (encodage attendu par Windows Script Host).
Option Explicit
Dim shell, fso, dossier
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dossier = fso.GetParentFolderName(WScript.ScriptFullName)
shell.CurrentDirectory = dossier

If shell.Run("cmd /c where node", 0, True) <> 0 Then
  MsgBox "Node n'est pas installé sur ce PC." & vbCrLf & _
         "Installe la version LTS depuis https://nodejs.org puis relance." & vbCrLf & vbCrLf & _
         "Le guide « Installer sur un autre PC.md » est dans le dossier de l'éditeur.", _
         vbExclamation, "Éditeur du GDD"
  WScript.Quit 1
End If

shell.Run "node """ & dossier & "\serveur.js"" --app", 0, False
