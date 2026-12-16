# Lance un script Python dans Blender, en arrière-plan, sur Ile_maquette.blend.
# Exemples (depuis n'importe quel dossier) :
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 ile_v4.py
#   powershell -ExecutionPolicy Bypass -File LW\Maquettes\scripts\lancer_blender.ps1 presentation_v4.py -Dossier captures\v4\presentation
#   $env:JOUEURS="5"; ...\lancer_blender.ps1 ile_v5.py      (île à 5 joueurs, enregistrée dans Ile_maquette_5J.blend)
#   ...\lancer_blender.ps1 presentation_v5.py -Fichier Ile_maquette_5J.blend -Dossier captures\v5_5J\presentation
# Le journal du script s'affiche à la fin. Les erreurs de Blender aussi, si le script plante.
param(
    [Parameter(Mandatory = $true)][string]$Script,   # nom du script dans ce dossier (ex. ile_v4.py)
    [string]$Dossier = "",                           # pour les captures : dossier de sortie, relatif à LW\Maquettes
    [string]$Fichier = "Ile_maquette.blend"          # fichier ouvert (ex. Ile_maquette_5J.blend pour les captures de l'île à 5 joueurs)
)
$scripts = $PSScriptRoot
$maquettes = Split-Path $scripts -Parent
$blend = Join-Path $maquettes $Fichier
$tmp = Join-Path $env:TEMP "maquette_ile"; New-Item -ItemType Directory -Force $tmp | Out-Null
$journal = Join-Path $tmp "journal.txt"

# Trouver Blender : version Microsoft Store, sinon installation classique, sinon le PATH
$candidats = @(
    "$env:LOCALAPPDATA\Microsoft\WindowsApps\BlenderFoundation.Blender_ppwjx1n5r4v9t\blender-launcher.exe"
) + (Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | ForEach-Object FullName)
$cmd = Get-Command blender -ErrorAction SilentlyContinue
if ($cmd) { $candidats += $cmd.Source }
$blender = $candidats | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $blender) { Write-Error "Blender introuvable. Installe Blender (Microsoft Store ou blender.org)."; exit 1 }

$args2 = @('-b', "`"$blend`"", '--python-exit-code', '1', '--python', "`"$(Join-Path $scripts $Script)`"", '--')
if ($Dossier) { $args2 += "`"$(Join-Path $maquettes $Dossier)`"" }
$args2 += "`"$journal`""
Remove-Item $journal, "$tmp\sortie.txt", "$tmp\erreurs.txt" -ErrorAction SilentlyContinue
"Blender : $blender"
$p = Start-Process -FilePath $blender -ArgumentList $args2 -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput "$tmp\sortie.txt" -RedirectStandardError "$tmp\erreurs.txt"
$p.WaitForExit()
if (Test-Path $journal) { Get-Content $journal }
else { "Pas de journal : le script a sans doute planté."; Get-Content "$tmp\sortie.txt" -Tail 30; Get-Content "$tmp\erreurs.txt" -Tail 30 }
