#!/bin/bash
# Startet das Spiel auf dem Mac per Doppelklick. Für Windows: "Spiel starten.bat" mit werkzeuge/spiel_starten.ps1, bitte beide gleich halten.
# Holt vorher den neuesten Stand von main, überschreibt dabei aber nie eigene Arbeit. Ohne Internet startet der vorhandene Stand.
# Alles steckt in einer Funktion, damit sich die Datei beim Holen selbst erneuern darf.
finde_godot() {
	local g p
	for g in "${GODOT:-}" godot4.8 godot4 godot /Applications/Godot*.app "$HOME"/Applications/Godot*.app "$HOME"/Downloads/Godot*.app "$HOME"/Downloads/*/Godot*.app "$HOME"/Desktop/Godot*.app "$PWD"/../Godot*.app; do
		[ -n "$g" ] || continue
		case "$g" in *.app) p="$g/Contents/MacOS/Godot";; *) p="$(command -v "$g" 2>/dev/null)";; esac
		[ -n "$p" ] && [ -x "$p" ] || continue
		case "$("$p" --version 2>/dev/null)" in 4.8*) echo "$p"; return 0;; esac
	done
	return 1
}
starten() {
	cd "$(dirname "$0")" || exit 1
	local ordner="$PWD" godot git="" zweig stand="" merker=".godot/spiel_starten.txt"
	printf 'Göttingen 1926\n\n'
	if ! godot="$(finde_godot)"; then
		echo "Godot 4.8 wurde nicht gefunden."; echo
		echo "1. Lade es hier: https://godotengine.org/download/macos (normale Version, ohne .NET)"
		echo "2. Ziehe Godot in den Ordner \"Programme\" und öffne es dort einmal von Hand."
		echo "3. Starte das Spiel noch einmal."
		exit 1
	fi

	# Ohne Xcode-Werkzeuge ist /usr/bin/git nur ein Platzhalter. GitHub Desktop bringt sein eigenes Git mit.
	for git in git "/Applications/GitHub Desktop.app/Contents/Resources/app/git/bin/git" ""; do
		[ "$git" = git ] && [ "$(command -v git)" = /usr/bin/git ] && ! xcode-select -p >/dev/null 2>&1 && continue
		[ -n "$git" ] && "$git" --version >/dev/null 2>&1 && break
	done
	if [ -z "$git" ]; then echo "Git fehlt, deshalb startet der Stand, der schon da ist. Git gibt es hier: https://git-scm.com/downloads"
	else
		export GIT_TERMINAL_PROMPT=0
		zweig="$("$git" branch --show-current 2>/dev/null)"
		if [ "$zweig" != main ]; then echo "Der Ordner steht auf dem Branch \"$zweig\", nicht auf main. Es startet dieser Stand, nichts wird geholt."
		elif [ -n "$("$git" status --porcelain 2>/dev/null)" ]; then echo "Im Ordner liegen eigene Änderungen. Es startet dieser Stand, nichts wird geholt."
		else
			echo "Hole den neuesten Stand ..."
			if ! "$git" fetch -q origin main 2>/dev/null; then echo "GitHub ist nicht erreichbar oder du bist nicht angemeldet. Es startet der Stand, der schon da ist."
			elif ! "$git" merge -q --ff-only FETCH_HEAD >/dev/null 2>&1; then echo "Der neue Stand passt nicht einfach auf deinen. Es startet der Stand, der schon da ist."; fi
		fi
		echo "Stand: $("$git" log -1 --format='%cd, %s' --date=format:'%d.%m.%Y %H:%M' 2>/dev/null)"
		[ -z "$("$git" status --porcelain 2>/dev/null)" ] && stand="$("$git" rev-parse HEAD 2>/dev/null)"
	fi

	# Neue Grafiken einlesen, nur wenn sich seit dem letzten Start etwas geändert hat
	if [ -z "$stand" ] || [ "$(cat "$merker" 2>/dev/null)" != "$stand" ]; then
		echo "Lese die Grafiken ein. Beim ersten Mal dauert das ein paar Minuten ..."
		if ! "$godot" --headless --path "$ordner" --import >/dev/null 2>&1; then echo "Beim Einlesen gab es einen Fehler, ich versuche das Spiel trotzdem zu starten."
		elif [ -n "$stand" ]; then echo "$stand" > "$merker"; fi
	fi
	echo "Das Spiel startet. Dieses Fenster kannst du danach schließen."
	nohup "$godot" --path "$ordner" >/dev/null 2>&1 &
	sleep 2; exit 0
}
starten "$@"; exit
