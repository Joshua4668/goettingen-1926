# Geschlossene Pferdedroschke für die Startplätze, nach dem gemalten Bild rahmen/kutsche.webp: dicke krumme Räder, geschwungener Kasten, Lederdach.
# Bilder: python spiel/werkstatt/kutsche.py bilder <wagen_blatt.png> -> spiel/bilder/kutsche_*.webp (das Blatt liegt bei Joshua in zielbilder/wagen)
# Bauen: blender -b --factory-startup -P spiel/werkstatt/kutsche.py -- [vorschau.png] -> spiel/kutsche.glb (unter einer Minute)
# Maße in Metern und in Godot-Achsen: x rechts, y oben, vorn ist -z, Ursprung am Boden unter dem Wagenkasten.
# Die Stoffe heißen lack, schwarz, dach, sitz, holz, bretter, metall, messing, polster, glas, laternenglas, laternenscheibe. Aussehen bekommen sie in spiel/kutsche.gd.
# Punktfarben: Rot = Schatten in Ecken, Grün = abgestoßene Kante, Blau = Helligkeit des einzelnen Teils.
# Maße für das Aussteigen stehen auch in kutsche.gd und müssen dazu passen.
import math, os, random, sys
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'kutsche.glb')
if 'bilder' in sys.argv:
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    b = Image.open(sys.argv[sys.argv.index('bilder') + 1]).convert('RGB'); F = b.width // 4
    # Feld im Blatt (Spalte, Zeile), Rand abschneiden, Größe, Stärke des Reliefs
    for n, (s, z), rand, gr, k in (('lack', (0, 0), .07, 768, 2.2), ('schwarz', (1, 0), .06, 512, 3), ('dach', (2, 0), .02, 768, 3), ('sitz', (3, 0), .06, 512, 3), ('holz', (0, 1), .02, 768, 3.5), ('bretter', (1, 1), 0, 768, 3.5),
            ('metall', (3, 1), .02, 512, 3), ('messing', (0, 2), .08, 512, 2), ('polster', (1, 2), None, 512, 4), ('schlamm', (3, 2), .02, 512, 3)):
        x, y = s * F, z * F
        if n == 'polster': f = b.crop((x + int(.1645 * F), y + int(.155 * F), x + int(.8355 * F), y + int(.8475 * F))).resize((gr, gr), Image.LANCZOS); a = np.asarray(f, 'float32')   # genau zwei Rauten, passt von selbst aneinander
        else:
            r = int(rand * F); a = np.asarray(b.crop((x + r, y + r, x + F - r, y + F - r)).resize((int(gr * 1.14),) * 2, Image.LANCZOS), 'float32')
            m = a.mean((0, 1), keepdims=True); g = gaussian_filter(a.mean(2), gr * .22, mode='nearest')[..., None]; a = a * (g.mean() / g) ** .8   # gemalte große Schatten heraus, sonst sieht man die Wiederholung
            u = a.shape[0] - gr; t = np.linspace(0, 1, u)[:, None, None]
            for _ in (0, 1): q = a[:gr].copy(); q[:u] = a[gr:] * (1 - t) + a[:u] * t; a = q.transpose(1, 0, 2)   # Ränder überblenden
        if n == 'metall': a = a * .85 + 12
        a = a.clip(0, 255); Image.fromarray(a.astype('uint8')).save(os.path.join(HIER, '..', 'bilder', f'kutsche_{n}.webp'), quality=90, method=6)
        l = a.mean(2) / 255; h = sum(w * gaussian_filter(l, o, mode='wrap') for w, o in ((.5, 1), (1.2, 2.5), (1.2, 6))); dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
        v = np.stack([-dx * k * 2, dy * k * 2, np.ones_like(dx)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True)
        if n != 'schlamm': Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).resize((512, 512), Image.LANCZOS).save(os.path.join(HIER, '..', 'bilder', f'kutsche_{n}_n.webp'), quality=92, method=6)
    sys.exit()

import bpy, bmesh
from mathutils import Vector, noise
sys.path.insert(0, os.path.join(HIER, '..', '..', 'karte', 'werkstatt', 'gen')); sys.dont_write_bytecode = True
from laternen import Schmied, MESSING, GLANZ   # Baukasten der Stadtlaternen
VORSCHAU = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else ''
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene; wuerfel = random.Random(1926)
KACHEL = dict(lack=1.1, schwarz=.7, dach=1.0, sitz=.7, holz=.55, bretter=.62, metall=.42, messing=.5, polster=.42, glas=1, laternenglas=1, laternenscheibe=1)   # Meter je Bild
STOFF = {n: bpy.data.materials.new(n) for n in KACHEL}; KANTE = bpy.data.materials.new('kante')
X = .62; GURT = 1.28; TUER = (-.36, .34)   # Außenseite der Seitenwand, Höhe der Zierleiste, Türöffnung von vorn nach hinten
HINTEN, VORN, RH, RV = .95, -1.28, .58, .43; RX = .80   # Achsen, Radien und Spur
def V(x, y, z): return Vector((x, -z, y))
rahmen = []; wagen = []; liste = rahmen   # rahmen: alles unter dem Kasten, wagen: der Kasten, er wird noch gebogen

def netz(p, f, stoff, fase=0., wohin=None, uv=None, dick=0., krumm=0.):
    """Ein Teil aus Punkten und Flächen. uv sind Meter je Ecke, sonst wird das Bild flach aufgelegt, Maserung längs"""
    m = bpy.data.meshes.new('n'); m.from_pydata([V(*(a + wuerfel.uniform(-krumm, krumm) for a in q)) for q in p], [], f); lage = m.uv_layers.new(name='uv'); k = KACHEL[stoff]; wo = (wuerfel.random(), wuerfel.random())
    if uv:
        for g in m.polygons:
            for i, l in enumerate(g.loop_indices): lage.data[l].uv = [a / k + b for a, b in zip(uv[g.index][i], wo)]
    b = bmesh.new(); b.from_mesh(m)
    if not uv: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    else: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free(); o = bpy.data.objects.new('n', m); szene.collection.objects.link(o)
    return fertig(o, stoff, fase, wohin, not uv, dick, wo)
def fertig(o, stoff, fase=0., wohin=None, flach=True, dick=0., wo=(0, 0)):
    m = o.data; m.materials.clear(); m.materials.append(STOFF[stoff]); m.materials.append(KANTE); lage = m.uv_layers[0] if m.uv_layers else m.uv_layers.new(name='uv'); lage.name = 'uv'   # überall derselbe Name, sonst gehen die Bilder beim Verbinden verloren
    for g in m.polygons: g.material_index = 0
    if flach:
        k = KACHEL[stoff]; e = [[v.co[i] for v in m.vertices] for i in range(3)]; lang = [max(a) - min(a) for a in e]
        for g in m.polygons:
            a = max(range(3), key=lambda i: abs(g.normal[i])); i, j = [(1, 2), (0, 2), (0, 1)][a]
            if stoff in ('holz', 'bretter', 'schwarz') and lang[j] > lang[i]: i, j = j, i
            for l in g.loop_indices: c = m.vertices[m.loops[l].vertex_index].co; lage.data[l].uv = (c[i] / k + wo[0], c[j] / k + wo[1])
    if dick: d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = dick; d.offset = 0
    if fase: d = o.modifiers.new('f', 'BEVEL'); d.width = fase; d.segments = 1 if fase < .012 else 2; d.angle_limit = math.radians(38); d.material = 1; d.limit_method = 'ANGLE'
    if dick or fase:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for d in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=d.name)
    m = o.data; c = m.color_attributes.new('Farbe', 'FLOAT_COLOR', 'CORNER'); hell = wuerfel.uniform(.35, .65)
    for g in m.polygons:
        for l in g.loop_indices: c.data[l].color = (1, float(g.material_index == 1), hell, 1)
        g.material_index = 0
    m.materials.pop(index=1); (liste if wohin is None else wohin).append(o); return o
def kasten(x, y, z, stoff, fase=.012, wohin=None, krumm=.004):
    p = [(a, b, c) for a in x for b in y for c in z]; return netz(p, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], stoff, fase, wohin, krumm=krumm)
def platte(rand, loecher, wo, stoff, achse='x', dick=.03, fase=.008, wohin=None):
    """Brett mit Löchern. achse x: Umriss aus (z, y) bei x = wo, achse z: Umriss aus (x, y) bei z = wo"""
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = dick / 2
    for r in [rand] + loecher:
        s = c.splines.new('POLY'); s.points.add(len(r) - 1); s.use_cyclic_u = True
        for q, e in zip(s.points, r): q.co = (e[0], e[1], 0, 1)
    o = bpy.data.objects.new('c', c); szene.collection.objects.link(o); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for v in m.vertices: a, b, t = v.co; v.co = V(wo + t, b, a) if achse == 'x' else V(a, b, wo + t)
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_limit(b, angle_limit=.01, verts=b.verts, edges=b.edges); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free()
    o = bpy.data.objects.new('p', m); szene.collection.objects.link(o); return fertig(o, stoff, fase, wohin, wo=(wuerfel.random(), wuerfel.random()))
def band(weg, breit, dick, stoff, quer=(1, 0, 0), fase=.006, wohin=None, krumm=.003, ecken=4, zu=True):
    """Balken oder Flacheisen entlang eines Weges, breit in Richtung quer. breit und dick dürfen Funktionen von 0 bis 1 sein, ecken > 4 macht eine Stange"""
    w = [Vector(p) for p in weg]; p = []; uv = []; s = 0.; n = ecken; wert = lambda a, t: a(t) if callable(a) else a; laenge = []
    for i, a in enumerate(w):
        if i: s += (a - w[i - 1]).length
        laenge.append(s)
    for i, a in enumerate(w):
        t = (w[min(i + 1, len(w) - 1)] - w[max(i - 1, 0)]).normalized(); q = Vector(quer); q = (q - t * q.dot(t)); q = q.normalized() if q.length > .05 else t.orthogonal().normalized(); h = t.cross(q); b, d = wert(breit, laenge[i] / s) / 2, wert(dick, laenge[i] / s) / 2
        r = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if n == 4 else [(math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n)]
        for x, y in r: p.append(tuple(a + q * b * x + h * d * y + Vector([wuerfel.uniform(-krumm, krumm) for _ in range(3)])))
    um = 2 * (wert(breit, .5) + wert(dick, .5)); f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(w) - 1) for k in range(n)]
    uv = [[(laenge[i], um * k / n), (laenge[i], um * (k + 1) / n), (laenge[i + 1], um * (k + 1) / n), (laenge[i + 1], um * k / n)] for i in range(len(w) - 1) for k in range(n)]
    if zu:
        for e in (tuple(range(n)), tuple(range((len(w) - 1) * n, len(w) * n))): f.append(e); uv.append([(.02 * (k % 2), .02 * (k // 2)) for k in range(n)])
    return netz(p, f, stoff, fase, wohin, uv)
def dreh(profil, mitte, stoff, n=20, achse='x', wohin=None, kante=(), krumm=0.):
    """Drehkörper, profil geschlossen aus (Weg auf der Achse, Radius). kante: Nummern der Ringe, die abgestoßen sind"""
    e = [((w, c * r, s * r) if achse == 'x' else (c * r, w, s * r)) for w, r in profil for c, s in ((math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n))]; m = len(profil); g = max(r for _, r in profil)
    weit = [0.]
    for a, b in zip(profil, profil[1:] + profil[:1]): weit.append(weit[-1] + math.dist(a, b))
    f = [(j * n + k, j * n + (k + 1) % n, (j + 1) % m * n + (k + 1) % n, (j + 1) % m * n + k) for j in range(m) for k in range(n)]; u = math.tau * g / n
    uv = [[(k * u, weit[j]), ((k + 1) * u, weit[j]), ((k + 1) * u, weit[j + 1]), (k * u, weit[j + 1])] for j in range(m) for k in range(n)]
    o = netz([tuple(a + b for a, b in zip(q, mitte)) for q in e], f, stoff, 0, wohin, uv, krumm=krumm)
    if kante:
        c = o.data.color_attributes['Farbe']; r_ = {round(profil[j][1], 4) for j in kante}; mitt = V(*mitte)
        for l in o.data.loops:
            q = o.data.vertices[l.vertex_index].co - mitt; r = math.hypot(q.y, q.z) if achse == 'x' else math.hypot(q.x, q.y)
            if any(abs(r - a) < .003 for a in r_): c.data[l.index].color[1] = .7
    return o
def niet(p, r, stoff='metall', wohin=None):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=r); m = bpy.data.meshes.new('n'); b.to_mesh(m); b.free()
    for v in m.vertices: v.co += V(*p)
    o = bpy.data.objects.new('n', m); szene.collection.objects.link(o); o = fertig(o, stoff, 0, wohin)
    for c in o.data.color_attributes['Farbe'].data: c.color[1] = .6
    return o
def bogen(m, r, a, b, n=10): return [(m[0] + r[0] * math.cos(math.radians(a + (b - a) * i / n)), m[1] + r[1] * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def glatt(p, n=3):   # weicher Bogen durch die Punkte
    p = [Vector(a) for a in p]; q = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]; e = []
    for i in range(1, len(q) - 2):
        for k in range(n): t = k / n; e.append(tuple(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3)))
    return e + [tuple(p[-1])]
def beide(f): f(-1); f(1)
def weich(a, b, x): t = min(max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t)
def stuetz(tab, y):
    for (a, p), (b, q) in zip(tab, tab[1:]):
        if y <= b: return p + (q - p) * weich(a, b, max(y, a))
    return tab[-1][1]

# --- Wagenkasten, erst gerade gebaut und am Ende gebogen: Seitenriss (z, y), vorn -z ---
liste = wagen
vorn = glatt([(-.74, GURT), (-.74, 1.08), (-.71, .92), (-.65, .77), (-.56, .65), (-.46, .58), (TUER[0], .56)], 2) + [(TUER[0], GURT)]
hinten = [(TUER[1], GURT)] + glatt([(TUER[1], .56), (.46, .575), (.60, .63), (.72, .73), (.82, .87), (.88, 1.05), (.90, GURT)], 2)
OBEN = 2.05; vz, hz = (lambda y: -.74 - .07 * (y - GURT) / .77), (lambda y: .90 + .09 * (y - GURT) / .77)
FENSTER = [(-.27, 1.40), (.25, 1.40), (.25, 1.80)] + bogen((-.01, 1.80), (.26, .11), 0, 180, 8)[1:-1] + [(-.27, 1.80)]
def zug(p, s, r, stoff, x=0., wohin=None, zu=False, fase=0, ecken=6):   # Leiste auf der Seitenwand entlang von (z, y)
    p = list(p) + ([p[0]] if zu else []); return band([(s * (X + x), y, z) for z, y in p], r, r, stoff, fase=fase, wohin=wohin, ecken=ecken, krumm=.0015)
def seite(s):
    for r in (vorn, hinten): platte(r, [], s * X, 'lack', dick=.04)
    platte([(-.74, GURT), (TUER[0], GURT), (TUER[0], 1.97), (TUER[1], 1.97), (TUER[1], GURT), (.90, GURT), (hz(OBEN), OBEN), (vz(OBEN), OBEN)], [], s * X, 'schwarz', dick=.04)
    # Messingfaden in den Feldern, Gurtleiste, schwarze Einfassung unten
    zug([(-.70, 1.35), (-.41, 1.35), (-.41, 1.92), (-.755, 1.92)], s, .013, 'messing', .021, zu=True); zug([(.39, 1.35), (.86, 1.35), (.925, 1.92), (.39, 1.92)], s, .013, 'messing', .021, zu=True)
    for a, b in ((-.76, TUER[0]), (TUER[1], .92)): band([(s * (X + .014), GURT, a + (b - a) * i / 4) for i in range(5)], .030, .046, 'messing', fase=.008)
    zug(vorn[:-1] + [(0, .54)] + hinten[1:], s, .050, 'schwarz', .004, fase=.010, ecken=4)
    for a, f in ((-.74, vz), (.90, hz)): band([(s * (X - .004), y, f(y)) for y in (GURT, 1.5, 1.8, OBEN)], .058, .058, 'schwarz', fase=.014)   # Eckpfosten
beide(seite)
def falz(s):   # Leisten hinter den Türspalten, sonst sieht man hindurch
    for z in TUER: kasten(sorted((s * (X - .050), s * (X - .026))), (.57, 2.02), (z - .035, z + .035), 'schwarz', 0)
    for y in (.585, 1.965): kasten(sorted((s * (X - .050), s * (X - .026))), (y - .03, y + .03), TUER, 'schwarz', 0)
beide(falz)
def huelle(rand, stoff, dick=.034, b=X - .01):
    p = [(x, y, z) for z, y in rand for x in (-b, -b / 3, b / 3, b)]; s = [0.]
    for a, c in zip(rand, rand[1:]): s.append(s[-1] + math.dist(a, c))
    x = (-b, -b / 3, b / 3, b); return netz(p, [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(len(rand) - 1) for k in range(3)], stoff, uv=[[(x[k], s[i]), (x[k + 1], s[i]), (x[k + 1], s[i + 1]), (x[k], s[i + 1])] for i in range(len(rand) - 1) for k in range(3)], dick=dick)
huelle(vorn[:-1] + hinten[1:], 'lack'); huelle([(hz(y), y) for y in (GURT, 1.5, 1.8, OBEN)], 'dach'); kuppe = platte([(-X, 2.0), (X, 2.0), (X, OBEN), (.4, 2.15), (0, 2.19), (-.4, 2.15), (-X, OBEN)], [], 0, 'dach', 'z', .034, 0)
stirn = platte([(-X, GURT), (X, GURT), (X, OBEN), (.4, 2.15), (0, 2.19), (-.4, 2.15), (-X, OBEN)], [[(-.36, 1.58), (.36, 1.58), (.36, 1.80)] + bogen((0, 1.80), (.36, .10), 0, 180, 8)[1:-1] + [(-.36, 1.80)]], 0, 'schwarz', 'z', .04)
scheibe = platte([(-.38, 1.56), (.38, 1.56), (.38, 1.92), (-.38, 1.92)], [], 0, 'glas', 'z', .008, 0)
for o in (stirn, scheibe):
    for v in o.data.vertices: v.co.y -= vz(v.co.z)
for v in kuppe.data.vertices: v.co.y -= hz(v.co.z)
band([(x, y, vz(y) - .02) for x, y in [(-.37, 1.57), (.37, 1.57), (.37, 1.80)] + bogen((0, 1.80), (.37, .11), 0, 180, 8)[1:-1] + [(-.37, 1.80), (-.37, 1.57)]], .034, .030, 'holz', quer=(0, 0, 1), fase=.006)
for z in (-.755, .915): band([(x, GURT, z) for x in (-.62, -.2, .2, .62)], .030, .046, 'messing', quer=(0, 0, 1), fase=.008)
band([(0, y, hz(y) + .018) for y in (GURT + .03, 1.5, 1.8, OBEN)], .030, .018, 'dach', fase=.005)   # Naht im Leder hinten
for x in (-.32, .32): dreh([(0, .001), (0, .052), (.016, .050), (.028, .026), (.042, .022), (.046, .001)], (0, 0, 0), 'messing', 12, 'y'); o = liste[-1]; [setattr(v, 'co', V(x + v.co.x, 1.80 + v.co.y, hz(1.80) + .015 + v.co.z)) for v in o.data.vertices]
# Dach: gewölbtes Leder mit dicker, hängender Kante und Nähten
def dachpunkt(u, v, h=0.):   # u quer, v längs, beide -1 bis 1
    x = .725 * u; z = .09 + 1.03 * v; k = max(abs(u), abs(v)); r = (abs(u) ** 5 + abs(v) ** 5) ** .2 or 1; f = k / r if k else 1
    return (x * f, 2.075 + .175 * (1 - abs(u) ** 2.6) * (1 - .45 * abs(v) ** 3) + .02 * (1 - v * v) - .030 * max(abs(u), abs(v)) ** 8 + h + .006 * noise.noise(Vector((u * 2.3, v * 4, 1))), z * f)
N, M = 14, 18; p = [dachpunkt(-1 + 2 * i / N, -1 + 2 * j / M) for j in range(M + 1) for i in range(N + 1)]; f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]
netz(p, f, 'dach', uv=[[(p[k][0], p[k][2]) for k in g] for g in f], dick=.05)
rund = [(-1 + 2 * i / 10, -1) for i in range(10)] + [(1, -1 + 2 * i / 12) for i in range(12)] + [(1 - 2 * i / 10, 1) for i in range(10)] + [(-1, 1 - 2 * i / 12) for i in range(13)]
band([Vector(dachpunkt(*q)) + Vector((0, -.022, 0)) for q in rund], .062, .074, 'dach', quer=(0, 1, 0), fase=.016, krumm=.005)
for v in (-.52, .02, .56): band([dachpunkt(-1 + 2 * i / 12, v, .026) for i in range(13)], .042, .026, 'dach', quer=(0, 0, 1), fase=.007)
for i, q in enumerate(rund[:-1]): (lambda a: niet((a[0] * 1.045, a[1] - .022, a[2] * 1.03 - .003), .012, 'messing'))(dachpunkt(*q)) if i % 2 else None
# Innen: Boden, Bank mit Polster und Lehne, Himmel
B = .585
kasten((-B, B), (.585, .615), (-.60, .56), 'bretter', 0); kasten((-B, B), (.61, .92), (.36, .80), 'schwarz', .01); kasten((-B, B), (.92, 1.05), (.32, .82), 'polster', .045)
kasten((-B, B), (1.03, 1.66), (.77, .87), 'polster', .04); kasten((-B, B), (1.965, 1.985), (-.70, .84), 'schwarz', 0)
def innenwand(s):   # gepolstertes Seitenteil hinter der Tür
    kasten(sorted((s * (B - .03), s * (B + .012))), (1.05, 1.62), (.37, .80), 'polster', .015)
beide(innenwand)

# --- Türen, Angel vorn ---
def tuer(s):
    t = []; z0, z1 = TUER[0] + .010, TUER[1] - .010; x = s * (X + .006)
    platte([(z0, .575), (z1, .575), (z1, GURT), (z0, GURT)], [], x, 'lack', dick=.044, fase=.010, wohin=t); platte([(z0, GURT), (z1, GURT), (z1, 1.96), (z0, 1.96)], [FENSTER], x, 'schwarz', dick=.044, fase=.010, wohin=t)
    platte([(-.29, 1.38), (.27, 1.38), (.27, 1.93), (-.29, 1.93)], [], x, 'glas', dick=.008, fase=0, wohin=t)
    band([(x + s * .024, y, z) for z, y in [(-.275, 1.395), (.255, 1.395), (.255, 1.80)] + bogen((-.01, 1.80), (.265, .115), 0, 180, 8)[1:-1] + [(-.275, 1.80), (-.275, 1.395)]], .034, .036, 'holz', fase=.007, wohin=t)
    band([(x + s * .010, GURT, z0 + (z1 - z0) * i / 3) for i in range(4)], .034, .046, 'messing', fase=.008, wohin=t)
    zug([(-.30, 1.22), (.28, 1.22), (.28, .72), (.20, .64), (-.22, .64), (-.30, .72)], s, .014, 'messing', .031, t, zu=True)
    # Knauf mit Schild, zwei geschmiedete Angelbänder
    kasten(sorted((x + s * .020, x + s * .034)), (1.02, 1.17), (z1 - .125, z1 - .065), 'messing', .006, t)
    k = [(.0, .001), (.0, .016), (.035, .014), (.045, .030), (.066, .036), (.086, .026), (.092, .001)]; dreh([(s * a, r) for a, r in k], (x + s * .03, 1.095, z1 - .095), 'messing', 12, wohin=t)
    for y, lg in ((.74, .20), (1.17, .20), (1.90, .07)):
        band([(x + s * .028, y + wuerfel.uniform(-.005, .005), z0 - .01 + lg * q) for q in (0, .5, 1)], .016, lambda u: .050 - .024 * u, 'metall', fase=.004, wohin=t); band([(x + s * .024, y - .045, z0 - .008), (x + s * .024, y + .045, z0 - .008)], .036, .036, 'metall', fase=0, wohin=t, ecken=8)
        for q in (.05, .14)[:1 if lg < .1 else 2]: niet((x + s * .038, y, z0 + q), .011, wohin=t)
    return t
tueren = {'TuerL': tuer(-1), 'TuerR': tuer(1)}

# --- Kutschbock: geschwungene Seiten, Bank, Fußbrett, Spritzleder ---
unten = glatt([(-.735, .76), (-.95, .70), (-1.28, .70), (-1.58, .76), (-1.76, .87), (-1.88, 1.06)]); oben = glatt([(-1.88, 1.06), (-1.80, 1.08), (-1.70, 1.01), (-1.56, .95), (-1.43, .945), (-1.34, .99), (-1.28, 1.08), (-1.25, 1.22)], 2); bock = [(-.735, 1.22)] + unten + oben[1:]
def bockseite(s):
    platte(bock, [], s * .475, 'lack', dick=.045, fase=.012); band([(s * .478, y + .004, z) for z, y in oben], .062, .026, 'schwarz', fase=.007); band([(s * .478, y - .004, z) for z, y in unten], .062, .030, 'schwarz', fase=.008)
    kasten(sorted((s * .495, s * .508)), (1.05, 1.12), (-1.10, -.92), 'messing', .005)
    # Armlehne aus Holz auf Eisenstütze
    band([(s * .50, 1.30, -1.14), (s * .52, 1.42, -1.17), (s * .52, 1.50, -1.16)], .026, .026, 'metall', fase=.004); band([(s * .51, 1.55, -.80), (s * .52, 1.535, -1.0), (s * .525, 1.52, -1.24)], .062, .038, 'holz', fase=.010)
beide(bockseite)
kasten((-.45, .45), (.76, 1.24), (-1.25, -1.215), 'dach', 0); kasten((-.53, .53), (1.225, 1.275), (-1.31, -.76), 'schwarz', .014); kasten((-.49, .49), (1.27, 1.39), (-1.30, -.86), 'sitz', .045, krumm=.010)
o = kasten((-.47, .47), (1.36, 1.60), (-.88, -.80), 'dach', .034, krumm=.008)
for i in range(4): kasten((-.455, .455), (.80 + .035 * i, .835 + .035 * i), (-1.32 - .125 * i - .118, -1.32 - .125 * i), 'holz', .008)
spritz = [(-1.83, .99), (-1.93, 1.12), (-1.985, 1.27), (-2.0, 1.42)]; netz([(x, y, z) for z, y in spritz for x in (-.46, -.15, .15, .46)], [(4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4) for i in range(3) for k in range(3)], 'dach', dick=.032)
band([(-.47, y, z) for z, y in spritz] + [(-.38, 1.46, -2.0), (0, 1.475, -2.005), (.38, 1.46, -2.0)] + [(.47, y, z) for z, y in spritz[::-1]], .036, .036, 'metall', quer=(0, 0, 1), fase=.006)
beide(lambda s: band([(s * .47, 1.485 - .075 * math.cos(w), -1.985 - .055 * math.sin(w)) for w in (math.tau * i / 10 for i in range(11))], .030, .030, 'metall', fase=0, ecken=6))   # Ringe für die Zügel

# --- Räder: krumme Felgen, dicke Speichen, Eisenreifen ---
liste = rahmen
def rad(s, z, r, speichen):
    x = s * RX; m = (x, r, z); vorher = len(rahmen); W = .043
    dreh([(-W, r - .022), (W, r - .022), (W - .004, r - .001), (-W + .004, r - .001)], m, 'metall', 40, kante=(2,)); dreh([(-W + .002, r - .020), (-W - .004, r - .060), (-W + .010, r - .108), (W - .010, r - .108), (W + .004, r - .060), (W - .002, r - .020)], m, 'holz', 40, kante=(2,))
    k = [(-.115, .001), (-.115, .052), (-.095, .060), (-.055, .082), (.045, .086), (.085, .066), (.115, .060), (.120, .001)]; dreh([(s * a, q) for a, q in k], m, 'holz', 14)
    for a, q in ((-.075, .080), (.075, .078)): dreh([(s * (a - .016), q - .02), (s * (a - .016), q + .004), (s * (a + .016), q + .004), (s * (a + .016), q - .02)], m, 'metall', 14, kante=(1,))
    dreh([(s * a, q) for a, q in ((.115, .001), (.115, .050), (.140, .050), (.158, .034), (.170, .018), (.172, .001))], m, 'metall', 10, kante=(2,))
    for k in range(speichen):
        a = math.tau * (k + .5) / speichen + wuerfel.uniform(-.035, .035); c, d = math.cos(a), math.sin(a); e = wuerfel.uniform(-.012, .012); L = r - .10
        band([(x + q2, r + c * q - d * q3, z + d * q + c * q3) for q, q2, q3 in ((.06, 0, 0), (.06 + (L - .06) * .45, .0, e), (L, 0, e * .3))], lambda u: .066 - .014 * u, lambda u: .072 - .022 * math.sin(math.pi * min(u * 1.2, 1)), 'holz', fase=.011)
    for k in range(5):   # Klammern über den Stößen der Felge
        a = math.tau * k / 5 + .2 + z; c, d = math.cos(a), math.sin(a)
        for q in (-1, 1):
            px = x + q * (W + .003); band([(px, r + c * R - d * t, z + d * R + c * t) for t, R in ((-.055, r - .063), (0, r - .060), (.055, r - .063))], .014, .034, 'metall', fase=.004); [niet((px + q * .008, r + c * (r - .062) - d * t, z + d * (r - .062) + c * t), .009) for t in (-.038, .038)]
    phase = wuerfel.uniform(0, 9)
    for o in rahmen[vorher:]:   # nicht ganz rund und leicht verzogen
        for v in o.data.vertices:
            w = V(x, r, z); q = v.co - w; a = math.atan2(q.z, q.y); l = math.hypot(q.y, q.z) / r; g = .011 * math.sin(2 * a + phase) + .006 * math.sin(5 * a + phase * 2); v.co = w + Vector((q.x + l * l * .012 * math.sin(a + phase), q.y * (1 + g * l), q.z * (1 + g * l)))
beide(lambda s: (rad(s, HINTEN, RH, 10), rad(s, VORN, RV, 8)))
# --- Fahrgestell ---
for z, r in ((HINTEN, RH), (VORN, RV)): kasten((-.66, .66), (r - .045, r + .05), (z - .045, z + .045), 'holz', .014); beide(lambda s: band([(s * .60, r, z), (s * .74, r, z)], .062, .062, 'metall', fase=0, ecken=8)); [kasten((x - .02, x + .02), (r - .056, r + .061), (z - .056, z + .056), 'metall', .005) for x in (-.56, -.22, .22, .56)]
band([(0, RH + .01, HINTEN), (0, .52, .5), (0, .455, 0), (0, .46, -.5), (0, .52, -.9), (0, .56, VORN)], .085, .075, 'holz', fase=.014)   # Langbaum
def feder(s, z, y, hoch, lang, x=.46):
    for d, l in ((0, 1.), (.017, .74), (.034, .50), (.051, .28)): band([(s * x, y - hoch * (1 - (l * k / 5) ** 2) - d, z + lang * k / 5 * l) for k in range(-5, 6)], .058, .015, 'metall', fase=.004)
    kasten(sorted((s * (x - .04), s * (x + .04))), (y - hoch - .065, y - hoch + .014), (z - .035, z + .035), 'metall', .007)
    for e in (-1, 1): band([(s * x - .042, y + .004, z + e * lang), (s * x + .042, y + .004, z + e * lang)], .036, .036, 'metall', fase=0, ecken=8)
beide(lambda s: feder(s, VORN, RV + .245, .10, .33))
def c_feder(s):   # hinten: großes C aus Eisen, der Kasten hängt an einem Lederriemen
    x = s * .44; w = glatt([(1.02, .62), (1.16, .66), (1.27, .77), (1.325, .92), (1.31, 1.07), (1.23, 1.18), (1.11, 1.215), (1.02, 1.17)], 2)
    band([(x, y, z) for z, y in w], .066, lambda u: .042 - .016 * u, 'metall', fase=.007); band([(x, y, z + .028) for z, y in w[2:11]], .058, .020, 'metall', fase=.005); band([(x, y, z + .045) for z, y in w[4:9]], .050, .018, 'metall', fase=.005)
    kasten(sorted((x - .05, x + .05)), (.60, .69), (.90, 1.04), 'metall', .010); dreh([(-.05, .001), (-.05, .034), (.05, .034), (.05, .001)], (x, 1.165, 1.015), 'messing', 10)
    band([(x, 1.15, 1.0), (x, .95, .955), (x, .74, .86), (x, .60, .66), (x, .545, .40)], .070, .020, 'sitz', fase=.005); kasten(sorted((x - .045, x + .045)), (.90, .97), (.93, .985), 'messing', .008)
beide(c_feder)
kasten((-.52, .52), (.86, .91), (1.00, 1.27), 'schwarz', .012); [band([(s * .50, .885, 1.02), (s * .50, .72, .98), (s * .50, .60, .97)], .034, .030, 'metall', fase=.005) for s in (-1, 1)]; band([(-.52, .92, 1.26), (0, .925, 1.27), (.52, .92, 1.26)], .026, .026, 'messing', quer=(0, 0, 1), fase=0, ecken=8)
dreh([(-.024, .001), (-.024, .30), (.024, .30), (.024, .001)], (0, .655, VORN), 'metall', 24, 'y', kante=(1,)); dreh([(-.03, .001), (-.03, .24), (.03, .24), (.03, .001)], (0, .60, VORN), 'holz', 20, 'y')
beide(lambda s: band([(s * .40, .62, -.76), (s * .41, .565, -.52), (s * .41, .50, -.25), (s * .41, .475, .15), (s * .41, .50, .50)], .06, .036, 'metall', fase=.008))
# --- Kotflügel hinten, Tritt ---
def fluegel(s):
    p = glatt([(.26, .62), (.29, .80), (.37, .98), (.50, 1.12), (.68, 1.215), (.88, 1.25), (1.10, 1.225), (1.28, 1.13)], 2); x = (.685, .80, .925)
    netz([(s * a, y + (.018 if k == 1 else 0), z) for z, y in p for k, a in enumerate(x)], [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(len(p) - 1) for k in range(2)], 'dach', dick=.026)
    for a in (x[0], x[2]): band([(s * a, y, z) for z, y in p], .028, .034, 'schwarz', fase=.007)
    for z, y in ((.42, 1.10), (.80, 1.27)): band([(s * .56, y - .12, z + .04), (s * .66, y - .06, z + .03), (s * .72, y - .045, z + .03)], .030, .024, 'metall', fase=.004)
beide(fluegel)
def tritt(s):
    kasten(sorted((s * .67, s * .93)), (.325, .36), (-.215, .175), 'holz', .010)
    for z in (-.16, .12): band([(s * .50, .56, z), (s * .60, .50, z), (s * .655, .40, z), (s * .68, .318, z), (s * .92, .312, z), (s * .945, .345, z)], .034, .022, 'metall', quer=(0, 0, 1), fase=.005); niet((s * .72, .362, z), .010); niet((s * .88, .362, z), .010)
beide(tritt)
# --- Laternen aus dem Baukasten der Stadt ---
def laterne(s):
    l = Schmied(); l.kopf((0, 0, 0), .86); l.eckig([(-.442, .012), (-.462, .026), (-.490, .030), (-.540, .014), (-.60, .010)], (0, 0), 8, farbe=MESSING, kante=GLANZ, fase=.003); l.bm.normal_update(); mitte = Vector((s * .835, 1.90, -.68)); gl = l.uv
    for stoff in ('metall', 'messing', 'laternenglas', 'laternenscheibe'):
        fl = [f for f in l.bm.faces if stoff == ((0, 'laternenglas', 'laternenscheibe')[f.material_index] if f.material_index else 'messing' if f.loops[0][l.farbe][0] > 2 * f.loops[0][l.farbe][2] else 'metall')]
        p = []; g = []; uv = []; kant = []
        for f in fl: g.append(tuple(range(len(p), len(p) + len(f.verts)))); p += [tuple(mitte + Vector((e.vert.co.x, e.vert.co.z, -e.vert.co.y))) for e in f.loops]; uv.append([tuple(e[gl].uv) if stoff[:7] == 'laterne' else (e[gl].uv.x * .06, e[gl].uv.y * .1) for e in f.loops]); kant.append(f.loops[0][l.farbe][2] > .25)
        m = bpy.data.meshes.new('l'); m.from_pydata([V(*q) for q in p], [], g); u = m.uv_layers.new(name='uv'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(q for f in uv for q in f)]
        if stoff == 'laternenglas': b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); b.to_mesh(m); b.free()   # die Flamme muss rund sein, daran erkennt der Shader ihre Mitte
        o = bpy.data.objects.new('l', m); szene.collection.objects.link(o); fertig(o, stoff, flach=False); c = o.data.color_attributes['Farbe']
        for f, k in zip(o.data.polygons, kant):
            for i in f.loop_indices: c.data[i].color[1] = float(k)
    band([(s * .60, 1.42, -.68), (s * .70, 1.40, -.68), (s * .78, 1.36, -.68), (s * .835, 1.40, -.68)], .036, .028, 'metall', quer=(0, 0, 1), fase=.005); band([(s * .60, 1.60, -.68), (s * .66, 1.50, -.68), (s * .74, 1.40, -.68)], .026, .022, 'metall', quer=(0, 0, 1), fase=.004); kasten(sorted((s * .625, s * .65)), (1.36, 1.64), (-.715, -.645), 'metall', .007)
beide(laterne)
# --- Schere, liegt rechts und links am Pferd an (pferd.py), dazu Schlaufen am Bauchgurt und Zügel bis zum Bock ---
def schere(s):
    band([(s * .38, .52, VORN + .02), (s * .43, .53, VORN - .4), (s * .47, .66, VORN - 1.0), (s * .47, .82, VORN - 1.7), (s * .445, .90, VORN - 2.3), (s * .42, .93, VORN - 2.75)], lambda u: .078 - .022 * u, lambda u: .078 - .022 * u, 'holz', fase=.015, krumm=.006)
    for z, y, x in ((-.10, .522, .39), (-.42, .535, .432), (-1.7, .82, .47), (-2.70, .928, .423)): kasten(sorted((s * x - .046, s * x + .046)), (y - .046, y + .046), (VORN + z - .025, VORN + z + .025), 'metall', .007)
    kasten(sorted((s * .445 - .052, s * .445 + .052)), (.845, .955), (VORN - 2.33, VORN - 2.26), 'schwarz', .010)
    band([(s * .12, 1.40, VORN - .30), (s * .14, 1.36, VORN - 1.1), (s * .14, 1.52, VORN - 1.9), (s * .17, 1.60, VORN - 2.42), (s * .20, 1.47, VORN - 2.85), (s * .185, 1.36, VORN - 3.19)], .022, .009, 'schwarz', quer=(0, 1, 0), fase=.002)
beide(schere); kasten((-.46, .46), (.43, .50), (VORN - .46, VORN - .38), 'holz', .014, krumm=.006); band([(-.62, .47, VORN - .22), (0, .485, VORN - .20), (.62, .47, VORN - .22)], .06, .05, 'holz', quer=(0, 1, 0), fase=.012)

# --- Biegen: Der Kasten wird unten schmal und oben breit, Gurt und Dach schwingen. Alles ist ein wenig krumm ---
BREITE = [(.50, .80), (.75, .91), (1.05, .985), (GURT, 1.0), (1.70, 1.035), (2.05, 1.075), (2.4, 1.075)]
def biegen(c):
    x, y, z = c.x, c.z, -c.y; q = ((z - .08) / .82) ** 2 if z > -.86 else ((-.86 - .08) / .82) ** 2; w = stuetz([(.5, 1.), (1.35, 1.), (2.0, -.75), (2.4, -.75)], y); bock = weich(-.74, -.95, z) if z < -.74 else 0
    y2 = y + (.050 * q - .020) * w * (1 - bock); x2 = x * (stuetz(BREITE, y) * (1 - bock) + bock); return krumm(V(x2, y2, z))
def krumm(c): return c + Vector((noise.noise(c * 1.5 + Vector((3, 0, 0))), noise.noise(c * 1.5 + Vector((0, 7, 0))), noise.noise(c * 1.7 + Vector((0, 0, 11))))) * .022
def schneiden(o):
    b = bmesh.new(); b.from_mesh(o.data)
    for achse, von, bis, schritt in ((2, .5, 2.1, .13), (1, -1.0, .9, .16)):
        k = [v.co[achse] for v in b.verts]; n = Vector((0, 0, 0)); n[achse] = 1; w = von + schritt
        while w < bis:
            if min(k) + .02 < w < max(k) - .02: p = Vector((0, 0, 0)); p[achse] = w; bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=n, dist=1e-4)
            w += schritt
    b.to_mesh(o.data); b.free()
for o in wagen + tueren['TuerL'] + tueren['TuerR']:
    if max(o.dimensions) > .25 or len(o.data.vertices) < 9: schneiden(o)
    for v in o.data.vertices: v.co = biegen(v.co)

def verbinden(t, name, ort=(0, 0, 0)):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in t]; bpy.context.view_layer.objects.active = t[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(34)); v = V(*ort); u = o.data.uv_layers['uv'].data; k = {tuple(sorted(e.vertices)): e for e in o.data.edges}
    for f in o.data.polygons:   # die Flamme bleibt rund
        if o.data.materials[f.material_index].name == 'laternenglas' and min(u[i].uv.x for i in f.loop_indices) > 1.5:
            for e in f.edge_keys: k[tuple(sorted(e))].use_edge_sharp = False
    for p in o.data.vertices: p.co -= v
    o.location = v; return o
teile = [verbinden(wagen + rahmen, 'Kasten')] + [verbinden(t, n, ((-1 if n == 'TuerL' else 1) * X, 0, TUER[0])) for n, t in tueren.items()]
print('Dreiecke', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in teile}, 'Maße', [round(x, 2) for x in teile[0].dimensions])

# --- Schatten in den Ecken in die Punktfarben rechnen (Rot) ---
bpy.ops.mesh.primitive_plane_add(size=12); boden = bpy.context.object; szene.render.engine = 'CYCLES'; szene.cycles.samples = 24; szene.world = bpy.data.worlds.new('w'); szene.world.light_settings.distance = .55
glas = []
for o in teile:   # Scheiben werfen keinen Schatten
    b = bmesh.new(); b.from_mesh(o.data); i = [k for k, m in enumerate(o.data.materials) if m.name in ('glas', 'laternenglas', 'laternenscheibe')]; c = b.copy(); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in i], context='FACES'); bmesh.ops.delete(c, geom=[f for f in c.faces if f.material_index not in i], context='FACES')
    m = o.data.copy(); c.to_mesh(m); b.to_mesh(o.data); b.free(); c.free(); g = bpy.data.objects.new('g', m); szene.collection.objects.link(g); g.location = o.location; g.hide_render = True; glas.append(g)
    a = o.data.color_attributes.new('Schatten', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a
FLAECHE = ('lack', 'schwarz', 'dach', 'sitz', 'polster', 'bretter'); klein = []
for o in teile:   # Beschläge getrennt rechnen, sonst machen sie dunkle Flecken auf die großen Flächen
    i = [k for k, m in enumerate(o.data.materials) if m.name in FLAECHE]; b = bmesh.new(); b.from_mesh(o.data); c = b.copy(); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index not in i], context='FACES'); bmesh.ops.delete(c, geom=[f for f in c.faces if f.material_index in i], context='FACES')
    m = o.data.copy(); c.to_mesh(m); b.to_mesh(o.data); b.free(); c.free(); g = bpy.data.objects.new('k', m); szene.collection.objects.link(g); g.location = o.location; klein.append(g)
def rechnen(l): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]; bpy.context.view_layer.objects.active = l[0]; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
for g in klein: g.hide_render = True
rechnen(teile)
for g in klein: g.hide_render = False
rechnen(klein); bpy.data.objects.remove(boden)
for o, g in zip(teile, klein): bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
for o, g in zip(teile, glas):
    f, a = o.data.color_attributes['Farbe'], o.data.color_attributes['Schatten']
    for l in o.data.loops: f.data[l.index].color[0] = a.data[l.vertex_index].color[0]
    o.data.color_attributes.remove(o.data.color_attributes['Schatten']); n = o.name; g.hide_render = False
    bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.data.color_attributes.active_color = o.data.color_attributes['Farbe']; o.data.color_attributes.render_color_index = o.data.color_attributes.active_color_index
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in teile]
bpy.ops.export_scene.gltf(filepath=ZIEL, export_format='GLB', use_selection=True, export_yup=True, export_tangents=False, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('Fertig', os.path.getsize(ZIEL) // 1024, 'KB')
if VORSCHAU:   # ohne Bilder, nur um die Form zu beurteilen
    F = dict(lack=(.05, .32, .32), schwarz=(.03, .028, .03), dach=(.05, .045, .045), sitz=(.25, .08, .03), holz=(.30, .15, .06), bretter=(.2, .1, .05), metall=(.10, .10, .12), messing=(.6, .4, .12), polster=(.3, .02, .03), glas=(.5, .6, .65), laternenglas=(1, .6, .2), laternenscheibe=(.5, .6, .65))
    for m in bpy.data.materials:
        if m.name in F: m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*F[m.name], 1); p.inputs['Roughness'].default_value = .6; p.inputs['Alpha'].default_value = .3 if m.name in ('glas', 'laternenscheibe') else 1
    szene.world.use_nodes = True; szene.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .68, 1)
    bpy.ops.mesh.primitive_plane_add(size=30); l = bpy.data.lights.new('l', 'SUN'); l.energy = 3; l.angle = .1; o = bpy.data.objects.new('l', l); szene.collection.objects.link(o); o.rotation_euler = (.7, .3, .6)
    k = bpy.data.cameras.new('k'); k.lens = 45; o = bpy.data.objects.new('k', k); szene.collection.objects.link(o); szene.camera = o; szene.render.engine = 'BLENDER_EEVEE'; szene.render.resolution_x, szene.render.resolution_y = 1100, 760
    for n, a, b in (('vorn', (4.4, 2.3, -4.6), (0, 1.0, -.6)), ('seite', (6.9, 1.5, -.5), (0, 1.05, -.5)), ('hinten', (-3.4, 2.0, 5.0), (0, 1.05, 0))):
        o.location = V(*a); o.rotation_euler = (V(*b) - V(*a)).to_track_quat('-Z', 'Y').to_euler(); szene.render.filepath = VORSCHAU.replace('.png', f'_{n}.png'); bpy.ops.render.render(write_still=True)
