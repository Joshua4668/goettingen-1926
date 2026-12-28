# Die Laterne an den Türen der offenen Häuser bei der Gänsejagd, nach dem Bild rahmen/laterne.webp. Das Eisen ist aus der Malerei geschnitten, Glas und Wachs aus rahmen/glas.webp.
# Bauen: python spiel/werkstatt/laterne.py bilder && blender -b --factory-startup -P spiel/werkstatt/laterne.py -> spiel/laterne.glb (wenige Sekunden)
# Der Ursprung liegt an der Wand hinter der Mitte des Wandblechs. x rechts, y von der Wand weg, z oben, in Metern.
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); ROH = os.path.join(HIER, 'rahmen'); ZIEL = os.environ.get('ZIEL', os.path.join(HIER, '..'))
if 'bilder' in sys.argv:
    from PIL import Image, ImageFilter
    import numpy as np
    b = Image.open(os.path.join(ROH, 'laterne.webp')).convert('RGB')
    def ecken(q, w, h): return b.transform((w, h), Image.QUAD, [k for p in (q[0], q[3], q[2], q[1]) for k in p], Image.BICUBIC)   # q: oben links, oben rechts, unten rechts, unten links
    g = Image.open(os.path.join(ROH, 'glas.webp')); w = g.width // 2; z = Image.new('RGB', (512, 512))   # vier Felder, ohne die gemalten Ränder und ohne den Docht
    for (x, y), (l, o, r, u) in {(0, 0): (.05, .12, .95, 1), (1, 0): (.05, .05, .95, .95), (0, 1): (.06, .10, .94, 1), (1, 1): (.03, .16, .97, 1)}.items():
        z.paste(g.crop([int((x + l) * w), int((y + o) * w), int((x + r) * w), int((y + u) * w)]).resize((256, 256), Image.LANCZOS), (x * 256, y * 256))
    z.save(os.path.join(HIER, '..', '..', 'karte', 'material', 'laternenglas.png'))
    e = np.asarray(ecken(((697, 425), (722, 425), (728, 685), (686, 685)), 256, 512), 'float32').copy()   # Schaft der Straßenlaterne, aufgehellt: dunkel wird er erst durch die gemalten Farben, so bleiben helle Kanten möglich
    e = e / np.asarray(Image.fromarray(e.astype('uint8')).filter(ImageFilter.GaussianBlur(70)), 'float32').mean(2, keepdims=True); s = 64; t = np.linspace(0, 1, s)[None, :, None]
    q = e[:, :-s].copy(); q[:, :s] = e[:, -s:] * (1 - t) + e[:, :s] * t; t = t.transpose(1, 0, 2); e = q; q = e[:-s].copy(); q[:s] = e[-s:] * (1 - t) + e[:s] * t
    Image.fromarray((150 * q ** .55).clip(0, 255).astype('uint8')).resize((256, 512), Image.LANCZOS).save(os.path.join(ROH, 'eisen.jpg'), quality=93); sys.exit()
import bpy
sys.path.insert(0, os.path.join(HIER, '..', '..', 'karte', 'werkstatt', 'gen')); sys.dont_write_bytecode = True
from laternen import Schmied, MESSING, GLANZ   # der Baukasten, aus dem auch die Laternen der Stadt sind
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene
def stoff(name, bild=None, rau=.5, metall=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall
    if bild: k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = bpy.data.images.load(os.path.join(ROH, bild)); m.node_tree.links.new(k.outputs[0], b.inputs['Base Color'])
    return m
STOFFE = [stoff('Eisen', 'eisen.jpg', .62, .15), stoff('laternenglas'), stoff('laternenscheibe')]   # Glas und Kerze malt spielfeld.gd mit den Shadern der Karte

class Bau(Schmied):
    def fertig(s, name):
        m = bpy.data.meshes.new(name); s.bm.to_mesh(m); s.bm.free(); o = bpy.data.objects.new(name, m); szene.collection.objects.link(o); [m.materials.append(k) for k in STOFFE]; print(name, 'Dreiecke', sum(len(p.vertices) - 2 for p in m.polygons)); return o

l = Bau(); AB = .285   # so weit hängt sie vor der Wand
umriss = ((-.030, -.135), (0, -.165), (.030, -.135), (.036, 0), (.030, .125), (0, .155), (-.030, .125), (-.036, 0)); l.schmieden([[(x, y, z) for x, z in umriss] for y in (-.03, .018)], fase=.005)   # Wandblech, reicht etwas in die Wand
[l.niet((0, .020, z), .009) for z in (.115, -.125)]
l.band([(0, .01, .075), (0, .12, .092), (0, .24, .104), (0, AB + .012, .112)], .024, .020)
l.band([(0, y, z) for y, z in ((.205, .092), (.180, .045), (.140, -.012), (.095, -.066), (.058, -.088), (.030, -.066), (.026, -.024), (.048, .014), (.080, .016), (.094, -.010), (.078, -.030), (.062, -.018))], lambda u: .022 - .008 * u, .014)   # Schnecke unter dem Arm
l.band([(0, AB + .038 * math.sin(w) + .010, .125 - .040 * math.cos(w)) for w in (math.pi * (.0 + .19 * i) for i in range(9))], lambda u: .026 - .010 * u, .016)   # Haken
l.band([(.030 * math.sin(w), AB + .012, .068 - .034 * math.cos(w) + .008) for w in (2 * math.pi * i / 14 for i in range(15))], .010, .010, fase=.002)   # Ring
l.kopf((0, AB + .012, .044)); l.eckig([(-.462, .010), (-.474, .024), (-.488, .026), (-.500, .016), (-.512, .008)], (0, AB + .012), 8, farbe=MESSING, kante=GLANZ, fase=.003)
o = l.fertig('Laterne'); o.data.color_attributes.active_color = o.data.color_attributes['Farbe']; o.data.color_attributes.render_color_index = o.data.color_attributes.active_color_index
for b in bpy.data.images: b.name = b.name.split('.')[0].split('_')[-1]   # Godot legt es als laterne_eisen.jpg ab
bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, 'laterne.glb'), export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
