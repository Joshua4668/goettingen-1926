# Marktstände, Schirme, Litfaßsäule, Markisen, Lauben, Gräber, Wäscheleinen und Möbel nach zielbilder/rest/strasse_vorlage.png und moebel_vorlage.png.
# stadt.gd ersetzt damit beim Start die einfachen Formen gleichen Namens aus module.glb und innen/module.glb. Maße und Ursprung sind dieselben. Obst, Licht und Blumen der alten Formen bleiben (BLEIBT in stadt.gd).
# Bauen: blender -b --factory-startup -P karte/werkstatt/gen/hausrat.py -> karte/stadt/hausrat.glb (unter einer Minute). Bilder: hausrat_bilder.py, Baukasten: wagner.py.
# Gebaut wird wie in Godot: x an der Wand entlang, y oben, z von der Wand weg, Maße in Metern. Ausnahmen mit Breite 1 stehen dabei.
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); sys.dont_write_bytecode = True
from hausrat_bilder import SCHICHT, KACHEL, REIHEN
import wagner; wagner.einrichten(SCHICHT, KACHEL, REIHEN)
from wagner import *
cos, sin, pi, tau = math.cos, math.sin, math.pi, math.tau
def ab(f, *a, **k): vor = len(teile); f(*a, **k); return teile[vor:]
def drehen(o, winkel, um_=(0, 0, 0), achse='y'):   # Grad
    c, s = cos(math.radians(winkel)), sin(math.radians(winkel)); a, b, d = um_
    return um(o, {'y': lambda x, y, z: (a + (x - a) * c + (z - d) * s, y, d - (x - a) * s + (z - d) * c), 'x': lambda x, y, z: (x, b + (y - b) * c - (z - d) * s, d + (y - b) * s + (z - d) * c), 'z': lambda x, y, z: (a + (x - a) * c - (y - b) * s, b + (x - a) * s + (y - b) * c, z)}[achse])
def schieben(o, *d): return um(o, lambda x, y, z: (x + d[0], y + d[1], z + d[2]))
def bogen(mitte, r, a0, a1, n, quer=(1, 0, 0), hoch=(0, 1, 0)): m, q, h = Vector(mitte), Vector(quer), Vector(hoch); r1, r2 = r if isinstance(r, tuple) else (r, r); return [m + q * r1 * cos(math.radians(a0 + (a1 - a0) * i / n)) + h * r2 * sin(math.radians(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def reif(mitte, r, dick, stoff, n=12, ecken=5, quer=(1, 0, 0), hoch=(0, 1, 0)): return band(bogen(mitte, r, 0, 360, n, quer, hoch), dick, dick, stoff, quer=Vector(quer).cross(Vector(hoch)), ecken=ecken, zu=False)
def rund(profil, stoff, n=12, ort=(0, 0, 0), kante=()): return dreh(profil, ort, stoff, n, 'y', kante, True)   # Profil von unten nach oben: (Höhe, Radius)
def blob(m, r, stoff, n=8, ringe=5): r = r if isinstance(r, tuple) else (r, r, r); o = rund([(-cos(pi * j / ringe), max(.001, sin(pi * j / ringe))) for j in range(ringe + 1)], stoff, n); return um(o, lambda x, y, z: (m[0] + x * r[0], m[1] + y * r[1], m[2] + z * r[2]))
def bild(m, b, h, stoff, ecke=(.01, .01, .99, .99), grad=0., nach=None):   # flaches Bild, das nach vorn zeigt
    c, s = cos(math.radians(grad)), sin(math.radians(grad)); u0, v0, u1, v1 = ecke; p = [(m[0] + x * c - y * s, m[1] + x * s + y * c, m[2]) for x, y in ((-b / 2, -h / 2), (b / 2, -h / 2), (b / 2, h / 2), (-b / 2, h / 2))]; o = flach(p, stoff, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0, 1)); return um(o, nach) if nach else o
def tuch(p, stoff, dick=.012, farben=None, rund_=False, uv=None):   # Stoffbahn aus Reihen von Punkten, mit Dicke. farben(Reihe, Spalte)
    R, C = len(p), len(p[0]); p = [[Vector(q) for q in z] for z in p]; P = []; Q = []
    for r in range(R):
        for c in range(C):
            a = p[min(r + 1, R - 1)][c] - p[max(r - 1, 0)][c]; b = p[r][(c + 1) % (C - 1) if rund_ and c == C - 1 else min(c + 1, C - 1)] - p[r][C - 2 if rund_ and c == 0 else max(c - 1, 0)]; n = b.cross(a); n = n.normalized() if n.length > 1e-7 else Vector((0, 1, 0)); P.append(tuple(p[r][c])); Q.append(tuple(p[r][c] - n * dick))
    l = [[0.] * C for _ in range(R)]; w = [[0.] * C for _ in range(R)]
    for r in range(R):
        for c in range(C): l[r][c] = l[r - 1][c] + (p[r][c] - p[r - 1][c]).length if r else 0.; w[r][c] = w[r][c - 1] + (p[r][c] - p[r][c - 1]).length if c else 0.
    t = uv or (lambda r, c: (w[R // 2][c], -l[r][c])); N = R * C; i = lambda r, c: r * C + c; f = []; u = []; welche = []
    for r in range(R - 1):
        for c in range(C - 1): e = [(r, c), (r + 1, c), (r + 1, c + 1), (r, c + 1)]; f += [tuple(i(*q) for q in e), tuple(N + i(*q) for q in e[::-1])]; u += [[t(*q) for q in e], [t(*q) for q in e[::-1]]]; welche += [(r, c)] * 2
    rand = [((0, c + 1), (0, c)) for c in range(C - 1)] + [((R - 1, c), (R - 1, c + 1)) for c in range(C - 1)] + ([] if rund_ else [((r, 0), (r + 1, 0)) for r in range(R - 1)] + [((r + 1, C - 1), (r, C - 1)) for r in range(R - 1)])
    for a, b in rand: f.append((i(*b), i(*a), N + i(*a), N + i(*b))); u.append([t(*b), t(*a), t(*a), t(*b)]); welche.append((min(a[0], b[0], R - 2), min(a[1], b[1], C - 2)))
    o = netz(P + Q, f, stoff, uv=u); m = o.data
    if farben:
        for g in m.polygons:
            k = farben(*welche[g.index])
            for q in g.loop_indices: m.color_attributes['Farbe'].data[q].color = (*k, 1)
    return o
def wand(p, stoff, hin, c=1., steil=True):   # Fläche aus Brettern oder Schindeln, das Bild liegt senkrecht oder waagerecht
    a = Vector(p[0]); q = (Vector(p[1]) - a).normalized(); n = Vector(hin).normalized(); h = n.cross(q).normalized(); h = -h if h.y < 0 else h; k = [((Vector(e) - a).dot(q), (Vector(e) - a).dot(h)) for e in p]; o = flach(p, stoff, [(y, x) if steil else (x, y) for x, y in k], hin); return farbe(o, *(c if isinstance(c, tuple) else (c,)))
ROT, CREME, GRUEN, BLAU = (.56, .075, .045), (.88, .75, .53), (.085, .23, .13), (.055, .20, .27)

# ---------- Markt
def stand(f):
    for sx in (-1, 1):
        for z, h in ((.75, 2.10), (-.75, 2.30)): band([(sx * 1.36, 0, z), (sx * 1.35, h * .5, z + w_.uniform(-.02, .02)), (sx * 1.35, h, z)], .10, .10, 'holz', fase=.014)
        band([(sx * 1.35, 2.10, .78), (sx * 1.35, 2.54, 0)], .075, .07, 'holz', fase=.010); band([(sx * 1.35, 2.54, 0), (sx * 1.35, 2.26, -.80)], .075, .07, 'holz', fase=.010); band([(sx * 1.35, 1.62, .75), (sx * 1.35, 2.04, .30)], .055, .05, 'holz', fase=.008); band([(sx * 1.33, 1.66, .74), (sx * .98, 2.08, .75)], .055, .05, 'holz', quer=(0, 0, 1), fase=.008); band([(sx * 1.35, 2.06, .72), (sx * 1.35, 2.14, -.72)], .06, .06, 'holz', fase=.008)
        band([(sx * 1.35, .30, .74), (sx * 1.35, .34, -.74)], .06, .07, 'holz', fase=.008); band([(sx * 1.35, .78, .74), (sx * 1.35, .78, -.74)], .06, .08, 'holz', fase=.008); strick((sx * 1.35, 2.02, .75), .066, (0, 1, 0), .018)
    for y, z in ((2.08, .77), (2.55, 0), (2.25, -.78)): band([(-1.52, y, z), (0, y - .015, z), (1.52, y, z)], .07, .07, 'holz', quer=(0, 0, 1), fase=.010)
    for i in range(4): z = .68 - .27 * i; band([(-1.46 - w_.uniform(0, .04), .832, z), (0, .826, z), (1.46 + w_.uniform(0, .04), .832, z)], .262, .045, 'bretter', quer=(0, 0, 1), fase=.007)
    for i in range(3): farbe(band([(-1.42 - w_.uniform(0, .03), .20 + .215 * i, .81), (1.42 + w_.uniform(0, .03), .20 + .215 * i + w_.uniform(-.012, .012), .81)], .03, .20, 'bretter', quer=(0, 0, 1), fase=.007), w_.uniform(.85, 1.05))
    [band([(x, .06, .835), (x, .76, .835)], .08, .03, 'holz', fase=.007) for x in (-.70, .70)]
    n = 8; j = 4; C = n * j; X = [-1.62 + 3.24 * c / C for c in range(C + 1)]; sack_ = lambda x: .035 * abs(sin((x + 1.35) / 2.7 * pi)); v = lambda c: .15 + .07 * abs(sin(pi * c / j)); z_ = []
    for y, z, d in ((2.145, -1.02, 0), (2.42, -.55, .6), (2.635, 0, .1), (2.42, .48, 1), (2.18, .98, .7), (2.115, 1.15, .2)): z_.append([(x, y - d * sack_(x) + .006 * sin(x * 9), z) for x in X])
    tuch([[(X[c], z_[0][c][1] - v(c) * .9, -1.03) for c in range(C + 1)]] + z_ + [[(X[c], z_[-1][c][1] - v(c) * .5, 1.165) for c in range(C + 1)], [(X[c], z_[-1][c][1] - v(c), 1.15 + .012 * sin(c)) for c in range(C + 1)]], 'tuch', .014, lambda r, c: f if c // j % 2 else CREME, uv=lambda r, c: (X[c], (-.2, 0, .55, 1.15, 1.7, 2.25, 2.45, 2.55, 2.68)[r]))
def marktschirm(a, b, ring=False):
    n = 8; j = 4; C = n * j; w = lambda c: tau * c / C; e = lambda c: 1 - .055 * abs(sin(pi * c / j))
    p = [[((r * e(c)) * cos(w(c)), y - q * abs(sin(pi * c / j)), (r * e(c)) * sin(w(c))) for c in range(C + 1)] for r, y, q in ((.02, 2.56, 0), (.40, 2.46, .02), (.80, 2.29, .045), (1.12, 2.14, .055), (1.36, 2.01, .05))]
    p += [[(1.375 * e(c) * cos(w(c)), 2.01 - .05 * abs(sin(pi * c / j)) - t * (.13 + .06 * abs(sin(pi * c / 2))), 1.375 * e(c) * sin(w(c))) for c in range(C + 1)] for t in (.5, 1.)]
    tuch([z[::-1] for z in p], 'tuch', .012, lambda r, c: ((ROT if r == 3 or r == 5 else CREME) if ring else (a if c // j % 2 else b)), True, lambda r, c: (1.6 * c / C * 3, (0, .4, .85, 1.2, 1.48, 1.58, 1.68)[r])); vor = teile[-1:]
    band([(0, .02, 0), (.01, 1.3, 0), (0, 2.66, 0)], .066, .066, 'holz', ecken=7); rund([(2.60, .05), (2.66, .06), (2.72, .035), (2.75, .001)], 'holz', 7); rund([(0, .36), (.09, .37), (.13, .33), (.14, .10), (.24, .075), (.26, .035)], 'grab', 12, kante=(1, 2)); rund([(1.55, .034), (1.56, .055), (1.63, .055), (1.64, .034)], 'metall', 8)
    for k in range(n): c = tau * k / n; band([(.03 * cos(c), 2.50, .03 * sin(c)), (.78 * cos(c), 2.245, .78 * sin(c)), (1.35 * cos(c), 1.965, 1.35 * sin(c))], .026, .026, 'holz', quer=(0, 1, 0), ecken=4); band([(.05 * cos(c), 1.60, .05 * sin(c)), (.72 * cos(c), 2.235, .72 * sin(c))], .018, .018, 'holz', quer=(0, 1, 0), ecken=4)
    um(teile[:], lambda x, y, z: (x + .035 * y * y / 6, y, z + .04 * y * y / 6))
def saeule():
    rund([(0, .86), (.05, .87), (.17, .86), (.22, .80), (.28, .755), (.34, .74), (.35, .60)], 'grab', 20, kante=(2,)); farbe(rund([(.32, .700), (2.76, .700)], 'zeitung', 24), .80, .74, .62); arten = ['zirkus', 'tanz', 'konzert', 'variete', 'kaffee', 'licht', 'messe', 'ball', 'theater']; alt = None
    for reihe in range(4):
        for k in range(7):
            s = arten[(k * 4 + reihe * 5) % 9] if (k + reihe * 3) % 8 != 5 else w_.choice(('zettel', 'zeitung')); b = w_.uniform(.54, .63); h = b * (1.25 if s in ('zettel', 'zeitung') and reihe in (1, 2) else 1.); m = (k + .5 * (reihe % 2) + w_.uniform(-.05, .05)) * tau / 7; y0 = .64 + .585 * reihe + w_.uniform(-.03, .03); y0 = min(max(y0, .345 + h / 2), 2.745 - h / 2); g = w_.uniform(-.025, .025); q = .704 + .003 * ((k + reihe) % 3) + .001 * reihe; n = 5; p = []; u = []
            for i in range(n + 1): t = i / n - .5; p += [(q * sin(m + t * b / q), y0 + v * h / 2 + t * b * g * 2, q * cos(m + t * b / q)) for v in (-1, 1)]
            farbe(netz(p, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], s, uv=[[(.01 + .98 * i / n, .01), (.01 + .98 * (i + 1) / n, .01), (.01 + .98 * (i + 1) / n, .99), (.01 + .98 * i / n, .99)] for i in range(n)]), w_.uniform(.86, 1.05)); nach_aussen(teile[-1])
    rund([(2.70, .72), (2.72, .80), (2.78, .87), (2.84, .88), (2.88, .84), (2.90, .78), (3.04, .73), (3.22, .60), (3.40, .40), (3.52, .20), (3.56, .13), (3.60, .14), (3.64, .13), (3.68, .05), (3.74, .045), (3.78, .10), (3.86, .125), (3.94, .10), (4.0, .001)], 'zinkdach', 20, kante=(3, 11))
def nach_aussen(o):   # offene Flächen zeigen von der Achse weg
    m = o.data; m.update(); s = sum(g.normal.x * g.center.x + g.normal.y * g.center.y for g in m.polygons)
    if s < 0: b = bmesh.new(); b.from_mesh(m); bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(m); b.free()
def markise():   # Breite 1, eigener Stoff mit shader/markise.gdshader: Streifen, Bögen am Saum und die Dicke der Arme rechnet er aus der echten Breite
    X = [-.5 + c / 24 for c in range(25)]; z_ = [(.05, .02, 0, 0), (-.075, .36, .33, 0), (-.215, .70, .70, 0), (-.36, 1.04, 1.07, 0), (-.50, 1.35, 1.40, 0), (-.62, 1.365, 1.52, .5), (-.745, 1.355, 1.645, 1.)]
    p = [(x, y, z) for y, z, _, _ in z_ for x in X]; C = 25; f = [(r * C + c, (r + 1) * C + c, (r + 1) * C + c + 1, r * C + c + 1) for r in range(6) for c in range(24)]; o = netz(p, f, 'tuch', uv=[[(X[c_] * .8, z_[r_][2] * .8) for r_, c_ in ((r, c), (r + 1, c), (r + 1, c + 1), (r, c + 1))] for r in range(6) for c in range(24)])
    for d, l in zip(o.data.uv_layers['art'].data, o.data.loops): y = o.data.vertices[l.vertex_index].co.z; d.uv[1] = max(0, min(1, (-.50 - y) / .245))
    vor = len(teile); band([(-.5, .045, .045), (.5, .045, .045)], .07, .07, 'metall', quer=(0, 1, 0), ecken=6); band([(-.5, -.525, 1.335), (.5, -.525, 1.335)], .04, .04, 'metall', quer=(0, 1, 0), ecken=5)
    for s in (-1, 1): x = s * .5 - s * .05; band([(x, -.78, .03), (x, -.62, .60), (x, -.53, 1.33)], .035, .035, 'metall', fase=.004); band([(x, -.98, .035), (x, .06, .035)], .05, .03, 'metall', fase=.004); band([(x, -.90 + .0 * t, .05) if t == 0 else (x, -.90 + .20 * t + .06 * sin(t * pi), .05 + .42 * t) for t in (0, .25, .5, .75, 1)], .022, .022, 'metall', ecken=4); band([Vector((x, -.80, .17)) + Vector((0, sin(q), cos(q))) * (.075 - .009 * q) for q in (k * .7 for k in range(9))], .018, .018, 'metall', ecken=4)
def aushang():
    for i in range(5): farbe(kasten((-.40 + .16 * i, -.243 + .16 * i), (-.43, .43), (.005, .045), 'bretter', .005), w_.uniform(.78, .95))
    beide(lambda s: band([(s * .405, -.47, .055), (s * .405, .50, .055)], .075, .10, 'holz', fase=.012)); [band([(-.45, y, .06), (.45, y, .06)], .11, .07, 'holz', quer=(0, 0, 1), fase=.012) for y in (-.42, .44)]
    for x, y, b, g, s in ((-.19, .20, .29, 3, 'zettel'), (.17, .19, .30, -3, 'theater'), (-.20, -.17, .30, -4, 'zeitung'), (.12, -.20, .27, 5, 'konzert'), (.27, .0, .15, -8, 'zettel')): z = .052 + .004 * w_.random(); bild((x, y, z), b, b * (1.2 if s[0] == 'z' else 1), s, grad=g); niet((x, y + b * (.52 if s[0] == 'z' else .44), z), .011, 'z')
    farbe(netz([(-.50, .68, .0), (.50, .68, .0), (.50, .52, .27), (-.50, .52, .27), (-.50, .635, .0), (.50, .635, .0), (.50, .475, .26), (-.50, .475, .26)], [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], 'schindel', uv=[[(0, .32), (1, .32), (1, 0), (0, 0)], [(0, 0), (0, .3), (1, .3), (1, 0)], [(0, .04), (1, .04), (1, 0), (0, 0)], [(0, 0), (.3, 0), (.3, .04), (0, .04)], [(0, 0), (0, .04), (.3, .04), (.3, 0)]]), 1.1); beide(lambda s: band([(s * .43, .40, .06), (s * .43, .50, .20)], .05, .045, 'holz', fase=.007)); band([(-.51, .69, .02), (.51, .69, .02)], .07, .05, 'holz', quer=(0, 0, 1), fase=.012)
def schild(unten, hinten=False):
    if unten: band([(0, 0, -.06), (.01, .9, -.06), (0, 1.80, -.06)], .10, .08, 'holz', fase=.014)
    else: beide(lambda s: band([(s * .43, 0, -.01), (s * .42, .9, -.015), (s * .42, 1.78, -.01)], .07, .06, 'holz', fase=.010))
    h = .56 if unten else .50; [kasten((-.57, .57), (1.42 - h / 2 + i * h / 3 + .003, 1.42 - h / 2 + (i + 1) * h / 3 - .003), (.022, .055), 'bretter', .006) for i in range(3)]; bild((0, 1.42, .064), 1.12, h - .02, 'schild', (.01, .01, .99, .49) if unten else (.01, .51, .99, .99)); [niet((x, y, .064), .014, 'z') for x in ((0,) if unten else (-.42, .42)) for y in (1.42 - h * .42, 1.42 + h * .42)]
def schranke():
    WEISS, RT = (.98, .93, .84), (.62, .06, .035)
    for s in (-1, 1): [band([(s * (.95 + .02 * q), 0, q * .34), (s * .95, 1.12, q * .035)], .075, .06, 'holz', fase=.009) for q in (-1, 1)]; band([(s * .95, .38, -.24), (s * .95, .38, .24)], .05, .045, 'holz', fase=.007)
    for y in (.62, 1.02):
        for i in range(6): a = -1.05 + .35 * i; o = netz([(x + d * (.05 if 0 < x + 1.05 < 2.0 else 0), y + yy, z) for z in (.050, .092) for x, yy, d in ((a, -.10, -1), (a + .35, -.10, -1), (a + .35, .10, 1), (a, .10, 1))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], 'email'); farbe(o, *(WEISS if (i + (y > .8)) % 2 else RT))
        [niet((s * .95, y, .092), .016, 'z') for s in (-1, 1)]
    c = (.62, 0, .05); [farbe(rund(p, 'email', 9, c, k), .50, .05, .03) for p, k in (([(1.115, .085), (1.13, .095), (1.17, .09), (1.19, .060)], (1,)), ([(1.355, .055), (1.365, .092), (1.38, .085), (1.42, .045), (1.45, .03), (1.46, .001)], (1,)))]; [band([(c[0] + .082 * cos(a), 1.17, c[2] + .082 * sin(a)), (c[0] + .090 * cos(a), 1.27, c[2] + .090 * sin(a)), (c[0] + .080 * cos(a), 1.37, c[2] + .080 * sin(a))], .010, .010, 'metall') for a in (.4, 1.97, 3.54, 5.11)]; band(bogen((c[0], 1.42, c[2]), (.075, .10), 0, 180, 8), .009, .009, 'metall')
# ---------- Gärten und Hinterhöfe
def leine():   # Breite 1, wird auf etwa sieben Meter gestreckt
    L = 7.; sag = lambda x: -.24 * (1 - (2 * x / L) ** 2); band([(-L / 2 + L * i / 14, sag(-L / 2 + L * i / 14), 0) for i in range(15)], .016, .016, 'sack', ecken=4, krumm=0)
    def haengt(x0, b, h, stoff, c, n=7, m=5): tuch([[(x0 + b * i / n, sag(x0 + b * i / n) - h * r / m, .035 * sin(i * 1.7 + x0) * r / m + .02 * sin(i * .9)) for i in range(n + 1)] for r in range(m + 1)], stoff, .010, lambda r, i: c); [kasten((x - .010, x + .010), (sag(x) - .055, sag(x) + .035), (-.020, .022), 'holz', 0) for x in (x0 + .06, x0 + b - .06)]
    haengt(-2.75, .95, .85, 'leinen', (1, .98, .93)); haengt(.75, .75, .62, 'karo', (1, 1, 1)); haengt(1.72, 1.15, .92, 'decke', (1, 1, 1))
    def kleid(x0, rand, stoff, c): o = farbe(platte([(x0 + x, y) for x, y in rand], 0, .022, stoff, 0), *c); um(o, lambda x, y, z: (x, y + sag(x0) - .01, z + .03 * sin(x * 7) * min(1, -y))); [kasten((x0 + x - .010, x0 + x + .010), (sag(x0) - .055, sag(x0) + .035), (-.022, .024), 'holz', 0) for x in (-.13, .13)]
    kleid(-1.28, [(-.17, 0), (-.07, -.05), (.07, -.05), (.17, 0), (.42, -.22), (.33, -.36), (.21, -.27), (.24, -.76), (0, -.79), (-.24, -.76), (-.21, -.27), (-.33, -.36), (-.42, -.22)], 'leinen', (.62, .74, .90)); kleid(.18, [(-.22, 0), (.22, 0), (.25, -.45), (.24, -.98), (.05, -.99), (0, -.36), (-.05, -.99), (-.24, -.98), (-.25, -.45)], 'tuch', (.10, .13, .19))
    um(teile[:], lambda x, y, z: (x / L, y, z))
def waeschepfahl():
    band([(0, -.3, 0), (.01, 1., 0), (0, 2.13, 0)], lambda t: .115 - .02 * t, lambda t: .115 - .02 * t, 'holz', fase=.016); band([(0, 2.00, -.47), (0, 2.05, 0), (0, 2.0, .47)], .08, .085, 'holz', fase=.012); [band([(0, 1.62, s * .04), (0, 1.97, s * .34)], .05, .05, 'holz') for s in (-1, 1)]
def wetterfahne():
    G = (1.25, 1.12, .9); band([(0, -.3, 0), (0, .60, 0)], .042, .042, 'metall', ecken=6); farbe(blob((0, .26, 0), .062, 'messing', 9), *G); farbe(blob((0, .52, 0), .04, 'messing', 8), *G); band([(-.24, .42, 0), (.22, .42, 0)], .022, .022, 'metall'); farbe(platte([(-.24, .47), (-.24, .37), (-.36, .42)], 0, .025, 'messing', .005), *G); farbe(platte([(.18, .42), (.24, .47), (.34, .47), (.29, .42), (.34, .37), (.24, .37)], 0, .02, 'messing', .004), *G)
    for s in (-1, 1): band([Vector((s * .03, .20, 0)) + Vector((s * (.10 - .10 * cos(q) * (1 - q / 9)), .10 + .075 * sin(q) * (1 - q / 9) - .06, 0)) for q in (k * .62 for k in range(9))], .014, .014, 'metall', quer=(0, 0, 1))
    farbe(blob((.0, .70, 0), (.135, .105, .062), 'messing', 10, 6), *G); farbe(band([(-.05, .72, 0), (-.105, .82, 0), (-.115, .90, 0)], lambda t: .15 - .07 * t, lambda t: .10 - .045 * t, 'messing', quer=(1, 0, 0), ecken=8), *G); farbe(blob((-.122, .925, 0), (.046, .040, .032), 'messing', 8), *G); farbe(platte([(-.155, .935), (-.155, .905), (-.205, .912)], 0, .018, 'messing', .003), 1.1, .8, .4)
    farbe(platte([(-.165, .95), (-.07, .945), (-.06, .985), (-.085, .97), (-.095, 1.005), (-.115, .975), (-.13, 1.015), (-.145, .975), (-.165, .995)], 0, .016, 'messing', .003), 1.3, .55, .3); farbe(platte([(-.155, .90), (-.125, .90), (-.128, .855), (-.148, .855)], 0, .018, 'messing', .003), 1.3, .55, .3)
    for i, (h, w) in enumerate(((.20, .10), (.255, .155), (.29, .215), (.26, .27), (.19, .29))): farbe(band([(.06, .72, 0), (.10 + w * .25, .74 + h * .75, 0), (.10 + w * .62, .74 + h, 0), (.10 + w, .74 + h * .72, 0), (.11 + w * 1.02, .74 + h * .35, 0)], .022, lambda t: .055 * (1 - .55 * t), 'messing', quer=(0, 0, 1), ecken=6), *G)
    [farbe(band([(x, .62, z), (x - .01, .54, z)], .016, .016, 'messing'), *G) for x, z in ((-.02, .02), (.03, -.02))]
def laube(wand_, rahmen, tuer_, holz='holz'):
    b, t, h, f = 1.3, 1.1, 2.0, 2.75; w = lambda p, hin: wand(p, 'bretter', hin, wand_); R_ = lambda o: farbe(o, *rahmen)
    w([(-b, -.5, t), (b, -.5, t), (b, h, t), (-b, h, t)], (0, 0, 1)); w([(-b, -.5, -t), (b, -.5, -t), (b, h, -t), (-b, h, -t)], (0, 0, -1)); beide(lambda s: w([(s * b, -.5, -t), (s * b, -.5, t), (s * b, h, t), (s * b, f, 0), (s * b, h, -t)], (s, 0, 0)))
    for x in (-b, b):
        for z in (-t, t): R_(band([(x, -.5, z), (x + w_.uniform(-.01, .01), h + .02, z)], .14, .14, holz, fase=.014))
    for s in (-1, 1): R_(band([(-b - .05, h - .04, s * t), (b + .05, h - .04, s * t)], .12, .13, holz, quer=(0, 0, 1), fase=.010)); farbe(band([(-b, .06, s * (t + .015)), (b, .06, s * (t + .015))], .06, .16, 'grab', quer=(0, 0, 1), fase=.012), .8); R_(band([(s * (b + .02), 1.98, -t), (s * (b + .02), 1.98, t)], .05, .10, holz, fase=.008)); farbe(band([(s * (b + .015), .06, -t), (s * (b + .015), .06, t)], .06, .16, 'grab', fase=.012), .8)
    e = .26; g = (f - h) / t; l = math.hypot(t + e, (t + e) * g)
    for s in (-1, 1):
        n = 6; X = [-b - e + (2 * b + 2 * e) * i / n for i in range(n + 1)]; tuch([[(x, f + .06 - g * d - .05 * sin(pi * d / (t + e)) * (.4 + .6 * abs(sin(x * 1.3 + s))), s * d) for x in X[::s]] for d in ((t + e) * k / 3 for k in range(4))], 'schindel', .055, lambda r, c: (1., .97, .92), uv=lambda r, c: (X[::s][c] * s, -l * r / 3))
        for i in range(11): x = -b - e + .13 + i * .286; farbe(band([(x + w_.uniform(-.02, .02), f + .10 - g * (t + e) + .16 * g, s * (t + e - .16)), (x, f + .075 - g * (t + e) - .03 * w_.random(), s * (t + e + .035))], w_.uniform(.21, .27), .028, 'holz'), .58, .52, .50)
        beide(lambda q: R_(band([(q * (b + e + .01), f + .03 - g * (t + e), s * (t + e)), (q * (b + e + .01), f + .04, 0)], .035, .13, holz, fase=.008)))
    farbe(band([(-b - e - .03, f + .085, 0), (0, f + .06, 0), (b + e + .03, f + .085, 0)], .20, .06, 'holz', quer=(0, 0, 1), fase=.016), .62, .56, .52)
    wand([(-.94, 0, t + .035), (-.16, 0, t + .035), (-.16, 1.80, t + .035), (-.94, 1.80, t + .035)], 'bretter', (0, 0, 1), tuer_); [R_(band(p, .10, .07, holz, quer=q, fase=.010)) for p, q in (([(-.98, 0, t + .03), (-.98, 1.88, t + .03)], (1, 0, 0)), ([(-.12, 0, t + .03), (-.12, 1.88, t + .03)], (1, 0, 0)), ([(-1.05, 1.86, t + .035), (-.05, 1.86, t + .035)], (0, 1, 0)))]; band([(-.55, .03, t + .02), (-.55, .03, t + .24)], .90, .09, 'grab', fase=.016)
    [band([(-.92, y, t + .045), (-.35, y, t + .045)], .055, .016, 'metall', quer=(0, 1, 0)) for y in (.40, 1.45)]; blob((-.24, .92, t + .07), .028, 'metall', 6, 4)
    bild((.60, 1.25, t + .012), .72, .62, 'glas'); [R_(band(p, d, .06, holz, quer=q, fase=.008)) for p, d, q in (([(.21, .90, t + .025), (.21, 1.60, t + .025)], .08, (1, 0, 0)), ([(.99, .90, t + .025), (.99, 1.60, t + .025)], .08, (1, 0, 0)), ([(.60, .92, t + .02), (.60, 1.58, t + .02)], .045, (1, 0, 0)), ([(.15, 1.60, t + .03), (1.05, 1.60, t + .03)], .10, (0, 1, 0)), ([(.22, 1.26, t + .02), (.98, 1.26, t + .02)], .04, (0, 1, 0)))]; R_(band([(.12, .90, t + .07), (1.08, .90, t + .07)], .16, .05, holz, quer=(0, 0, 1), fase=.010))
def kompost():
    for sx in (-1, 1):
        for sz in (-1, 1): band([(sx * .57, 0, sz * .52), (sx * (.57 + w_.uniform(-.02, .02)), w_.uniform(.88, .97), sz * .52)], .10, .10, 'holz', fase=.012)
    for i in range(3):
        y = .17 + .27 * i; c = lambda: w_.uniform(.85, 1.1); q = lambda: w_.uniform(-.015, .015)
        for s in (-1, 1): farbe(band([(-.64 + q(), y + q(), s * .585), (.64 + q(), y + q(), s * .585)], .035, .225, 'bretter', quer=(0, 0, 1)), c()); farbe(band([(s * .635, y + q(), -.55), (s * .635, y + q(), .55)], .035, .225, 'bretter'), c())
    farbe(um(rund([(.40, .72), (.62, .68), (.74, .50), (.83, .26), (.86, .001)], 'laub', 10), lambda x, y, z: (max(-.55, min(.55, x)), y + .02 * sin(9 * x + 7 * z), max(-.50, min(.50, z)))), .62, .60, .55)
def blatt(p, r, n):   # ein Ahornblatt
    a0 = w_.uniform(0, tau); q = Vector(n).normalized(); a = q.orthogonal().normalized(); b = q.cross(a); e = [(cos(a0 + tau * k / 10) * (r if k % 2 == 0 else r * .52), sin(a0 + tau * k / 10) * (r if k % 2 == 0 else r * .52)) for k in range(10)]; u = w_.choice(((.22, .20), (.55, .42), (.72, .75), (.30, .68))); farbe(flach([Vector(p) + a * x + b * y for x, y in e], 'laub', [(u[0] + x * .6, u[1] + y * .6) for x, y in e], n), w_.uniform(.9, 1.3))
def laubhaufen():
    ph = w_.uniform(0, 6); um(rund([(-.02, .52), (.05, .47), (.12, .36), (.19, .22), (.23, .10), (.24, .001)], 'laub', 14), lambda x, y, z: (x * (1 + .12 * sin(3 * math.atan2(z, x) + ph)) + .05, y * (1 + .18 * sin(9 * x + 7 * z)), z * (1 + .10 * sin(2 * math.atan2(z, x))) + .02))
    for _ in range(34): a = w_.uniform(0, tau); r = w_.uniform(.12, .68); y = max(.014, .245 - .45 * r) + .015; blatt((r * cos(a) + .05, y, r * sin(a)), w_.uniform(.045, .065), (cos(a) * .5 * (r < .5) + w_.uniform(-.25, .25), 1, sin(a) * .5 * (r < .5) + w_.uniform(-.25, .25)))
def prellstein(): farbe(rund([(-.02, .19), (.05, .195), (.10, .175), (.44, .135), (.54, .11), (.60, .065), (.62, .001)], 'grab', 9, kante=(1, 4)), 1.05, 1., .94); rund([(.29, .150), (.30, .170), (.36, .163), (.37, .142)], 'metall', 9, kante=(1, 2))
def steinhaufen():
    farbe(um(rund([(-.05, 1.0), (.10, .86), (.28, .52), (.40, .24), (.43, .001)], 'grab', 12), lambda x, y, z: (x, y, z * .75)), .42, .38, .34)
    for i in range(46):
        r = (i / 46) ** .5; a = i * 2.4; y = max(.05, .43 * (1 - r ** 1.4)); g = w_.uniform(.085, .115); o = kasten((-g, g), (-g * .8, g * .8), (-g, g), 'grab', .026, .018); drehen(o, w_.uniform(0, 90)); drehen(o, w_.uniform(-24, 24), achse='x'); drehen(o, w_.uniform(-24, 24), achse='z'); schieben(o, .98 * r * cos(a), y, .72 * r * sin(a)); q = w_.uniform(.62, 1.05); farbe(o, q, q * w_.uniform(.88, .98), q * w_.uniform(.80, .95))
def kellerluke():
    c = (1.02, .97, .90); farbe(kasten((-.66, .66), (-.02, .125), (.66, .82), 'grab', .022), *c); beide(lambda s: farbe(kasten((s * .53, s * .67), (-.02, .13), (0, .70), 'grab', .020), *c)); GR = (.52, 1.40, 1.05); y = lambda z: .375 - .30 * z
    for s in (-1, 1):
        farbe(netz([(s * .57, .10, .01), (s * .57, .10, .72), (s * .57, y(.72) - .03, .72), (s * .57, y(.01) - .03, .01), (s * .53, .10, .01), (s * .53, .10, .72), (s * .53, y(.72) - .03, .72), (s * .53, y(.01) - .03, .01)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'bretter'), *GR)
        for i in range(3): x = s * (.105 + .19 * i); farbe(band([(x, y(.01), .01), (x, y(.79), .79)], .182, .035, 'bretter', quer=(1, 0, 0), fase=.006), *(v * w_.uniform(.9, 1.1) for v in GR))
        [band([(s * .04, y(z) + .024, z), (s * .57, y(z) + .024, z)], .055, .014, 'metall', quer=(0, -.30, 1)) for z in (.16, .62)]; o = reif((0, 0, 0), .045, .013, 'metall', 9, 4, hoch=(0, 0, 1)); drehen(o, 16.7, achse='x'); schieben(o, s * .12, y(.45) + .035, .45)
# ---------- Friedhof
def grab(b, t, y0, y1, f=.03, c=1.): return farbe(kasten((-b / 2, b / 2), (y0, y1), (-t / 2, t / 2), 'grab', f, .008), c)
def grab_stele():
    grab(.82, .48, -.07, .15); grab(.70, .36, .13, .27); e = [(-.28, .25), (.28, .25), (.29, 1.02)] + [(.29 * cos(a), 1.02 + .29 * sin(a)) for a in (pi * k / 10 for k in range(1, 10))] + [(-.29, 1.02)]; platte(e, 0, .19, 'grab', .020); [band([(s * .315, .27, .0), (s * .315, 1.0, .0)], .085, .22, 'grab', fase=.016) for s in (-1, 1)]; band([(.325 * cos(a), 1.0 + .325 * sin(a), 0) for a in (pi * k / 12 for k in range(13))], .26, .075, 'grab', quer=(0, 0, 1), fase=.014)
    bild((0, .74, .098), .48, .30, 'tafel', (.03, .03, .97, .47)); [reif((0, 1.06, .095), r, .018, 'grab', 12, 5) for r in (.125,)]; beide(lambda s: [farbe(blob((s * .035 * k, 1.03 + .03 * k, .10), (.028, .014, .008), 'grab', 6, 3), .75) for k in (0, 1, 2)]); band([(0, .97, .10), (0, 1.13, .10)], .012, .012, 'grab')
def grab_kreuz():
    grab(.62, .46, -.08, .18); grab(.50, .36, .16, .38); grab(.38, .28, .36, .50, .025, 1.05); E = 'gusseisen'; band([(0, .48, 0), (0, 1.60, 0)], .070, .055, E, fase=.012); band([(-.27, 1.26, 0), (.27, 1.26, 0)], .070, .055, E, quer=(0, 1, 0), fase=.012); reif((0, 1.26, 0), .155, .030, E, 16, 5)
    for x, y, dx, dy in ((-.27, 1.26, -1, 0), (.27, 1.26, 1, 0), (0, 1.60, 0, 1)): [blob((x + dx * .025 + a * dy * .045 + dx * .02 * (a == 0), y + dy * .025 + a * dx * .045 + dy * .02 * (a == 0), 0), .036, E, 7, 4) for a in (-1, 0, 1)]
    beide(lambda s: band([Vector((s * .035, .52, 0)) + Vector((s * (.085 - .085 * cos(q) * (1 - q / 9)), .085 + .07 * sin(q) * (1 - q / 9), 0)) for q in (k * .62 for k in range(10))], .022, .022, E, quer=(0, 0, 1))); blob((0, 1.26, .03), (.05, .05, .02), 'messing', 8, 4)
def grab_saeule():
    grab(.88, .88, -.08, .16); grab(.74, .74, .14, .46); grab(.84, .84, .44, .54, .025); rund([(.52, .30), (.58, .31), (.62, .27), (.66, .235), (.72, .22), (1.44, .19), (1.48, .22), (1.52, .21), (1.56, .27), (1.63, .28), (1.64, .001)], 'grab', 14, kante=(7, 9)); rund([(1.62, .15), (1.67, .15), (1.70, .08), (1.76, .065), (1.80, .12), (1.90, .215), (2.02, .235), (2.10, .20), (2.12, .245), (2.17, .25), (2.18, .21), (2.12, .17), (2.05, .001)], 'grab', 14, kante=(8, 9))
def grab_platte():
    o = ab(lambda: (grab(.96, 1.90, -.06, .18), grab(.82, 1.74, .16, .30, .03, 1.05))); um(o, lambda x, y, z: (x, y + (.05 * (-z) if y > .1 else 0), z)); flach([(-.34, .318, .42), (.34, .318, .42), (.34, .340, -.16), (-.34, .340, -.16)], 'tafel', [(.03, .03), (.97, .03), (.97, .47), (.03, .47)], (0, 1, 0)); [band([(x, .322, z0), (x, .322 + (z0 - z1) * .045, z1)], .06, .022, 'grab', fase=.005) for x, z0, z1 in ((0, .84, .52),)]; band([(-.10, .330, .73), (.10, .330, .73)], .06, .022, 'grab', quer=(0, 0, 1), fase=.005)
# ---------- Stuben. x -Mitte, z = 0 an der Wand
N, M = 'nussholz', 'messing'
def bein(x, z, h, r=.04, y0=0., c=1.): farbe(rund([(y0, r * .55), (y0 + h * .06, r * .85), (y0 + h * .14, r * .6), (y0 + h * .22, r * 1.05), (y0 + h * .5, r * .95), (y0 + h * .66, r * .62), (y0 + h * .72, r * 1.05), (y0 + h * .78, r * .9), (y0 + h, r)], N, 8, (x, 0, z)), c)
def bett():
    e = [(-.45, .30)] + [(-.45 + .9 * k / 12, .86 + .20 * sin(pi * k / 12) ** .8) for k in range(13)] + [(.45, .30)]; platte(e, .035, .045, N, .010); band([(-.45 + .9 * k / 12, .875 + .20 * sin(pi * k / 12) ** .8, .035) for k in range(13)], .08, .05, N, quer=(0, 0, 1), fase=.012)
    e = [(-.45, .20)] + [(-.45 + .9 * k / 8, .60 + .08 * sin(pi * k / 8)) for k in range(9)] + [(.45, .20)]; platte(e, 2.02, .045, N, .010); band([(-.45 + .9 * k / 8, .61 + .08 * sin(pi * k / 8), 2.02) for k in range(9)], .08, .05, N, quer=(0, 0, 1), fase=.012)
    for s in (-1, 1):
        for z, h in ((.035, 1.03), (2.02, .72)): band([(s * .46, 0, z), (s * .46, h, z)], .085, .075, N, fase=.012); blob((s * .46, h + .04, z), .046, N, 8, 5)
        band([(s * .465, .32, .06), (s * .465, .32, 2.0)], .05, .20, N, fase=.010)
    farbe(kasten((-.43, .43), (.36, .52), (.07, 1.98), 'leinen', .04, 0), .92, .89, .82)
    X = [-.49 + .98 * k / 10 for k in range(11)]; hoch = lambda x, z: .66 + .045 * sin(z * 7 + 1) * sin(x * 8 + 2) - .28 * max(0, abs(x) - .36) ** 1 * 5 * .35 - .20 * max(0, abs(x) - .44) * 5; Z = [.52, .60, .78, .98, 1.18, 1.38, 1.58, 1.78, 1.94, 1.985]
    tuch([[(x * (1.0 if 0 < r < 9 else .96), max(.40, hoch(x, z) - (.12 if r in (0, 9) else 0)), z) for x in X[::-1]] for r, z in enumerate(Z)], 'decke', .05, lambda r, c: (1., .97, .90)); tuch([[(x * 1.04, max(.33, hoch(x, z) + .020 - (.05 if abs(x) > .45 else 0)), z) for x in X[::-1]] for z in (1.32, 1.42, 1.54, 1.66, 1.78)], 'karo', .014, lambda r, c: (1., 1., 1.))
    k = blob((0, 0, 0), (.37, .085, .21), 'leinen', 14, 8); um(k, lambda x, y, z: (x * (1 + .12 * abs(z) / .21), y * (1 - .5 * (abs(x) / .37) ** 4) + .01 * sin(x * 22), z * (1 + .10 * (abs(x) / .37) ** 2))); drehen(k, 20, achse='x'); schieben(k, 0, .64, .31); farbe(k, 1., .97, .90)
def tuchkissen(b, h, t_, stoff, n=8):   # Kissen: zwei gewölbte Seiten, die sich am Rand treffen
    q = [-1 + 2 * k / n for k in range(n + 1)]; w = lambda a, c: (max(0, 1 - a ** 4) * max(0, 1 - c ** 4)) ** .5; e = lambda a, c: 1 - .05 * (1 - a * a) * abs(c) ** 3; p = [(a * b / 2 * e(c, a), s * h / 2 * w(a, c), c * t_ / 2 * e(a, c)) for s in (1, -1) for a in q for c in q]; i = lambda s, a, c: s * (n + 1) ** 2 + a * (n + 1) + c
    f = [(i(s, a, c), i(s, a + 1, c), i(s, a + 1, c + 1), i(s, a, c + 1)) for s in (0, 1) for a in range(n) for c in range(n)]; return netz(p, f, stoff, uv=[[(p[k][0], p[k][2]) for k in g] for g in f], krumm=.002)
def sofa():
    SA = 'samt'; e = [(-.80, .36)] + [(-.80 + 1.6 * k / 14, .74 + .20 * sin(pi * k / 14) ** .7) for k in range(15)] + [(.80, .36)]; platte(e, .13, .10, SA, .03); band([(-.84, .40, .12), (-.86, .62, .12)] + [(-.82 + 1.64 * k / 14, .77 + .21 * sin(pi * k / 14) ** .7, .12) for k in range(15)] + [(.86, .62, .12), (.84, .40, .12)], .13, .055, N, quer=(0, 0, 1), fase=.016)
    for i, z in enumerate((.70, .56)):
        for x in [(-.52 + .26 * k + (.13 if i else 0)) for k in range(5 - i)]: farbe(blob((x, z + .06 * cos(x * 1.7), .182), (.020, .020, .012), SA, 6, 3), .7)
    polster = lambda b, h, t_, stoff: tuchkissen(b, h, t_, stoff); [schieben(polster(.745, .19, .64, SA), s * .378, .41, .47) for s in (-1, 1)]
    kasten((-.77, .77), (.24, .38), (.12, .77), SA, .03); band([(-.80, .245, .775)] + [(-.80 + 1.6 * k / 12, .235 - .03 * abs(sin(pi * k / 4)), .775) for k in range(1, 12)] + [(.80, .245, .775)], .05, .07, N, quer=(0, 0, 1), fase=.012); beide(lambda s: band([(s * .81, .24, .12), (s * .81, .24, .76)], .05, .07, N, fase=.012))
    for s in (-1, 1): dreh([(.10, .001), (.10, .085), (.14, .105), (.72, .105), (.76, .085), (.765, .001)], (0, 0, 0), SA, 12, 'x', offen=True); um(teile[-1:], lambda x, y, z: (s * .82 + z * .8, .58 + y * .85, x)); kasten((s * .765, s * .875), (.25, .60), (.13, .74), SA, .03); band([(s * .82 + .085 * cos(q) * (1 - q / 14), .585 + .085 * sin(q) * (1 - q / 14), .775) for q in (k * .7 for k in range(9))], .03, .03, N, quer=(0, 0, 1), ecken=5); band([(s * .84, .26, .775), (s * .86, .42, .775), (s * .90, .56, .775)], .05, .045, N, quer=(1, 0, 0), fase=.010)
    [bein(x, z, .24, .040) for x in (-.78, .78) for z in (.13, .72)]; k = tuchkissen(.36, .17, .36, 'karo'); drehen(k, 12); drehen(k, 66, achse='x'); drehen(k, 8, achse='z'); schieben(k, -.50, .65, .31)
def herd():
    E = 'gusseisen'; kasten((-.46, .46), (.16, .76), (.03, .62), E, .014); kasten((-.50, .50), (.75, .81), (0, .67), E, .014); kasten((-.49, .49), (.13, .19), (.01, .65), E, .012); [band([(x, .16, z), (x + .02 * (1 if x > 0 else -1), .07, z + .02 * (1 if z > .3 else -1)), (x + .05 * (1 if x > 0 else -1), 0, z + .03 * (1 if z > .3 else -1))], .075, .065, E, fase=.012) for x in (-.40, .40) for z in (.08, .56)]
    for x0, x1, y0, y1 in ((-.02, .42, .28, .70), (-.42, -.08, .46, .70), (-.42, -.08, .24, .42)): kasten((x0, x1), (y0, y1), (.61, .645), E, .012); [band([(x0 + .02, y, .645), (x1 - .02, y, .645)], .016, .014, E, quer=(0, 1, 0)) for y in (y0 + .03, y1 - .03)]; [kasten((x1 - .015, x1 + .01), (y - .03, y + .03), (.63, .662), 'metall', .004) for y in (y0 + .08, y1 - .08)]
    kasten((.10, .30), (.46, .54), (.642, .654), M, .006); [band([(x - .06, y, .675), (x + .06, y, .675)], .022, .022, M, quer=(0, 1, 0), ecken=6) for x, y in ((.07, .62), (-.32, .60), (-.25, .33))]; band([(-.53, .725, .725), (.53, .725, .725)], .030, .030, M, quer=(0, 1, 0), ecken=8); [(blob((x * 1.12, .725, .725), .026, M, 8, 4), band([(x, .725, .64), (x, .725, .725)], .020, .020, M, ecken=5)) for x in (-.46, .46)]; [reif((x, .812, z), r, .012, E, 14, 4, hoch=(0, 0, 1)) for x, z, r in ((-.22, .36, .13), (-.22, .36, .07), (.14, .40, .11))]
    rund([(.80, .10), (.83, .095), (.85, .075), (1.30, .072), (1.31, .082), (1.35, .082), (1.36, .070), (1.74, .068), (1.75, .078), (1.79, .078), (1.80, .066), (2.0, .066)], E, 11, (.32, 0, .16), (4, 5)); kasten((.24, .40), (1.88, 2.02), (-.04, .20), E, .02)
    farbe(rund([(.815, .110), (.83, .128), (.95, .130), (.965, .138), (.975, .136), (.985, .12), (1.01, .06), (1.02, .02), (1.03, .028), (1.05, .024), (1.055, .001)], 'email', 14, (-.22, 0, .34), (3,)), 1., .97, .90); beide(lambda s: band([(-.22 + s * .128, .92, .31), (-.22 + s * .165, .925, .325), (-.22 + s * .165, .925, .355), (-.22 + s * .128, .92, .37)], .016, .016, 'metall', quer=(0, 1, 0)))
def schrank():
    kasten((-.58, .58), (.12, 1.86), (.02, .56), N, .012); kasten((-.62, .62), (.08, .18), (.0, .60), N, .018); [blob((x, .045, z), (.065, .048, .065), N, 9, 4) for x in (-.52, .52) for z in (.08, .53)]; farbe(kasten((-.55, .55), (.20, 1.80), (.55, .566), N, 0), .5)
    e = [(-.64, 1.80), (.64, 1.80), (.64, 1.88)] + [(.64 - 1.28 * k / 14, 1.88 + .12 * max(0, sin(pi * (k - 2) / 10) if 2 <= k <= 12 else 0)) for k in range(1, 14)] + [(-.64, 1.88)]; platte(e, .30, .60, N, .016); band([(.66 - 1.32 * k / 14, 1.895 + .12 * max(0, sin(pi * (k - 2) / 10) if 2 <= k <= 12 else 0), .585) for k in range(15)], .07, .055, N, quer=(0, 0, 1), fase=.016)
    for s in (-1, 1):
        kasten((s * .012, s * .535), (.22, 1.77), (.565, .590), N, .008)
        for y0, y1 in ((.32, .86), (.98, 1.66)): e = [(s * .10, y0), (s * .45, y0), (s * .45, y1 - .07)] + [(s * (.45 - .35 * k / 6), y1 - .07 + .07 * sin(pi * k / 12)) for k in range(1, 7)]; platte(e, .594, .022, N, .012); farbe(teile[-1], 1.12); band([Vector((x, y, .592)) for x, y in e + e[:1]], .018, .018, N, quer=(0, 0, 1), zu=False); farbe(teile[-1], .7)
        platte([(s * .05, .90), (s * .035, .96), (s * .05, 1.10), (s * .065, .96)], .596, .012, M, .003); band([(s * .05, .99, .60), (s * .05, .98, .63), (s * .05, .93, .63), (s * .05, .92, .605)], .012, .012, M); [kasten((s * .53, s * .555), (y - .04, y + .04), (.57, .600), M, .004) for y in (.40, 1.58)]; band([(s * .56, .20, .56), (s * .56, 1.78, .56)], .06, .06, N, fase=.012)
def kommode():
    kasten((-.45, .45), (.09, .79), (.02, .46), N, .012); kasten((-.49, .49), (.78, .84), (0, .51), N, .014); kasten((-.475, .475), (.07, .13), (.0, .49), N, .014); [blob((x, .04, z), (.055, .042, .055), N, 9, 4) for x in (-.41, .41) for z in (.07, .43)]
    for y in (.24, .46, .68):
        kasten((-.40, .40), (y - .095, y + .085), (.455, .485), N, .014); farbe(teile[-1], w_.uniform(1.02, 1.15))
        for x in (-.22, .22): blob((x, y + .01, .488), (.035, .022, .008), M, 7, 3); band([(x - .045, y + .01, .490), (x - .040, y - .02, .505), (x, y - .032, .508), (x + .040, y - .02, .505), (x + .045, y + .01, .490)], .011, .011, M, quer=(0, 0, 1), ecken=5)
        farbe(blob((0, y + .01, .487), (.012, .018, .006), M, 6, 3), .5)
    beide(lambda s: band([(s * .44, .12, .465), (s * .44, .78, .465)], .06, .05, N, fase=.014)); C = 16; farbe(tuch([[(x, y, z) for x in [(-.20 + .40 * c / C) for c in range(C + 1)]] for y, z in ((.846, .10), (.846, .30), (.846, .505))] + [[(-.20 + .40 * c / C, .846 - .16 * (1 - abs(2 * c / C - 1)) - .015 * abs(sin(pi * c / 2)), .518) for c in range(C + 1)]], 'leinen', .006), 1., .96, .86)
def zimmertisch():
    [farbe(kasten((-.62, .62), (.715, .76), (.005 + .2 * i, .197 + .2 * i), 'holz', .010, .004), w_.uniform(.95, 1.12)) for i in range(4)]; [kasten((-.54, .54), (.62, .72), (z - .018, z + .018), 'holz', .008) for z in (.09, .71)]; beide(lambda s: kasten((s * .52, s * .555), (.62, .72), (.08, .72), 'holz', .008))
    for x in (-.52, .52):
        for z in (.09, .71): kasten((x - .05, x + .05), (.50, .72), (z - .05, z + .05), 'holz', .010); rund([(0, .032), (.05, .045), (.09, .030), (.14, .046), (.30, .052), (.40, .034), (.43, .052), (.47, .040), (.51, .048)], 'holz', 9, (x, 0, z), (1, 6))
def zimmerstuhl():
    H = 'holz'; platte([(-.20, .06), (.20, .06), (.225, .43), (.17, .475), (-.17, .475), (-.225, .43)], 0, .042, H, .014); um(teile[-1:], lambda x, y, z: (x, .452 + z - .012 * max(0, 1 - (x * x + (y - .27) ** 2) / .03), y))
    for s in (-1, 1): bein_ = lambda a, b_: band([a, Vector(a).lerp(Vector(b_), .5), b_], lambda t: .036 * (1 + .22 * sin(pi * t)), lambda t: .036 * (1 + .22 * sin(pi * t)), H, ecken=6); bein_((s * .165, .44, .43), (s * .20, 0, .465)); bein_((s * .16, .44, .10), (s * .195, 0, .045)); band([(s * .175, .45, .085), (s * .185, .70, .055), (s * .195, .88, .025)], .036, .032, H, ecken=6); band([(s * .186, .19, .455), (s * .182, .19, .06)], .022, .022, H, ecken=5)
    band([(-.186, .24, .455), (.186, .24, .455)], .022, .022, H, ecken=5); [band([(x * .9, .46, .08), (x, .82, .035)], .020, .020, H, ecken=5) for x in (-.10, 0, .10)]; band([(-.225, .845, .045), (-.12, .868, .028), (0, .875, .024), (.12, .868, .028), (.225, .845, .045)], .032, lambda t: .095 + .035 * sin(pi * t), H, quer=(0, 0, 1), fase=.010)
def wanduhr():   # das Zifferblatt hängt stadt.gd davor: Mitte y = .13, z = .1207
    kasten((-.15, .15), (-.34, .29), (0, .09), N, .008); farbe(kasten((-.105, .105), (-.31, -.02), (.085, .096), N, 0), .25); [kasten((x0, x1), (y0, y1), (.08, .115), N, .008) for x0, x1, y0, y1 in ((-.15, -.10, -.35, .29), (.10, .15, -.35, .29), (-.15, .15, -.36, -.30), (-.15, .15, -.035, .0))]; farbe(kasten((-.11, .11), (-.01, .28), (.08, .108), N, 0), .75); kasten((-.185, .185), (.265, .31), (0, .13), N, .012); kasten((-.18, .18), (-.39, -.345), (0, .125), N, .012)
    e = [(-.17, .30)] + [(-.17 + .34 * k / 12, .31 + .075 * sin(pi * k / 12) ** .7) for k in range(13)] + [(.17, .30)]; platte(e, .055, .10, N, .012); blob((0, .372, .10), (.035, .022, .02), M, 8, 4); reif((0, .13, .112), .122, .020, M, 18, 6); [rund([(-.28, .014), (-.26, .020), (-.22, .014), (-.13, .019), (-.06, .013), (-.03, .020), (-.01, .014)], N, 7, (x, 0, .118)) for x in (-.125, .125)]; band([(0, -.03, .106), (0, -.22, .106)], .008, .006, M); dreh([(0, .034), (.006, .036), (.012, .02), (.013, .001)], (0, 0, 0), M, 12, 'y', offen=True); um(teile[-1:], lambda x, y, z: (x, -.235 + z, .102 + y))
    for a, l, b in ((.95, .062, .013), (-.55, .090, .009)): farbe(band([(-.018 * sin(a), .13 - .018 * cos(a), .125), (l * sin(a), .13 + l * cos(a), .125)], b, .004, 'metall', quer=(cos(a), -sin(a), 0), krumm=0), .25)
    farbe(blob((0, .13, .126), (.010, .010, .005), M, 6, 3), .8)
def pendel():   # y = 0 ist die Decke, die Birne bleibt von der alten Lampe
    rund([(-.045, .012), (-.040, .04), (-.012, .055), (0, .055)], M, 10); [reif((0, -.065 - .036 * i, 0), .020, .008, M, 8, 4, quer=(1, 0, 0) if i % 2 else (0, 0, 1)) for i in range(12)]; rund([(-.565, .055), (-.55, .06), (-.535, .035), (-.50, .012), (-.485, .001)], M, 10); n = 24; a = lambda c: tau * c / n
    tuch([[(r * (1 - .02 * (c % 2)) * cos(a(c)), y - q * abs(sin(pi * c / 4)), r * (1 - .02 * (c % 2)) * sin(a(c))) for c in range(n, -1, -1)] for r, y, q in ((.05, -.555, 0), (.12, -.580, 0), (.175, -.625, 0), (.205, -.69, 0), (.212, -.72, .012))], 'schirm', .004, None, True, lambda r, c: (.35 * 4 * c / n, -.05 * r)); band([(.212 * cos(a(c)), -.722 - .012 * abs(sin(pi * c / 4)), .212 * sin(a(c))) for c in range(n + 1)], .012, .014, M, quer=(0, 1, 0), zu=False)
    [farbe(band([(.212 * cos(a(c / 2)), -.725 - .012 * abs(sin(pi * c / 8)), .212 * sin(a(c / 2))), (.212 * cos(a(c / 2)), -.768 - .012 * abs(sin(pi * c / 8)), .212 * sin(a(c / 2)))], .008, .008, 'schirm'), .85, .78, .62) for c in range(2 * n)]
def gardine():   # Einheit ist die Fensteröffnung
    band([(-.76, 1.13, .10), (.76, 1.13, .10)], .034, .034, N, quer=(0, 1, 0), ecken=7); beide(lambda s: blob((s * .775, 1.13, .10), (.032, .030, .030), N, 8, 4))
    for s in (-1, 1):
        C = 18; Y = ((1.15, 0), (1.06, .02), (.88, .12), (.70, .34), (.55, .72), (.44, 1.), (.40, 1.), (.32, .82), (.12, .60), (-.10, .52)); z_ = []
        for y, eng in Y: x0, x1 = .73, .73 - (.40 - .28 * eng); z_.append([(s * (x0 + (x1 - x0) * c / C), y - .010 * sin(c * 1.1), .10 + (.026 - .010 * eng) * sin(c * 1.75)) for c in range(C + 1)][::s])
        tuch(z_, 'vorhang', .006, lambda r, c: (1., 1., 1.)); band([(s * .735, .42, .075), (s * .67, .405, .062), (s * .60, .42, .10), (s * .67, .425, .138), (s * .735, .42, .125)], .055, .012, 'vorhang', quer=(0, 1, 0)); farbe(teile[-1], .8, .66, .45); [reif((s * (.71 - .065 * k), 1.128, .10), .026, .007, M, 8, 4, quer=(0, 1, 0), hoch=(0, 0, 1)) for k in range(6)]
def gemaelde(b, h, stoff, ecke, rahmen, c):
    farbe(kasten((-b / 2, b / 2), (-h / 2, h / 2), (.002, .012), N, 0), .5); bild((0, 0, .016), b, h, stoff, ecke)
    for x0, y0, x1, y1, q in ((-1, -1, 1, -1, (0, 1, 0)), (-1, 1, 1, 1, (0, 1, 0)), (-1, -1, -1, 1, (1, 0, 0)), (1, -1, 1, 1, (1, 0, 0))): e = .022; [farbe(band([(x0 * (b / 2 + e) - (.03 if y0 == y1 else 0), y0 * (h / 2 + e), z), (x1 * (b / 2 + e) + (.03 if y0 == y1 else 0), y1 * (h / 2 + e), z)], w, d, rahmen, quer=q, fase=.006), *c) for w, d, z in ((.062, .024, .014), (.030, .020, .030))]

draussen = [('stand', lambda: stand(ROT)), ('stand2', lambda: stand(BLAU)), ('marktschirm', lambda: marktschirm(CREME, CREME, True)), ('marktschirm2', lambda: marktschirm(GRUEN, CREME)), ('marktschirm3', lambda: marktschirm(ROT, CREME)), saeule, ('sperrschild', lambda: schild(False)), ('badeschild', lambda: schild(True)), schranke, waeschepfahl,
    ('laube', lambda: laube((.95, .88, .80), (.62, .55, .50), (.62, .54, .48))), ('laube2', lambda: laube((.50, 1.32, .92), (.90, .82, .62), (.80, 1.55, 1.3), 'email')), kompost, laubhaufen, prellstein, steinhaufen, kellerluke, grab_stele, grab_kreuz, grab_saeule, grab_platte, bett, sofa, herd, schrank, kommode, zimmertisch, zimmerstuhl]
haengend = [aushang, leine, wetterfahne, markise, wanduhr, pendel, gardine, ('bild1', lambda: gemaelde(.62, .42, 'land', (.01, .16, .99, .82), M, (1.1, .95, .75))), ('bild2', lambda: gemaelde(.36, .48, 'dame', (.125, .01, .875, .99), N, (1, 1, 1))), ('bild3', lambda: gemaelde(.52, .36, 'schiff', (.01, .17, .99, .85), M, (.8, .66, .5)))]
WEICH = ('tuch', 'decke', 'karo', 'samt', 'vorhang', 'schirm', 'leinen', 'laub', 'messing', 'email'); FEST = dict.fromkeys(('sperrschild', 'badeschild', 'leine', 'markise', 'gardine', 'pendel', 'wanduhr', 'bild1', 'bild2', 'bild3', 'wetterfahne', 'saeule', 'schranke', 'herd', 'kommode', 'schrank', 'bett', 'sofa', 'zimmertisch', 'zimmerstuhl'), .0015)
nur = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; alle = []
for gruppe, boden in ((draussen, True), (haengend, False)):
    fertige = []
    for nr, b in enumerate(gruppe):
        name, bauen = b if isinstance(b, tuple) else (b.__name__, b)
        if nur and name not in nur: continue
        neu(name); bauen(); fertige.append(verbinden(name, FEST.get(name, .009), nr * 7.3, eben=boden, rund=WEICH)); zeigen(fertige[-1])
    if fertige: backen(fertige, boden, .5); alle += fertige; [setattr(o, 'hide_render', True) for o in fertige]
farbe(alle, .625); speichern(alle, os.path.join(HIER, '..', '..', 'stadt', 'hausrat.glb'))
