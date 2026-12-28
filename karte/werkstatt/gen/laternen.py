# Laternen nach dem Bild spiel/werkstatt/rahmen/laterne.webp: der Baukasten (Schmied) und daraus die Laternen der Stadt.
# Den Baukasten benutzt auch spiel/werkstatt/laterne.py. Maße in Metern, x rechts, y von der Wand weg, z oben. Eisen hat heller gemalte Kanten.
import math, random, bmesh
from mathutils import Vector, Matrix
wuerfel = random.Random(26)
EISEN, KANTE, MESSING, GLANZ = (.085, .080, .088), (.40, .385, .40), (.42, .27, .085), (.95, .72, .32)   # Fläche und abgegriffene Kante

class Schmied:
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
    # Glas und Kerze. laternenglas.png hat vier Felder: oben zwei glühende Scheiben, unten links die Schlieren im Glas, unten rechts Wachs
    def scheibe(s, q, feld, stoff):   # Ecken von der sichtbaren Seite: unten links, unten rechts, oben rechts, oben links
        f = s.bm.faces.new([s.bm.verts.new(p) for p in q]); f.material_index = stoff
        for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[s.uv].uv = ((feld[0] + .02 + .96 * u) / 2, (feld[1] + .02 + .96 * v) / 2); l[s.farbe] = (1, 1, 1, 1)
    def kerze(s, m, unten, oben, r, flamme, n=8):   # Wachs mit unebenem Rand, darüber die Flamme. Die Flamme hat u ab 2 und v von 0 (unten) bis 1, daran erkennt sie laterne.gdshader
        x, y = m; hoch = [wuerfel.uniform(-.10, .10) * (oben - unten) for _ in range(n)]
        def ring(z, r, uneben=0): return [Vector((x + math.cos(2 * math.pi * i / n) * r, y + math.sin(2 * math.pi * i / n) * r, z + uneben * hoch[i])) for i in range(n)]
        def rund(ringe, uv):
            v = [[s.bm.verts.new(p) for p in g] for g in ringe]; fl = []
            for j in range(len(v) - 1):
                for i in range(n):
                    f = s.bm.faces.new((v[j][i], v[j][(i + 1) % n], v[j + 1][(i + 1) % n], v[j + 1][i])); f.material_index = 1; f.smooth = True; fl.append(f)
                    for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[s.uv].uv = uv(a / n, b); l[s.farbe] = (1, 1, 1, 1)
            return v
        h = (0, .97, 1.); w = lambda a, b: ((1.02 + .96 * a) / 2, (.02 + .96 * h[b]) / 2) if b < 3 else (.75, .45)
        rund([ring(unten, r * 1.12), ring(oben, r, 1), ring(oben, r * .78, 1), ring(oben - .12 * (oben - unten), r * .08)], w)
        st = ((0, .10), (.10, .70), (.25, 1.), (.42, .86), (.62, .50), (.82, .20), (1., .02)); L = flamme; u = oben + .06 * (oben - unten)
        rund([ring(u + L * t, L * .24 * q) for t, q in st], lambda a, b: (2 + a, st[b][0]))
    def kopf(s, m, g=1., fein=True):   # der Laternenkopf, sein Dachknauf sitzt bei m, g ist die Größe. Von oben nach unten. Ohne fein: weniger Flächen, für die vielen Laternen der Stadt
        x0, y0, z0 = m; z = lambda h: z0 - h * g; e = lambda *st, **a: s.eckig([(z(h), r * g) for h, r in st], (x0, y0), **a)
        e((.0, .012), (.012, .021), (.024, .012), n=8 if fein else 6, farbe=MESSING, kante=GLANZ, fase=.002 if fein else 0)
        e((.024, .020), (.040, .052), (.050, .054)); e((.050, .034), (.066, .040)); e((.066, .058), (.076, .060))
        # Dach: geschwungen, die Ecken ziehen nach oben
        ringe = []; dach = ((.074, .042, 0), (.100, .054, 0), (.128, .076, .001), (.152, .106, .004), (.170, .142, .010), (.180, .160, .016), (.192, .158, .016), (.186, .110, 0))
        for h, r, hoch in dach if fein else dach[:1] + dach[2:4] + dach[5:]:
            q = []
            for i in range(4):
                w = math.pi / 4 + math.pi / 2 * i; a = Vector((math.cos(w), math.sin(w), 0)) * r * math.sqrt(2) * g; w += math.pi / 2; b = Vector((math.cos(w), math.sin(w), 0)) * r * math.sqrt(2) * g
                for u in (0, .25, .5, .75) if fein else (0, .5): p = a.lerp(b, u); q.append((x0 + p.x, y0 + p.y, z(h) + hoch * g * (abs(2 * u - 1) ** 2.2) * 1.6))
            ringe.append(q)
        s.schmieden(ringe, fase=.0026 * g, krumm=.0016)
        e((.184, .112), (.206, .110)); e((.418, .086), (.440, .088)); e((.440, .098), (.456, .094))
        for sx in (-1, 1):
            for sy in (-1, 1):
                o, u = Vector((x0 + sx * .100 * g, y0 + sy * .100 * g, z(.200))), Vector((x0 + sx * .076 * g, y0 + sy * .076 * g, z(.424))); s.band([o, u], .020 * g, .020 * g, fase=.003)
                for p, r in () if not fein else ((o + Vector((0, 0, .006 * g)), .112), (u + Vector((0, 0, -.006 * g)), .088)):
                    s.niet((x0 + sx * r * g, p.y, p.z), .006 * g); s.niet((p.x, y0 + sy * r * g, p.z), .006 * g)
                s.band([(x0 + sx * .070 * g, y0 + sy * .070 * g, z(.456)), (x0 + sx * .058 * g, y0 + sy * .058 * g, z(.480)), (x0 + sx * .030 * g, y0 + sy * .030 * g, z(.496)), (x0 + sx * .014 * g, y0 + sy * .014 * g, z(.515))][::1 if fein else 3], .012 * g, .012 * g, fase=.002 if fein else 0)
        for w in range(4):
            d = Matrix.Rotation(math.pi / 2 * w, 3, 'Z'); q = [Vector((x0, y0, 0)) + d @ Vector((x * g, -y * g, 0)) + Vector((0, 0, z(h))) for x, y, h in ((-.070, .072, .420), (.070, .072, .420), (.094, .096, .204), (-.094, .096, .204))]
            s.scheibe(q, (0, 0), 2); s.scheibe([q[1], q[0], q[3], q[2]], (w % 2, 1), 1)   # vorn dünnes Glas, dahinter sieht man die anderen Scheiben von innen glühen
        s.scheibe([Vector((x0 + x * .108 * g, y0 + y * .108 * g, z(.208))) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))], (1, 1), 1)   # die Decke, man schaut ja meist von unten hinein
        s.kerze((x0, y0), z(.419), z(.345), .026 * g, .078 * g, 10 if fein else 8)
    def nach_geo(s, G):   # an die Werkstatt der Karte übergeben, dort ist vorn bei -y
        s.bm.normal_update()
        for f in s.bm.faces:
            c = f.loops[0][s.farbe]; P = [(-l.vert.co.x, -l.vert.co.y, l.vert.co.z) for l in f.loops]
            if f.material_index: G.add(('laternenglas', 'laternenscheibe')[f.material_index - 1], [P], [[tuple(l[s.uv].uv) for l in f.loops]]); continue
            for q in ([P] if len(P) < 5 else [[P[0], P[i], P[i + 1]] for i in range(1, len(P) - 1)]): G.add('metall', [q], None, tuple(c[:3]))
        s.bm.free()

# Laternen der Stadt, je mit dem Fuß oder dem Wandblech im Ursprung
def pfosten(l, hoch, g=1., fuss=True):   # achteckiger Schaft mit Ringen, hoch ist die Unterkante des Laternenkopfs
    a = dict(n=8, krumm=.002, fase=.006 * g)
    if fuss:
        l.eckig([(0, .235 * g), (.13 * g, .225 * g)], **a); l.eckig([(.13 * g, .175 * g), (.32 * g, .125 * g)], **a); l.eckig([(.32 * g, .145 * g), (.40 * g, .145 * g)], **a)
        l.eckig([(.40 * g, .118 * g), (.96 * g, .088 * g)], **a); l.eckig([(.96 * g, .118 * g), (1.03 * g, .118 * g)], **a); l.eckig([(1.07 * g, .104 * g), (1.13 * g, .104 * g)], **a)
    u = 1.03 * g if fuss else 0.; l.eckig([(u, .080 * g), (hoch - .42 * g, .056 * g)], **a); l.eckig([(hoch - .47 * g, .074 * g), (hoch - .40 * g, .074 * g)], **a); l.eckig([(hoch - .42 * g, .048 * g), (hoch, .044 * g)], **a)
    l.eckig([(hoch - .10 * g, .066 * g), (hoch - .05 * g, .066 * g)], farbe=MESSING, kante=GLANZ, **a)
def buegel(l, hoch, r, g):   # vier geschwungene Streben vom Schaft unter den Kopf
    for i in range(4):
        w = math.pi / 4 + math.pi / 2 * i; l.band([(math.cos(w) * q * g, math.sin(w) * q * g, hoch + z * g) for q, z in ((.05, -.06), (.10, .02), (r, .13))], .030 * g, .026 * g, fase=0)
def strasse(G):
    l = Schmied(); pfosten(l, 3.17); buegel(l, 3.17, .20, 1.); l.kopf((0, 0, 4.21), 2.0, fein=False)
    l.band([(-.34, 0, 2.93), (.34, 0, 2.93)], .034, .034, fase=.006); [l.eckig([(2.90, .020), (2.93, .036), (2.96, .020)], (s * .35, 0), 6, fase=0) for s in (-1, 1)]   # Querstange für die Leiter
    l.nach_geo(G)
def platz(G):   # Kandelaber: gedrungener, mit größerem Fuß
    l = Schmied(); pfosten(l, 2.76, 1.12); buegel(l, 2.76, .18, 1.); l.kopf((0, 0, 3.72), 1.85, fein=False); l.nach_geo(G)
def klein(G):   # auf Mauern und Treppen
    l = Schmied(); l.eckig([(-.1, .10), (.08, .10)], n=8, fase=.006); pfosten(l, .72, .8, fuss=False); buegel(l, .72, .16, .8); l.kopf((0, 0, 1.55), 1.6, fein=False); l.nach_geo(G)
def wand(G):   # steht auf einem geschwungenen Arm, damit man sie nicht mit den hängenden Laternen der offenen Häuser bei der Gänsejagd verwechselt
    l = Schmied(); AB = .46
    l.schmieden([[(x, y, z) for x, z in ((-.045, -.20), (0, -.25), (.045, -.20), (.05, .0), (.045, .20), (0, .25), (-.045, .20), (-.05, 0))] for y in (-.05, .025)], fase=.007)
    l.band([(0, .02, .13), (0, .16, .06), (0, .32, .03), (0, AB, .06)], .036, .030, fase=.006); l.band([(0, y, z) for y, z in ((.34, .02), (.26, -.06), (.16, -.12), (.08, -.10), (.05, -.03), (.09, .02), (.14, .0), (.12, -.04))], .026, .020, fase=.004)
    l.eckig([(.03, .034), (.09, .050), (.13, .034)], (0, AB), 6, farbe=MESSING, kante=GLANZ, fase=.004)
    for i in range(4): w = math.pi / 4 + math.pi / 2 * i; l.band([(math.cos(w) * q, AB + math.sin(w) * q, z) for q, z in ((.03, .11), (.08, .15), (.13, .21))], .020, .018, fase=0)
    l.kopf((0, AB, .80), 1.3, fein=False); l.nach_geo(G)
def bogen(G):   # die elektrische Bogenlampe auf dem Markt
    l = Schmied(); a = dict(n=8, krumm=.003, fase=.008); pfosten(l, 7.2, 1.3); l.eckig([(7.15, .10), (7.30, .10)], farbe=MESSING, kante=GLANZ, **a); l.eckig([(7.30, .05), (7.55, .07), (7.75, .012)], **a)
    l.band([(0, .0, 6.25), (0, .30, 6.85), (0, .85, 7.22), (0, 1.35, 7.26), (0, 1.62, 7.12)], lambda u: .075 - .025 * u, .060, fase=.010)
    l.band([(0, y, z) for y, z in ((1.05, 7.20), (.80, 6.98), (.56, 6.82), (.38, 6.90), (.36, 7.06), (.47, 7.14), (.57, 7.06), (.52, 6.98))], .045, .034, fase=.006)   # Schnecke im Bogen
    l.band([(0, 1.5, 7.16), (0, 1.5, 6.74)], .030, .030, fase=0); l.eckig([(6.80, .05), (6.74, .10), (6.66, .13), (6.56, .30), (6.50, .31), (6.47, .20)], (0, 1.5), 8, fase=.008); l.eckig([(6.03, .02), (5.98, .05), (5.93, .02)], (0, 1.5), 6, farbe=MESSING, kante=GLANZ, fase=.004)
    for i in range(4): w = math.pi / 2 * i + .4; l.band([(math.cos(w) * q, 1.5 + math.sin(w) * q, z) for q, z in ((.17, 6.50), (.215, 6.28), (.15, 6.08), (.03, 6.01))], .020, .016, fase=0)
    l.nach_geo(G); G.lathe('licht', [(.02, 6.02), (.11, 6.06), (.175, 6.18), (.185, 6.30), (.14, 6.48)], (0, -1.5, 0), 14, (1, .86, .60))
