# Sucht Teile der Stadt (Wände der Kacheln und einzelne Bauteile), die man im Inneren eines großen Gebäudes sieht, obwohl dort Luft oder eine Innenwand sein müsste.
# Schickt von Standorten im Haus Strahlen in alle Richtungen, die Haustüren sind zu. Ausgabe je Teil: Strahlen, Tiefe vor der Innenwand, Ort in Hausmaßen a, b, z.
# Die Außenhülle des Hauses (Kachel h_<name>) zählt nicht mit, das Spiel blendet sie drinnen aus.
# Mit --aussen vergleicht es von draußen mit einem älteren Kachelordner und nennt Löcher in Wänden und Dächern. --stadt <Ordner> nimmt andere Kacheln als karte/stadt, z. B. aus einem Ausschnitt.
#   blender -b --factory-startup -P karte/werkstatt/gross/ragt_hinein.py -- <name> [--aussen <älterer Ordner stadt>]
import sys, os, json, math, random, struct, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); K = f'{R}/karte'; n, *mehr = sys.argv[sys.argv.index('--') + 1:]; T = mehr[mehr.index('--stadt') + 1] if '--stadt' in mehr else f'{K}/stadt'; DA = set(); AUSSEN = mehr[mehr.index('--aussen') + 1] if '--aussen' in mehr else None
src = open(f'{K}/werkstatt/geo_in/grosstuer.py', encoding='utf8').read(); i = src.index('def glb_dreiecke'); exec(src[i:src.index('def baeume_raus')])
h = json.load(open(f'{K}/innen/gross/{n}.json', encoding='utf8')); o = json.load(open(f'{K}/innen/gross/orte.json', encoding='utf8'))[n]
q0 = np.array([o['o'][0], -o['o'][2]]); a1 = np.array([o['e1'][0], -o['e1'][1]]); a2 = np.array([-a1[1], a1[0]]); zo = o['o'][1]
haus = lambda P: np.stack([(P[..., :2] - q0) @ a1, (P[..., :2] - q0) @ a2, P[..., 2] - zo], -1)
D = [(None, P) for m, P in glb_dreiecke(f'{K}/innen/gross/{n}.glb', ('kollision', 'strahl'))]
r = np.concatenate([P.reshape(-1, 3) for _, P in D]); lo, hi = r.min(0) - .1, r.max(0) + .1; modul = collections.defaultdict(list)
for m, P in glb_dreiecke(f'{K}/stadt/module.glb'): modul[m.rsplit('_', 1)[0]].append(P)
def nimm(name, P):
    P = haus(P); k = (P.max(1) > lo).all(1) & (P.min(1) < hi).all(1)
    if k.any(): D.append((name, P[k]))
def laden(T):
    for k in json.load(open(f'{T}/stadt.json', encoding='utf8'))['kacheln']:
        m = haus(np.array([k['x'], -k['z'], 0.]))[:2]
        if (m < lo[:2] - 70).any() or (m > hi[:2] + 70).any() or AUSSEN is None and k.get('haus') == n: continue
        if T == AUSSEN and k['n'] not in DA: continue
        DA.add(k['n'])
        for name, P in glb_dreiecke(f"{T}/kacheln/{k['n']}.glb", ('kollision',)): nimm((k['n'], 'Fläche ' + name, -1), P)
        d = np.fromfile(f"{T}/kacheln/{k['n']}.bin", '<f4'); s = 0; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])
        for typ, z in k['m']:
            b = d[s:s + 16 * z].reshape(-1, 16); s += 16 * z; M = (C.T @ b[:, [0, 1, 2, 4, 5, 6, 8, 9, 10]].reshape(-1, 3, 3) @ C).transpose(0, 2, 1); O = b[:, [3, 7, 11]] @ C; g = haus(O)
            for i in np.flatnonzero(((g > lo - 4) & (g < hi + 4)).all(1)):
                    for P in modul.get(typ, ()): nimm((k['n'], 'Teil ' + typ, int(i)), P @ M[i] + O[i])
laden(T)
if '--markt' in mehr or n == 'rathaus':
    for name, P in glb_dreiecke(f'{K}/stadt/markt.glb', ('kollision',)): nimm(('markt', 'Fläche ' + name, -1), P)
bau = lambda Q: BVHTree.FromPolygons(Q.reshape(-1, 3).tolist(), np.arange(len(Q) * 3).reshape(-1, 3).tolist())
IN = bau(np.concatenate([p for m, p in D if m is None])); STADT = {}
for m, p in D:
    if m: STADT.setdefault(m, []).append(p)
STADT = {m: np.concatenate(p) for m, p in STADT.items()}
if AUSSEN:   # Vergleich von draußen mit einem älteren Kachelordner: Wo man vorher eine Wand traf und jetzt dahinter schaut, ist ein Loch
    neu = STADT; D = []; laden(AUSSEN); alt = {}; mitte = Vector(((lo + hi) / 2)); fund = collections.defaultdict(list); ges = 0; gold = math.pi * (3 - math.sqrt(5))
    for m, p in D: alt.setdefault(m, []).append(p)
    def netz(S): S = {m: (np.concatenate(p) if isinstance(p, list) else p) for m, p in S.items()}; N_ = list(S); return bau(np.concatenate([S[m] for m in N_])), N_, np.repeat(np.arange(len(N_)), [len(S[m]) for m in N_])
    A, NA, WA = netz(alt); B, NB, WB = netz(neu)
    def treffer(b, o, d):
        s = 0
        for _ in range(40):
            t = b.ray_cast(o, d)
            if t[0] is None or t[1].dot(d) < 0: return t[0], t[2], s + (t[3] or 0)
            s += t[3] + 1e-4; o = t[0] + d * 1e-4
        return None, None, 0
    ziele = [Vector(p) for m in alt for q in alt[m] for p in q.mean(1)[::max(1, len(q) // 400)]]; random.seed(2)
    for w in range(24):
        for hoch in (1.7, 9, 26):
            r = max(hi[0] - lo[0], hi[1] - lo[1]) / 2 + (6 if hoch < 5 else 14); c = Vector((mitte.x + r * math.cos(w * math.pi / 12), mitte.y + r * math.sin(w * math.pi / 12), hoch))
            for z in random.sample(ziele, min(len(ziele), 1800)):
                d = (z - c).normalized(); x = treffer(A, c, d); y = treffer(B, c, d); ges += 1
                if x[0] is not None and (y[0] is None or y[2] > x[2] + .35): fund[NA[WA[x[1]]][:2]].append(x[0])
    print(f'AUSSEN {n}: {sum(map(len, fund.values()))} von {ges} Blicken gehen jetzt durch eine frühere Außenfläche')
    for m, l in sorted(fund.items(), key=lambda q: -len(q[1]))[:8]: l = np.array(l); u, v = l.min(0), l.max(0); print(f'AUSSEN {n}: {len(l)}x {m[0]} {m[1]} a {u[0]:.1f}..{v[0]:.1f} b {u[1]:.1f}..{v[1]:.1f} z {u[2]:.1f}..{v[2]:.1f}')
    sys.exit()
random.seed(1); gold = math.pi * (3 - math.sqrt(5)); N = 1500
def strahl(B, o, d, weit=1e4):
    s = 0
    for _ in range(60):
        t = B.ray_cast(o, d, weit - s)
        if t[0] is None or t[1].dot(d) < 0: return (t[0], t[2], s + (t[3] or 0), t[1])
        s += t[3] + 1e-4; o = t[0] + d * 1e-4
    return (None, None, 0, None)
augen = []; weg = [Vector(p) for p in h['weg']]
for p, q in zip(weg, weg[1:]):
    for i in range(max(1, round((q - p).length / .8))):
        c = p.lerp(q, i / max(1, round((q - p).length / .8)))
        if c.y > .75: augen.append(c + Vector((0, 0, 1.6)))
z = [z for g in h['gruppen'] for z in g['zonen']]; k = 0
for _ in range(6000):
    q = random.choice(z); c = Vector([random.uniform(q[i], q[i + 3]) for i in range(3)]); t = IN.ray_cast(c, Vector((0, 0, -1)))
    if t[0] is None or t[1].z < .9 or strahl(IN, t[0] + Vector((0, 0, .05)), Vector((0, 0, 1)))[0] is None: continue
    c = t[0] + Vector((0, 0, 1.6))
    if any(IN.find_nearest(c - Vector((0, 0, e)), .25)[0] for e in (0, .8)): continue
    augen.append(c); k += 1
    if k == 160: break
BLICK = []   # alle Strahlen gegen das Innere, gleich für jede Messung
for k, c in enumerate(augen):
    for i in range(N):
        y = 1 - 2 * (i + .5) / N; r = math.sqrt(1 - y * y); w = gold * i + k * .7; d = Vector((math.cos(w) * r, math.sin(w) * r, y)); a = strahl(IN, c, d)
        if a[0] is not None: BLICK.append((c, d, a[2], a[0], a[3]))
def messen():
    namen = list(STADT); WA = np.repeat(np.arange(len(namen)), [len(STADT[m]) for m in namen]); AU = bau(np.concatenate([STADT[m] for m in namen])); fund = collections.defaultdict(list)
    for c, d, weit, ziel, nrm in BLICK:
        b = strahl(AU, c, d, weit - .004)
        if b[0] is not None: fund[namen[WA[b[1]]]].append((*b[0], weit - b[2], *nrm, (b[0] - ziel).dot(nrm), ziel.dot(nrm)))
    return fund
def bericht(wann, fund, zeilen):
    summe = sum(map(len, fund.values())); art = collections.Counter()
    for (_, m, i), l in fund.items(): art[m] += len(l)
    print(f'RAGT {n} {wann}: {summe} von {len(BLICK)} Strahlen treffen Stadtteile ({100 * summe / len(BLICK):.3f} %), {len(fund)} Teile', dict(art.most_common(12)))
    for (t, m, i), l in sorted(fund.items(), key=lambda q: -len(q[1]))[:zeilen]:
        l = np.array(l); u, v = l[:, :3].min(0), l[:, :3].max(0); print(f'RAGT {n} {wann}: {len(l)}x {t} {m} {i if i >= 0 else ""} a {u[0]:.2f}..{v[0]:.2f} b {u[1]:.2f}..{v[1]:.2f} z {u[2]:.2f}..{v[2]:.2f}, vor der Innenwand {np.median(l[:, 3]):.2f} m')
bericht('jetzt', messen(), 16)
