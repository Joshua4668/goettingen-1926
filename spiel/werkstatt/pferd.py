# Pferd vor der Kutsche. Gekauft bei WaveSpeed (Tripo, nach einem eigenen gemalten Vorbild), hier verkleinert und auf Maß gebracht.
# Bauen: blender -b --factory-startup -P spiel/werkstatt/pferd.py -- <pferd.glb> -> spiel/pferd.glb und spiel/bilder/pferd.webp (das große Modell liegt bei Joshua in zielbilder/rest)
# Godot-Achsen wie bei kutsche.py: vorn ist -z, Ursprung unter dem Wagenkasten. Schere und Zügel in kutsche.py und die Kästen in kutsche.gd passen zu GROSS und HECK.
# Punktfarben für pferd.gdshader: Rot = wie weit der Schweif schwingt, Grün = wie weit der Kopf nickt, Blau = wie weit der Bauch atmet.
import bmesh, bpy, os, sys
from mathutils import Matrix
HIER = os.path.dirname(os.path.abspath(__file__)); GROSS, HECK, DREIECKE = 2.7, -2.02, 9000
weich = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index('--') + 1])
o = [q for q in bpy.context.scene.objects if q.type == 'MESH'][0]; bpy.context.view_layer.objects.active = o; o.select_set(True); m = o.data; m.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); unten = min(v.co.z for v in m.vertices)
e = bmesh.new(); e.from_mesh(m); bmesh.ops.remove_doubles(e, verts=e.verts, dist=1e-5); e.to_mesh(m); e.free()   # sonst reißen die Bildnähte beim Verkleinern auf
d = o.modifiers.new('d', 'DECIMATE'); d.ratio = DREIECKE / sum(len(f.vertices) - 2 for f in m.polygons); bpy.ops.object.modifier_apply(modifier='d'); m = o.data
c = m.color_attributes.new('Farbe', 'FLOAT_COLOR', 'POINT')
for v in m.vertices:
    x, y, z = v.co; c.data[v.index].color = (weich(-.33, -.47, x) if x < -.33 else 0, weich(.17, .40, x) * weich(-.05, .10, z), weich(-.30, -.15, x) * (1 - weich(.10, .22, x)) * weich(-.16, -.06, z), 1)
    v.co = (-y * GROSS, HECK * -1 + (x + .5) * GROSS, (z - unten) * GROSS)   # Blender: y zeigt nach vorn, das wird in Godot -z
m.update(); m.color_attributes.active_color = c; [setattr(f, 'use_smooth', True) for f in m.polygons]; o.name = m.name = 'Pferd'
mat = m.materials[0]; mat.name = 'pferd'; b = [n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; b.scale(1024, 1024);
b.file_format = 'WEBP'; b.filepath_raw = os.path.join(HIER, '..', 'bilder', 'pferd.webp'); b.save(quality=88); mat.node_tree.nodes.clear()
q = [v.co for v in m.vertices]; print('Pferd', len(m.polygons), [round(f(p[i] for p in q), 2) for i in range(3) for f in (min, max)])
bpy.ops.export_scene.gltf(filepath=os.path.join(HIER, '..', 'pferd.glb'), export_format='GLB', use_selection=True, export_vertex_color='ACTIVE', export_yup=True)
