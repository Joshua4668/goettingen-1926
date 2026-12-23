# Setzt GODOT auf eine Godot-4.8-Programmdatei. Vorgabe über die Umgebungsvariable GODOT.
if [ -z "${GODOT:-}" ]; then
  for g in godot4.8 godot4 godot "$PWD"/../Goettingen-1926_Godot/Godot_v4.8*console.exe "$PWD"/../Godot*/Godot_v4.8*console.exe "$HOME"/Projects/*/Godot_v4.8*console.exe "$HOME"/Downloads/Godot_v4.8*console.exe "$HOME"/Downloads/*/Godot_v4.8*console.exe /Applications/Godot.app/Contents/MacOS/Godot; do
    p="$(command -v "$g" 2>/dev/null || true)"; [ -z "$p" ] && [ -x "$g" ] && p="$g"
    [ -n "$p" ] && "$p" --version 2>/dev/null | grep -q '^4\.8' && GODOT="$p" && break
  done
fi
[ -n "${GODOT:-}" ] || { echo "Godot 4.8 nicht gefunden. Pfad angeben: GODOT=/pfad/zu/godot bash $0"; exit 2; }
