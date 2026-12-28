# Hühner, Katzen und Tauben der Stadt aus den 3D-Modellen in zielbilder/tiere (Kosten und Herkunft: AUSGABEN.md dort).
# 1. blender -b --factory-startup -P karte/werkstatt/gen/tiere.py -- <Ordner mit huhn.glb ...> <Zwischenordner> -> karte/stadt/tiere.glb: vereinfacht, je Tier ein Netz, Farben und Relief in den Zwischenordner
# 2. python karte/werkstatt/gen/tiere.py bilder <Zwischenordner> -> karte/material/tiere.webp und tiere_n.webp, sechs Bilder untereinander (je Tier zwei Farben)
# Füße bei 0, Blick nach +z (Godot). Farbe je Punkt: r wie stark der Rumpf, g wie stark Hals und Kopf, b wie stark der Schwanz mitgeht. Bewegt wird in shader/tiere.gdshader, aufgestellt in stadt.gd (TIERE).
import os, sys, math
HIER = os.path.dirname(os.path.abspath(__file__)); KARTE = os.path.join(HIER, '..', '..')
TIERE = dict(huhn=dict(hoch=.42, dreiecke=3200), katze=dict(hoch=.44, dreiecke=3000), taube=dict(hoch=.235, dreiecke=1400))   # Höhe in Metern
if 'bilder' in sys.argv:
    import numpy as np
    from PIL import Image
    Z = sys.argv[sys.argv.index('bilder') + 1]; G = 1024; farben, reliefs = [], []
    da = [n for n in TIERE if os.path.exists(f'{Z}/{n}_farbe.png')]; lade = lambda n, g=G: np.asarray(Image.open(f'{Z}/{n}.png').convert('RGB').resize((g, g), Image.LANCZOS), 'float32') / 255
    for n in TIERE:
        if n not in da: farben += [np.full((G, G, 3), .5)] * 2; reliefs += [np.full((512, 512, 3), (.5, .5, 1.))] * 2; continue
        a = lade(n + '_farbe'); s = lade(n + '_schatten')[..., :1]; bein = lade(n + '_bein')[..., :1]; v = a.max(2, keepdims=True); tief = a.min(2, keepdims=True); satt = (v - tief) / (v + 1e-4); r, g, b = a[..., :1], a[..., 1:2], a[..., 2:]; stufe = lambda x, u, o: np.clip((x - u) / (o - u), 0, 1)
        if n == 'huhn':
            bein = bein * stufe(g / (r + .01), .62, .78); a = a * (1 - bein) + bein * np.array([.88, .62, .22]) * (.72 + .9 * a.mean(2, keepdims=True)); rot = stufe(r - 2.0 * g, .02, .14); gelb = stufe(g - 2.2 * b, .06, .16) * stufe(v, .55, .66); fest = np.clip(rot + gelb + bein, 0, 1)
            hell = np.clip(a.mean(2, keepdims=True) / .40, 0, 1.5) ** .75; zwei = np.array([.90, .86, .78]) * (.42 + .52 * hell); zwei = a * fest + zwei * (1 - fest)
        elif n == 'katze': a = a.mean(2, keepdims=True) * .14 + a * .86; grau = a.mean(2, keepdims=True); warm = stufe(satt, .25, .5) * stufe(r - b, .15, .3); zwei = a * (1 - warm) + warm * np.array([.93, .90, .87]) * np.clip((grau - .36) * 1.9 + .36, .12, .85); gruen = stufe(g - r, .0, .05); zwei = zwei * (1 - gruen) + a * gruen
        else:
            rot = stufe(r - g, .10, .22) * stufe(r - b, .05, .15); grau = a.mean(2, keepdims=True); bunt = np.clip(stufe(g - b, -.02, .08) + stufe(r - g, .03, .12), 0, 1); a = np.where(rot > .5, a * 1.15, (grau + (a - grau) * (.45 + .75 * bunt)) * 1.05 + .10)   # weniger blau, der Hals schillert weiter
            zwei = a * rot + (1 - rot) * np.array([1., .97, .92]) * np.clip(.38 + 1.0 * grau, 0, .95)
        for q in (a, zwei): farben.append(np.clip(q * (.72 + .28 * s ** .7), 0, 1))
        v = lade(n + '_relief', 512); v = np.where(v[..., 2:] < .80, np.array([.5, .5, 1.]), v); v = np.array([.5, .5, 1.]) + (v - np.array([.5, .5, 1.])) * (.4 if n == 'katze' else 1); reliefs += [v] * 2   # steile Stellen sind Fehlgriffe am Rand, dort glatt
    for l, n in ((farben, 'tiere'), (reliefs, 'tiere_n')): Image.fromarray((np.concatenate(l) * 255).astype('uint8')).save(os.path.join(KARTE, 'material', n + '.webp'), quality=90, method=6)
    sys.exit()

import bpy, bmesh
import numpy as np
from mathutils import Vector
QUELLE, Z = sys.argv[sys.argv.index('--') + 1:][:2]; os.makedirs(Z, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene; szene.render.engine = 'CYCLES'; szene.cycles.samples = 16; stufe = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); fertige = []
def wahl(aktiv, *mit): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (aktiv, *mit)]; bpy.context.view_layer.objects.active = aktiv
def leuchten(m, farbe):   # Material, das nur die Farbe zeigt
    k = m.node_tree; aus = next(n for n in k.nodes if n.type == 'OUTPUT_MATERIAL'); e = k.nodes.get('leucht') or k.nodes.new('ShaderNodeEmission'); e.name = 'leucht'; k.links.new(farbe, e.inputs[0]); k.links.new(e.outputs[0], aus.inputs[0])
def dicht(m, hoch, fein=170, zu=3):
    """Die gekauften Modelle sind tausende Splitter ohne Verbindung. Daraus wird ein geschlossener Körper: Oberfläche in Zellen eintragen, Ritzen schließen, von außen fluten, was trocken bleibt, ist Tier"""
    m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, 'int32'); m.loop_triangles.foreach_get('vertices', t); v = np.empty(len(m.vertices) * 3, 'float32'); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); z = hoch / fein; r = zu + 3; u = v.min(0) - r * z; g = np.ceil((v.max(0) - u) / z).astype(int) + r + 1; voll = np.zeros(g, bool); a, b, c = (v[t.reshape(-1, 3)[:, i]] for i in range(3))
    n = np.clip(np.ceil(np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))) / z * 1.6), 1, 60).astype(int)
    for k in np.unique(n):
        w = n == k
        for i in range(k + 1):
            for j in range(k + 1 - i): voll[tuple((((a[w] + (b[w] - a[w]) * i / k + (c[w] - a[w]) * j / k) - u) / z + .5).astype(int).T)] = True
    def dick(x):
        y = x.copy()
        for i in range(3): y |= np.roll(x, 1, i) | np.roll(x, -1, i)
        return y
    x = voll
    for _ in range(zu): x = dick(x)
    luft = np.zeros_like(x); luft[0] = True; alt = 0
    while True:
        for _ in range(8): luft = dick(luft) & ~x
        if luft.sum() == alt: break
        alt = luft.sum()
    for _ in range(zu): luft = dick(luft)
    f = (~luft).astype('float32')
    for _ in range(2):
        for i in range(3): f = (np.roll(f, 1, i) + 2 * f + np.roll(f, -1, i)) / 4
    import openvdb; q = openvdb.FloatGrid(); q.copyFromArray(f); p, vier = q.convertToQuads(.5); o = bpy.data.meshes.new('t'); o.from_pydata((p * z + u).tolist(), [], vier.tolist()); b = bmesh.new(); b.from_mesh(o); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if b.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
    b.to_mesh(o); b.free(); return o
for nr, (name, d) in enumerate(TIERE.items()):
    if not os.path.exists(f'{QUELLE}/{name}.glb') or name in sys.argv[sys.argv.index('--') + 3:]: continue   # weitere Namen: auslassen
    bpy.ops.import_scene.gltf(filepath=f'{QUELLE}/{name}.glb'); gross = next(o for o in bpy.context.selected_objects if o.type == 'MESH'); wahl(gross); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    e = gross.data.vertices; u = min(v.co.z for v in e); f = d['hoch'] / (max(v.co.z for v in e) - u)
    for v in e: v.co = Vector((v.co.x, v.co.y, v.co.z - u)) * f
    klein = bpy.data.objects.new(name, dicht(gross.data, d['hoch'])); klein.data.name = name; szene.collection.objects.link(klein); wahl(klein)
    m = klein.modifiers.new('weniger', 'DECIMATE'); m.ratio = d['dreiecke'] / sum(len(f.vertices) - 2 for f in klein.data.polygons); bpy.ops.object.modifier_apply(modifier='weniger'); bpy.ops.object.shade_smooth()
    while klein.data.uv_layers: klein.data.uv_layers.remove(klein.data.uv_layers[0])
    klein.data.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
    stoff = bpy.data.materials.new('tiere_' + name); stoff.use_nodes = True; klein.data.materials.clear(); klein.data.materials.append(stoff); ziel = stoff.node_tree.nodes.new('ShaderNodeTexImage'); stoff.node_tree.nodes.active = ziel
    q = gross.data.materials[0]; k = q.node_tree; bild = next(l.from_socket for l in k.links if l.to_socket.name == 'Base Color'); geo = k.nodes.new('ShaderNodeNewGeometry'); xyz = k.nodes.new('ShaderNodeSeparateXYZ'); k.links.new(geo.outputs['Position'], xyz.inputs[0]); unten = k.nodes.new('ShaderNodeMath'); unten.operation = 'LESS_THAN'; k.links.new(xyz.outputs['Z'], unten.inputs[0]); unten.inputs[1].default_value = d['hoch'] * .152
    for art, typ, von in (('farbe', 'EMIT', bild), ('bein', 'EMIT', unten.outputs[0]), ('schatten', 'AO', None), ('relief', 'NORMAL', None)):
        i = bpy.data.images.new(f'{name}_{art}', 1024, 1024, float_buffer=False); i.colorspace_settings.name = 'sRGB' if art == 'farbe' else 'Non-Color'; ziel.image = i
        if von: leuchten(q, von)
        eigen = art == 'schatten'; gross.hide_render = eigen; wahl(klein, *([] if eigen else [gross]))   # Schatten vom vereinfachten Körper selbst, sonst verdunkelt er das Original darunter
        bpy.ops.object.bake(type=typ, use_selected_to_active=not eigen, cage_extrusion=d['hoch'] * .03, max_ray_distance=d['hoch'] * .08, margin=12); i.filepath_raw = f'{Z}/{name}_{art}.png'; i.file_format = 'PNG'; i.save()
    bpy.data.objects.remove(gross); h = d['hoch']; c = klein.data.color_attributes.new('Farbe', 'FLOAT_COLOR', 'POINT'); klein.data.color_attributes.active_color = c
    for v in klein.data.vertices:   # Gewichte, x, z wie in Godot, y Höhe, alles in Körperhöhen
        x, y, z = v.co.x / h, v.co.z / h, -v.co.y / h
        if name == 'katze': r, g, s = 1, stufe(y, .52, .66), stufe(x, .17, .25) * stufe(z, -.28, .28) * stufe(y, .34, .24)
        elif name == 'huhn': r, g, s = stufe(y, .13, .21), stufe(y * .8 + z * .6, .62, .86) * stufe(y, .40, .55), stufe(-z, .16, .42) * stufe(y, .35, .5)
        else: r, g, s = stufe(y, .11, .20), stufe(y * .8 + z * .6, .66, .92) * stufe(y, .45, .62), stufe(-z, .35, 1.)
        c.data[v.index].color = (max(r, stufe(-z, .20, .30)), g, s, 1)   # was weit hinten liegt, ist nie ein Bein, auch wenn es tief hängt
    print(name, len(klein.data.polygons), 'Dreiecke', [round(max(v.co[i] for v in klein.data.vertices) - min(v.co[i] for v in klein.data.vertices), 3) for i in range(3)]); fertige.append(klein); klein.hide_render = True   # sonst wirft es Schatten auf das nächste Tier
for o in fertige: o.data.materials.clear()
wahl(*fertige); bpy.ops.export_scene.gltf(filepath=os.path.join(KARTE, 'stadt', 'tiere.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_tangents=True); print('Fertig')
