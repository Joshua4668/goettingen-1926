# Prüft die fertigen Innenräume auf zwei Fehler, die man auf Bildern leicht übersieht:
#   blinken: zwei Flächen mit gleicher Blickrichtung liegen näher als 3 mm hintereinander und überdecken sich (die Grafikkarte wechselt zwischen beiden hin und her)
#   loch:    man steht auf fester Kollision, sieht dort aber keinen Boden
# Aufruf: ~/.cache/goettingen-1926/venv/Scripts/python.exe karte/werkstatt/gross/flaechen.py [name ...]    Maße in Metern des Hauses: a, b, z
import sys, os, json, struct, collections
import numpy as np, shapely
from shapely.geometry import Polygon
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross'); NAH, MIN = .003, .004
TYP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
def lesen(f):
    r = open(f, 'rb').read(); n = struct.unpack('<I', r[12:16])[0]; j = json.loads(r[20:20 + n]); B = r[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(TYP[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize))
    for d in j['nodes']:
        if 'mesh' not in d or d['name'].startswith('tuer_'): continue
        for p in j['meshes'][d['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION'])[acc(p['indices']).ravel()].astype(float).reshape(-1, 3, 3)
            yield d['name'], j['materials'][p['material']]['name'] if 'material' in p else '', np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)
def pruefen(n):
    T, M, K = [], [], []
    for name, mat, P in lesen(f'{Z}/{n}.glb'):
        if 'kollision' in name: K.append(P)
        else: T.append(P); M += [(name, mat)] * len(P)
    T, K = np.concatenate(T), np.concatenate(K); nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fl = np.linalg.norm(nn, axis=1); g = fl > 2e-5; T, nn, fl = T[g], nn[g], fl[g]; M = [m for m, x in zip(M, g) if x]; nn /= fl[:, None]
    # ---- Blinken: Bäume über die Kästen, grob nach Blickrichtung getrennt
    fund = collections.defaultdict(lambda: [0., 9e9, np.full(3, 9e9), np.full(3, -9e9)])
    for ax in range(3):
        for vz in (1, -1):
            ix = np.where((np.abs(nn).argmax(1) == ax) & (nn[:, ax] * vz > 0))[0]
            if not len(ix): continue
            u, v = [q for q in range(3) if q != ax]; Q = T[ix][:, :, [u, v]]; poly = shapely.polygons(Q); baum = shapely.STRtree(poly); i, j = baum.query(poly, predicate='intersects'); k = i < j; i, j = i[k], j[k]
            a, b = ix[i], ix[j]; k = (nn[a] * nn[b]).sum(1) > .9999; i, j, a, b = i[k], j[k], a[k], b[k]; dist = np.abs(((T[b].mean(1) - T[a].mean(1)) * nn[a]).sum(1)); k = dist < NAH; i, j, a, b, dist = i[k], j[k], a[k], b[k], dist[k]
            s = shapely.intersection(poly[i], poly[j]); ar = shapely.area(s) / np.abs(nn[a, ax]); k = ar > MIN
            for x, y, d, f, p in zip(a[k], b[k], dist[k], ar[k], s[k]):
                e = fund[tuple(sorted((M[x], M[y])))]; e[0] += f; e[1] = min(e[1], d); c = np.concatenate([T[x], T[y]]); x0, y0, x1, y1 = p.bounds; lo, hi = np.zeros(3), np.zeros(3); lo[[u, v]] = x0, y0; hi[[u, v]] = x1, y1; lo[ax] = hi[ax] = T[x][:, ax].mean(); e[2] = np.minimum(e[2], lo); e[3] = np.maximum(e[3], hi)
                e.append((round(f, 3), *np.round((lo + hi) / 2, 2), 'abz'[ax]))
    for k, e in sorted(fund.items(), key=lambda q: -q[1][0]): print(f'{n} BLINKEN {e[0]:.2f} m2, Abstand ab {e[1] * 1000:.1f} mm: {k[0][0]}/{k[0][1]} + {k[1][0]}/{k[1][1]}, {len(e) - 4} Stellen, größte (m2, a, b, z, Blickachse):', *[tuple(map(lambda w: w if isinstance(w, str) else float(w), q)) for q in sorted(e[4:], reverse=True)[:4]])
    # ---- Löcher: Raster 6 cm auf begehbarer Kollision
    kn = np.cross(K[:, 1] - K[:, 0], K[:, 2] - K[:, 0]); kn /= np.maximum(np.linalg.norm(kn, axis=1), 1e-9)[:, None]; F = K[np.abs(kn[:, 2]) > .95]; V = T[nn[:, 2] > .3]; R = .06; P = []
    for t in F:
        x, y = (np.arange(np.ceil(t[:, q].min() / R), np.floor(t[:, q].max() / R) + 1) * R + .0137 for q in (0, 1)); X, Y = (q.ravel() for q in np.meshgrid(x, y)); d = shapely.contains_xy(Polygon(t[:, :2]), X, Y); X, Y = X[d], Y[d]
        m = np.linalg.lstsq(np.c_[t[:, :2], np.ones(3)], t[:, 2], rcond=None)[0]; P.append(np.c_[X, Y, m[0] * X + m[1] * Y + m[2]])
    P = np.concatenate(P); gut = np.zeros(len(P), bool); poly = shapely.polygons(V[:, :, :2]); i, j = shapely.STRtree(poly).query(shapely.points(P[:, :2]), predicate='dwithin', distance=.004); t = V[j]; nv = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); z = t[:, 0, 2] - ((P[i, :2] - t[:, 0, :2]) * nv[:, :2]).sum(1) / nv[:, 2]; np.logical_or.at(gut, i, np.abs(z - P[i, 2]) < .13)
    r = [Polygon(u['ring']).buffer(.45) for u in json.load(open(f'{Z}/{n}.json', encoding='utf8'))['umrisse']]; L = P[~gut]; L = L[np.any([shapely.contains_xy(q, L[:, 0], L[:, 1]) for q in r], 0)] if len(L) else L
    if len(L):   # nur auf und neben dem Laufweg und vor den Türen, sonst zählen die Klötze der Bänke und Altäre mit
        h = json.load(open(f'{Z}/{n}.json', encoding='utf8')); W = np.array(h['weg']); W = np.concatenate([np.linspace(p, q, max(2, int(np.linalg.norm(q - p) / .25) + 1)) for p, q in zip(W[:-1], W[1:])] + [np.c_[np.full(9, t['a']), np.linspace(t['b'] - 1, t['b'] + 3, 9), np.full(9, t['z'])] for t in h['tueren']])
        d, i = cKDTree(W * (1, 1, 3)).query(L * (1, 1, 3)); L = L[(d < 1.3) & (np.abs(W[i, 2] - L[:, 2]) < .3)]
    if len(L):   # zusammenhängende Flecken
        _, w = connected_components(cKDTree(L * (1, 1, .5)).sparse_distance_matrix(cKDTree(L * (1, 1, .5)), .1)); 
        for q in sorted(set(w), key=lambda q: -(w == q).sum()):
            l = L[w == q]
            if len(l) >= 4: print(f'{n} LOCH {len(l) * R * R:.2f} m2: a {l[:, 0].min():.2f} bis {l[:, 0].max():.2f}, b {l[:, 1].min():.2f} bis {l[:, 1].max():.2f}, z {l[:, 2].min():.2f} bis {l[:, 2].max():.2f}')
    print(n, 'geprüft', len(T), 'Dreiecke')
for n in sys.argv[1:] or sorted(json.load(open(f'{Z}/orte.json', encoding='utf8'))): pruefen(n)
