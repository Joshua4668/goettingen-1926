# Die Laterne an den Türen der offenen Häuser bei der Gänsejagd, nach dem Bild rahmen/laterne.webp. Eisen und Glas sind aus der Malerei geschnitten.
# Bauen: python spiel/werkstatt/laterne.py bilder && blender -b --factory-startup -P spiel/werkstatt/laterne.py -> spiel/laterne.glb (wenige Sekunden)
# Der Ursprung liegt an der Wand hinter der Mitte des Wandblechs. x rechts, y von der Wand weg, z oben, in Metern.
import math, os, random, sys
HIER = os.path.dirname(os.path.abspath(__file__)); ROH = os.path.join(HIER, 'rahmen'); ZIEL = os.environ.get('ZIEL', os.path.join(HIER, '..'))
if 'bilder' in sys.argv:
    from PIL import Image, ImageFilter
    import numpy as np
    b = Image.open(os.path.join(ROH, 'laterne.webp')).convert('RGB')
    def ecken(q, w, h): return b.transform((w, h), Image.QUAD, [k for p in (q[0], q[3], q[2], q[1]) for k in p], Image.BICUBIC)   # q: oben links, oben rechts, unten rechts, unten links
    ecken(((301, 494), (445, 496), (409, 667), (313, 670)), 256, 320).save(os.path.join(ROH, 'glas.jpg'), quality=93)
    e = np.asarray(ecken(((697, 425), (722, 425), (728, 685), (686, 685)), 256, 512), 'float32').copy()   # Schaft der Straßenlaterne, aufgehellt: dunkel wird er erst durch die gemalten Farben, so bleiben helle Kanten möglich
    e = e / np.asarray(Image.fromarray(e.astype('uint8')).filter(ImageFilter.GaussianBlur(70)), 'float32').mean(2, keepdims=True); s = 64; t = np.linspace(0, 1, s)[None, :, None]
    q = e[:, :-s].copy(); q[:, :s] = e[:, -s:] * (1 - t) + e[:, :s] * t; t = t.transpose(1, 0, 2); e = q; q = e[:-s].copy(); q[:s] = e[-s:] * (1 - t) + e[:s] * t
    Image.fromarray((150 * q ** .55).clip(0, 255).astype('uint8')).resize((256, 512), Image.LANCZOS).save(os.path.join(ROH, 'eisen.jpg'), quality=93); sys.exit()
import bpy, bmesh
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene; wuerfel = random.Random(26)
def stoff(name, bild, rau, metall, leuchten=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rau; b.inputs['Metallic'].default_value = metall
    k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = bpy.data.images.load(os.path.join(ROH, bild)); m.node_tree.links.new(k.outputs[0], b.inputs['Base Color'])
    if leuchten: m.node_tree.links.new(k.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = leuchten
    return m
STOFFE = [stoff('Eisen', 'eisen.jpg', .62, .15), stoff('Scheibe', 'glas.jpg', .3, 0, 1.5)]
EISEN, KANTE, MESSING, GLANZ = (.085, .080, .088), (.40, .385, .40), (.42, .27, .085), (.95, .72, .32)   # Fläche und abgegriffene Kante

class Bau:
    def __init__(s): s.bm = bmesh.new(); s.farbe = s.bm.loops.layers.float_color.new('Farbe'); s.uv = s.bm.loops.layers.uv.new('uv')
    def malen(s, flaechen, farbe):   # das Eisenbild von der Seite auf jede Fläche gelegt, ein Bild je 25 cm
        for f in flaechen:
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); f.material_index = 0; f.smooth = False
            for l in f.loops: p = l.vert.co; u, v = ((p.y, p.z), (p.x, p.z), (p.x, p.y))[a]; l[s.uv].uv = (u * 8 + .37 * a, v * 4); l[s.farbe] = (*farbe, 1)
    def schmieden(s, ringe, farbe=EISEN, kante=KANTE, fase=.0035, krumm=.0012, zu=True):   # verbindet Ringe aus gleich vielen Punkten, bricht die Kanten und malt sie heller
        v = [[s.bm.verts.new(Vector(p) + Vector([wuerfel.uniform(-krumm, krumm) for _ in range(3)])) for p in r] for r in ringe]; n = len(v[0]); fl = []
        for a, b in zip(v, v[1:]): fl += [s.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        if zu: fl += [s.bm.faces.new(v[0][::-1]), s.bm.faces.new(v[-1])]
        bmesh.ops.recalc_face_normals(s.bm, faces=fl); s.malen(fl, farbe)
        if fase:
            k = [k for k in {k for f in fl for k in f.edges} if len(k.link_faces) == 2 and k.calc_face_angle(0) > .45]
            neu = bmesh.ops.bevel(s.bm, geom=k, offset=fase, segments=1, affect='EDGES', clamp_overlap=True)['faces']; [f.normal_update() for f in neu]; s.malen(neu, kante)
    def eckig(s, stufen, mitte=(0, 0), n=4, **a):   # Turm aus n-Ecken: Höhe, halbe Breite
        q = [(math.cos(w), math.sin(w)) for w in (math.pi * (2 * i + 1) / n for i in range(n))]; k = 1 / math.cos(math.pi / n)
        s.schmieden([[(mitte[0] + c * r * k, mitte[1] + d * r * k, z) for c, d in q] for z, r in stufen], **a)
    def band(s, weg, breit, dick, **a):   # Flacheisen entlang eines Weges aus (x, y, z)
        weg = [Vector(p) for p in weg]; r = []
        for i, p in enumerate(weg):
            t = (weg[min(i + 1, len(weg) - 1)] - weg[max(i - 1, 0)]).normalized(); q = Vector((1, 0, 0)) if abs(t.x) < .5 else Vector((0, 1, 0)); q = (q - t * q.dot(t)).normalized(); h = t.cross(q); b = breit(i / (len(weg) - 1)) if callable(breit) else breit
            r.append([p + q * b / 2 * x + h * dick / 2 * y for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        s.schmieden(r, **a)
    def niet(s, p, r=.0075, farbe=KANTE):
        v = bmesh.ops.create_icosphere(s.bm, subdivisions=1, radius=r, matrix=Matrix.Translation(p))['verts']; s.malen({f for e in v for f in e.link_faces}, farbe)
    def scheibe(s, q):   # Ecken: unten links, unten rechts, oben rechts, oben links
        f = s.bm.faces.new([s.bm.verts.new(p) for p in q]); f.material_index = 1
        for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[s.uv].uv = u; l[s.farbe] = (1, 1, 1, 1)
    def kopf(s, m, g=1., offen=True):   # der Laternenkopf, sein Dachknauf sitzt bei m, g ist die Größe. Von oben nach unten
        x0, y0, z0 = m; z = lambda h: z0 - h * g; e = lambda *st, **a: s.eckig([(z(h), r * g) for h, r in st], (x0, y0), **a)
        e((.0, .012), (.012, .021), (.024, .012), n=8, farbe=MESSING, kante=GLANZ, fase=.002)
        e((.024, .020), (.040, .052), (.050, .054)); e((.050, .034), (.066, .040)); e((.066, .058), (.076, .060))
        # Dach: geschwungen, die Ecken ziehen nach oben
        ringe = []
        for h, r, hoch in ((.074, .042, 0), (.100, .054, 0), (.128, .076, .001), (.152, .106, .004), (.170, .142, .010), (.180, .160, .016), (.192, .158, .016), (.186, .110, 0)):
            q = []
            for i in range(4):
                w = math.pi / 4 + math.pi / 2 * i; a = Vector((math.cos(w), math.sin(w), 0)) * r * math.sqrt(2) * g; w += math.pi / 2; b = Vector((math.cos(w), math.sin(w), 0)) * r * math.sqrt(2) * g
                for u in (0, .25, .5, .75): p = a.lerp(b, u); q.append((x0 + p.x, y0 + p.y, z(h) + hoch * g * (abs(2 * u - 1) ** 2.2) * 1.6))
            ringe.append(q)
        s.schmieden(ringe, fase=.0026 * g, krumm=.0016)
        e((.184, .112), (.206, .110)); e((.418, .086), (.440, .088)); e((.440, .098), (.456, .094))
        for sx in (-1, 1):
            for sy in (-1, 1):
                o, u = Vector((x0 + sx * .100 * g, y0 + sy * .100 * g, z(.200))), Vector((x0 + sx * .076 * g, y0 + sy * .076 * g, z(.424))); s.band([o, u], .020 * g, .020 * g, fase=.003)
                for p, r in ((o + Vector((0, 0, .006 * g)), .112), (u + Vector((0, 0, -.006 * g)), .088)):
                    s.niet((x0 + sx * r * g, p.y, p.z), .006 * g); s.niet((p.x, y0 + sy * r * g, p.z), .006 * g)
                if offen: s.band([(x0 + sx * .070 * g, y0 + sy * .070 * g, z(.456)), (x0 + sx * .058 * g, y0 + sy * .058 * g, z(.480)), (x0 + sx * .030 * g, y0 + sy * .030 * g, z(.496)), (x0 + sx * .014 * g, y0 + sy * .014 * g, z(.515))], .012 * g, .012 * g, fase=.002)
        for w in range(4):
            d = Matrix.Rotation(math.pi / 2 * w, 3, 'Z'); s.scheibe([Vector((x0, y0, 0)) + d @ Vector((x * g, -y * g, 0)) + Vector((0, 0, z(h))) for x, y, h in ((-.070, .072, .420), (.070, .072, .420), (.094, .096, .204), (-.094, .096, .204))])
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
for b in bpy.data.images: b.name = b.name.split('.')[0].split('_')[-1]   # Godot legt sie als laterne_eisen.jpg und laterne_glas.jpg ab
bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, 'laterne.glb'), export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
