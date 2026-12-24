#!/usr/bin/env bash
# Bringt fertige Arbeit ohne Nachfrage nach main. Kommt sie einer anderen laufenden Arbeit in die Quere, wird sie nur hochgeladen und wartet.
#   bash werkzeuge/uebernehmen.sh schauen               zeigt nur, ob etwas im Weg ist
#   bash werkzeuge/uebernehmen.sh "Titel" text.md       hochladen, Pull Request öffnen, Prüfungen abwarten, übernehmen (rund 2 Minuten)
#   bash werkzeuge/uebernehmen.sh nachholen             wartende Pull Requests übernehmen, deren Weg jetzt frei ist
# Ende 0 = erledigt, 3 = wartet auf eine andere Arbeit, 1 = Fehler. Vorher selbst prüfen (pruefen.sh) und alles committen.
set -u; cd "$(git rev-parse --show-toplevel)" || exit 1
TAGE=3   # so lange gilt ein fremder Stand als laufende Arbeit
git fetch -q --prune origin || { echo "FEHLER: GitHub ist nicht erreichbar."; exit 1; }
FERTIG="$(gh pr list --state merged --limit 60 --json headRefOid --jq '.[].headRefOid')" || { echo "FEHLER: gh ist nicht angemeldet."; exit 1; }
WARTEND="$(gh pr list --state open --label wartet --json headRefName --jq '.[].headRefName')"

# Texte lassen sich leicht zusammenführen. Alles, was die Werkstatt baut, zählt als ein Stück: Zwei Umbauten der Karte überschreiben sich gegenseitig.
bereich(){ grep -vE '\.md$' | sed -E 's#^karte/(stadt|werkstatt|innen|umland)/.*#Kartenbau (stadt, werkstatt, innen, umland)#' | sort -u; }
geaendert(){ git diff --name-only "$(git merge-base origin/main "$1")" "$1"; }
erledigt(){ git merge-base --is-ancestor "$1" origin/main && return 0; local h; for h in $FERTIG; do git merge-base --is-ancestor "$1" "$h" 2>/dev/null && return 0; done; return 1; }
frisch(){ [ $(( $(date +%s) - $(git log -1 --format=%ct "$1") )) -lt $((TAGE * 86400)) ]; }

# im_weg <Stand> <Branch>: nennt jede andere laufende Arbeit, die dieselben Stellen anfasst
im_weg(){ local meins o b k d g gesehen=" $2 "; meins="$(geaendert "$1" | bereich)"
  while read -r o; do
    b="$(git -C "$o" branch --show-current)"; k="$(git -C "$o" rev-parse HEAD)"; [ "$b" = "$2" ] && continue; gesehen="$gesehen$b "
    d="$(git -C "$o" -c core.quotepath=off status --porcelain -uall | cut -c4- | while read -r f; do find "$o/$f" -mtime -$TAGE 2>/dev/null | grep -q . && echo "$f"; done)"
    if [ "$b" != main ] && ! erledigt "$k" && frisch "$k" && ! grep -qx -- "$b" <<<"$WARTEND"; then d="$d"$'\n'"$(geaendert "$k")"; fi
    g="$(comm -12 <(echo "$meins") <(echo "$d" | bereich) | grep . | head -5 | paste -sd, -)"
    [ -n "$g" ] && echo "Ordner $(basename "$o"), Branch ${b:-ohne}: $g"
  done < <(git worktree list --porcelain | sed -n 's/^worktree //p')
  for b in $(git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin); do
    case "$b" in main|HEAD) continue;; esac; case "$gesehen" in *" $b "*) continue;; esac
    grep -qx -- "$b" <<<"$WARTEND" && continue; erledigt "origin/$b" && continue; frisch "origin/$b" || continue
    g="$(comm -12 <(echo "$meins") <(geaendert "origin/$b" | bereich) | grep . | head -5 | paste -sd, -)"
    [ -n "$g" ] && echo "Branch $b von $(git log -1 --format=%an "origin/$b"): $g"
  done; }

# Wartet auf beide Prüfungen. Sie zählen hier selbst, weil GitHub Joshua als Besitzer auch ohne sie übernehmen ließe.
pruefungen(){ local i s; for i in $(seq 150); do
    s="$(gh api "repos/{owner}/{repo}/commits/$1/check-runs" --jq '[.check_runs[]|select(.name=="Regeln" or .name=="Spiel startet")|.conclusion // "offen"]|sort|join(" ")')"
    case "$s" in "success success") return 0;; *failure*|*cancelled*|*timed_out*) echo "FEHLER: Prüfung auf GitHub ist rot ($s)."; return 1;; esac
    [ "$i" = 15 ] && [ -z "$s" ] && { echo "FEHLER: Prüfung startet nicht, meist ein Konflikt mit main."; return 1; }; sleep 8; done
  echo "FEHLER: Prüfung ist nach 20 Minuten nicht fertig."; return 1; }

# Den Ordner mit main nur nachziehen, wenn dort nichts offen ist und kein Spiel läuft, sonst stört es eine andere Sitzung
hauptordner(){ local o v; o="$(git worktree list --porcelain | awk '/^worktree /{p=substr($0,10)} /^branch refs\/heads\/main$/{print p}')"; [ -n "$o" ] || return 0
  if [ -n "$(git -C "$o" status --porcelain)" ] || (tasklist 2>/dev/null || ps -A) | grep -qi godot; then echo "Ordner $(basename "$o") nicht nachgezogen, dort ist etwas offen oder es läuft gerade Godot. Später: git pull und einmal Godot --import."; return 0; fi
  git fetch -q origin; v="$(git -C "$o" rev-parse HEAD)"; git -C "$o" merge -q --ff-only origin/main || return 0; echo "Ordner $(basename "$o") ist auf dem neuen Stand."
  git diff --quiet "$v" origin/main -- karte figuren || ( . werkzeuge/godot_finden.sh; "$GODOT" --headless --path "$o" --import >/dev/null 2>&1 ); }

# uebernehmen <Nummer> <Commit> <Branch>
uebernehmen(){ pruefungen "$2" || return 1; gh pr merge "$1" --squash --match-head-commit "$2" 2>&1 | grep -v '^$'
  [ "$(gh pr view "$1" --json state --jq .state)" = MERGED ] || { echo "FEHLER: Pull Request $1 wurde nicht übernommen."; return 1; }
  FERTIG="$FERTIG $2"; git push -q origin --delete "$3" 2>/dev/null; echo "ÜBERNOMMEN: Pull Request $1 ($3) ist in main."; }

nachholen(){ local n b w s; while read -r n b; do [ -n "$n" ] || continue; git fetch -q --prune origin
    w="$(im_weg "origin/$b" "$b")"; [ -n "$w" ] && { echo "WARTET WEITER: Pull Request $n ($b)"; echo "$w"; continue; }
    if ! git merge-base --is-ancestor origin/main "origin/$b"; then
      if [ -n "$(comm -12 <(geaendert "origin/$b" | bereich) <(git diff --name-only "$(git merge-base origin/main "origin/$b")" origin/main | bereich))" ] || ! gh pr update-branch "$n" >/dev/null 2>&1; then
        echo "VON HAND: Pull Request $n ($b): Weg ist frei, aber main hat dieselben Stellen geändert. Branch holen, main hineinholen, bei der Karte neu bauen, prüfen, dann dieses Skript."; continue; fi
      git fetch -q origin; fi
    s="$(git rev-parse "origin/$b")"; uebernehmen "$n" "$s" "$b"
  done < <(gh pr list --state open --label wartet --author @me --json number,headRefName --jq 'sort_by(.number)[]|"\(.number) \(.headRefName)"'); }

if [ "${1:-}" = nachholen ]; then nachholen; hauptordner; exit 0; fi
B="$(git branch --show-current)"; case "$B" in ''|main) echo "FEHLER: erst einen eigenen Branch anlegen."; exit 1;; esac
W="$(im_weg HEAD "$B")"
if [ "${1:-}" = schauen ]; then [ -z "$W" ] && echo "FREI: nichts im Weg." || { echo "IM WEG:"; echo "$W"; }; [ -n "$WARTEND" ] && echo "Es warten noch: $(paste -sd' ' - <<<"$WARTEND")"; exit 0; fi
[ -z "$(git status --porcelain)" ] || { echo "FEHLER: erst alles committen."; git status --short | head -5; exit 1; }
git merge-base --is-ancestor origin/main HEAD || { echo "FEHLER: main ist weiter. Erst git merge origin/main, neu prüfen, dann noch einmal."; exit 1; }
git push -q -u origin "$B" || exit 1
N="$(gh pr list --state open --head "$B" --json number --jq '.[0].number // empty')"
if [ -z "$N" ]; then [ $# = 2 ] && [ -f "$2" ] || { echo 'FEHLER: Es fehlt noch: "Titel" text.md'; exit 1; }
  gh pr create --base main --head "$B" --title "$1" --body-file "$2" || exit 1; N="$(gh pr list --state open --head "$B" --json number --jq '.[0].number')"; fi
if [ -n "$W" ]; then gh label create wartet --color FBCA04 --description "Fertig, wartet auf eine andere laufende Arbeit" >/dev/null 2>&1
  gh pr edit "$N" --add-label wartet >/dev/null || { echo "FEHLER: Label wartet fehlt am Pull Request $N."; exit 1; }; gh pr comment "$N" --body "Fertig und geprüft, wartet auf:
$W

Wer damit fertig ist: \`bash werkzeuge/uebernehmen.sh nachholen\`" >/dev/null
  echo "WARTET: Pull Request $N ist hochgeladen, aber noch nicht in main. Im Weg:"; echo "$W"; echo "Jetzt der anderen Sitzung Bescheid geben (CLAUDE.md, Schritt 6)."; exit 3; fi
uebernehmen "$N" "$(git rev-parse HEAD)" "$B" || exit 1
WARTEND="$(gh pr list --state open --label wartet --json headRefName --jq '.[].headRefName')"; [ -n "$WARTEND" ] && nachholen
hauptordner; exit 0
