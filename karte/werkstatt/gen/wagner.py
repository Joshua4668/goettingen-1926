# Baukasten für gemalte Dinge aus Holz und Eisen: krumme Balken, Bretter, Räder, Säcke, Beschläge. Benutzt von wagen.py, zunft.py und kleinkram.py, läuft nur in Blender.
# Gebaut wird wie in Godot: x rechts, y oben, Maße in Metern. Erst einrichten(), je Gegenstand neu() und verbinden(), am Ende backen() und speichern().
# Jeder Punkt hat zwei UV-Lagen: uv für das Bild, art mit der Nummer der Schicht und wie stark die Kante abgestoßen ist. Farbe: Schatten mal Helligkeit.
import math, os, random, zlib
import bpy, bmesh
from mathutils import Vector, noise
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene
SCHICHT = []; KACHEL = {}; REIHEN = []; teile = []; w_ = random.Random(1)   # teile: woran gerade gebaut wird
def einrichten(schichten, kachel, reihen=()): SCHICHT[:] = schichten; KACHEL.update(kachel); REIHEN[:] = reihen   # Bilder übereinander, Meter je Bild, Bilder aus vier Brettern
def neu(name): teile.clear(); w_.seed(zlib.crc32(name.encode()))
def V(x, y, z): return Vector((x, -z, y))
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
def farbe(o, *c):   # einfärben, dunkler oder heller machen
    for o_ in o if isinstance(o, list) else [o]:
        for d in o_.data.color_attributes['Farbe'].data: d.color = (d.color[0] * c[0], d.color[1] * c[-2 if len(c) > 1 else 0], d.color[2] * c[-1], 1)
    return o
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

def verbinden(name, stark, ph=0., eben=True, rund=()):   # alles ein wenig krumm machen und zu einem Netz zusammenfügen. eben: der Boden bleibt gerade, rund: Stoffe ohne harte Kanten
    for o in teile:
        for v in o.data.vertices: c = v.co; v.co = c + Vector((noise.noise(c * 1.3 + Vector((ph, 0, 0))), noise.noise(c * 1.3 + Vector((0, ph, 5))), .5 * noise.noise(c * 1.5 + Vector((0, 9, ph))))) * stark * (min(1, max(c.z, 0) / .3) if eben else 1)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in teile]; bpy.context.view_layer.objects.active = teile[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(34)); m = o.data
    if rund:
        z = m.uv_layers['art'].data; k = {tuple(sorted(e.vertices)): e for e in m.edges}
        for f in m.polygons:
            if SCHICHT[round(z[f.loop_indices[0]].uv.x) % 100] in rund:
                for e in f.edge_keys: k[tuple(sorted(e))].use_edge_sharp = False
    return o
def zeigen(o): a = o.data; print(o.name, 'Dreiecke', sum(len(p.vertices) - 2 for p in a.polygons), 'von', [round(min(v.co[i] for v in a.vertices), 2) for i in range(3)], 'bis', [round(max(v.co[i] for v in a.vertices), 2) for i in range(3)])
def backen(fertige, boden=True, weit=.5):   # Schatten in den Ecken, Ergebnis je Ecke in der Farbe "Farbe"
    for i, o in enumerate(fertige): o.location = (i * 8, 0, 0); a = o.data; a.color_attributes.active_color = a.color_attributes.new('Schatten', 'FLOAT_COLOR', 'POINT')
    if boden: bpy.ops.mesh.primitive_plane_add(size=200); boden = bpy.context.object
    szene.render.engine = 'CYCLES'; szene.cycles.samples = 24; szene.world = bpy.data.worlds.new('w'); szene.world.light_settings.distance = weit
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in fertige]; bpy.context.view_layer.objects.active = fertige[0]; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    if boden: bpy.data.objects.remove(boden)
    for o in fertige:
        f, a = o.data.color_attributes['Farbe'], o.data.color_attributes['Schatten']
        for l in o.data.loops: s = min(1, a.data[l.vertex_index].color[0] * 1.1); h = f.data[l.index].color; f.data[l.index].color = (h[0] * (.34 + .66 * s), h[1] * (.27 + .73 * s), h[2] * (.28 + .72 * s), 1)
        o.data.color_attributes.remove(o.data.color_attributes['Schatten']); o.location = (0, 0, 0)
def speichern(fertige, ziel):
    stoff = bpy.data.materials.new('gemalt')
    for o in fertige: c = o.data.color_attributes; c.active_color = c['Farbe']; c.render_color_index = c.active_color_index; o.data.materials.clear(); o.data.materials.append(stoff)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in fertige]; bpy.context.view_layer.objects.active = fertige[0]
    bpy.ops.export_scene.gltf(filepath=ziel, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('Fertig', os.path.getsize(ziel) // 1024, 'KB')
