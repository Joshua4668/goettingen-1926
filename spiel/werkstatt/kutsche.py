# Geschlossene Pferdedroschke für die Startplätze, lackiert in der Farbe des Spielers.
# Bauen: blender -b --factory-startup -P spiel/werkstatt/kutsche.py -- [vorschau.png] -> spiel/kutsche.glb (wenige Sekunden)
# Maße in Metern und in Godot-Achsen: x rechts, y oben, vorn ist -z, Ursprung am Boden unter dem Wagenkasten.
# Die Stoffe heißen lack, schwarz, holz, metall, messing, polster, leder, glas, licht. Aussehen bekommen sie in spiel/kutsche.gd.
# Maße für das Aussteigen stehen auch dort und müssen dazu passen.
import bpy, bmesh, math, os, sys
from mathutils import Vector
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'kutsche.glb')
VORSCHAU = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else ''
bpy.ops.wm.read_factory_settings(use_empty=True); szene = bpy.context.scene
FARBE = dict(lack=(.02, .35, .42), schwarz=(.012, .011, .013), holz=(.16, .075, .03), metall=(.05, .05, .055), messing=(.62, .40, .13), polster=(.25, .03, .035), leder=(.045, .03, .022), glas=(.55, .68, .70), licht=(1, .75, .4))
STOFF = {}
for n, f in FARBE.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*f, 1)
    p.inputs['Roughness'].default_value = .25 if n in ('lack', 'schwarz', 'glas', 'messing') else .6; p.inputs['Metallic'].default_value = float(n in ('messing', 'metall')) * .8
    if n == 'glas': p.inputs['Alpha'].default_value = .3
    STOFF[n] = m
BREIT = .60; X = .62           # halbe Breite innen und Außenseite der Seitenwand
GURT = 1.28; TUER = (-.36, .34)   # Höhe der Zierleiste, Türöffnung von vorn nach hinten
liste = []
def V(x, y, z): return Vector((x, -z, y))

def fertig(o, stoff, wohin=None):
    o.data.materials.clear(); o.data.materials.append(STOFF[stoff])
    for f in o.data.polygons: f.material_index = 0
    (liste if wohin is None else wohin).append(o); return o
def netz(p, f, stoff, fase=0., wohin=None, dick=0.):
    m = bpy.data.meshes.new('n'); m.from_pydata([V(*q) for q in p], [], f); b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free()
    o = bpy.data.objects.new('n', m); szene.collection.objects.link(o)
    if dick: d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = dick; d.offset = 0
    if fase: d = o.modifiers.new('f', 'BEVEL'); d.width = fase; d.segments = 2; d.angle_limit = math.radians(40)
    if dick or fase:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for d in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=d.name)
    return fertig(o, stoff, wohin)
def kasten(x, y, z, stoff, fase=.008, wohin=None):
    p = [(a, b, c) for a in x for b in y for c in z]; return netz(p, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], stoff, fase, wohin)
def platte(rand, loecher, wo, stoff, achse='x', dick=.03, fase=.006, wohin=None):
    """Brett mit Löchern. achse x: Umriss aus (z, y) bei x = wo, achse z: Umriss aus (x, y) bei z = wo"""
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = dick / 2 - fase; c.bevel_depth = fase; c.bevel_resolution = 1; c.offset = -fase
    for r in [rand] + loecher:
        s = c.splines.new('POLY'); s.points.add(len(r) - 1); s.use_cyclic_u = True
        for q, e in zip(s.points, r): q.co = (e[0], e[1], 0, 1)
    o = bpy.data.objects.new('c', c); szene.collection.objects.link(o); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for v in m.vertices: a, b, t = v.co; v.co = V(wo + t, b, a) if achse == 'x' else V(a, b, wo + t)
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free()
    o = bpy.data.objects.new('p', m); szene.collection.objects.link(o); return fertig(o, stoff, wohin)
def rohr(p, r, stoff, wohin=None, flach=1., n=10):
    """Stange durch die Punkte, flach macht sie zum Band"""
    q = [Vector(a) for a in p]; e = []; f = []
    for i, a in enumerate(q):
        t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); u = t.cross(Vector((1, 0, 0)) if abs(t.x) < .9 else Vector((0, 1, 0))).normalized(); v = t.cross(u)
        e += [tuple(a + u * r * flach * math.cos(math.tau * k / n) + v * r * math.sin(math.tau * k / n)) for k in range(n)]
    for i in range(len(q) - 1): f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    return netz(e, f + [tuple(range(n)), tuple(range((len(q) - 1) * n, len(q) * n))], stoff, 0, wohin)
def dreh(profil, mitte, stoff, n=40, achse='x', wohin=None):
    """Drehkörper, profil geschlossen aus (Weg auf der Achse, Radius)"""
    e = [((w, c * r, s * r) if achse == 'x' else (c * r, w, s * r)) for w, r in profil for c, s in ((math.cos(math.tau * k / n), math.sin(math.tau * k / n)) for k in range(n))]; m = len(profil)
    return netz([tuple(a + b for a, b in zip(q, mitte)) for q in e], [(j * n + k, j * n + (k + 1) % n, (j + 1) % m * n + (k + 1) % n, (j + 1) % m * n + k) for j in range(m) for k in range(n)], stoff, 0, wohin)
def bogen(m, r, a, b, n=10): return [(m[0] + r[0] * math.cos(math.radians(a + (b - a) * i / n)), m[1] + r[1] * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def spiegeln(f):
    for s in (-1, 1): f(s)

# --- Wagenkasten: Seitenriss (z, y), vorn -z ---
unten = [(-.70, GURT), (-.70, .98)] + bogen((-.42, .98), (.28, .42), 180, 270, 8) + [(.40, .56)] + bogen((.40, 1.06), (.46, .50), 270, 360, 9) + [(.88, GURT)]
oben = [(-.70, GURT), (.88, GURT)] + [(.86, 1.62)] + bogen((.70, 1.92), (.17, .15), 0, 90, 6) + [(-.62, 2.09)] + bogen((-.62, 2.01), (.08, .08), 90, 180, 4)
FENSTER = [(-.28, 1.36), (.26, 1.36), (.26, 1.90)] + bogen((-.01, 1.90), (.27, .06), 0, 180, 8)[1:-1] + [(-.28, 1.90)]
def seite(s):
    vorn = [(-.70, GURT), (-.70, .98)] + bogen((-.42, .98), (.28, .42), 180, 270, 8) + [(TUER[0], .56), (TUER[0], GURT)]
    hinten = [(TUER[1], GURT), (TUER[1], .56), (.40, .56)] + bogen((.40, 1.06), (.46, .50), 270, 360, 9) + [(.88, GURT)]
    for r in (vorn, hinten): platte(r, [], s * X, 'lack')
    o1 = [(-.70, GURT), (TUER[0], GURT), (TUER[0], 1.99), (TUER[1], 1.99), (TUER[1], GURT), (.88, GURT)] + oben[2:]
    platte(o1, [], s * X, 'schwarz')
    for z in ((-.70, TUER[0]), (TUER[1], .885)): kasten((s * X - .024, s * X + .024), (GURT - .018, GURT + .018), z, 'messing', .006)
    rohr([(s * (X + .012), .56, TUER[0] - .02), (s * (X + .012), .545, 0), (s * (X + .012), .56, TUER[1] + .02)], .022, 'schwarz')
spiegeln(seite)
def huelle(rand, stoff, innen=False):
    b = BREIT + .012; p = [(x, y, z) for z, y in rand for x in (-b, b)]; return netz(p, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(rand) - 1)], stoff, 0, dick=.026)
huelle(unten, 'lack'); huelle(oben[1:-5], 'schwarz')
platte([(-BREIT, GURT), (BREIT, GURT), (BREIT, 2.08), (-BREIT, 2.08)], [[(-.42, 1.38), (.42, 1.38), (.42, 1.90), (-.42, 1.90)]], -.69, 'schwarz', 'z')
platte([(-.44, 1.36), (.44, 1.36), (.44, 1.92), (-.44, 1.92)], [], -.69, 'glas', 'z', .008, .002)
kasten((-BREIT, BREIT), (GURT - .018, GURT + .018), (-.722, -.69), 'messing', .006); kasten((-BREIT, BREIT), (GURT - .018, GURT + .018), (.87, .902), 'messing', .006)
# Dach mit überstehender Kante
platte([(-.69, .80 - 1.55), (.69, -.75), (.69, .92), (-.69, .92)], [], 0, 'schwarz', 'z', .07, .025)
dach = liste.pop(); 
for v in dach.data.vertices: x, y, z = v.co.x, v.co.z, -v.co.y; v.co = V(x, 2.085 + z + .035 * (1 - (x / .69) ** 2), y)
liste.append(dach)
# Innen: Boden, Bank mit Polster und Lehne, Himmel
kasten((-BREIT, BREIT), (.585, .61), (-.62, .55), 'holz', 0); kasten((-BREIT, BREIT), (.61, .93), (.36, .80), 'leder', .01); kasten((-.58, .58), (.93, 1.04), (.32, .80), 'polster', .045)
kasten((-.58, .58), (1.02, 1.60), (.76, .85), 'polster', .04); kasten((-.60, .60), (2.02, 2.04), (-.64, .72), 'polster', 0)
for x in (-.39, -.13, .13, .39):
    for y in (1.18, 1.40): dreh([(-.01, .001), (-.012, .014), (.0, .018), (.01, .001)], (x, y, .757), 'messing', 8, 'y')

# --- Türen, Angel vorn ---
def tuer(s):
    t = []; z0, z1 = TUER[0] + .008, TUER[1] - .008; x = s * (X + .004)
    platte([(z0, .575), (z1, .575), (z1, GURT), (z0, GURT)], [], x, 'lack', dick=.036, wohin=t); platte([(z0, GURT), (z1, GURT), (z1, 1.98), (z0, 1.98)], [FENSTER], x, 'schwarz', dick=.036, wohin=t)
    platte([(-.30, 1.34), (.28, 1.34), (.28, 1.965), (-.30, 1.965)], [], x, 'glas', dick=.008, fase=.002, wohin=t); kasten((x - .026, x + .026), (GURT - .018, GURT + .018), (z0, z1), 'messing', .006, t)
    rohr([(x + s * .02, 1.16, z1 - .07), (x + s * .055, 1.16, z1 - .07), (x + s * .055, 1.16, z1 - .19)], .011, 'messing', t)
    platte([(-.13, .80), (.11, .80), (.11, 1.10), (-.01, 1.17), (-.13, 1.10)], [[(-.11, .82), (.09, .82), (.09, 1.09), (-.01, 1.145), (-.11, 1.09)]], x + s * .02, 'messing', dick=.012, fase=.003, wohin=t)
    return t
tueren = {'TuerL': tuer(-1), 'TuerR': tuer(1)}

# --- Räder ---
def rad(s, z, r, speichen):
    x = s * .80; m = (x, r, z)
    dreh([(-.024, r - .012), (.024, r - .012), (.026, r), (-.026, r)], m, 'metall', 56); dreh([(-.027, r - .012), (-.030, r - .040), (-.020, r - .066), (.020, r - .066), (.030, r - .040), (.027, r - .012)], m, 'lack', 56)
    dreh([(-.10, .001), (-.10, .040), (-.05, .062), (.05, .062), (.10, .045), (.13, .040), (.135, .001)] if s > 0 else [(-.135, .001), (-.13, .040), (-.10, .045), (-.05, .062), (.05, .062), (.10, .040), (.10, .001)], m, 'lack', 20)
    dreh([(s * .125, .001), (s * .125, .034), (s * .16, .028), (s * .165, .001)], m, 'messing', 16)
    for k in range(speichen): a = math.tau * (k + .5) / speichen; c, d = math.cos(a), math.sin(a); rohr([(x, r + c * .05, z + d * .05), (x, r + c * (r - .3), z + d * (r - .3)), (x, r + c * (r - .055), z + d * (r - .055))], .017, 'lack', flach=1.25, n=8)
HINTEN = .80; VORN = -1.28; RH = .54; RV = .43
spiegeln(lambda s: (rad(s, HINTEN, RH, 14), rad(s, VORN, RV, 12)))
# --- Fahrgestell: Achsen, Federn, Schwanenhals ---
for z, r in ((HINTEN, RH), (VORN, RV)): rohr([(-.76, r, z), (.76, r, z)], .026, 'metall')
def feder(s, z, y, hoch, lang):
    for o in (1, -1):
        for d, l in ((0, 1.), (.014, .72), (.028, .45)): rohr([(s * .50, y + o * (hoch * (1 - (k / 6) ** 2) - d), z + lang * k / 6 * l) for k in range(-6, 7)], .024, 'metall', flach=.30, n=8)
    for e in (-1, 1): rohr([(s * .50 - .03, y, z + e * lang), (s * .50 + .03, y, z + e * lang)], .016, 'metall')
spiegeln(lambda s: (feder(s, HINTEN - .02, RH + .13, .10, .36), feder(s, VORN, RV + .12, .10, .34)))
for z, y in ((HINTEN, RH + .24), (VORN, RV + .23)): kasten((-.56, .56), (y - .02, y + .03), (z - .05, z + .05), 'schwarz', .01)
spiegeln(lambda s: rohr([(s * .46, .72, .80), (s * .46, .58, .55), (s * .46, .535, .2), (s * .46, .535, -.40), (s * .46, .62, -.66), (s * .44, .86, -.84), (s * .42, .92, -1.05), (s * .42, .86, -1.25), (s * .42, .70, -1.36)], .032, 'schwarz', flach=.7))
dreh([(-.02, .001), (-.02, .27), (.02, .27), (.02, .001)], (0, RV + .275, VORN), 'metall', 32, 'y')
# --- Kutschbock ---
kasten((-.46, .46), (.90, 1.26), (-1.24, -.80), 'lack', .02); kasten((-.50, .50), (1.26, 1.30), (-1.29, -.76), 'schwarz', .012); kasten((-.48, .48), (1.30, 1.40), (-1.27, -.78), 'leder', .045)
rohr([(-.49, 1.30, -1.18), (-.49, 1.50, -1.10), (-.49, 1.58, -.78), (.49, 1.58, -.78), (.49, 1.50, -1.10), (.49, 1.30, -1.18)], .013, 'metall')
kasten((-.46, .46), (.70, .73), (-1.74, -1.20), 'holz', .008); netz([(x, y, z) for y, z in ((.715, -1.70), (.80, -1.82), (.98, -1.90), (1.16, -1.92)) for x in (-.46, .46)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)], 'schwarz', 0, dick=.024)
spiegeln(lambda s: rohr([(s * .42, .72, -1.70), (s * .42, .74, -1.25), (s * .42, .92, -1.0)], .022, 'schwarz'))
# --- Schutzbleche und Tritte ---
def blech(s, z, r, a, b, mehr):
    p = [(z + (r + .07) * math.cos(math.radians(w)), r + (r + .07) * math.sin(math.radians(w))) for w in range(a, b + 1, 10)] + mehr
    netz([(x, y, zz) for zz, y in p for x in (s * .70, s * .90)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(p) - 1)], 'schwarz', 0, dick=.016)
spiegeln(lambda s: (blech(s, HINTEN, RH, 20, 170, [(.16, .50), (.12, .40)]), blech(s, VORN, RV, 10, 150, [])))
def tritt(s):
    kasten((s * .66, s * .92) if s > 0 else (s * .92, s * .66), (.335, .355), (-.20, .16), 'metall', .006)
    for z in (-.16, .12): rohr([(s * .56, .55, z), (s * .64, .45, z), (s * .68, .345, z), (s * .88, .335, z)], .012, 'metall')
    for z in (HINTEN, VORN): rohr([(s * .60, .92 if z > 0 else .72, z - (.0 if z > 0 else .02)), (s * .80, 1.13 if z > 0 else .925, z)], .011, 'metall')
spiegeln(tritt)
# --- Laternen ---
def laterne(s):
    x, y, z = s * .735, 1.50, -.60
    kasten((x - .062, x + .062), (y - .10, y - .085), (z - .062, z + .062), 'messing', .004); kasten((x - .062, x + .062), (y + .085, y + .10), (z - .062, z + .062), 'messing', .004)
    for a in (-1, 1):
        for b in (-1, 1): kasten((x + a * .053 - .007, x + a * .053 + .007), (y - .09, y + .09), (z + b * .053 - .007, z + b * .053 + .007), 'messing', 0)
    kasten((x - .047, x + .047), (y - .085, y + .085), (z - .047, z + .047), 'glas', 0); kasten((x - .016, x + .016), (y - .08, y + .03), (z - .016, z + .016), 'licht', .006)
    dreh([(.10, .001), (.10, .066), (.125, .060), (.165, .024), (.20, .024), (.21, .001)], (x, y, z), 'messing', 16, 'y'); dreh([(-.24, .001), (-.24, .012), (-.13, .022), (-.10, .035), (-.10, .001)], (x, y, z), 'messing', 12, 'y')
    rohr([(s * .62, y - .06, z), (x - s * .05, y - .06, z)], .011, 'metall')
spiegeln(laterne)
# --- Schere für das Pferd, liegt vorn auf dem Boden ---
spiegeln(lambda s: rohr([(s * .40, RV + .02, VORN - .05), (s * .44, RV - .04, VORN - .5), (s * .36, .24, VORN - 1.3), (s * .33, .10, VORN - 2.0), (s * .30, .035, VORN - 2.45)], .026, 'holz'))
rohr([(-.42, RV - .01, VORN - .38), (.42, RV - .01, VORN - .38)], .024, 'holz'); rohr([(-.41, RV, VORN - .10), (.41, RV, VORN - .10)], .022, 'metall')

def verbinden(t, name, ort=(0, 0, 0)):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in t]; bpy.context.view_layer.objects.active = t[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    # Bildkoordinaten in Metern, je nach Richtung der Fläche
    uv = o.data.uv_layers.new(name='uv') if not o.data.uv_layers else o.data.uv_layers[0]
    for f in o.data.polygons:
        a = max(range(3), key=lambda i: abs(f.normal[i])); i, j = [(1, 2), (0, 2), (0, 1)][a]
        for l in f.loop_indices: c = o.data.vertices[o.data.loops[l].vertex_index].co; uv.data[l].uv = (c[i], c[j])
    v = V(*ort)
    for p in o.data.vertices: p.co -= v
    o.location = v; return o
teile = [verbinden(liste, 'Kasten')] + [verbinden(t, n, ((-1 if n == 'TuerL' else 1) * X, 0, TUER[0])) for n, t in tueren.items()]
print('Dreiecke', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in teile}, 'Maße', [round(x, 2) for x in teile[0].dimensions])
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in teile]
bpy.ops.export_scene.gltf(filepath=ZIEL, export_format='GLB', use_selection=True, export_yup=True, export_tangents=True, export_animations=False); print('Fertig', os.path.getsize(ZIEL) // 1024, 'KB')
if VORSCHAU:
    bpy.data.objects['TuerR'].rotation_euler.z = math.radians(-70)
    w = bpy.data.worlds.new('w'); szene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .68, 1)
    bpy.ops.mesh.primitive_plane_add(size=30); l = bpy.data.lights.new('l', 'SUN'); l.energy = 3; l.angle = .1; o = bpy.data.objects.new('l', l); szene.collection.objects.link(o); o.rotation_euler = (.7, .3, .6)
    k = bpy.data.cameras.new('k'); k.lens = 45; o = bpy.data.objects.new('k', k); szene.collection.objects.link(o); szene.camera = o; szene.render.engine = 'BLENDER_EEVEE'; szene.render.resolution_x, szene.render.resolution_y = 1200, 800
    for n, a, b in (('vorn', (4.6, 2.2, -4.2), (0, 1.0, -.7)), ('seite', (6.6, 1.5, -.5), (0, 1.05, -.6)), ('hinten', (-3.6, 2.0, 4.6), (0, 1.0, -.2))):
        o.location = V(*a); o.rotation_euler = (V(*b) - V(*a)).to_track_quat('-Z', 'Y').to_euler(); szene.render.filepath = VORSCHAU.replace('.png', f'_{n}.png'); bpy.ops.render.render(write_still=True)
