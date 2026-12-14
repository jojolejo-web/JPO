@echo off
chcp 65001 >nul
title Editeur du GDD
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node n'est pas installé sur ce PC.
  echo Installe la version LTS depuis https://nodejs.org puis relance.
  echo Le guide « Installer sur un autre PC.md » est dans ce dossier.
  pause
  exit /b 1
)
where git >nul 2>nul
if errorlevel 1 echo Git n'est pas installé : l'éditeur marche, mais sans synchronisation avec GitHub.
node serveur.js --ouvrir
pause
