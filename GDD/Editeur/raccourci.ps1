# Crée sur le bureau le raccourci « GDD - <nom du jeu> », qui lance l'éditeur du GDD.
# Le nom du jeu est le titre (# ...) du premier onglet, le sommaire ; l'icône est le premier .ico de ce dossier.
# Lancé par « Créer le raccourci sur le bureau.bat ». Le bureau est trouvé même s'il est dans OneDrive.
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$sommaire = Get-ChildItem (Join-Path $ici '..\Onglets') -Filter '*.md' | Where-Object { $_.Name -match '^\d+_' } | Sort-Object { [int]($_.Name -split '_')[0] } | Select-Object -First 1
$jeu = $null
if ($sommaire) { $jeu = Get-Content $sommaire.FullName -Encoding UTF8 | Where-Object { $_ -match '^# ' } | Select-Object -First 1 }
$nom = if ($jeu) { 'GDD - ' + ($jeu -replace '^# ', '').Trim() } else { 'GDD' }
$nom = $nom -replace '[\/:*?"<>|]', ''   # caractères interdits dans un nom de fichier
$bureau = [Environment]::GetFolderPath('Desktop')
$lien = Join-Path $bureau "$nom.lnk"
$raccourci = (New-Object -ComObject WScript.Shell).CreateShortcut($lien)
# wscript lance le .vbs sans fenêtre noire ; l'éditeur s'ouvre dans sa propre fenêtre de Brave (ou d'Edge).
$raccourci.TargetPath = Join-Path $env:SystemRoot 'System32\wscript.exe'
$raccourci.Arguments = '"' + (Join-Path $ici "Ouvrir l'éditeur.vbs") + '"'
$raccourci.WorkingDirectory = $ici
$ico = Get-ChildItem $ici -Filter '*.ico' | Select-Object -First 1
if ($ico) { $raccourci.IconLocation = $ico.FullName + ',0' }
$raccourci.Description = "Ouvre l'éditeur du GDD, après avoir récupéré la dernière version sur GitHub"
$raccourci.Save()
Write-Host "Raccourci créé sur le bureau : $lien"
