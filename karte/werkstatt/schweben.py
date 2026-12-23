"""Sucht in der fertigen Karte Bauteile, die frei in der Luft hängen: Jedes Bauteil muss an einer Wand, einem Dach, dem Boden oder
einem anderen Bauteil anliegen, das selbst Halt hat. Dazu: Boden und Hauswände ohne Verbindung zueinander.
Aufruf: python schweben.py [karte/stadt] , braucht numpy und scipy.
Mit "probe" dahinter: Selbsttest, hebt zufällige Bauteile an und zählt, wie viele davon auffallen."""
import collections, json, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

# Hängt mit Absicht in der Luft: Rauch, Vögel, Seile zwischen zwei Masten oder Häusern
FREI = {'rauch', 'dampf', 'wirbel', 'vogel', 'draht', 'leine', 'girlande', 'waesche', 'laubhaufen', 'balken_saum'}
LANG = {'balken', 'stein', 'schnitz', 'first', 'rinne', 'rohr'}
SPIEL = .12      # so viel Abstand darf sein (Meter)
RASTER = .30     # Abstand der Tastpunkte auf den Flächen
_FELD = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: '<u1'}


def netze(pfad):
    """Alle Dreiecke einer .glb-Datei je Knoten: {name: (n,3,3)}"""
    b = Path(pfad).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); roh = b[28 + n:]
    def feld(i, breit):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(roh, _FELD[a['componentType']], a['count'] * breit, o).reshape(-1, breit)
    aus = {}
    for k in j['nodes']:
        if 'mesh' not in k: continue
        for p in j['meshes'][k['mesh']]['primitives']:
            P = feld(p['attributes']['POSITION'], 3).astype(np.float64)
            P = P[feld(p['indices'], 1).ravel()] if 'indices' in p else P
            aus.setdefault(k['name'], []).append(P.reshape(-1, 3, 3))
    return {k: np.concatenate(v) for k, v in aus.items()}


def punkte(D, h=RASTER):
    """Tastpunkte auf Dreiecken, höchstens h auseinander"""
    if not len(D): return np.zeros((0, 3))
    L = np.linalg.norm(D - np.roll(D, 1, 1), axis=2).max(1); n = np.clip(np.ceil(L / h), 1, 60).astype(int); aus = []
    for m in np.unique(n):
        i, k = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); g = i + k <= m; w = np.c_[i[g], k[g], m - i[g] - k[g]] / m
        aus.append(np.einsum('wk,dkx->dwx', w, D[n == m]).reshape(-1, 3))
    return np.concatenate(aus)


def duenn(P, h):
    """Nur einen Punkt je Würfel mit Kantenlänge h behalten"""
    q = np.floor((P - P.min(0)) / h).astype(np.int64); n = q.max(0) + 1; _, i = np.unique((q[:, 0] * n[1] + q[:, 1]) * n[2] + q[:, 2], return_index=True); return P[i]


def bauteile(ordner):
    """Grobe Tastpunkte je Bauteil, alle Werkstoffe zusammen"""
    T = collections.defaultdict(list)
    for p in (Path(ordner) / 'module.glb', Path(ordner).parent / 'innen' / 'module.glb'):   # innen: Fenster und Türen begehbarer Häuser
        for name, D in (netze(p) if p.exists() else {}).items(): T[name.rsplit('_', 1)[0]].append(D)
    aus = {}
    for t, D in T.items():
        aus[t] = duenn(punkte(np.concatenate(D), .25), .12)
    return aus


def kachel(arg):
    ordner, k, nachbarn, T, probe = arg; fest = []; B = np.fromfile(Path(ordner) / 'kacheln' / f"{k['n']}.bin", '<f4').reshape(-1, 16).astype(float)
    if not len(B): return 0, []
    # Bauteile und Wände ragen über den Rand ihrer Kachel hinaus, also alles mitnehmen, was in deren Reichweite liegt
    x0, z0 = B[:, [3, 11]].min(0) - 3; x1, z1 = B[:, [3, 11]].max(0) + 3
    for n in nachbarn:
        for name, D in netze(Path(ordner) / 'kacheln' / f'{n}.glb').items():
            if 'kollision' in name.lower() or name.endswith('-colonly') or name.endswith('_col'): continue
            lo, hi = D.min(1), D.max(1); fest.append(punkte(D[(hi[:, 0] > x0) & (lo[:, 0] < x1) & (hi[:, 2] > z0) & (lo[:, 2] < z1)]))
    P = np.concatenate(fest); P = P[(P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 2] > z0) & (P[:, 2] < z1)]; P = duenn(P, .1); baum = cKDTree(P, balanced_tree=False)
    i = 0; offen = []; halt = []; zahl = 0; nah = SPIEL + RASTER * .6; zufall = np.random.default_rng(int(abs(k['x'] * 7 + k['z'])) + 1); gehoben = 0
    for e in k['m']:
        typ, n = e[0], int(e[1]); M = B[i:i + n, :12].reshape(-1, 3, 4).copy(); i += n
        if typ not in T or not n: continue
        G = T[typ]; hoch = np.zeros(n, bool)
        if typ in LANG:   # wird stark gestreckt, dort feiner tasten
            s = np.linspace(0, 1, 9); lo, hi = G.min(0), G.max(0); G = np.concatenate([np.c_[lo[0] + (hi[0] - lo[0]) * s, np.full(9, (lo[1] + hi[1]) / 2), np.full(9, (lo[2] + hi[2]) / 2)], G])
        if probe and typ not in FREI: hoch = zufall.random(n) < .002; M[hoch, 1, 3] += 40; gehoben += int(hoch.sum())
        zahl += n; wenig = G[np.unique(np.linspace(0, len(G) - 1, 40).astype(int))]
        W = np.einsum('nij,pj->npi', M[:, :, :3], wenig) + M[:, None, :, 3]; fest_ = (baum.query(W.reshape(-1, 3), distance_upper_bound=nah)[0].reshape(n, -1).min(1) < nah) | (typ in FREI)
        for j in range(n): (halt if fest_[j] else offen).append((typ, M[j], G))
    voll = lambda o: o[2] @ o[1][:, :3].T + o[1][:, 3]; rest = []
    for o in offen:   # schnelle Probe nicht bestanden: alle Tastpunkte nehmen
        W = voll(o); ab = baum.query(W, distance_upper_bound=1.5)[0].min()
        if ab < nah: halt.append(o)
        else: rest.append((o[0], W, o[1][:, 3], ab))
    # Was an einem gehaltenen Bauteil anliegt, hat selbst Halt (Fensterladen am Fenster, Krone am Stamm)
    if rest and halt:
        O = np.array([h[1][:, 3] for h in halt]); r_ = np.array([np.abs(h[2]).max() * np.linalg.norm(h[1][:, :3], axis=0).max() for h in halt]) + 1; R = cKDTree(np.concatenate([o[1] for o in rest])); d = R.query(O)[0]
        halt = [voll(halt[j]) for j in np.flatnonzero(d < r_ + 2)]
    while rest and halt:
        H = cKDTree(np.concatenate(halt)); gut = [H.query(o[1], distance_upper_bound=.5)[0].min() < SPIEL + .16 for o in rest]
        if not any(gut): break
        halt = [o[1] for o, g in zip(rest, gut) if g]; rest = [o for o, g in zip(rest, gut) if not g]
    if rest and not probe:   # Ladung auf einem Wagen, der zur Nachbarkachel gehört
        plan = {q['n']: q['m'] for q in json.loads((Path(ordner) / 'stadt.json').read_text(encoding='utf-8'))['kacheln']}; O = np.array([o[2] for o in rest]); H = []
        for n in nachbarn:
            C = np.fromfile(Path(ordner) / 'kacheln' / f'{n}.bin', '<f4').reshape(-1, 16).astype(float); j = 0
            for e in plan[n]:
                Q = C[j:j + int(e[1])]; j += int(e[1])
                if n != k['n'] and e[0] in T and len(Q): H += [T[e[0]] @ q[:12].reshape(3, 4)[:, :3].T + q[[3, 7, 11]] for q in Q if np.linalg.norm(O - q[[3, 7, 11]], axis=1).min() < 6]
        if H: H = cKDTree(np.concatenate(H)); rest = [o for o in rest if H.query(o[1])[0].min() >= SPIEL + .16]
    return (gehoben if probe else zahl), [(t, *np.round(o, 1).tolist(), round(min(float(a), 9.), 2)) for t, _, o, a in rest]


def main():
    probe = 'probe' in sys.argv; w = [a for a in sys.argv[1:] if a != 'probe']; ordner = w[0] if w else 'karte/stadt'; T = bauteile(ordner)
    K = json.loads((Path(ordner) / 'stadt.json').read_text(encoding='utf-8'))['kacheln']
    A = [(ordner, k, [q['n'] for q in K if abs(q['x'] - k['x']) < 81 and abs(q['z'] - k['z']) < 81], T, probe) for k in K]
    with ProcessPoolExecutor(8) as ex: E = list(ex.map(kachel, A, chunksize=4))
    alle = [o for _, a in E for o in a]
    if probe: print(f'Selbsttest: {sum(z for z, _ in E)} Bauteile 40 m angehoben, {sum(a[4] > 1.4 for a in alle)} davon gefunden'); return
    print(f'{sum(z for z, _ in E)} Bauteile geprüft, {len(alle)} hängen frei:', dict(collections.Counter(a[0] for a in alle).most_common()))
    Path('schweben.json').write_text(json.dumps(alle)); gezeigt = collections.Counter()
    for a in sorted(alle, key=lambda a: -a[4]):
        gezeigt[a[0]] += 1
        if gezeigt[a[0]] <= 4: print(f'  {a[0]:16} bei {a[1]:7.1f} {a[2]:6.1f} {a[3]:7.1f}  Abstand {a[4]}')
    sys.exit(bool(alle))


if __name__ == '__main__': main()
