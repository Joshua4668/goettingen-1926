# Alte Maschinenpistole mit Trommel, dazu die Hände für die Ego-Ansicht.
# Bauen: blender -b --factory-startup -P spiel/werkstatt/waffe.py -- [vorschau.png] -> spiel/waffe.glb (rund eine Minute)
# Alle Maße in Metern und in Godot-Achsen: x rechts, y oben, der Lauf zeigt nach -z, Ursprung am hinteren Griff.
# LAUF, VISIER, Mündung und vorderer Griff stehen auch in spiel/waffe.gd und müssen dort dazu passen.
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'waffe.glb')
VORSCHAU = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else ''
LAUF = .078; VISIER = .117; BILD = 2048; ANFANG = time.time()
def zeit(was): print(f'[{time.time() - ANFANG:5.1f} s] {was}', flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
szene = bpy.context.scene

def V(x, y, z): return Vector((x, -z, y))   # Godot -> Blender

# --- Formen ---
def netz(name, punkte, flaechen, stoff):
    m = bpy.data.meshes.new(name); m.from_pydata([V(*p) for p in punkte], [], flaechen); m.validate()
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free()
    o = bpy.data.objects.new(name, m); szene.collection.objects.link(o); m.materials.append(STOFF[stoff]); return o
def zug(ecken, a, b, stoff, name='zug', achse='z'):
    """Fläche aus Ecken entlang einer Achse gezogen: achse z -> Ecken (x, y), achse x -> Ecken (z, y)"""
    n = len(ecken); p = [((e[0], e[1], t) if achse == 'z' else (t, e[1], e[0])) for t in (a, b) for e in ecken]
    return netz(name, p, [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], stoff)
def kasten(x, y, z, stoff='stahl'): return zug([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], z[0], z[1], stoff, 'kasten')
def gedreht(profil, mitte, achse, stoff='stahl', n=48):
    """Drehkörper: profil aus (Weg auf der Achse, Radius)"""
    p = []; f = []
    for w, r in profil:
        for i in range(n):
            c, s = r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)
            q = {'x': (w, c, s), 'y': (c, w, s), 'z': (c, s, w)}[achse]; p.append([q[k] + mitte[k] for k in range(3)])
    for j in range(len(profil) - 1):
        for i in range(n): f.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])
    f += [list(range(n)), list(range((len(profil) - 1) * n, len(profil) * n))]
    return netz('dreh', p, f, stoff)
def rund(p, teile=5, zu=True):
    """Weiche Linie durch die Punkte. Ein doppelter Punkt ist eine Ecke."""
    e = []; n = len(p)
    for i in range(n if zu else n - 1):
        a, b, c, d = [p[(i + k) % n] if zu else p[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2)]
        if b == c: continue
        for k in range(teile):
            t = k / teile; e.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    if not zu: return e + [tuple(p[-1])]
    k = [e[0]]
    for q in e[1:]:
        if math.dist(q, k[-1]) > .0016 and math.dist(q, e[0]) > .0016: k.append(q)
    return k
def band(weg, breite, dicke, stoff='stahl', teile=5):
    """Blechstreifen: weg aus (z, y), breite quer in x"""
    w = rund(weg, teile, False); l = []; r = []
    for i, q in enumerate(w):
        a, b = w[max(i - 1, 0)], w[min(i + 1, len(w) - 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized() * dicke / 2
        l.append((q[0] - d.y, q[1] + d.x)); r.append((q[0] + d.y, q[1] - d.x))
    return zug(l + r[::-1], -breite / 2, breite / 2, stoff, 'band', 'x')
def anwenden(o):
    bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = m; return o
def ab(o, *schnitte):
    for s in schnitte:
        d = o.modifiers.new('ab', 'BOOLEAN'); d.operation = 'DIFFERENCE'; d.solver = 'EXACT'; d.object = s; anwenden(o); bpy.data.objects.remove(s)
    return o
def runden(o, breite, stufen=3):
    d = o.modifiers.new('rund', 'BEVEL'); d.width = breite; d.segments = stufen; d.limit_method = 'ANGLE'; d.angle_limit = math.radians(50); d.use_clamp_overlap = False; return anwenden(o)
def schraube(x, y, z, r=.0038, achse='x', winkel=.6):
    s = 1 if x > 0 else -1
    if achse == 'x':
        o = gedreht([(-.002 * s, r), (.0007 * s, r), (.0011 * s, r * .8)], (x, y, z), 'x', n=20); k = kasten((x + .0002 * s, x + .003 * s) if s > 0 else (x - .003, x - .0002), (-r * 1.2, r * 1.2), (-.0005, .0005))
        k.data.transform(Matrix.Translation(V(0, y, z)) @ Matrix.Rotation(winkel, 4, 'X'))
    else:
        o = gedreht([(-.002, r), (.0007, r), (.0011, r * .8)], (x, y, z), 'y', n=20); k = kasten((-r * 1.2, r * 1.2), (y + .0002, y + .003), (-.0005, .0005)); k.data.transform(Matrix.Translation(V(x, 0, z)) @ Matrix.Rotation(winkel, 4, 'Z'))
    return ab(o, k)

# --- Stoffe zum Backen: jeder liefert Farbe, Rauheit und Metall ---
STOFF = {}
def stoffe():
    for name in ('stahl', 'holz', 'holz_griff'):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); STOFF[name] = m
        def k(typ, ein={}, **werte):
            n = nt.nodes.new(typ)
            for a, w in werte.items(): setattr(n, a, w)
            for a, w in ein.items():
                if isinstance(w, bpy.types.NodeSocket): nt.links.new(w, n.inputs[a])
                else: n.inputs[a].default_value = w
            return n
        def r(op, a, b=0., c=0.): return k('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op).outputs[0]
        def stufe(x, von, bis, a=0., b=1.): return k('ShaderNodeMapRange', {'Value': x, 'From Min': von, 'From Max': bis, 'To Min': a, 'To Max': b}, interpolation_type='SMOOTHSTEP').outputs[0]
        def misch(f, a, b): return k('ShaderNodeMix', {0: f, 6: a, 7: b}, data_type='RGBA').outputs[2]
        ort = k('ShaderNodeTexCoord').outputs['Object']
        def rausch(skala, streck=(1, 1, 1), fein=4., rau=.6, dreh=(0, 0, 0)):
            v = k('ShaderNodeMapping', {'Vector': k('ShaderNodeMapping', {'Vector': ort, 'Rotation': dreh}).outputs[0], 'Scale': streck}).outputs[0]; return k('ShaderNodeTexNoise', {'Vector': v, 'Scale': skala, 'Detail': fein, 'Roughness': rau}).outputs[0]
        ecke_n = k('ShaderNodeBevel', {'Radius': .0024}, samples=16).outputs[0]; glatt = k('ShaderNodeNewGeometry').outputs['Normal']
        ecke = r('SUBTRACT', 1., k('ShaderNodeVectorMath', {0: ecke_n, 1: glatt}, operation='DOT_PRODUCT').outputs['Value'])
        ao = k('ShaderNodeAmbientOcclusion', {'Distance': .012}, samples=16).outputs['AO']; weit = k('ShaderNodeAmbientOcclusion', {'Distance': .05}, samples=16).outputs['AO']
        flecken = rausch(38.); fein = rausch(420.); wolken = rausch(14.)
        kante = r('MULTIPLY', stufe(r('ADD', ecke, r('MULTIPLY', r('SUBTRACT', flecken, .5), .22)), .035, .16), stufe(ao, .45, .8))
        if name == 'stahl':
            kratzer = 0.
            for i, d in enumerate(((.5, 0, .2), (-.35, .3, 0), (1.1, 0, -.2), (-.9, .2, .1), (.12, 0, 0))):   # um x gedreht laufen sie schräg über die Seiten
                n = stufe(rausch(1.6, (260 + 20 * i, 16 + 5 * i, 300 - 15 * i), 1., dreh=d), .745, .775); kratzer = n if kratzer == 0. else r('MAXIMUM', kratzer, n)
            kratzer = r('MULTIPLY', kratzer, stufe(wolken, .36, .54)); griffig = r('MULTIPLY', stufe(flecken, .60, .74), stufe(fein, .35, .6))
            blank = r('MINIMUM', r('ADD', r('ADD', r('MULTIPLY', kante, .85), r('MULTIPLY', kratzer, .60)), r('MULTIPLY', griffig, .22)), 1.)
            grund = misch(stufe(wolken, .3, .7), (.066, .059, .049, 1), (.098, .088, .073, 1)); rost = r('MULTIPLY', r('MULTIPLY', stufe(ao, .85, .4), stufe(flecken, .42, .62)), .55)
            farbe = misch(blank, misch(rost, grund, (.115, .066, .038, 1)), (.52, .48, .42, 1)); farbe = misch(stufe(weit, .75, .15, 0., .75), farbe, (.016, .015, .015, 1))
            rauh = r('ADD', r('SUBTRACT', stufe(flecken, .3, .7, .38, .54), r('MULTIPLY', blank, .12)), r('ADD', r('MULTIPLY', rost, .3), r('MULTIPLY', r('SUBTRACT', fein, .5), .10))); metall = r('SUBTRACT', .18, r('MULTIPLY', rost, .18))   # die Stadt spiegelt kaum, mit mehr Metall wird der Stahl im Schatten schwarz und blau
            hoehe = r('SUBTRACT', r('MULTIPLY', fein, .12), r('MULTIPLY', kratzer, .25)); tief = .00025
        else:
            s = (34, 3.2, 34) if name == 'holz' else (34, 34, 4.5)
            verzug = rausch(9.); faser = rausch(3.2, s, 6., .62); poren = stufe(rausch(9., s, 3., .7), .60, .68); ringe = stufe(r('SINE', r('ADD', r('MULTIPLY', faser, 34.), r('MULTIPLY', verzug, 9.))), -1., 1.)
            grund = misch(r('MULTIPLY', ringe, .75), (.024, .0135, .0085, 1), (.070, .0370, .0205, 1)); grund = misch(stufe(wolken, .35, .7, 0., .5), grund, (.010, .0065, .0045, 1))
            abrieb = r('MULTIPLY', stufe(r('ADD', ecke, r('MULTIPLY', r('SUBTRACT', flecken, .5), .30)), .06, .22), stufe(ao, .5, .8)); macke = r('MULTIPLY', stufe(rausch(1.5, (70, 90, 60), 2.), .70, .74), stufe(wolken, .45, .6))
            farbe = misch(r('MULTIPLY', r('MAXIMUM', abrieb, r('MULTIPLY', macke, .5)), .8), grund, (.20, .115, .065, 1)); farbe = misch(r('MULTIPLY', poren, .7), farbe, (.006, .004, .003, 1)); farbe = misch(stufe(weit, .75, .15, 0., .75), farbe, (.004, .003, .002, 1))
            rauh = r('ADD', stufe(flecken, .3, .7, .40, .56), r('MULTIPLY', poren, .2)); metall = r('MULTIPLY', ao, 0.); hoehe = r('SUBTRACT', r('MULTIPLY', ringe, .10), r('ADD', r('MULTIPLY', poren, .5), macke)); tief = .0005
        innen = k('ShaderNodeBevel', {'Radius': .0011}, samples=16).outputs[0]; beule = k('ShaderNodeBump', {'Strength': 1., 'Distance': tief, 'Height': hoehe, 'Normal': innen}).outputs[0]
        p = k('ShaderNodeBsdfPrincipled', {'Base Color': farbe, 'Roughness': rauh, 'Metallic': metall, 'Normal': beule}); leucht = k('ShaderNodeEmission', {'Strength': 1.}); aus = k('ShaderNodeOutputMaterial', {'Surface': p.outputs[0]})
        orm = k('ShaderNodeCombineColor', {0: 1., 1: rauh, 2: metall}).outputs[0]
        m['x'] = 1; WEGE[name] = (nt, p.outputs[0], leucht, aus, farbe, orm)
    for name, f, rau in (('haut', (.70, .355, .245, 1), .62), ('hemd', (.86, .78, .64, 1), .85)):
        m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = f; p.inputs['Roughness'].default_value = rau; STOFF[name] = m
WEGE = {}; stoffe()

# --- Waffe ---
TEILE = ('Trommel', 'Spanner')   # bewegen sich beim Nachladen und werden nach dem Backen eigene Objekte
def gehoert_zu(name, vorher):
    """Alles, was seit vorher dazugekommen ist, gehört zu diesem beweglichen Teil"""
    for o in set(szene.objects) - vorher: o.vertex_groups.new(name=name).add(range(len(o.data.vertices)), 1., 'REPLACE')
def kasten_form(h, unten, oben, fase): return [(-h, unten), (h, unten), (h, oben - fase), (h - fase, oben), (fase - h, oben), (-h, oben - fase)]
def waffe():
    # Gehäuse mit Schlitz für den Spannknopf, Auswurf rechts, flache Mulde links
    ab(zug(kasten_form(.0225, .036, .098, .006), -.116, .092, 'stahl'), kasten((-.0038, .0038), (.090, .11), (-.112, -.022)), kasten((.0170, .03), (.064, .086), (-.106, -.052)), kasten((-.03, -.0212), (.066, .084), (-.100, .066)))
    ab(zug(kasten_form(.0268, .028, .0998, .007), -.184, -.114, 'stahl'), kasten((-.03, -.0250), (.060, .078), (-.170, -.132)), kasten((.0250, .03), (.060, .078), (-.170, -.132)))
    zug(kasten_form(.0240, .0345, .0420, .001), -.114, .094, 'stahl'); zug(kasten_form(.0180, .020, .036, .0005), -.086, .098, 'stahl')
    zug(kasten_form(.0185, .046, .094, .005), .092, .099, 'stahl'); gedreht([(.098, .0068), (.1030, .0068), (.1042, .0054)], (0, .076, 0), 'z', n=28)
    vorher = set(szene.objects); gedreht([(.088, .0032), (.0985, .0032), (.0992, .0050), (.1015, .0063), (.1045, .0066), (.1075, .0058), (.1095, .0036), (.1100, .0008)], (0, 0, -.078), 'y', n=28); gehoert_zu('Spanner', vorher)
    # Lauf: Kühlrippen, glattes Rohr, Mündung mit vier Schlitzen
    p = [(-.178, .0215), (-.187, .0215)]
    for i in range(14): z = -.1885 - i * .0084; p += [(z, .0148), (z - .0040, .0148), (z - .0046, .0205), (z - .0078, .0205)]
    p += [(-.3065, .0140), (-.330, .0128), (-.421, .0116), (-.4215, .0172), (-.4245, .0180), (-.4365, .0180), (-.4380, .0165), (-.4800, .0165), (-.4822, .0148), (-.4822, .0078), (-.450, .0072)]
    ab(gedreht(p, (0, LAUF, 0), 'z', n=40), *[kasten((-.03, .03), (LAUF + .0045, .12), (z - .0021, z + .0021)) for z in (-.4455, -.4540, -.4625, -.4710)])
    # Korn, dahinter die Kimme: Ring zwischen zwei Backen
    zug([(-.4375, .0935), (-.4215, .0935), (-.4235, .1010), (-.4310, .1165), (-.4325, VISIER), (-.4350, VISIER), (-.4365, .1120)], -.0016, .0016, 'stahl', achse='x')
    zug(kasten_form(.0150, .097, .1022, .001), .030, .089, 'stahl')
    for s in (-1, 1): zug([(.034, .1015), (.087, .1015), (.079, .1125), (.050, .1125)], s * .0128, s * .0150, 'stahl', achse='x'); gedreht([(s * .012, .0030), (s * .0165, .0030), (s * .0170, .0022)], (0, .1072, .065), 'x', n=16)
    kasten((-.0125, .0125), (.1010, .1035), (.0600, .0700)); ring = []; f = []
    for i in range(48):
        for j in range(10): a, b = 2 * math.pi * i / 48, 2 * math.pi * j / 10; q = .0148 + .0018 * math.cos(b); ring.append((q * math.cos(a), VISIER + q * math.sin(a), .065 + .0024 * math.sin(b))); f.append([i * 10 + j, i * 10 + (j + 1) % 10, ((i + 1) % 48) * 10 + (j + 1) % 10, ((i + 1) % 48) * 10 + j])
    netz('ring', ring, f, 'stahl')
    # Trommel quer zum Lauf: von vorn und hinten sieht man die runde Fläche, von der Seite nur den Rand
    vorher = set(szene.objects); M = (0, -.042, -.1150); h = [(.0232, .0010), (.0232, .0675), (.0252, .0705), (.0262, .0740), (.0262, .0855), (.0248, .0888), (.0225, .0900), (.0028, .0900), (.0020, .0886)]
    gedreht([(-a, b) for a, b in h] + h[::-1], M, 'z', n=72)
    for s in (-1, 1):
        gedreht([(s * .022, .0205), (s * .0252, .0205), (s * .0262, .0192), (s * .0262, .0110), (s * .0300, .0110), (s * .0310, .0098)], M, 'z', n=36)
        for i in range(8):
            if i in (0, 7): continue   # oben sitzt der Halter
            o = kasten((-.0016, .0016), (.045, .060), (-.0008 + s * .0236, .0008 + s * .0236)); o.data.transform(Matrix.Translation(V(*M)) @ Matrix.Rotation(math.pi * (i + .5) / 4, 4, 'Y'))
    # Flügelschraube zum Aufziehen, nur vorn
    o = zug([(-.042, -.0045), (-.038, -.0068), (-.012, -.0085), (.012, -.0085), (.038, -.0068), (.042, -.0045), (.042, .0045), (.038, .0068), (.012, .0085), (-.012, .0085), (-.038, .0068), (-.042, .0045)], -.0335, -.0280, 'stahl'); o.data.transform(Matrix.Translation(V(*M)) @ Matrix.Rotation(.45, 4, 'Y')); runden(o, .0012, 2)
    gedreht([(-.032, .0080), (-.0365, .0080), (-.0375, .0068)], M, 'z', n=24); gehoert_zu('Trommel', vorher)
    for s in (-1, 1):
        # Halter: Blech vom Gehäuse herunter auf die Trommel, mit Nieten
        a, b = sorted((M[2] + s * .0225, M[2] + s * .0278)); runden(zug([(-.0175, .040), (.0175, .040), (.0175, -.0040), (.0135, -.0085), (-.0135, -.0085), (-.0175, -.0040)], a, b, 'stahl'), .0010, 2)
        for x, y in ((-.0125, .0020), (.0125, .0020), (-.0125, .0200), (.0125, .0200)): gedreht([(s * .027, .0030), (s * .0285, .0030), (s * .0295, .0018)], (x, y, M[2]), 'z', n=16)
    # Abzug, Bügel, Hebel, Schrauben
    band([(-.034, .022), (-.034, .006), (-.028, -.008), (-.012, -.0155), (.010, -.0150), (.026, -.0060), (.034, .008), (.036, .022)], .0115, .0026, teile=6); band([(.010, .024), (.0085, .010), (.0035, -.001), (-.0035, -.0085)], .0065, .0042, teile=6)
    for s in (-1, 1):
        for y, z, r in ((.0500, -.150, .0042), (.0350, -.176, .0034), (.0500, -.122, .0030), (.0500, .082, .0036)): schraube(s * (.0268 if z < -.114 else .0225), y, z, r, winkel=z * 40)
        for y, z, r in ((.028, -.072, .0034), (.028, .088, .0034)): schraube(s * .0180, y, z, r, winkel=z * 30)
        schraube(s * .0186, .030, .124, .0062, winkel=.9)
    for z, w in ((-.040, .35), (.012, -.5)):
        gedreht([(-.017, .0056), (-.0212, .0056), (-.0220, .0046)], (0, .0285, z), 'x', n=24); o = zug([(0, -.0026), (.017, -.0020), (.019, 0), (.017, .0020), (0, .0026)], -.0214, -.0190, 'stahl', achse='x'); o.data.transform(Matrix.Translation(V(0, .0285, z)) @ Matrix.Rotation(w, 4, 'X')); gedreht([(-.0185, .0030), (-.0242, .0030), (-.0248, .0022)], (0, .0285 - math.sin(w) * .016 * -1, z + math.cos(w) * .016), 'x', n=16)
    # Holz: vorderer Griff, hinterer Griff, Schaft
    v = -.010   # so weit vor der Trommel, dass die Hand dazwischen passt
    runden(zug(rund([(.190 * -1, .0570), (.190 * -1, .0570), (-.190, .0400), (-.190, .0400), (-.206 + v / 2, .0345), (-.226 + v, .0220), (-.232 + v, .0000), (-.236 + v, -.0300), (-.243 + v, -.0600), (-.254 + v, -.0705), (-.270 + v, -.0670), (-.2765 + v, -.0560), (-.2700 + v, -.0430), (-.2745 + v, -.0320), (-.2675 + v, -.0200), (-.2715 + v, -.0085), (-.2650 + v, .0030), (-.2690 + v, .0150), (-.2670 + v, .0270), (-.2850 + v, .0370), (-.300 + v, .0390), (-.300 + v, .0390), (-.300 + v, .0570), (-.300 + v, .0570)]), -.0165, .0165, 'holz_griff', achse='x'), .0050)
    runden(zug(rund([(.030, .0230), (.030, .0230), (.0420, .0100), (.0425, .0000), (.0510, -.0100), (.0500, -.0210), (.0590, -.0310), (.0580, -.0420), (.0670, -.0520), (.0665, -.0640), (.0670, -.0760), (.0790, -.0830), (.0970, -.0790), (.1030, -.0680), (.0985, -.0480), (.0890, -.0200), (.0820, .0030), (.0920, .0230), (.0920, .0230)]), -.0165, .0165, 'holz_griff', achse='x'), .0055)
    linie = rund([(.0960, .0530, .0125, .0165), (.1080, .0508, .0105, .0165), (.1250, .0462, .0072, .0162), (.1480, .0462, .0010, .0162), (.1700, .0540, -.0062, .0168), (.1900, .0572, -.0150, .0176), (.2300, .0535, -.0335, .0188), (.2750, .0485, -.0590, .0197), (.3120, .0440, -.0790, .0200)], 5, False)
    n = 36; p = []; hoch = lambda x, e=.62: math.copysign(abs(x) ** e, x)
    for z, o, u, b in linie: p += [(b * hoch(math.cos(2 * math.pi * i / n)), (o + u) / 2 + (o - u) / 2 * hoch(math.sin(2 * math.pi * i / n)), z) for i in range(n)]
    m = len(linie); netz('schaft', p, [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(m - 1) for i in range(n)] + [list(range(n)), list(range((m - 1) * n, m * n))], 'holz')
    zug(kasten_form(.0178, .0115, .0560, .004), .0900, .1040, 'stahl'); band([(.1000, .0560), (.1200, .0490), (.1480, .0478)], .0135, .0030); schraube(.0001, .0488, .1390, .0048, 'y')
    band([(.3110, .0420), (.3155, .0100), (.3165, -.0200), (.3145, -.0500), (.3112, -.0770)], .0370, .0050);

# --- Hände: Finger als Kugelketten, dann zu einer Haut verschmolzen ---
def haende():
    t = []; b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=14, v_segments=9, radius=1.); b.verts.index_update(); KUGEL = [v.co.copy() for v in b.verts], [[v.index for v in f.verts] for f in b.faces]; b.free()
    def kette(p, stelle, seite):
        for (a, ra), (b, rb) in zip(p, p[1:]):
            l = (Vector(a) - Vector(b)).length; n = max(int(l / .0035), 1)
            for i in range(n + 1):
                f = i / n; c = Vector(a).lerp(Vector(b), f); g = V(c.x * seite, c.y, c.z); r = ra + (rb - ra) * f; j = len(stelle[0]); stelle[0].extend(g + v * r for v in KUGEL[0]); stelle[1].extend([k + j for k in q] for q in KUGEL[1])
    def hand(oben, unten, seite, arm, zeigefinger):
        """Hand um einen Griff. oben, unten: Achse des Griffs (y, z). Die Finger laufen außen herum nach vorn und liegen innen auf."""
        s = [], []; c = lambda f: (oben[0] + (unten[0] - oben[0]) * f, oben[1] + (unten[1] - oben[1]) * f); reihe = [.30, .53, .76] if zeigefinger else [.10, .33, .56, .78]
        for i, f in enumerate(reihe):
            y, z = c(f); d = [.0100, .0098, .0092, .0082][i + (1 if zeigefinger else 0)]; lang = [.004, .000, -.004][i % 3]
            kette([((.018, y + .002, z + .028), d * 1.25), ((.0300, y + .001, z + .008), d * 1.12), ((.0285, y - .001, z - .018), d * 1.05), ((.0120, y - .002, z - .0330), d), ((-.0120, y - .002, z - .0320), d * .96), ((-.0265, y - .001, z - .0150), d * .9), ((-.0275, y - .001, z + lang), d * .82)], s, seite)
        if zeigefinger: kette([((.020, oben[0] - .004, oben[1] + .024), .0125), ((.0290, .010, .040), .0108), ((.0285, .008, .014), .0098), ((.0170, .004, -.004), .0090), ((.0000, .001, -.0075), .0082), ((-.0080, .001, -.0060), .0076)], s, seite)
        a, b, m = c(.10), c(.85), c(.45)
        kette([((.017, a[0], a[1] + .028), .0165), ((.019, b[0], b[1] + .026), .0150)], s, seite); kette([((.002, a[0] - .004, a[1] + .034), .0150), ((.006, b[0], b[1] + .032), .0160)], s, seite)
        kette([((.006, a[0] - .010, a[1] + .036), .0165), ((-.012, a[0] + .003, a[1] + .029), .0132), ((-.0265, a[0] + .008, a[1] + .010), .0112), ((-.0285, a[0] + .007, a[1] - .012), .0100), ((-.0270, a[0] + .005, a[1] - .026), .0086)], s, seite)
        g = Vector((.008, m[0] - .004, m[1] + .036)); r = (Vector(arm) - Vector((g.x * seite, g.y, g.z))).normalized(); r.x *= seite; w = g + r * .055
        kette([(g[:], .0250), (w[:], .0225), ((g + r * .16)[:], .0270)], s, seite)
        m = bpy.data.meshes.new('hand'); m.from_pydata(*[s[0], [], s[1]]); o = bpy.data.objects.new('hand', m); szene.collection.objects.link(o)
        d = o.modifiers.new('haut', 'REMESH'); d.mode = 'VOXEL'; d.voxel_size = .0021; d = o.modifiers.new('glatt', 'SMOOTH'); d.iterations = 5; d.factor = .5; d = o.modifiers.new('weniger', 'DECIMATE'); d.ratio = .055; anwenden(o); o.data.materials.clear(); o.data.materials.append(STOFF['haut']); t.append(o)
        # Ärmel: Bündchen und ein Rohr mit Falten
        r = Vector((r.x * seite, r.y, r.z)); g = Vector((g.x * seite, g.y, g.z)); quer = r.cross(Vector((0, 1, 0))).normalized(); hoch = quer.cross(r); n = 28; p = []; f = []
        ring = [(.074, .029), (.072, .0335), (.074, .0360), (.108, .0375), (.111, .0360), (.112, .0400), (.122, .0455), (.140, .0480), (.165, .0470), (.190, .0510), (.220, .0500), (.260, .0560), (.340, .0600), (.460, .0660)]
        for j, (l, q) in enumerate(ring):
            for i in range(n): w = 2 * math.pi * i / n; e = q * (1 + (.035 * math.sin(3 * w + j * 1.9) + .025 * math.sin(5 * w - j * 2.7) if j > 5 else 0)); p.append(g + r * l + (quer * math.cos(w) + hoch * math.sin(w)) * e)
        for j in range(len(ring) - 1):
            for i in range(n): f.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])
        t.append(netz('aermel', p, f, 'hemd'))
    hand((.012, .062), (-.074, .083), 1, (.10, -.26, .40), True); hand((.022, -.256), (-.062, -.264), -1, (-.38, -.25, -.02), False)   # der Arm geht außen an der Trommel vorbei
    return t

def verbinden(teile, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in teile: o.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = name; o.data.name = name; d = o.modifiers.new('drei', 'TRIANGULATE'); anwenden(o); o.data.name = name; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); return o

def backen(o):
    """Alle Stoffe der Waffe in drei Bilder: Farbe, Relief, Rauheit mit Metall"""
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=0.); bpy.ops.object.mode_set(mode='OBJECT')
    szene.render.engine = 'CYCLES'; szene.cycles.samples = 24; szene.cycles.use_denoising = False; e = bpy.context.preferences.addons['cycles'].preferences
    for art in ('OPTIX', 'CUDA', 'NONE'):
        try: e.compute_device_type = art; e.get_devices()
        except TypeError: continue
        if art != 'NONE' and any(d.type == art for d in e.devices):
            for d in e.devices: d.use = d.type == art
            szene.cycles.device = 'GPU'; break
    print('Backen mit', szene.cycles.device); bild = {}
    for art in ('farbe', 'orm', 'n'):
        b = bpy.data.images.new(art, BILD, BILD, alpha=False); b.colorspace_settings.name = 'sRGB' if art == 'farbe' else 'Non-Color'; bild[art] = b
        for nt, p, leucht, aus, farbe, orm in WEGE.values():
            n = nt.nodes.new('ShaderNodeTexImage'); n.image = b; nt.nodes.active = n
            if art == 'n': nt.links.new(p, aus.inputs[0])
            else: nt.links.new(farbe if art == 'farbe' else orm, leucht.inputs[0]); nt.links.new(leucht.outputs[0], aus.inputs[0])
        bpy.ops.object.bake(type='NORMAL' if art == 'n' else 'EMIT', margin=6, use_clear=True)
        b.pack(); zeit('gebacken: ' + art)
    m = bpy.data.materials.new('waffe'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    def tex(art): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bild[art]; return n.outputs[0]
    nt.links.new(tex('farbe'), p.inputs['Base Color']); t = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex('orm'), t.inputs[0]); nt.links.new(t.outputs[1], p.inputs['Roughness']); nt.links.new(t.outputs[2], p.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('n'), n.inputs['Color']); nt.links.new(n.outputs[0], p.inputs['Normal'])
    o.data.materials.clear(); o.data.materials.append(m)
    for f in o.data.polygons: f.material_index = 0

def trennen(o):
    """Bewegliche Teile herauslösen. Alle behalten dasselbe Bild und denselben Ursprung."""
    neu = []
    for name in TEILE:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.vertex_groups.active_index = o.vertex_groups[name].index
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.vertex_group_select(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
        n = next(x for x in bpy.context.selected_objects if x != o); n.name = name; n.data.name = name; neu.append(n)
    for x in [o] + neu: x.vertex_groups.clear()
    return neu

def vorschau(pfad, hand):
    w = bpy.data.worlds.new('w'); szene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .38, .42, 1)
    for ort, kraft, gr in ((V(-.8, 1.0, -.5), 22, .5), (V(-.5, .5, 1.0), 10, .4), (V(1., .6, 0), 9, .6)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = kraft; l.size = gr; o = bpy.data.objects.new('l', l); szene.collection.objects.link(o); o.location = ort; o.rotation_euler = (V(0, 0, -.08) - ort).to_track_quat('-Z', 'Y').to_euler()
    k = bpy.data.cameras.new('k'); k.clip_start = .01; o = bpy.data.objects.new('k', k); szene.collection.objects.link(o); szene.camera = o; szene.cycles.samples = 32; szene.cycles.use_denoising = True; szene.render.resolution_x, szene.render.resolution_y = 1600, 800; szene.view_settings.view_transform = 'AgX'
    for name, ort, ziel, brenn, h in (('seite', (-1.5, .10, -.08), (0, .0, -.08), 60, 0), ('vorn', (-.95, .16, -.95), (0, .0, -.09), 60, 0), ('schraeg', (-.62, .42, .50), (0, .01, -.02), 44, 0), ('ego', (-.17, .26, .36), (-.05, .02, -.12), 32, 1), ('visier', (0, VISIER, .31), (0, VISIER, -1), 26, 1)):
        for x in hand: x.hide_render = not h
        o.location = V(*ort); o.rotation_euler = (V(*ziel) - V(*ort)).to_track_quat('-Z', 'Y').to_euler(); k.lens = brenn; szene.render.filepath = pfad.replace('.png', '_' + name + '.png'); bpy.ops.render.render(write_still=True); zeit('Bild ' + name)

waffe(); w = verbinden([o for o in szene.objects if o.type == 'MESH'], 'Waffe'); zeit('Waffe'); t = haende(); h = [verbinden(t[:2], 'HandR'), verbinden(t[2:], 'HandL')]; zeit('Hände')
print('Dreiecke', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in [w] + h}, 'Maße', [round(x, 3) for x in w.dimensions])
backen(w); teile = [w] + trennen(w)
if VORSCHAU: vorschau(VORSCHAU, h)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in teile + h]
bpy.ops.export_scene.gltf(filepath=ZIEL, export_format='GLB', use_selection=True, export_yup=True, export_tangents=True, export_image_format='JPEG', export_image_quality=92, export_animations=False)
print('Fertig', os.path.getsize(ZIEL) // 1024, 'KB')
