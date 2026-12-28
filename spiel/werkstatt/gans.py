# Die Gans für die Gänsejagd: gibt dem gekauften Modell rahmen/gans_roh.glb (aus dem Bild rahmen/gans.webp, siehe rahmen/AUSGABEN.md) ein Skelett, damit sie sich bewegen kann.
# Bauen: blender -b --factory-startup -P spiel/werkstatt/gans.py -> spiel/gans.glb (wenige Sekunden)
# Knochen: Rumpf, Hals, Hals2, Kopf, Schnabel (nur die untere Hälfte), FluegelL, FluegelR, FussL, FussR, Schwanz. Bewegt werden sie in spiel/gans.gd.
# Alle Knochen stehen senkrecht, dann ist ihre Ruhelage in Godot ungedreht. Hier gilt x rechts, y vorn, z oben, Meter, Füße bei z = 0.
import bpy, bmesh, math, os
from mathutils import Matrix, Vector
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.environ.get('ZIEL', os.path.join(HIER, '..')); HOCH = .8
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HIER, 'rahmen', 'gans_roh.glb')); o = [o for o in szene.objects if o.type == 'MESH'][0]; o.parent = None; o.name = o.data.name = 'Gans'
o.data.transform(Matrix.Scale(HOCH, 4) @ Matrix.Rotation(math.radians(135), 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix.Identity(4)   # im Rohmodell schaut sie schräg
o.data.transform(Matrix.Translation((-.018, 0, -min(v.co.z for v in o.data.vertices))))
def stufe(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def innen(q, p):   # Punkt im Vieleck
    n = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax: n = not n
    return n
FLUEGEL = [(.152, .40), (.147, .36), (.125, .32), (.095, .285), (.07, .262), (.03, .262), (.0, .248), (-.06, .255), (-.15, .285), (-.18, .36), (-.165, .385), (-.06, .412), (.0, .426), (.08, .430), (.13, .423)]   # Umriss von der Seite (y, z)
KNOCHEN = {'Rumpf': ((0, 0, .25), None), 'Hals': ((0, .10, .46), 'Rumpf'), 'Hals2': ((0, .075, .58), 'Hals'), 'Kopf': ((0, .085, .68), 'Hals2'), 'Schnabel': ((0, .218, .695), 'Kopf'), 'FluegelL': ((-.095, .02, .415), 'Rumpf'), 'FluegelR': ((.095, .02, .415), 'Rumpf'), 'FussL': ((-.088, -.02, .15), 'Rumpf'), 'FussR': ((.088, -.02, .15), 'Rumpf'), 'Schwanz': ((0, -.19, .34), 'Rumpf')}

bm = bmesh.new(); bm.from_mesh(o.data); lage = bm.verts.layers.deform.verify(); nr = {n: i for i, n in enumerate(KNOCHEN)}
roh = o.data.materials[0]; roh.name = 'Gans'; rachen = bpy.data.materials.new('Rachen'); rachen.use_nodes = True; rachen.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .025, .022, 1); rachen.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; o.data.materials.append(rachen)
# Flügel: eine Schale zum Abheben, darunter bleibt der Rumpf zu und wird etwas eingedrückt
fluegel = {}
for x, name in ((-1, 'FluegelL'), (1, 'FluegelR')):
    fl = [f for f in bm.faces if (lambda c: c.x * x > .055 and innen(FLUEGEL, (c.y, c.z)))(f.calc_center_median())]
    fluegel[name] = {v for v in bmesh.ops.duplicate(bm, geom=fl)['geom'] if isinstance(v, bmesh.types.BMVert)}
    ecken = {v for f in fl for v in f.verts}; rand = {v for v in ecken if any(f not in set(v.link_faces) & set(fl) for f in v.link_faces)}; weg = {v: v.normal.copy() for v in ecken - rand}
    for v in weg: v.co -= Vector((x * .8, 0, .3)).normalized() * .022
# Schnabel: an der Mundlinie auftrennen und beide Hälften mit Rachen schließen
def mund(y): return .697 - .24 * (y - .215)
unten = [f for f in bm.faces if (lambda c: c.y > .216 and .6 < c.z < mund(c.y))(f.calc_center_median())]; vorher = set(bm.verts)
unten = [f for f in bmesh.ops.split(bm, geom=unten)['geom'] if isinstance(f, bmesh.types.BMFace)]; kiefer = {v for f in unten for v in f.verts}
def schliessen(kanten):
    for f in bmesh.ops.holes_fill(bm, edges=kanten, sides=0)['faces']: f.material_index = 1; f.smooth = False
schliessen([k for k in bm.edges if k.is_boundary and k.verts[0] in kiefer]); offen = [k for k in bm.edges if k.is_boundary and all(v.co.y > .205 and v.co.z > .6 for v in k.verts)]; schliessen(offen)
kiefer |= {v for f in bm.faces if f.material_index == 1 and any(e in kiefer for e in f.verts) for v in f.verts}
for v in bm.verts:
    p = v.co; g = {}; eigen = next((n for n, m in fluegel.items() if v in m), '')
    if eigen: g[eigen] = 1.
    elif v in kiefer: g['Schnabel'] = 1.
    else:
        a, b, c = stufe(.43, .54, p.z), stufe(.54, .64, p.z), stufe(.66, .73, p.z + .5 * (p.y - .06)) if p.z > .6 else 0.; seite = 'FussL' if p.x < 0 else 'FussR'; k = KNOCHEN[seite][0]
        f = 1 - stufe(.118, .150, p.z) if p.z < .118 or math.hypot(p.x - k[0], p.y - k[1]) < .05 else 0.; s = 1 - stufe(-.27, -.18, p.y)
        for n, w in ((seite, f), ('Schwanz', s)): g[n] = w
        rest = 1 - max(f, s); g['Kopf'] = rest * c; g['Hals2'] = rest * (1 - c) * b; g['Hals'] = rest * (1 - c) * (1 - b) * a; g['Rumpf'] = rest * (1 - c) * (1 - b) * (1 - a)
    for n, w in g.items():
        if w > .001: v[lage][nr[n]] = w
bm.to_mesh(o.data); bm.free(); [o.vertex_groups.new(name=n) for n in KNOCHEN]; roh.use_backface_culling = False
sk = bpy.data.objects.new('Skelett', bpy.data.armatures.new('Skelett')); szene.collection.objects.link(sk); bpy.context.view_layer.objects.active = sk; bpy.ops.object.mode_set(mode='EDIT')
for n, (p, eltern) in KNOCHEN.items():
    k = sk.data.edit_bones.new(n); k.head = p; k.tail = Vector(p) + Vector((0, 0, .06)); k.roll = 0
    if eltern: k.parent = sk.data.edit_bones[eltern]
bpy.ops.object.mode_set(mode='OBJECT'); o.parent = sk; o.modifiers.new('Skelett', 'ARMATURE').object = sk
for b in bpy.data.images:   # Farbe bleibt groß, für Relief und Rauheit reicht die Hälfte
    b.name = b.name.split('_')[0].lower()
    if 'color' not in b.name: b.scale(1024, 1024); b.pack()
bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, 'gans.glb'), export_yup=True, export_animations=False, export_skins=True, export_image_format='JPEG', export_jpeg_quality=90)
print('Dreiecke', sum(len(p.vertices) - 2 for p in o.data.polygons), 'Kiefer', len(kiefer), {n: len(m) for n, m in fluegel.items()}, {n: [round(x, 3) for r in sk.data.bones[n].matrix_local for x in r][:12] for n in ('Kopf',)})
