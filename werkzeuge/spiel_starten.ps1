# Startet das Spiel unter Windows, aufgerufen von "Spiel starten.bat". Für den Mac: "Spiel starten.command", bitte beide gleich halten.
# Holt vorher den neuesten Stand von main, überschreibt dabei aber nie eigene Arbeit. Ohne Internet startet der vorhandene Stand.
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ordner = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $ordner
Write-Host "Göttingen 1926`n"

# --- Godot 4.8 suchen
function Finde-Godot {
	foreach ($g in @($env:GODOT, 'godot4.8', 'godot4', 'godot')) {
		if (-not $g) { continue }
		$b = Get-Command $g -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
		if ($b -and ("$(& $b.Source --version 2>$null)" -match '^4\.8')) { return $b.Source }
	}
	$oben = Split-Path -Parent $ordner
	$schreibtisch = [Environment]::GetFolderPath('Desktop')
	$stellen = @($ordner, $oben, "$oben\*", "$HOME\Downloads", "$HOME\Downloads\*", $schreibtisch, "$schreibtisch\*", "$HOME\Projects\*", "$HOME\Documents\*",
		"$env:ProgramFiles\Godot*", "$env:LOCALAPPDATA\Programs\Godot*", "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\GodotEngine*", 'C:\Godot*')
	foreach ($s in $stellen) {
		$f = Get-ChildItem -Path "$s\Godot_v4.8*stable*.exe" -File -ErrorAction SilentlyContinue | Where-Object Name -notmatch 'console' | Select-Object -First 1
		if ($f) { return $f.FullName }
	}
}
$godot = Finde-Godot
if (-not $godot) {
	Write-Host "Godot 4.8 wurde nicht gefunden.`n"
	Write-Host '1. Lade es hier: https://godotengine.org/download/windows (normale Version, ohne .NET)'
	Write-Host '2. Entpacke die Datei in deinen Ordner "Downloads".'
	Write-Host '3. Starte das Spiel noch einmal.'
	exit 1
}

# --- Neuesten Stand holen. GitHub Desktop bringt sein eigenes Git mit.
$git = (Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $git) { $git = (Get-ChildItem "$env:LOCALAPPDATA\GitHubDesktop\app-*\resources\app\git\cmd\git.exe" -ErrorAction SilentlyContinue | Select-Object -Last 1).FullName }
$stand = ''
if (-not $git) { Write-Host 'Git fehlt, deshalb startet der Stand, der schon da ist. Git gibt es hier: https://git-scm.com/downloads' }
else {
	$env:GIT_TERMINAL_PROMPT = '0'
	$zweig = & $git branch --show-current 2>$null
	$offen = & $git status --porcelain 2>$null
	if ($zweig -ne 'main') { Write-Host "Der Ordner steht auf dem Branch ""$zweig"", nicht auf main. Es startet dieser Stand, nichts wird geholt." }
	elseif ($offen) { Write-Host 'Im Ordner liegen eigene Änderungen. Es startet dieser Stand, nichts wird geholt.' }
	else {
		Write-Host 'Hole den neuesten Stand ...'
		& $git fetch -q origin main 2>$null
		if ($LASTEXITCODE -ne 0) { Write-Host 'GitHub ist nicht erreichbar oder du bist nicht angemeldet. Es startet der Stand, der schon da ist.' }
		else {
			& $git merge -q --ff-only FETCH_HEAD 2>$null | Out-Null
			if ($LASTEXITCODE -ne 0) { Write-Host 'Der neue Stand passt nicht einfach auf deinen. Es startet der Stand, der schon da ist.' }
		}
	}
	Write-Host "Stand: $(& $git log -1 --format='%cd, %s' --date=format:'%d.%m.%Y %H:%M' 2>$null)"
	$stand = "$(& $git rev-parse HEAD 2>$null)"
	if (& $git status --porcelain 2>$null) { $stand = '' }
}

# --- Neue Grafiken einlesen, nur wenn sich seit dem letzten Start etwas geändert hat
$merker = Join-Path $ordner '.godot\spiel_starten.txt'
if (-not $stand -or -not (Test-Path -LiteralPath $merker) -or (Get-Content -LiteralPath $merker -TotalCount 1) -ne $stand) {
	Write-Host 'Lese die Grafiken ein. Beim ersten Mal dauert das ein paar Minuten ...'
	$p = Start-Process -FilePath $godot -ArgumentList "--headless --path ""$ordner"" --import" -WindowStyle Hidden -PassThru -Wait
	if ($p.ExitCode -ne 0) { Write-Host 'Beim Einlesen gab es einen Fehler, ich versuche das Spiel trotzdem zu starten.' }
	elseif ($stand) { Set-Content -LiteralPath $merker -Value $stand }
}
Write-Host 'Das Spiel startet.'

# --- Spiel starten, dazu unsichtbar den Wächter, der bei einem Absturz einen Bericht schreibt (nur Windows).
# --accurate-breadcrumbs: Stürzt die Grafikkarte ab, nennt Godot genauer, was sie gerade gezeichnet hat.
$env:GOETTINGEN_PROTOKOLL = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss'
$spiel = Start-Process -FilePath $godot -ArgumentList "--accurate-breadcrumbs --path ""$ordner""" -WorkingDirectory $ordner -PassThru
$waechter = Join-Path $PSScriptRoot 'waechter.ps1'
Start-Process -FilePath "$PSHOME\powershell.exe" -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File ""$waechter"" -Spiel $($spiel.Id) -Stempel $env:GOETTINGEN_PROTOKOLL"
exit 0
