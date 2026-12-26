# Läuft unsichtbar neben dem Spiel mit und hält fest, was das Spiel selbst nicht sieht: Temperatur, Takt und Speicher der Grafikkarte, Netzteil und Akku.
# Endet das Spiel mit einem Absturz, sammelt er alles in bericht.txt. Wird von spiel_starten.ps1 gestartet und hört mit dem Spiel auf.
# Alles bleibt auf diesem Rechner, in %APPDATA%\Godot\app_userdata\Göttingen 1926\absturz.
param([Parameter(Mandatory)][int]$Spiel, [Parameter(Mandatory)][string]$Stempel)
$ErrorActionPreference = 'SilentlyContinue'
$daten = Join-Path $env:APPDATA 'Godot\app_userdata\Göttingen 1926'
$ordner = Join-Path $daten "absturz\$Stempel"
New-Item -ItemType Directory -Force -Path $ordner | Out-Null
$p = Get-Process -Id $Spiel
if (-not $p) { exit }
$null = $p.Handle   # sonst gibt es am Ende keinen Rückgabewert
$beginn = $p.StartTime
$aufruf = (Get-CimInstance Win32_Process -Filter "ProcessId=$Spiel").CommandLine
Add-Type -AssemblyName System.Windows.Forms

# --- Messwerte jede Sekunde. nvidia-smi gehört zum NVIDIA-Treiber, auf anderen Karten fehlt nur diese Datei.
$karte = Join-Path $ordner 'grafikkarte.csv'
$messung = $null
if (Get-Command nvidia-smi) {
	$felder = 'timestamp,temperature.gpu,power.draw,clocks.gr,clocks.mem,memory.used,utilization.gpu,pstate,clocks_event_reasons.active'
	$messung = Start-Process nvidia-smi -ArgumentList "--query-gpu=$felder --format=csv -l 1" -WindowStyle Hidden -RedirectStandardOutput $karte -PassThru
}
$strom = Join-Path $ordner 'strom.txt'
$vorher = ''
while (-not $p.WaitForExit(1000)) {
	$s = [System.Windows.Forms.SystemInformation]::PowerStatus
	$jetzt = "Netzteil $(if ($s.PowerLineStatus -eq 'Online') { 'an' } else { 'aus' })"
	if ($jetzt -ne $vorher) { Add-Content -LiteralPath $strom -Encoding UTF8 -Value "$(Get-Date -Format 'HH:mm:ss') | $jetzt, Akku $([int]($s.BatteryLifePercent * 100)) %"; $vorher = $jetzt }
}
$ende = Get-Date
$rueckgabe = $p.ExitCode
Start-Sleep -Seconds 2
if ($messung -and -not $messung.HasExited) { $messung.Kill() }

# --- Normal beendet? Dann ist hier Schluss.
$spieltext = Join-Path $ordner 'spiel.txt'
if ((Get-Content -LiteralPath $spieltext -Encoding UTF8 -Tail 1) -match 'Ende: normal beendet') { exit }

# --- Absturz. Windows braucht einen Moment, bis seine Meldungen da sind.
Copy-Item -LiteralPath (Join-Path $daten 'logs\godot.log') -Destination (Join-Path $ordner 'godot.log')
Start-Sleep -Seconds 20
function Titel($t) { "`r`n=== $t ===" }
function Zeige($e) { "{0:dd.MM. HH:mm:ss} | {1} {2} | {3} {4}" -f $e.TimeCreated, $e.ProviderName, $e.Id, ("$($e.Message)" -replace '\s+', ' '), $(if (-not $e.Message) { ($e.Properties | ForEach-Object Value | Select-Object -First 16) -join ' ' }) }
$bericht = @(
	"Absturzbericht Göttingen 1926"
	"Start $($beginn.ToString('dd.MM.yyyy HH:mm:ss')), Ende $($ende.ToString('HH:mm:ss')), gespielt $([int]($ende - $beginn).TotalMinutes) Minuten, Rückgabewert $rueckgabe"
	"Aufruf: $aufruf"
	(Get-CimInstance Win32_VideoController | ForEach-Object { "$($_.Name), Treiber $($_.DriverVersion)" })
	Titel 'Spiel, letzte 90 Zeilen (alles in spiel.txt)'
	Get-Content -LiteralPath $spieltext -Encoding UTF8 -TotalCount 4
	Get-Content -LiteralPath $spieltext -Encoding UTF8 -Tail 90
	Titel 'Netzteil und Akku'
	Get-Content -LiteralPath $strom -Encoding UTF8
	Titel 'Grafikkarte, letzte 90 Sekunden (alles in grafikkarte.csv)'
	Get-Content -LiteralPath $karte -TotalCount 1
	Get-Content -LiteralPath $karte -Tail 90
	Titel 'Windows: Grafiktreiber, Hardware und Strom seit dem Start'
	Get-WinEvent -FilterHashtable @{ LogName = 'System'; StartTime = $beginn } | Where-Object { $_.ProviderName -match 'nvlddmkm|amdkmdag|amdwddmg|igfx|^Display$|WHEA|Kernel-Power|dxgkrnl' } | ForEach-Object { Zeige $_ }
	Titel 'Windows: Abstürze seit dem Start'
	Get-WinEvent -FilterHashtable @{ LogName = 'Application'; StartTime = $beginn; ProviderName = 'Application Error', 'Windows Error Reporting' } | Where-Object { $_.Message -match 'godot|LiveKernelEvent' } | ForEach-Object { Zeige $_ }
	Titel 'Godot (godot.log)'
	Get-Content -LiteralPath (Join-Path $ordner 'godot.log') -Encoding UTF8 -TotalCount 200
)
$bericht | Set-Content -LiteralPath (Join-Path $ordner 'bericht.txt') -Encoding UTF8
