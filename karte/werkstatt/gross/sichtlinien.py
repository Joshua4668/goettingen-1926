# Prüft "sieht" in der <name>.json: Steht man irgendwo in einer Raumgruppe und sieht Flächen einer Gruppe, die das Spiel von dort aus nicht zeichnet, ist da ein Loch zum Himmel.
#   blender -b --factory-startup -P karte/werkstatt/gross/sichtlinien.py -- <name>
import sys, os, json, math, random, collections, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../innen/gross'); n = sys.argv[sys.argv.index('--') + 1]; h = json.load(open(f'{Z}/{n}.json', encoding='utf8'))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{Z}/{n}.glb'); P, F, W = [], [], []; namen = {g['name'] for g in h['gruppen']}
for o in bpy.data.objects:
    if o.type != 'MESH' or 'kollision' in o.name: continue
    g = next((s for s in sorted(namen, key=len, reverse=True) if o.name.startswith(s)), None); k = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([i + k for i in p.vertices]); W.append(g)
print('SICHT Teile ohne Gruppe:', n, sorted({o.name for o in bpy.data.objects if o.type == 'MESH' and not any(o.name.startswith(s) for s in namen)})[:8])
B = BVHTree.FromPolygons(P, F); random.seed(1); fund = collections.defaultdict(list); ges = collections.Counter(); gold = math.pi * (3 - math.sqrt(5)); N = 1200
def zeichnet(q):
    da = set()
    for g in h['gruppen']:
        if any(z[0] <= q.x <= z[3] and z[1] <= q.y <= z[4] and z[2] <= q.z <= z[5] for z in g['zonen']): da |= {g['name'], *g['sieht']}
    return da or namen
def strahl(o, d):   # erste Vorderseite
    for _ in range(60):
        t = B.ray_cast(o, d)
        if t[0] is None or t[1].dot(d) < 0: return t
        o = t[0] + d * 1e-4
    return t
augen = []
for g in h['gruppen']:
    k = 0
    for _ in range(4000):
        z = random.choice(g['zonen']); c = Vector([random.uniform(z[i], z[i + 3]) for i in range(3)]); t = strahl(c, Vector((0, 0, -1)))
        # auf festem Boden, über sich eine Decke, um sich herum Platz
        if t[0] is None or t[1].z < .9: continue
        c = t[0] + Vector((0, 0, 1.6))
        if W[t[2]] != g['name'] or strahl(t[0] + Vector((0, 0, .05)), Vector((0, 0, 1)))[0] is None or any(B.find_nearest(c - Vector((0, 0, e)), .25)[0] for e in (0, .8)): continue
        augen.append((g['name'], c)); k += 1
        if k == 110: break
for k, (g, c) in enumerate(augen):
    da = zeichnet(c)
    for i in range(N):
        y = 1 - 2 * (i + .5) / N; r = math.sqrt(1 - y * y); w = gold * i + k * .7; d = Vector((math.cos(w) * r, math.sin(w) * r, y)); t = strahl(c, d); ges[g] += 1
        if t[0] is not None and W[t[2]] and W[t[2]] not in da: fund[g, W[t[2]]].append((c, t[0].copy()))
print(f'SICHT {n}: {len(augen)} Standorte', dict(ges), 'keine Lücke' if not fund else '')
for (g, s), l in sorted(fund.items(), key=lambda q: -len(q[1])): c, t = l[len(l) // 2]; print(f'SICHT {n}: {g} sieht {s} nicht: {len(l)} Strahlen von {len({tuple(x) for x, _ in l})} Standorten, z. B. von {c.x:.1f}, {c.y:.1f}, {c.z:.1f} nach {t.x:.1f}, {t.y:.1f}, {t.z:.1f}')
