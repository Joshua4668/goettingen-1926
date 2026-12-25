# Sucht Löcher in den fertigen Innenräumen: schickt von jeder begehbaren Stelle (alle 60 cm, vom Laufweg aus über Treppen und Emporen weitergesucht) Strahlen in alle Richtungen, wie das Auge der Figur. Trifft einer keine Vorderseite, schaut man
# dort ins Nichts (Rückseiten sind im Spiel unsichtbar). Die Haustüren sind geschlossen. Ausgabe: Stellen in Hausmaßen a, b, z, nach Häufigkeit.
#   blender -b --factory-startup -P karte/werkstatt/gross/durchblick.py -- <name>
import sys, os, json, math, collections, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross'); n = sys.argv[sys.argv.index('--') + 1]; h = json.load(open(f'{Z}/{n}.json', encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{Z}/{n}.glb'); P, F, PK, FK = [], [], [], []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    p_, f_ = (PK, FK) if 'kollision' in o.name else (P, F); k = len(p_); p_ += [o.matrix_world @ v.co for v in o.data.vertices]; f_ += [[i + k for i in p.vertices] for p in o.data.polygons]
B = BVHTree.FromPolygons(P, F); K = BVHTree.FromPolygons(PK, FK)
def frei(a, b): d = b - a; l = d.length; return K.ray_cast(a, d / l, l + .3)[0] is None and K.ray_cast(b, -d / l, l)[0] is None
def begehbar(start, weite=.6):   # Augenpunkte überall, wo man vom Laufweg aus hinkommt
    da, offen, aus = set(), list(start), []
    while offen:
        p = offen.pop()
        for x, y in ((weite, 0), (-weite, 0), (0, weite), (0, -weite)):
            q = Vector((round((p.x + x) / weite) * weite, round((p.y + y) / weite) * weite, p.z)); t = K.ray_cast(q + Vector((0, 0, 1.3)), Vector((0, 0, -1)), 2.3)
            if t[0] is None or t[1].z < .6 or abs(t[0].z - p.z) > .6: continue
            q.z = t[0].z; s = (round(q.x / weite), round(q.y / weite), round(q.z / 1.2))
            if s in da or q.y < .75 or not frei(p + Vector((0, 0, 1.3)), q + Vector((0, 0, 1.3))) or not frei(p + Vector((0, 0, .75)), q + Vector((0, 0, .75))): continue
            da.add(s); offen.append(q)
            if all(K.find_nearest(q + Vector((0, 0, z)), .27)[0] is None for z in (.9, 1.3, 1.6)): aus.append(q + Vector((0, 0, 1.6)))   # so nah wie die Figur breit ist, kommt man nicht an die Wand
    return aus
W = [Vector(p) for p in h['weg']]; auge = []; g = math.pi * (3 - math.sqrt(5)); N = 1200
for p, q in zip(W, W[1:]):
    for i in range(max(1, round((q - p).length / 1.2))): c = p.lerp(q, i / max(1, round((q - p).length / 1.2))); c.y > .75 and auge.append(c + Vector((0, 0, 1.6)))
auge += begehbar([p for p in W if p.y > .75]); ein = h['tueren'][0]; auge += [Vector((ein['a'] + s, ein['b'] + b, ein['z'] + 1.6)) for b in (.4, .8, 1.3, 2.) for s in (-.3, .3)]
fund = collections.defaultdict(list); ges = 0
for k, c in enumerate(auge):
    for i in range(N):
        y = 1 - 2 * (i + .5) / N; r = math.sqrt(1 - y * y); w = g * i + k * .7; d = Vector((math.cos(w) * r, math.sin(w) * r, y)); o = c.copy(); ges += 1; letzte = None
        for _ in range(60):
            t = B.ray_cast(o, d)
            if t[0] is None: break
            if t[1].dot(d) < 0: break
            letzte = letzte or t[0].copy(); o = t[0] + d * 1e-4
        if t[0] is None:
            unten = d.z < -.15 and letzte is None   # Boden fehlt: Schnitt mit der Ebene, auf der man steht
            ort = c + d * (-1.6 / d.z) if d.z < -.15 else (letzte or c + d * 3)
            fund[tuple(round(x / .5) * .5 for x in ort)].append((ort, c))
print(f'DURCHBLICK {n}: {sum(map(len, fund.values()))} von {ges} Strahlen ins Nichts, {len(auge)} Standorte')
haufen = []   # benachbarte Treffer gehören zu einem Spalt
offen = set(fund)
while offen:
    l = [offen.pop()]
    for k in l:
        n_ = [q for q in offen if max(abs(a - b) for a, b in zip(k, q)) < .8]; l += n_; offen -= set(n_)
    haufen.append([x for k in l for x in fund[k]])
for l in sorted(haufen, key=len, reverse=True)[:14]:
    if len(l) < 3: break   # einzelne Strahlen treffen genau eine Fuge, das sieht man nicht
    lo, hi = [[f(x[0][i] for x in l) for i in range(3)] for f in (min, max)]; c = l[len(l) // 2][1]
    print(f'DURCHBLICK {n}: {len(l)}x a {lo[0]:.2f}..{hi[0]:.2f} b {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}   von {len({tuple(x[1]) for x in l})} Standorten, z. B. {c.x:.2f}, {c.y:.2f}, {c.z:.2f}')
