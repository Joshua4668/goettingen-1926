@echo off
rem Startet die Stadt zum Herumlaufen mit der neuen Grafik, nur als Test. "spielen.cmd heute" zeigt den heutigen Stand.
setlocal
set "T=%~dp0"
set "G="
set "R=%T%..\..\.."
for %%g in ("%R%\..\Goettingen-1926_Godot\Godot_v4.8*console.exe" "%USERPROFILE%\Projects\Goettingen-1926_Godot\Godot_v4.8*console.exe") do set "G=%%~fg"
if not defined G (echo Godot 4.8 nicht gefunden & exit /b 1)
if not defined SPIELORDNER set "SPIELORDNER=%TEMP%/"
set SPIELEN=1
set M=alt
if /i not "%~1"=="heute" (
  set M=gras
  set HIMMEL=1
  set FLAECHEN=1
  set ZUSATZ=haeuser.gd,strasse.gd,ranken.gd,laeden.gd,wasser.gd
)
if /i not "%~1"=="heute" echo ACHTUNG: Die neue Grafik ist am 24.12.2026 einmal abgestuerzt, Ursache noch offen.
echo Die Stadt laedt, das dauert knapp eine Minute. Zum Beenden Esc druecken und das Fenster schliessen.
"%G%" --path "%R%" --maximized --script "%T%werkzeug\probe_pflanzen.gd" -- "%SPIELORDNER%" %M% "%T%." 0
