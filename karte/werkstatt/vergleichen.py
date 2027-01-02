"""Vergleicht einen Neubau mit karte/stadt und übernimmt nur, was sich wirklich geändert hat. Aufruf über bauen.sh.

Byte für Byte geht nicht: Je nach Rechner weichen Zahlen in der letzten Stelle ab, und ebene Flächen werden
anders in Dreiecke geteilt. Gleich heißt hier: dieselben Netze mit gleich vielen Dreiecken und gleicher Fläche,
zu jedem Eckpunkt (Lage, Normale, UV, Farbe) ein Gegenstück, und dieselben Bauteile an derselben Stelle.
Mit BASIS=ordner (der Ordner gen eines Baus OHNE die Änderung, auf demselben Rechner) bleibt außerdem alles unangetastet, was der
Neubau genauso baut wie dieser. So bringt ein anderer Rechner nicht hunderte Zimmer mit, in denen nur ein Bild anders hängt.
Einzelne Punkte ohne Gegenstück sind erlaubt, wenn sie in beiden Netzen mitten auf derselben Fläche liegen, mit
denselben Merkmalen: Dann liegt nur eine Diagonale anders. Im Zweifel gilt eine Datei als geändert.
"""
import json, os, shutil, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

TOL = 2e-3  # Meter, bei Normalen, UV und Farben dieselbe Zahl ohne Einheit
TOL_FLAECHE = 0.05  # für Punkte mitten auf einer Fläche mehr, weil der Verzug (verzug.py) Wände leicht wölbt
TYP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
ZAHL = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)


def netze(pfad):
    """GLB lesen: {(Netz, Material): (Eckpunkte mit allen Merkmalen, Dreiecke)}"""
    roh = pfad.read_bytes(); n = struct.unpack('<I', roh[12:16])[0]; j = json.loads(roh[20:20 + n]); daten = roh[28 + n:]

    def feld(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(TYP[a['componentType']]); k = ZAHL[a['type']]
        ab = v.get('byteOffset', 0) + a.get('byteOffset', 0); schritt = v.get('byteStride', t.itemsize * k)
        w = np.ndarray((a['count'], k), t, daten, ab, (schritt, t.itemsize))
        return w / np.iinfo(t).max if a.get('normalized') else w

    aus = {}
    for knoten in j['nodes']:
        if 'mesh' not in knoten: continue
        if knoten.keys() & {'matrix', 'translation', 'rotation', 'scale'}: sys.exit(f"{pfad.name}: {knoten['name']} ist verschoben, das kann der Vergleich nicht")
        for p in j['meshes'][knoten['mesh']]['primitives']:
            m = j['materials'][p['material']]['name'] if 'material' in p else ''
            merkmale = ['POSITION'] + sorted(k for k in p['attributes'] if k != 'POSITION')
            aus[knoten['name'], m] = (np.hstack([feld(p['attributes'][k]).astype(float) for k in merkmale]), feld(p['indices']).reshape(-1, 3).astype(int))
    return aus


def flaeche(ecken, dreiecke):
    p = ecken[:, :3][dreiecke]
    return np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum() / 2


def ist_ecke(p, d, i):
    """Ecke einer Fläche? Mitten auf einer Fläche ergeben die Winkel rundherum 360 Grad, mitten auf einer Kante 180."""
    r, s = np.where(d == i); a, b, c = (p[d[r, (s + k) % 3], :3] for k in range(3)); u, v = b - a, c - a
    w = np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v), axis=1), (u * v).sum(1))).sum()
    return min(abs(w - 180), abs(w - 360)) > 5


def abweichung(e, d, f, g):
    """Größter Abstand der Punkte des Netzes (e, d) vom Netz (f, g), in Lage und Merkmalen. 0 gilt als gleich."""
    w = cKDTree(f).query(e)[0]; fremd = np.where(w > TOL)[0]
    if not len(fremd): return 0.0
    if len(fremd) > 50 or cKDTree(f[:, :3]).query(e[fremd, :3])[0].min() <= TOL: return w.max()  # gleiche Lage, andere Merkmale
    if any(ist_ecke(e, d, i) for i in fremd): return w.max()
    a, b, c = (f[g[:, i]] for i in range(3)); u, v = (b - a)[:, :3], (c - a)[:, :3]; schlimmste = 0.0
    uu, uv, vv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1); det = uu * vv - uv * uv; ok = det > 1e-12
    for p in e[fremd]:
        r = p[:3] - a[ok, :3]; du, dv = (r * u[ok]).sum(1), (r * v[ok]).sum(1)
        s, t = (vv[ok] * du - uv[ok] * dv) / det[ok], (uu[ok] * dv - uv[ok] * du) / det[ok]; drin = (s > -.02) & (t > -.02) & (s + t < 1.02)
        if not drin.any(): return w.max()
        s, t = s[drin, None], t[drin, None]; q = a[ok][drin] * (1 - s - t) + b[ok][drin] * s + c[ok][drin] * t
        schlimmste = max(schlimmste, np.abs(q - p).max(1).min())
    return w.max() if schlimmste > TOL_FLAECHE else 0.0


def glb(neu, alt):
    a, b = netze(neu), netze(alt); aus = []
    for k in sorted(set(a) | set(b)):
        name = k[0] if k[1] in ('', k[0]) else f'{k[0]}/{k[1]}'
        if k not in a or k not in b: aus.append(f"{name} {'neu' if k in a else 'entfällt'}"); continue
        (e, d), (f, g) = a[k], b[k]
        if len(d) != len(g): aus.append(f'{name} {len(g)} -> {len(d)} Dreiecke'); continue
        if e.shape[1] != f.shape[1]: aus.append(f'{name} andere Merkmale'); continue
        x, y = flaeche(e, d), flaeche(f, g)
        if abs(x - y) > max(1e-2, 1e-4 * y): aus.append(f'{name} Fläche {y:.2f} -> {x:.2f} m²'); continue
        w = max(abweichung(e, d, f, g), abweichung(f, g, e, d))
        if w > TOL: aus.append(f'{name} Eckpunkte oder Merkmale bis {w:.4f} anders')
    return aus


def teile(neu, alt, liste_neu, liste_alt):
    if liste_neu != liste_alt:
        a, b = dict(liste_neu), dict(liste_alt)
        return [f'{t} {b.get(t, 0)} -> {a.get(t, 0)}' for t in sorted(set(a) | set(b)) if a.get(t) != b.get(t)] or ['andere Reihenfolge']
    a, b = (np.fromfile(p, np.float32).reshape(-1, 16) for p in (neu, alt))
    w = np.abs(a - b).max(1) if len(a) else np.zeros(1); typ = [t for t, n in liste_neu for _ in range(n)]
    return [f'{typ[w.argmax()]} und {(w > TOL).sum() - 1} weitere bis {w.max():.4f} verschoben'] if w.max() > TOL else []


def daecher(neu, alt):
    """Feste Dächer, Aufbau siehe geo_in/dachfest.py: je Kachel gleich viele Dreiecke und gleiche Fläche"""
    def lesen(p):
        roh = p.read_bytes(); n = struct.unpack('<i', roh[4:8])[0]; o = 8 + 16 * n; aus = {}
        for kx, ky, ne, nd in np.frombuffer(roh, '<i4', 4 * n, 8).reshape(-1, 4).tolist():
            e = np.frombuffer(roh, '<f4', 3 * ne, o).reshape(-1, 3).astype(float); d = np.frombuffer(roh, '<u2', 3 * nd, o + 12 * ne).reshape(-1, 3).astype(int)
            o += -(-(12 * ne + 6 * nd) // 4) * 4; aus[f'k_{kx}_{ky}'] = (nd, flaeche(e, d))
        return aus
    a, b = lesen(neu), lesen(alt)
    return [f'Dächer {k}' for k in sorted(set(a) | set(b)) if k not in a or k not in b or a[k][0] != b[k][0] or abs(a[k][1] - b[k][1]) > .5]


def gleich(a, b):
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(gleich(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(gleich, a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return abs(a - b) <= TOL
    return a == b


def main():
    gen, stadt, was = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; probe = 'probe' in sys.argv[4:]
    paare = []; lesen = lambda p: json.loads(p.read_text(encoding='utf-8'))
    if was != 'kacheln': paare += [(gen / f'stadt_{n}.glb', stadt / f'{n}.glb') for n in ('module', 'markt')]
    paare += [(gen / 'innen_module.glb', stadt.parent / 'innen' / 'module.glb')]
    if was != 'module':
        aus = gen / 'stadt_out'; paare += [(aus / n, stadt / n) for n in ('stadt.json', 'wege.json', 'daecher.bin')]
        paare += [(p, stadt / 'kacheln' / p.name) for p in sorted((aus / 'kacheln').iterdir())]
        paare += [(p, stadt.parent / 'umland' / p.name) for p in sorted((gen / 'umland_out').iterdir())]
        plan = [{k['n']: k['m'] for k in lesen(p)['kacheln']} for p in (aus / 'stadt.json', stadt / 'stadt.json')]
        innen = stadt.parent / 'innen'; paare += [(p, innen / p.name) for p in sorted((aus / 'innen').iterdir())]   # begehbare Häuser
        paare += [(aus / 'gross' / n, innen / 'gross' / n) for n in ('orte.json', 'fenster.json')]   # große Gebäude: Lage, Türen und Fenster
        for i, p in enumerate((aus / 'innen' / 'haeuser.json', innen / 'haeuser.json')): plan[i].update({n: [[f'{t} in Raum {r}', k] for t, k, *r in h['m']] for n, h in lesen(p).items()} if p.exists() else {})
        for p in sorted(p for e in ('*.glb', '*.bin') for p in (stadt / 'kacheln').glob(e) if not (aus / 'kacheln' / p.name).exists()):
            print(f'  {p.name}: gibt es im Neubau nicht mehr, bitte von Hand löschen')
        for p in sorted(p for e in ('D*.glb', 'D*.bin') for p in innen.glob(e) if not (aus / 'innen' / p.name).exists()): print(f'  innen/{p.name}: Haus ist nicht mehr begehbar, bitte von Hand löschen')
    bytegleich = gerundet = 0; anders = []; basis = os.environ.get('BASIS')
    for neu, alt in paare:
        if basis and alt.exists() and (b := Path(basis) / neu.relative_to(gen)).exists() and b.read_bytes() == neu.read_bytes(): bytegleich += 1; continue
        if not alt.exists(): anders.append((neu, alt, ['neu'])); continue
        if neu.read_bytes() == alt.read_bytes(): bytegleich += 1; continue
        if neu.suffix == '.glb': b = glb(neu, alt)
        elif neu.name == 'daecher.bin': b = daecher(neu, alt)
        elif neu.suffix == '.bin': b = teile(neu, alt, plan[0][neu.stem], plan[1].get(neu.stem, []))
        else: b = [] if gleich(lesen(neu), lesen(alt)) else ['Inhalt geändert']
        if b: anders.append((neu, alt, b))
        else: gerundet += 1
    for neu, alt, b in anders:
        print(f"  {alt.name}: {'; '.join(b[:4])}{f' und {len(b) - 4} weitere' if len(b) > 4 else ''}")
        if not probe: shutil.copyfile(neu, alt)
    print(f"{len(paare)} Dateien: {bytegleich} gleich, {gerundet} nur Rundung, {len(anders)} geändert{'' if probe or not anders else ' und übernommen'}")


main()
