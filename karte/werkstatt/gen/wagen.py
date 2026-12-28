# Die gemalten Wagen der Stadt nach zielbilder/wagen/wagen_vorlage.png: Leiterwagen, Heu dazu, Pritschenwagen, Bollerwagen, Bäckerkarren, Bücherkarren, Sackkarren.
# stadt.gd ersetzt damit beim Start die einfachen Formen gleichen Namens aus module.glb. Bodenhöhen und Umrisse sind dieselben, darauf stehen Säcke, Koffer und Bücher.
# Bilder: python karte/werkstatt/gen/wagen.py bilder <wagen_blatt.png> -> karte/material/wagen.webp und wagen_n.webp, 12 Bilder untereinander (SCHICHT)
# Bauen: blender -b --factory-startup -P karte/werkstatt/gen/wagen.py -> karte/stadt/wagen.glb (unter einer Minute)
# Gebaut wird wie in Godot: x rechts, y oben, vorn ist -z, Maße in Metern. Am Ende drehen sich die Wagen, in der Stadt zeigt die Deichsel nach -x.
# Punktfarbe: Schatten mal Helligkeit. Zweites UV: Nummer der Schicht und wie stark die Kante abgestoßen ist.
import math, os, random, sys, zlib
HIER = os.path.dirname(os.path.abspath(__file__)); KARTE = os.path.join(HIER, '..', '..')
SCHICHT = ['holz', 'bretter', 'metall', 'rot', 'creme', 'gruen', 'stroh', 'sack', 'brot', 'schlamm', 'buch', 'stirn']
REIHEN = ('bretter', 'rot', 'creme', 'gruen')   # vier gemalte Bretter untereinander
if 'bilder' in sys.argv:
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    b = Image.open(sys.argv[sys.argv.index('bilder') + 1]).convert('RGB'); F = b.width // 4; G = 768; farben, reliefs = [], []
    # Feld im Blatt (Spalte, Zeile), Rand abschneiden, Stärke des Reliefs
    feld = dict(holz=(0, 1, .02, 3.5), bretter=(1, 1, 0, 3.5), metall=(3, 1, .02, 3), rot=(0, 3, 0, 3.5), creme=(1, 3, 0, 3.5), gruen=(2, 3, 0, 3.5), stroh=(3, 3, .01, 4), sack=(2, 2, .09, 3), brot=(3, 0, .06, 3), schlamm=(3, 2, .02, 3), stirn=(2, 1, .01, 3))
    for n in SCHICHT:
        if n == 'buch': k = 2.5; a = np.asarray(Image.open(os.path.join(KARTE, 'material', 'kram.webp')).convert('RGB').crop((0, 3072, 1024, 4096)).resize((G, G), Image.LANCZOS), 'float32')
        else:
            s, z, rand, k = feld[n]; r = int(rand * F); q = b.crop((s * F + r, z * F + r, s * F + F - r, z * F + F - r)); fest = n in REIHEN
            a = np.asarray(q.resize((G if n == 'stirn' else int(G * 1.12), G if fest or n == 'stirn' else int(G * 1.12)), Image.LANCZOS), 'float32')
            if n != 'stirn':
                m = a.mean((0, 1), keepdims=True); g = gaussian_filter(a.mean(2), G * .22, mode='nearest')[..., None]; a = a * (g.mean() / g) ** .7; u = a.shape[1] - G
                for achse in ((1,) if fest else (1, 0)):   # Ränder überblenden, damit sich das Bild unsichtbar wiederholt
                    a = np.moveaxis(a, achse, 0); q = a[:G].copy(); t = np.linspace(0, 1, u)[:, None, None]
                    if n != 'bretter': q[:u] = a[G:] * (1 - t) + a[:u] * t
                    a = np.moveaxis(q, 0, achse)
        if n == 'brot':   # aus dem Leder wird Kruste: Falten dunkel gebacken, der Rest goldbraun
            l = a.mean(2) / 255; l = ((l - l.min()) / (np.percentile(l, 99) - l.min())).clip(0, 1)[..., None]; a = (np.array([95, 42, 14]) * (1 - l) + np.array([238, 172, 88]) * l).astype('float32')
        if n == 'creme': a = a * (1.12, 1.08, .97)
        if n in ('holz', 'stirn'): a = a * (.90, .84, .80)
        a = a.clip(0, 255).astype('float32'); farben.append(a.astype('uint8')); l = a.mean(2) / 255; h = sum(w * gaussian_filter(l, o, mode='wrap') for w, o in ((.5, 1), (1.2, 2.5), (1.2, 6)))
        v = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); reliefs.append(np.asarray(Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).resize((512, 512), Image.LANCZOS)))
    for l, n in ((farben, 'wagen'), (reliefs, 'wagen_n')): Image.fromarray(np.concatenate(l)).save(os.path.join(KARTE, 'material', n + '.webp'), quality=90, method=6)
    sys.exit()

import bpy, bmesh
from mathutils import Vector, noise
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene
KACHEL = dict(holz=.62, bretter=1.1, metall=.40, rot=1.1, creme=1.1, gruen=1.1, stroh=.55, sack=.50, brot=.35, schlamm=1, buch=1, stirn=1)   # Meter je Bild
def V(x, y, z): return Vector((x, -z, y))
teile = []; w_ = random.Random(1)   # Teile des Wagens, an dem gerade gebaut wird
def fertig(m, stoff, fase=0., wo=None, uv=False):
    """Bild auflegen, Kanten brechen, Schicht und Helligkeit merken"""
    o = bpy.data.objects.new('t', m); szene.collection.objects.link(o); lage = m.uv_layers[0] if m.uv_layers else m.uv_layers.new(name='uv'); lage.name = 'uv'
    if not uv:
        k = KACHEL[stoff]; e = [[v.co[i] for v in m.vertices] for i in range(3)]; u0 = [min(a) for a in e]; lang = [max(a) - min(a) for a in e]; L = max(range(3), key=lambda i: lang[i]); wo = (w_.random(), w_.random()); reihe = w_.randrange(4); um = w_.random() < .5
        for g in m.polygons:
            a = max(range(3), key=lambda i: abs(g.normal[i])); i, j = [(1, 2), (0, 2), (0, 1)][a]
            if lang[j] > lang[i]: i, j = j, i
            for l in g.loop_indices:
                c = m.vertices[m.loops[l].vertex_index].co
                if stoff in REIHEN:   # ein Brett bekommt eine der vier gemalten Reihen, die Nägel sitzen an den Enden
                    s = (c[L] - u0[L]) / lang[L] * max(1, round(lang[L] / k)) if a != L else (c[i] - u0[i]) / lang[i] * .1; q = [n for n in range(3) if n not in (L, a)][0] if a != L else j
                    b = max(lang[n] for n in range(3) if n != L); t = (c[q] - u0[q]) / b if lang[q] else .5; lage.data[l].uv = (1 - s if um else s, (reihe + .07 + .86 * t) / 4)
                else: lage.data[l].uv = (c[i] / k + wo[0], c[j] / k + wo[1])
    m.materials.append(None); m.materials.append(None)
    for g in m.polygons: g.material_index = 0
    if fase:
        d = o.modifiers.new('f', 'BEVEL'); d.width = fase; d.segments = 1; d.angle_limit = math.radians(38); d.material = 1; d.limit_method = 'ANGLE'
        neu = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m = neu
    c = m.color_attributes.new('Farbe', 'FLOAT_COLOR', 'CORNER'); z = m.uv_layers.new(name='art'); hell = w_.uniform(.80, 1.); nr = SCHICHT.index(stoff)
    for g in m.polygons:
        for l in g.loop_indices: c.data[l].color = (hell, hell, hell, 1); z.data[l].uv = (nr, float(g.material_index == 1))
        g.material_index = 0
    m.materials.clear(); teile.append(o); return o
def netz(p, f, stoff, fase=0., uv=None, krumm=0.):
    m = bpy.data.meshes.new('n'); m.from_pydata([V(*(a + w_.uniform(-krumm, krumm) for a in q)) for q in p], [], f)
    if uv:
        l_ = m.uv_layers.new(name='uv'); k = KACHEL[stoff]; wo = (w_.random(), w_.random()) if k != 1 else (0, 0)
        for g in m.polygons:
            for i, l in enumerate(g.loop_indices): l_.data[l].uv = [a / k + b for a, b in zip(uv[g.index][i], wo)]
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free(); m.update(); return fertig(m, stoff, fase, uv=bool(uv))
def kasten(x, y, z, stoff='holz', fase=.010, krumm=.006):
    p = [(a, b, c) for a in sorted(x) for b in sorted(y) for c in sorted(z)]; return netz(p, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], stoff, fase, krumm=krumm)
def um(o, f):   # nachträglich verformen, f nimmt und gibt Punkte wie in Godot
    for o_ in o if isinstance(o, list) else [o]:
        for v in o_.data.vertices: v.co = V(*f(v.co.x, v.co.z, -v.co.y))
    return o
def platte(rand, wo, dick, stoff, fase=.008):   # Umriss (x, y) an der Stelle z = wo
    n = len(rand); p = [(x, y, wo + s * dick / 2) for s in (-1, 1) for x, y in rand]; return netz(p, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], stoff, fase)
def band(weg, breit, dick, stoff='holz', quer=(1, 0, 0), fase=0., krumm=.003, ecken=4, zu=True):
    """Balken, Flacheisen oder Stange (ecken > 4) entlang eines Weges, breit in Richtung quer"""
    w = [Vector(p) for p in weg]; p = []; laenge = [0.]; n = ecken; wert = lambda a, t: a(t) if callable(a) else a
    for a, b in zip(w, w[1:]): laenge.append(laenge[-1] + (b - a).length)
    for i, a in enumerate(w):
        t = (w[min(i + 1, len(w) - 1)] - w[max(i - 1, 0)]).normalized(); q = Vector(quer); q = q - t * q.dot(t); q = q.normalized() if q.length > .05 else t.orthogonal().normalized(); h = t.cross(q); s = laenge[i] / laenge[-1]; b, d = wert(breit, s) / 2, wert(dick, s) / 2
        for x, y in [(-1, -1), (1, -1), (1, 1), (-1, 1)] if n == 4 else [(math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n)]: p.append(tuple(a + q * b * x + h * d * y + Vector([w_.uniform(-krumm, krumm) for _ in range(3)])))
    u = 2 * (wert(breit, .5) + wert(dick, .5)); f = []; uv = []
    for i in range(len(w) - 1):
        for k in range(n): f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)); uv.append([(laenge[i], u * k / n), (laenge[i], u * (k + 1) / n), (laenge[i + 1], u * (k + 1) / n), (laenge[i + 1], u * k / n)])
    if zu:
        for e in (tuple(range(n)), tuple(range((len(w) - 1) * n, len(w) * n))): f.append(e); uv.append([(.02 * (k % 2), .02 * (k // 2)) for k in range(n)])
    return netz(p, f, stoff, fase, uv)
def dreh(profil, mitte, stoff, n=12, achse='x', kante=(), offen=False):
    """Drehkörper aus (Weg auf der Achse, Radius). kante: Nummern der abgestoßenen Ringe"""
    e = [((w, c * r, s * r) if achse == 'x' else (c * r, w, s * r)) for w, r in profil for c, s in ((math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n))]; m = len(profil); u = math.tau * max(r for _, r in profil) / n; j_ = m - 1 if offen else m; weit = [0.]
    for a, b in zip(profil, profil[1:] + profil[:1]): weit.append(weit[-1] + math.dist(a, b))
    o = netz([tuple(a + b for a, b in zip(q, mitte)) for q in e], [(j * n + k, j * n + (k + 1) % n, (j + 1) % m * n + (k + 1) % n, (j + 1) % m * n + k) for j in range(j_) for k in range(n)], stoff, uv=[[(k * u, weit[j]), ((k + 1) * u, weit[j]), ((k + 1) * u, weit[j + 1]), (k * u, weit[j + 1])] for j in range(j_) for k in range(n)])
    r_ = [profil[j][1] for j in kante]; c = V(*mitte)
    for l in o.data.loops:
        q = o.data.vertices[l.vertex_index].co - c; r = math.hypot(q.y, q.z) if achse == 'x' else math.hypot(q.x, q.y)
        if any(abs(r - a) < .003 for a in r_): o.data.uv_layers['art'].data[l.index].uv[1] = .7
    return o
def niet(p, r=.016, achse='x', s=1):
    o = dreh([(0, r), (s * r * .5, r * .8), (s * r * .8, .001)], p, 'metall', 5, achse, offen=True)
    for d in o.data.uv_layers['art'].data: d.uv[1] = .6
def flach(p, stoff, uv, hin):   # einzelne Fläche, die nach hin zeigt
    o = netz(p, [tuple(range(len(p)))], stoff, uv=[uv]); m = o.data; m.update()
    if m.polygons[0].normal.dot(V(*hin)) < 0: g = bmesh.new(); g.from_mesh(m); bmesh.ops.reverse_faces(g, faces=g.faces); g.to_mesh(m); g.free()
    return o
def beide(f): f(-1); f(1)
def rad(m, r, s, speichen=10, n=26, dick=1.):   # krummes Holzrad mit Eisenreifen, s: Seite, nach außen zeigt die Nabe
    x, y, z = m; vor = len(teile); W = .040 * dick; H = .085 * dick * (.6 + .4 * r / .42)
    dreh([(-W, r - .020), (W, r - .020), (W - .003, r), (-W + .003, r)], m, 'metall', n, kante=(2, 3)); dreh([(-W + .002, r - .018), (-W - .004, r - H * .5), (-W + .010, r - H), (W - .010, r - H), (W + .004, r - H * .5), (W - .002, r - .018)], m, 'holz', n, kante=(2, 3))
    dreh([(s * a * dick, q * dick) for a, q in ((-.10, .001), (-.10, .048), (-.05, .074), (.045, .078), (.085, .058), (.115, .054), (.118, .001))], m, 'holz', 10, kante=(3,))
    for a, q in ((-.065, .074), (.075, .070)): dreh([(s * (a - .015) * dick, (q - .02) * dick), (s * (a - .015) * dick, q * dick), (s * (a + .015) * dick, q * dick), (s * (a + .015) * dick, (q - .02) * dick)], m, 'metall', 10, kante=(1,))
    dreh([(s * a * dick, q * dick) for a, q in ((.112, .040), (.140, .038), (.160, .018), (.162, .001))], m, 'metall', 7, kante=(1,), offen=True)
    for k in range(speichen):
        a = math.tau * (k + .5) / speichen + w_.uniform(-.045, .045); c, d = math.cos(a), math.sin(a); e = w_.uniform(-.012, .012); L = r - H + .01
        band([(x, y + c * q - d * q3, z + d * q + c * q3) for q, q3 in ((.05 * dick, 0), (L * .55, e), (L, e * .3))], lambda u: (.052 - .010 * u) * dick, lambda u: (.056 - .018 * math.sin(math.pi * min(u * 1.2, 1))) * dick, ecken=6)
    ph = w_.uniform(0, 9)
    for k in range(4):
        a = math.tau * k / 4 + ph; c, d = math.cos(a), math.sin(a); R = r - H * .5
        band([(x + s * (W + .004), y + c * R - d * t, z + d * R + c * t) for t in (-.05, .05)], .014, .032 * dick, 'metall'); [niet((x + s * (W + .010), y + c * R - d * t, z + d * R + c * t), .010, s=s) for t in (-.034, .034)]
    for o in teile[vor:]:   # nicht ganz rund
        for v in o.data.vertices:
            w = V(x, y, z); q = v.co - w; a = math.atan2(q.z, q.y); l = math.hypot(q.y, q.z) / r; g = 1 + l * (.012 * math.sin(2 * a + ph) + .007 * math.sin(5 * a + ph)); v.co = w + Vector((q.x + l * l * .014 * math.sin(a + ph), q.y * g, q.z * g))
def scheibenrad(m, r, s, d=.032):   # volles Rad aus einem Baumstamm, vorn die Jahresringe
    x, y, z = m; n = 16; kr = [(math.cos(math.tau * k / n) * r * w_.uniform(.975, 1.02), math.sin(math.tau * k / n) * r * w_.uniform(.975, 1.02)) for k in range(n)]
    f = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(3) for k in range(n)] + [tuple(range(n)), tuple(range(3 * n, 4 * n))]
    netz([(x + t * d, y + a * g, z + b * g) for t, g in ((-1, .95), (-.65, 1.), (.65, 1.), (1, .95)) for a, b in kr], f, 'holz')
    for t in (-1, 1): flach([(x + t * (d + .002), y + a * .95, z + b * .95) for a, b in kr], 'stirn', [(.5 + .46 * a / r, .5 + .46 * b / r) for a, b in kr], (t, 0, 0))
    dreh([(s * d, .040), (s * (d + .022), .038), (s * (d + .034), .020), (s * (d + .036), .001)], m, 'metall', 7, kante=(1,), offen=True); [niet((x + s * d, y + .62 * r * math.cos(a), z + .62 * r * math.sin(a)), .010, s=s) for a in (.6, 2.7, 4.8)]
def strick(p, r=.045, q=(1, 0, 0), dick=.020):   # drei Windungen um einen Balken
    a = Vector(q).normalized(); b = a.orthogonal().normalized(); c = a.cross(b); band([Vector(p) + a * (.05 * (i / 24 - .5)) + (b * math.cos(i * math.pi / 4) + c * math.sin(i * math.pi / 4)) * r for i in range(25)], dick, dick, 'sack', ecken=4)
def sack(m, r=.24, h=.52, dreht=0., kippt=0.):
    prof = [(0, .02), (.01, .72), (.10, .97), (.26, 1.), (.46, .93), (.62, .72), (.72, .42), (.76, .24), (.82, .27), (.92, .50), (.93, .40), (.84, .05)]; n = 12; vor = len(teile); ph = w_.uniform(0, 9)
    o = dreh([(a * h, b * r) for a, b in prof], (0, 0, 0), 'sack', n, 'y', offen=True); strick((0, .76 * h, 0), r * .27, (0, 1, 0), .022)
    def f(x, y, z):
        a = math.atan2(z, x); t = y / h; g = 1 + .07 * math.sin(3 * a + ph) * (1 - t) + (.16 * math.sin(6 * a + ph) if t > .6 else .03 * math.sin(7 * a)); x, z = x * g * 1.05, z * g * .9; x += .10 * t * t * r + kippt * y; c, s = math.cos(dreht), math.sin(dreht); return (m[0] + x * c - z * s, m[1] + y * (1 - .10 * abs(kippt)), m[2] + x * s + z * c)
    um(teile[vor:], f)
def halme(ort, zahl, lang=.22):   # einzelne Halme, die abstehen
    for _ in range(zahl):
        p, n = ort(); d = (n + Vector([w_.uniform(-.9, .9) for _ in range(3)])).normalized() * lang * w_.uniform(.5, 1.1); q = d.orthogonal().normalized() * .013; v = w_.random(); a = Vector(p) - d * .25; b = Vector(p) + d
        netz([a - q, a + q, b + q * .3, b - q * .3] * 2, [(0, 1, 2, 3)], 'stroh', uv=[[(0, v), (.05, v), (.05, v + .2), (0, v + .2)]]); m = teile[-1].data
        g = bmesh.new(); g.from_mesh(m); k = bmesh.ops.duplicate(g, geom=g.faces[:]); bmesh.ops.reverse_faces(g, faces=[e for e in k['geom'] if isinstance(e, bmesh.types.BMFace)]); g.to_mesh(m); g.free()

def achse(z, r, x, stark=.085): kasten((-x + .06, x - .06), (r - stark / 2, r + stark / 2), (z - stark / 2, z + stark / 2), 'holz', .012); beide(lambda s: band([(s * (x - .10), r, z), (s * x, r, z)], .058, .058, 'metall', ecken=6))
def beschlag(s, x, y0, y1, z, nr=3):   # Eisenband senkrecht auf einer Seitenwand
    kasten((s * x, s * (x + .014)), (y0, y1), (z - .028, z + .028), 'metall', .004, .002); [niet((s * (x + .014), y0 + (y1 - y0) * (i + .5) / nr, z), .014, s=s) for i in range(nr)]
def neigen(o, x0, y0, winkel): return um(o, lambda x, y, z: (x + (1 if x > 0 else -1) * (y - y0) * winkel, y, z))
def deichsel(weg, stark=.075):
    band(weg, lambda u: stark * (1.1 - .3 * u), lambda u: stark * (1.1 - .3 * u), 'holz', fase=.012, krumm=.006); a, b = Vector(weg[-2]), Vector(weg[-1]); d = (b - a).normalized(); c = b - d * .05
    band([c - d * .04, c + d * .04], stark * 1.05, stark * 1.05, 'metall'); band([b + d * .05 + d * .045 * math.cos(i * math.pi / 4) + Vector((0, 1, 0)).cross(d).normalized() * .045 * math.sin(i * math.pi / 4) for i in range(9)], .020, .020, 'metall', ecken=5)

def leiterwagen():
    for i in range(5): kasten((-.45 + .18 * i + .006, -.27 + .18 * i - .006), (.765, .808), (-1.22 + w_.uniform(-.05, .02), 1.22 + w_.uniform(-.02, .05)), 'bretter', .007)
    for z in (-1.02, -.35, .35, 1.02): kasten((-.56, .56), (.685, .765), (z - .045, z + .045), 'holz', .012)
    for x in (-.24, .24): kasten((x - .04, x + .04), (.60, .69), (-1.10, 1.10), 'holz', .012)
    def seite(s):
        band([(s * .47, .845, -1.30), (s * .475, .84, 0), (s * .47, .85, 1.30)], .070, .080, fase=.014, krumm=.006); band([(s * .70, 1.50, -1.40), (s * .675, 1.445, -.5), (s * .67, 1.45, .5), (s * .70, 1.52, 1.40)], .068, .076, fase=.014, krumm=.008); band([(s * .59, 1.16, -1.22), (s * .585, 1.14, 0), (s * .59, 1.17, 1.22)], .045, .050, fase=.008)
        for i in range(8): z = -.98 + .28 * i + w_.uniform(-.03, .03); band([(s * .465, .83, z), (s * .675, 1.47, z + w_.uniform(-.04, .04))], .034, .066, quer=(1, 0, 0), fase=.007)
        for z in (-1.14, 1.14): band([(s * .52, .62, z), (s * .565, .95, z), (s * .755, 1.66, z * 1.05)], .066, .084, fase=.014); strick((s * .705, 1.49, z * 1.035), .068, (0, .25, 1)); beschlag(s, .555, .68, .80, z, 2)
    beide(seite)
    for z in (-1.24, 1.26): kasten((-.50, .50), (.80, .87), (z - .03, z + .03), 'holz', .012); band([(-.63, 1.24, z), (.63, 1.26, z)], .050, .06, quer=(0, 0, 1), fase=.010); [band([(x, .84, z), (x * 1.15, 1.25, z)], .05, .035, quer=(1, 0, 0), fase=.006) for x in (-.28, 0, .28)]
    beide(lambda s: (rad((s * .64, .38, -.85), .38, s, 10), rad((s * .64, .46, .85), .46, s, 12))); achse(-.85, .38, .64); achse(.85, .46, .64)
    for z, r in ((-.85, .38), (.85, .46)): kasten((-.34, .34), (r + .04, .62), (z - .05, z + .05), 'holz', .012)
    band([(0, .44, .9), (0, .45, 0), (0, .42, -.8)], .075, .075, fase=.012); deichsel([(0, .47, -.80), (.02, .44, -1.15), (.06, .27, -1.65), (.10, .07, -2.10)])
def heu():
    N, M = 9, 16; hoch = lambda u, v: (.10 + .46 * (1 - abs(u) ** 2.6) * (1 - abs(v) ** 5)) * (1 + .16 * noise.noise(Vector((u * 1.7, v * 3.2, 4)))) + .08 * noise.noise(Vector((u * 5, v * 9, 1))) + .10 * math.exp(-((v - .45) / .3) ** 2) * (1 - u * u)
    def punkt(u, v): h = hoch(u, v); b = .44 + .20 * min(h / .55, 1) * (1 - .3 * abs(u)); return Vector((u * b, .79 + h, v * 1.16))
    p = [punkt(-1 + 2 * i / N, -1 + 2 * j / M) for j in range(M + 1) for i in range(N + 1)]; rand = [i for i in range(N + 1)] + [(j + 1) * (N + 1) - 1 for j in range(1, M + 1)] + [M * (N + 1) + i for i in range(N - 1, -1, -1)] + [j * (N + 1) for j in range(M - 1, 0, -1)]
    unten = len(p); p += [Vector((p[k].x * .96, .79, p[k].z)) for k in rand]; f = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)]; uv = [[(p[k].x * 1.2, p[k].z) for k in g] for g in f]; n = len(rand)
    for i in range(n): g = (rand[i], rand[(i + 1) % n], unten + (i + 1) % n, unten + i); f.append(g); uv.append([(p[k].x + p[k].z, p[k].y) for k in g])
    netz(p, f, 'stroh', uv=uv)
    def ort(): u, v = w_.uniform(-1, 1), w_.uniform(-1, 1); u, v = (u, v) if w_.random() < .5 else (math.copysign(1, u), v) if w_.random() < .7 else (u, math.copysign(1, v)); return punkt(u, v) - Vector((0, w_.uniform(0, .12) if max(abs(u), abs(v)) == 1 else 0, 0)), Vector((u * .8, .7, v * .5))
    halme(ort, 170)
def pritschenwagen():
    for i in range(7): b = 1.5 / 7; kasten((-.75 + b * i + .006, -.75 + b * (i + 1) - .006), (.895, .940), (-1.44 + w_.uniform(-.03, .03), 1.40 + w_.uniform(-.02, .04)), 'bretter', .007)
    for z in (-1.30, -.65, 0, .65, 1.28): kasten((-.79, .79), (.81, .895), (z - .045, z + .045), 'holz', .012)
    for x in (-.36, .36): kasten((x - .05, x + .05), (.70, .81), (-1.36, 1.36), 'holz', .014)
    def seite(s):
        vor = len(teile)
        for y in (.945, 1.075): kasten((s * .735, s * .775), (y, y + .122), (-.86 + w_.uniform(-.03, .03), 1.42 + w_.uniform(-.03, .03)), 'rot', .008)
        for z in (-.70, .05, .80, 1.34): beschlag(s, .775, .80, 1.18, z, 3); kasten((s * .70, s * .737), (.94, 1.25), (z - .03, z + .03), 'holz', .008)
        neigen(teile[vor:], 0, .92, .16)
        kasten((s * .60, s * .64), (.94, 1.30), (-1.36, -.98), 'rot', .008); band([(s * .62, 1.30, -.98), (s * .62, 1.66, -.88)], .05, .07, fase=.010); beschlag(s, .64, .90, 1.24, -1.16, 2)
    beide(seite); vor = len(teile)
    for y in (.945, 1.075): kasten((-.76, .76), (y, y + .122), (1.385, 1.425), 'rot', .008)
    um(teile[vor:], lambda x, y, z: (x * (1 + (y - .92) * .2), y, z + (y - .92) * .14))
    for i in range(3): kasten((-.70, .70), (1.30, 1.345), (-1.42 + .165 * i, -1.262 + .165 * i), 'bretter', .008)   # Kutschbock
    kasten((-.68, .68), (1.50, 1.66), (-.915, -.875), 'rot', .010); kasten((-.60, .60), (.94, 1.30), (-1.0, -.965), 'bretter', .006)
    beide(lambda s: (rad((s * .87, .42, -.95), .42, s, 10), rad((s * .87, .42, .95), .42, s, 10)))
    for z in (-.95, .95):
        achse(z, .42, .87)
        for x in (-.36, .36):
            for d, l in ((0, .34), (.018, .24), (.036, .14)): band([(x, .645 - .10 * (1 - (l * k / .34 / 2) ** 2) - d, z + l * k / 2) for k in range(-2, 3)], .055, .016, 'metall')
            kasten((x - .04, x + .04), (.46, .58), (z - .035, z + .035), 'metall', .006); [kasten((x - .03, x + .03), (.63, .72), (z + e * .34 - .02, z + e * .34 + .02), 'metall', .005) for e in (-1, 1)]
    band([(0, .48, .95), (0, .50, 0), (0, .48, -.95)], .08, .08, fase=.012); deichsel([(0, .52, -.95), (0, .50, -1.40), (.03, .32, -1.80), (0, .08, -2.20)], .085)
def bollerwagen():
    for i in range(3): kasten((-.225 + .15 * i + .004, -.075 + .15 * i - .004), (.305, .342), (-.44, .44), 'bretter', .005, .004)
    for z in (-.28, .28): kasten((-.215, .215), (.215, .305), (z - .035, z + .035), 'holz', .008, .003)
    band([(0, .245, -.40), (0, .245, .32)], .055, .05, fase=.008); vor = len(teile)
    def seite(s):
        for y in (.330, .445): kasten((s * .218, s * .248), (y, y + .108), (-.45 + w_.uniform(-.015, .01), .45 + w_.uniform(-.01, .015)), 'bretter', .007, .004)
        for z in (-.30, .30): kasten((s * .248, s * .280), (.27, .60), (z - .026, z + .026), 'holz', .008, .003); [niet((s * .280, y, z), .011, s=s) for y in (.38, .50)]
        for z in (-.44, .44): kasten((s * .19, s * .252), (.36, .53), (z - .012, z + .012), 'metall', .004, .002)
    beide(seite)
    for z in (-.435, .435): [kasten((-.225, .225), (y, y + .108), (z - .015, z + .015), 'bretter', .007, .004) for y in (.330, .445)]
    um(teile[vor:], lambda x, y, z: (x * (1 + (y - .33) * .50), y, z * (1 + (y - .33) * .20)))
    for z in (-.28, .28): band([(-.27, .155, z), (.27, .155, z)], .035, .035, 'metall', ecken=6); [kasten((x - .022, x + .022), (.13, .22), (z - .025, z + .025), 'metall', .004, .002) for x in (-.17, .17)]; beide(lambda s: scheibenrad((s * .27, .158, z), .158, s))
    band([(0, .23, -.36), (.0, .235, -.50)], .07, .045, 'metall'); band([(0, .245, -.47), (.02, .38, -.72), (.05, .62, -1.05)], .042, .036, fase=.006); band([(-.09, .615, -1.05), (.05, .635, -1.055), (.19, .625, -1.05)], .042, .042, ecken=6)
def baeckerkarren():
    kasten((-.37, .37), (.46, .50), (-.56, .56), 'bretter', .008); vor = len(teile)
    def seite(s):
        for i in range(3): kasten((s * .345, s * .372), (.52 + .145 * i, .660 + .145 * i), (-.53, .53), 'creme', .006, .003)
        for y in (.500, .985): kasten((s * .352, s * .402), (y - .035, y + .035), (-.58, .58), 'rot', .010, .004)
        for z in (-.555, .555): kasten((s * .345, s * .405), (.44, 1.01), (z - .034, z + .034), 'rot', .010, .004)
        for z in (-.555, .555):
            for y in (.52, .955): kasten((s * .402, s * .414), (y - .04, y + .04), (z - .045, z + .045), 'metall', .004, .002); niet((s * .414, y, z), .014, s=s)
    beide(seite)
    for z in (-.545, .545): [kasten((-.34, .34), (.52 + .145 * i, .660 + .145 * i), (z - .013, z + .013), 'creme', .006, .003) for i in range(3)]; [kasten((-.36, .36), (y - .035, y + .035), (z - .024, z + .024), 'rot', .010, .004) for y in (.500, .985)]
    um(teile[vor:], lambda x, y, z: (x * (1 + (y - .5) * .12), y, z * (1 + (y - .5) * .06)))
    kasten((-.36, .36), (.90, .915), (-.52, .02), 'sack', 0, .004)   # Tuch, darauf liegen die Brote
    for i in range(3): kasten((-.43 + .287 * i + .003, -.143 + .287 * i - .003), (1.02, 1.055), (.02, .60), 'creme', .007, .003)
    for z in (.055, .565): kasten((-.44, .44), (1.052, 1.075), (z - .035, z + .035), 'rot', .007, .003)
    vor = len(teile)   # offene Klappe, Scharnier hinten
    for i in range(3): kasten((-.43 + .287 * i + .003, -.143 + .287 * i - .003), (0, .035), (-.59, -.005), 'creme', .007, .003)
    for z in (-.555, -.04): kasten((-.44, .44), (.032, .055), (z - .035, z + .035), 'rot', .007, .003); kasten((-.42, .42), (-.022, 0), (z - .03, z + .03), 'holz', .005, .003)
    c, d = math.cos(math.radians(58)), math.sin(math.radians(58)); um(teile[vor:], lambda x, y, z: (.42 + (x - .42) * c + y * d, 1.03 - (x - .42) * d + y * c, z)); band([(.30, .99, -.53), (.10, 1.40, -.55)], .018, .018, 'metall', ecken=5)
    for i in range(8):   # Brote mit Schnitten
        r = w_.uniform(.085, .10); x, z = (-.24 + .17 * (i % 4), -.40 + .25 * (i // 4)); dr = w_.uniform(-.5, .5); vor = len(teile); dreh([(math.sin(a) * r, math.cos(a) * r + .001) for a in (-1.2, -.7, -.1, .4, .8, 1.2, 1.55)], (0, 0, 0), 'brot', 11, 'y', offen=True)
        for k in (-1, 0, 1): band([(k * .055 - .02, r * (.86 - .10 * abs(k)), -.055), (k * .055, r * (1.0 - .12 * abs(k)), 0), (k * .055 + .02, r * (.86 - .10 * abs(k)), .055)], .013, .008, 'sack')
        um(teile[vor:], lambda a, y, b: (x + a * 1.35 * math.cos(dr) - b * math.sin(dr), .965 + .05 * (i % 3 == 1) + y * .85, z + a * 1.35 * math.sin(dr) + b * math.cos(dr)))
    beide(lambda s: (rad((s * .475, .40, -.05), .40, s, 9, 24, .85), kasten((s * .29, s * .34), (.36, .47), (-.10, 0), 'metall', .006), band([(s * .33, .84, .50), (s * .335, .90, .75), (s * .33, .98, 1.08)], .050, .055, fase=.010), kasten((s * .30, s * .365), (.80, .90), (.565, .60), 'metall', .005))); achse(-.05, .40, .47, .07)
    band([(-.37, .975, 1.05), (0, .99, 1.06), (.37, .975, 1.05)], .050, .050, ecken=7); band([(0, .48, .46), (0, .0, .53)], .06, .05, fase=.010); kasten((-.05, .05), (0, .03), (.49, .57), 'metall', .005)
BUCH = [(.004, .160), (.172, .318), (.332, .460), (.474, .672), (.684, .822), (.834, .990)]   # Buchrücken im Bild, siehe geo.py
def buch(m, dick, h, tief, neigt=0., liegt=False):   # der Rücken zeigt nach -x
    a, b = BUCH[w_.randrange(6)]; vor = len(teile); d = dick / 2; q = [(x, y, z) for x in (-tief / 2, tief / 2) for y in (0, h) for z in (-d, d)]; l, r = a + .1 * (b - a), b - .1 * (b - a); mm = (l + r) / 2
    netz(q, [(0, 1, 3, 2), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3), (4, 6, 7, 5), (0, 1, 5, 4)], 'buch', uv=[[(a, .03), (b, .03), (b, .95), (a, .95)], [(l, .04), (l, .09), (r, .09), (r, .04)], [(l, .1), (l, .9), (mm, .9), (mm, .1)], [(l, .1), (mm, .1), (mm, .9), (l, .9)], [(l, .1), (l, .9), (r, .9), (r, .1)], [(l, .04), (r, .04), (r, .09), (l, .09)]])
    flach([(x, h + .001, z) for x, z in ((-tief / 2 + .008, -d + .005), (tief / 2, -d + .005), (tief / 2, d - .005), (-tief / 2 + .008, d - .005))], 'sack', [(0, 0), (.1, 0), (.1, .03), (0, .03)], (0, 1, 0))
    um(teile[vor:], (lambda x, y, z: (m[0] + x, m[1] + d + z, m[2] + y)) if liegt else (lambda x, y, z: (m[0] + x, m[1] + y * math.cos(neigt) + abs(d * math.sin(neigt)), m[2] + z + y * math.sin(neigt))))
def buecherkarren():
    for x in (-.24, -.08, .08, .24): kasten((x - .077, x + .077), (.205, .245), (-.75, .75), 'gruen', .007, .004)
    kasten((-.335, -.305), (.19, .275), (-.77, .77), 'gruen', .008, .004); kasten((.305, .335), (.19, .275), (-.77, .77), 'gruen', .008, .004)
    for i in range(5): kasten((.245, .272), (.25 + .165 * i, .409 + .165 * i), (-.73, .73), 'gruen', .007, .004)
    um([teile[-1]], lambda x, y, z: (x, min(y, 1.07), z))
    wange = [(.26, .245), (-.30, .245), (-.30, .40), (-.10, .98), (-.07, 1.08), (.26, 1.08)]
    def seite(s):
        platte(wange, s * .735, .034, 'gruen', .009)
        for y in (.33, .62): kasten((-.22 if y < .5 else -.10, .27), (y - .026, y + .026), (s * .752, s * .766), 'metall', .004, .002); [niet((x, y, s * .766), .013, 'z', s) for x in ((-.17, .02, .22) if y < .5 else (-.06, .08, .22))]
        for x in (-.27, .27): kasten((x - .035, x + .035), (.16, .31), (s * .765, s * .782), 'metall', .004, .002); niet((x, .25, s * .782), .013, 'z', s)
        for x in (-.21, .21):   # Rollen
            kasten((x - .05, x + .05), (.09, .205), (s * .56 - .06, s * .56 - .045), 'metall', .004, .002); kasten((x - .05, x + .05), (.09, .205), (s * .56 + .045, s * .56 + .06), 'metall', .004, .002); vor = len(teile); scheibenrad((0, .10, 0), .10, 1, .034); um(teile[vor:], lambda a, y, z: (x + z, y, s * .56 + a))
    beide(seite); kasten((-.14, .30), (1.08, 1.125), (-.80, .80), 'gruen', .012, .006)
    for y, v in ((.52, -.235), (.80, -.140)): kasten((v, .245), (y - .028, y), (-.72, .72), 'bretter', .006, .003); kasten((v - .022, v), (y - .032, y + .030), (-.72, .72), 'gruen', .006, .003)
    for y, x in ((.245, -.12), (.52, -.10), (.80, -.03)):
        z = -.69; platz = .215 if y < .75 else .235
        while z < .62:
            if w_.random() < .09: n = w_.randint(2, 4); hh = 0; [buch((x + .02, y + .042 * i, z), .040, w_.uniform(.15, .18), .14, liegt=True) for i in range(n)]; z += .20; continue
            d = w_.uniform(.034, .062); nei = 0 if w_.random() < .84 else w_.uniform(.12, .22); buch((x + w_.uniform(-.012, .012), y, z + d / 2), d, w_.uniform(.165, platz), .15, nei); z += d + .003 + (.045 if nei else 0)
def karren():
    for i in range(5): kasten((-.48 + .192 * i + .005, -.288 + .192 * i - .005), (.755, .800), (-.96, .98), 'bretter', .007)
    for z in (-.80, 0, .80): kasten((-.52, .52), (.68, .755), (z - .045, z + .045), 'holz', .012)
    vor = len(teile)
    def seite(s):
        for i in range(2): kasten((s * .485, s * .520), (.80 + .165 * i, .958 + .165 * i), (-.97, .97), 'bretter', .008)
        for z in (-.82, 0, .82): kasten((s * .52, s * .565), (.70, 1.22 if z else 1.16), (z - .032, z + .032), 'holz', .010)
        band([(s * .53, 1.155, -1.02), (s * .53, 1.145, 0), (s * .53, 1.16, 1.02)], .07, .06, fase=.012); strick((s * .53, 1.155, -.82), .055, (0, 0, 1))
    beide(seite); [kasten((-.48, .48), (.80 + .165 * i, .958 + .165 * i), (.945, .98), 'bretter', .008) for i in range(2)]; neigen(teile[vor:], 0, .8, .22)
    beide(lambda s: (rad((s * .66, .55, 0), .55, s, 12, 30), band([(s * .36, .72, -.70), (s * .35, .66, -1.20), (s * .31, .42, -2.20)], .075, .075, fase=.013, krumm=.006), kasten((s * .30, s * .42), (.60, .69), (-.07, .07), 'metall', .007))); achse(0, .55, .66, .10); band([(-.40, .63, -1.35), (.40, .63, -1.35)], .055, .05, quer=(0, 0, 1), fase=.010)
    for x, z, r, h, d, k in ((-.22, .60, .26, .60, .3, 0), (.24, .55, .25, .56, 1.7, .05), (-.20, .02, .26, .62, 2.6, -.05), (.23, -.02, .25, .54, .9, 0), (.0, -.55, .27, .58, 4., .12)): sack((x, .80, z), r, h, d, k)

fertige = []
for nr, bauen in enumerate((leiterwagen, heu, pritschenwagen, bollerwagen, baeckerkarren, buecherkarren, karren)):
    teile = []; name = bauen.__name__; w_ = random.Random(zlib.crc32(name.encode())); bauen(); stark = .010 if name in ('bollerwagen', 'baeckerkarren', 'buecherkarren') else .022; ph = nr * 7.3 if name != 'heu' else 0
    for o in teile:   # alles ein wenig krumm, der Boden bleibt eben
        for v in o.data.vertices: c = v.co; v.co = c + Vector((noise.noise(c * 1.3 + Vector((ph, 0, 0))), noise.noise(c * 1.3 + Vector((0, ph, 5))), .5 * noise.noise(c * 1.5 + Vector((0, 9, ph))))) * stark * min(1, max(c.z, 0) / .3)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in teile]; bpy.context.view_layer.objects.active = teile[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(34))
    for v in o.data.vertices: x, y, z = v.co; v.co = (-y, x, z)   # vorn: in der Stadt nach -x
    o.location = (nr * 8, 0, 0); fertige.append(o); a = o.data; a.color_attributes.active_color = a.color_attributes.new('Schatten', 'FLOAT_COLOR', 'POINT')
    print(name, 'Dreiecke', sum(len(p.vertices) - 2 for p in a.polygons), 'von', [round(min(v.co[i] for v in a.vertices), 2) for i in range(3)], 'bis', [round(max(v.co[i] for v in a.vertices), 2) for i in range(3)])
bpy.ops.mesh.primitive_plane_add(size=200); boden = bpy.context.object; szene.render.engine = 'CYCLES'; szene.cycles.samples = 24; szene.world = bpy.data.worlds.new('w'); szene.world.light_settings.distance = .5
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in fertige]; bpy.context.view_layer.objects.active = fertige[0]; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); bpy.data.objects.remove(boden); stoff = bpy.data.materials.new('wagen')
for o in fertige:
    f, a = o.data.color_attributes['Farbe'], o.data.color_attributes['Schatten']
    for l in o.data.loops: s = min(1, a.data[l.vertex_index].color[0] * 1.1); h = f.data[l.index].color[0]; f.data[l.index].color = (h * (.34 + .66 * s), h * (.27 + .73 * s), h * (.28 + .72 * s), 1)
    o.data.color_attributes.remove(o.data.color_attributes['Schatten']); f = o.data.color_attributes['Farbe']; o.data.color_attributes.active_color = f; o.data.color_attributes.render_color_index = o.data.color_attributes.active_color_index; o.data.materials.clear(); o.data.materials.append(stoff); o.location = (0, 0, 0)
ZIEL = os.path.join(KARTE, 'stadt', 'wagen.glb'); bpy.ops.export_scene.gltf(filepath=ZIEL, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('Fertig', os.path.getsize(ZIEL) // 1024, 'KB')
