# Zunftzeichen, Aushängeschilder und Fahnen nach zielbilder/schilder/schilder_vorlage.png. stadt.gd ersetzt damit beim Start die einfachen Formen gleichen Namens aus module.glb.
# Bilder: python karte/werkstatt/gen/zunft.py bilder <schilder_blatt.png> <wagen_blatt.png> -> karte/material/zunft.webp und zunft_n.webp, 20 Bilder untereinander (SCHICHT)
# Bauen: blender -b --factory-startup -P karte/werkstatt/gen/zunft.py -> karte/stadt/zunft.glb (wenige Sekunden). Der Baukasten steht in wagner.py.
# Der Ursprung liegt an der Aufhängung, z zeigt von der Wand weg, y nach oben. zunft.gdshader lässt alles um die Aufhängung schaukeln, außer den Armen.
# Zweites UV: x ist die Schicht, 100 mehr heißt fest an der Wand, 200 mehr heißt Aufhängung 45 cm höher. y ist der Schatten, 2 mehr heißt abgestoßene Kante.
# Schicht 20 ist eine Tafel mit wechselndem Motiv, der Shader sucht es nach dem Standort aus.
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); KARTE = os.path.join(HIER, '..', '..')
SCHICHT = ['uhr', 'krug', 'kanne', 'hut', 'pfeife', 'fisch', 'moerser', 'schwan', 'gold', 'brezel', 'traube', 'blatt', 'leinen', 'seite', 'leder', 'stahl', 'metall', 'messing', 'holz', 'stiefel', 'motiv']
if 'bilder' in sys.argv:
    import numpy as np
    from PIL import Image, ImageFilter
    from scipy.ndimage import gaussian_filter
    i = sys.argv.index('bilder'); z, w = (Image.open(q).convert('RGB') for q in sys.argv[i + 1:i + 3]); G = 512; farben, reliefs = [], []
    # Feld im Blatt, Rand abschneiden, Relief, wiederholen
    feld = dict(uhr=(z, 0, 0, 0, 1, 0), krug=(z, 1, 0, 0, 2, 0), kanne=(z, 2, 0, 0, 2, 0), hut=(z, 3, 0, 0, 2, 0), pfeife=(z, 0, 1, 0, 2, 0), fisch=(z, 1, 1, 0, 2, 0), moerser=(z, 2, 1, 0, 2, 0), schwan=(z, 3, 1, 0, 2, 0), gold=(z, 0, 2, .11, 2, 1), brezel=(z, 1, 2, 0, 2, 0), traube=(z, 2, 2, 0, .5, 0), blatt=(z, 3, 2, 0, 2, 0),
        leinen=(z, 0, 3, .02, 1.5, 1), seite=(z, 1, 3, .03, .5, 0), leder=(z, 2, 3, .06, 2, 1), stahl=(z, 3, 3, .07, 2, 1), metall=(w, 3, 1, .02, 2.5, 1), messing=(w, 0, 2, .06, 2, 1), holz=(w, 0, 1, .02, 3, 1), stiefel=(w, 3, 0, .06, 2.5, 1))
    for n in SCHICHT[:-1]:
        b, s, y, rand, k, kachel = feld[n]; F = b.width // 4; r = int(rand * F); q = b.crop((s * F + r, y * F + r, s * F + F - r, y * F + F - r)); W = int(G * 1.12) if kachel else G; a = np.asarray(q.resize((W, W), Image.LANCZOS), 'float32')
        if kachel:   # große Flecken ausgleichen, Ränder überblenden
            l = a.mean(2); g = gaussian_filter(l, G * (.08 if n == 'leinen' else .22), mode='nearest')[..., None]; a = a * (g.mean() / g) ** (1. if n == 'leinen' else .7); u = W - G
            for achse in (1, 0): a = np.moveaxis(a, achse, 0); q = a[:G].copy(); t = np.linspace(0, 1, u)[:, None, None]; q[:u] = a[G:] * (1 - t) + a[:u] * t; a = np.moveaxis(q, 0, achse)
        if n == 'leinen': l = a.mean(2, keepdims=True); a = np.repeat((235 + (l - l.mean()) * 1.3), 3, 2)   # die Farbe kommt erst mit der Fahne
        if n == 'seite': a = np.asarray(Image.fromarray(a.astype('uint8')[::-1]).filter(ImageFilter.GaussianBlur(.8)), 'float32'); a = gaussian_filter(a, (0, 5, 0))   # auf dem Kopf, damit es nur nach Schrift aussieht
        if n == 'holz': a = a * (.90, .84, .80)
        a = a.clip(0, 255).astype('float32'); farben.append(a.astype('uint8')); l = a.mean(2) / 255; h = sum(v * gaussian_filter(l, o, mode='wrap') for v, o in ((.5, 1), (1.2, 2.5), (1.2, 6)))
        v = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); reliefs.append(np.asarray(Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).resize((256, 256), Image.LANCZOS)))
    for l, n in ((farben, 'zunft'), (reliefs, 'zunft_n')): Image.fromarray(np.concatenate(l)).save(os.path.join(KARTE, 'material', n + '.webp'), quality=92, method=6)
    sys.exit()

sys.path.insert(0, HIER); sys.dont_write_bytecode = True
import wagner; wagner.einrichten(SCHICHT, dict.fromkeys(SCHICHT, 1) | dict(gold=.45, leder=.5, stahl=.5, metall=.40, messing=.4, holz=.62, stiefel=.45))   # Meter je Bild
from wagner import *
from mathutils import Matrix
X = (1, 0, 0)
def legen(o, f):   # Bild gerade von der Seite auflegen: f macht aus (Tiefe, Höhe, Seite) die Bildstelle, v zählt von unten
    m = o.data; u = m.uv_layers['uv'].data
    for g in m.polygons:
        s = 1 if g.normal.x >= 0 else -1
        for l in g.loop_indices: c = m.vertices[m.loops[l].vertex_index].co; u[l].uv = f(-c.y, c.z, s)
    return o
def tafel(rand, x, dick, stoff, fase=.006):   # Umriss (z, y), steht wie ein Schild quer zur Wand
    n = len(rand); p = [(x + s * dick / 2, y, z) for s in (-1, 1) for z, y in rand]; return netz(p, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], stoff, fase)
def ring(m, r, dick, stoff, quer=(0, 1, 0), hoch=(0, 0, 1), n=12, ecken=6, von=0., bis=1., **a):   # Ring oder Bogen, r darf (r1, r2) sein
    a1, a2 = r if isinstance(r, tuple) else (r, r); q, h = Vector(quer), Vector(hoch); return band([Vector(m) + q * a1 * math.cos(math.tau * t) + h * a2 * math.sin(math.tau * t) for t in (von + (bis - von) * i / n for i in range(n + 1))], dick, dick, stoff, quer=q.cross(h), ecken=ecken, zu=bis - von < 1, **a)
def kette(z, oben, unten, x=0., glied=.052):   # Kettenglieder, abwechselnd gedreht
    n = max(1, round((oben - unten) / glied)); l = (oben - unten) / n
    for i in range(n): ring((x, oben - l * (i + .5), z), (.016, l * .5 + .012), .011, 'metall', quer=X if i % 2 else (0, 0, 1), hoch=(0, 1, 0), n=8, ecken=4)
def schnecke(mitte, r, von, dreh_, breit, dick, enger=.25, n=16):   # Spirale in der Ebene der Tafel
    y, z = mitte; return band([(0, y + math.sin(von + dreh_ * t) * r * (1 - (1 - enger) * t), z + math.cos(von + dreh_ * t) * r * (1 - (1 - enger) * t)) for t in (i / n for i in range(n + 1))], breit, dick, 'metall', quer=X, fase=.004)
def arm(y=0., lang=1.06):   # Wandblech mit Spitzen, geschwungener Träger, Schnecke und Messingkugel
    platte([(-.045, -.40), (0, -.46), (.045, -.40), (.040, -.15), (.045, .10), (0, .17), (-.045, .10), (-.040, -.15)], .012, .030, 'metall', .006); um(teile[-1:], lambda a, b, c: (a, b + y, c)); [niet((0, y + h, .028), .016, 'z') for h in (.09, -.38)]
    band([(0, y - .01, .02), (0, y + .012, lang * .25), (0, y + .016, lang * .5), (0, y + .002, lang * .8), (0, y - .002, lang * .93)] + [(0, y + .105 - .107 * math.cos(w) * (1 - .10 * w), lang * .93 + .107 * math.sin(w) * (1 - .10 * w)) for w in (.5 * i for i in range(1, 12))], lambda t: .046 - .012 * t, lambda t: .036 - .014 * t, 'metall', quer=X, fase=.005, krumm=.002)
    z = lang * .93 + .107 * .92; dreh([(-.034, .001), (-.026, .022), (0, .034), (.026, .022), (.034, .001)], (0, y + .112, z + .016), 'messing', 8, 'y', offen=True)
    band([(0, y - .34, .03), (0, y - .27, .13), (0, y - .15, .26), (0, y - .05, .40), (0, y - .012, .52)], .034, .024, 'metall', quer=X, fase=.004); schnecke((y - .115, .125), .070, -1.2, 7., .030, .018); schnecke((y - .295, .070), .045, 1.6, -5., .026, .016)
def zunftarm(): arm()

def z_brezel():
    F = .64; M = (0., -.47); feld = lambda z, y: ((z - M[0]) / F + .5, (y - M[1]) / F + .5)   # das gemalte Bild liegt genau auf der Form
    w = [(697, 1096), (640, 1040), (592, 990), (572, 950), (600, 905), (650, 886), (705, 886), (748, 925), (764, 1000), (748, 1066), (700, 1118), (600, 1148), (508, 1125), (452, 1066), (440, 1000), (456, 930), (500, 887), (560, 888), (608, 922), (626, 965), (603, 1012), (550, 1055), (487, 1096)]
    p = [((a - 600) / 400 * F + M[0], (1000 - b) / 400 * F + M[1]) for a, b in w]; n = len(p)
    def tief(i): return .035 * max(0, 1 - abs(i - 2) / 3) + (-.030 if i in (19, 20) else 0) + (.030 if i in (0, 1, n - 1, n - 2) else 0)
    g = [Vector((tief(i), y, z)) for i, (z, y) in enumerate(p)]; q = []
    for i in range(n - 1):   # runder machen
        a, b, c, d = g[max(i - 1, 0)], g[i], g[i + 1], g[min(i + 2, n - 1)]; q += [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (0, .5)]
    q.append(g[-1]); d = lambda t: .058 + .040 * math.sin(math.pi * t); o = band(q, lambda t: d(t) * 1.05, d, 'brezel', quer=X, ecken=8); legen(o, lambda z, y, s: feld(z, y))
    dreh([(-.030, .072), (-.034, .086), (.020, .092), (.022, .080)], (0, -.225, 0), 'gold', 10, 'y')   # Krone
    for k in range(5): a = math.tau * k / 5; c, s = math.cos(a) * .086, math.sin(a) * .086; band([(c, -.21, s), (c * 1.16, -.150, s * 1.16)], lambda t: .055 - .046 * t, .014, 'gold', quer=(-s, 0, c)); dreh([(-.012, .001), (0, .013), (.012, .001)], (c * 1.18, -.143, s * 1.18), 'gold', 5, 'y', offen=True)
    [kette(z, -.01, -.205) for z in (-.08, .08)]
def z_stiefel():
    R = [(-.175, -.045, .078, .094), (-.27, -.045, .072, .086), (-.36, -.040, .070, .084), (-.44, -.030, .076, .098), (-.50, -.020, .080, .125), (-.575, -.015, .082, .135)]   # Schaft: Höhe, Mitte, halbe Breite, halbe Länge
    def ringe(l, stoff, n=12): p = [q for r in l for q in r]; return netz(p, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(l) - 1) for k in range(n)] + [tuple(range(n)), tuple(range(len(p) - n, len(p)))], stoff)
    ringe([[(b * math.cos(math.tau * k / 12), y, z + t * math.sin(math.tau * k / 12)) for k in range(12)] for y, z, b, t in R], 'stiefel')
    fuss = [(.02, .070, -.440), (.09, .076, -.462), (.16, .086, -.480), (.23, .088, -.492), (.285, .074, -.515), (.315, .040, -.548)]   # Spann bis zur Kappe: Tiefe, halbe Breite, Oberkante
    ringe([[(b * math.cos(math.pi * k / 11), -.585 + (h + .585) * math.sin(math.pi * k / 11) ** .7, z) for k in range(12)] for z, b, h in fuss], 'stiefel')
    sohle = [(-.158, .040), (-.13, .075), (-.04, .088), (.06, .076), (.16, .094), (.25, .096), (.315, .062), (.338, .022)]; s_ = [(b, z) for z, b in sohle] + [(-b, z) for z, b in sohle[::-1]]; n = len(s_)
    netz([(x, y, z) for y in (-.625, -.582) for x, z in s_], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'holz', .008); kasten((-.074, .074), (-.685, -.622), (-.145, -.005), 'holz', .010)
    dreh([(-.045, .082), (-.050, .094), (.036, .100), (.042, .088)], (0, -.185, 0), 'gold', 12, 'y'); um(teile[-1:], lambda x, y, z: (x * .92, y, z * 1.1 - .045))
    for i in range(4):   # Schnürung
        y = -.275 - .050 * i; z = .052 + .012 * i + (.02 if i == 3 else 0); [band([(-.044 * s, y - .018, z - .010), (0, y, z + .010), (.044 * s, y + .018, z - .010)], .013, .013, 'messing', quer=(0, 1, 0), ecken=4) for s in (-1, 1)]
    [kette(z, -.01, -.165) for z in (-.105, .025)]
def z_schluessel():
    for a in (90, 210, 330): w = math.radians(a); ring((0, -.225 + .058 * math.sin(w), .066 * math.cos(w)), .058, .036, 'gold', n=12, von=.02, bis=1.02)
    dreh([(a, r) for a, r in ((-.305, .028), (-.318, .044), (-.350, .044), (-.360, .028), (-.385, .036), (-.40, .026), (-.62, .023), (-.635, .036), (-.655, .036), (-.665, .025), (-.77, .025), (-.785, .001))], (0, 0, 0), 'gold', 8, 'y', offen=True)
    tafel([(.015, -.680), (.135, -.680), (.135, -.715), (.100, -.715), (.100, -.735), (.135, -.735), (.135, -.768), (.015, -.768)], 0, .034, 'gold', .006); kette(0, -.01, -.135)
def z_buch():
    vor = len(teile)
    def seite(s):
        tafel([(s * .012, -.185), (s * .275, -.185), (s * .275, -.625), (s * .012, -.625)], -.020, .022, 'leder', .006); prof = [(.008, .012), (.035, .050), (.085, .062), (.16, .050), (.235, .026), (.255, .008)]; p = [(x, y, s * z) for y in (-.205, -.605) for z, x in prof] + [(-.008, y, s * z) for y in (-.205, -.605) for z in (.008, .255)]; k = len(prof)
        o = netz(p, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)] + [tuple(range(k)) + (2 * k + 1, 2 * k), tuple(range(k, 2 * k)) + (2 * k + 3, 2 * k + 2), (k - 1, 2 * k - 1, 2 * k + 3, 2 * k + 1)], 'seite'); legen(o, lambda z, y, t: ((.03 + abs(z) / .255 * .94) if s > 0 else (.97 - abs(z) / .255 * .94), .03 + (y + .605) / .40 * .94))
        for y in (-.198, -.612): q = 1 if y < -.4 else -1; tafel([(s * .285, y - q * .022), (s * .285, y + q * .055), (s * .215, y - q * .022)], -.020, .034, 'gold', .003)
        um(teile[vor2:], lambda x, y, z: (x + abs(z) * .30, y, z))
    vor2 = len(teile); seite(-1); vor2 = len(teile); seite(1)
    dreh([(-.44, .001), (-.44, .030), (0, .030), (0, .001)], (-.018, -.185, 0), 'leder', 8, 'y', offen=True); [ring((-.018, y, 0), .032, .012, 'gold', quer=X, hoch=(0, 0, 1), n=8, ecken=4) for y in (-.26, -.40, -.54)]
    band([(.03, -.60, .012), (.035, -.66, .018), (.025, -.72, .010)], .034, .006, 'leder', quer=(0, 0, 1)); [kette(z, -.01, -.19, .035) for z in (-.13, .13)]
def z_traube():
    M = lambda a, b, r, y, z: (.5 + a / r * .118, .5375 + b / r * .118); reihe = [(-.275, 4, 2), (-.350, 4, 3), (-.430, 4, 2), (-.505, 3, 2), (-.575, 2, 2), (-.640, 2, 1), (-.70, 1, 1)]
    for y, b, t in reihe:
        for i in range(b):
            for j in range(t):
                r = w_.uniform(.049, .057); z = (i - (b - 1) / 2) * .086 + w_.uniform(-.012, .012); x = (j - (t - 1) / 2) * .078 + w_.uniform(-.010, .010); yy = y + w_.uniform(-.014, .014); o = dreh([(-r, .001), (-.72 * r, .69 * r), (0, r), (.72 * r, .69 * r), (r, .001)], (x, yy, z), 'traube', 8, 'y', offen=True); legen(o, lambda a, c, s, z=z, yy=yy, r=r: (.5 + (a - z) / r * .118, .5375 + (c - yy) / r * .118))
    u = [(0, -188), (22, -140), (45, -140), (72, -132), (68, -84), (60, -45), (118, -82), (156, -84), (146, -28), (170, 8), (138, 30), (120, 50), (162, 92), (120, 108), (94, 158), (50, 128), (12, 84)]; u = u + [(-a, b) for a, b in u[::-1][:-1]]
    for s in (-1, 1):
        for t in (-1, 1):   # zwei Blätter, vorn und hinten bemalt
            p = [(t * .004 + .018, 0, 0)] + [(t * .004 + .018 - .035 * (math.hypot(a, b) / 180) ** 2, -b / 400 * .40, a / 400 * .40) for a, b in u]; k = len(u); f = [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]; g = lambda i: (.5, .5) if i == 0 else (.5 + u[i - 1][0] / 400, .5 - u[i - 1][1] / 400)
            m = bpy.data.meshes.new('b'); w = s * 1.95; m.from_pydata([V(.075 * s * .4 + x, -.215 + y * math.cos(w) - z * math.sin(w), s * .155 + y * -math.sin(w) * -1 + z * math.cos(w)) for x, y, z in p], [], f); l = m.uv_layers.new(name='uv')
            for q in m.polygons: [setattr(l.data[a], 'uv', g(m.loops[a].vertex_index)) for a in q.loop_indices]
            m.update()
            if (sum(q.normal.x for q in m.polygons) > 0) != (t > 0): m.flip_normals()
            fertig(m, 'blatt', uv=True)
    band([(0, -.10, .01), (.01, -.17, -.01), (0, -.26, 0)], .030, .030, 'holz', ecken=6); band([(0, -.17, -.01), (.0, -.13, .06), (0, -.12, .10)], .016, .016, 'holz', ecken=5); [band([(.01, -.18, 0), (.02, -.19, s * .06), (.02, -.215, s * .13)], .014, .014, 'holz', ecken=5) for s in (-1, 1)]; kette(0, -.01, -.115)
def z_schere():
    for s in (-1, 1):
        tafel([(s * .150, -.150), (s * .118, -.185), (-s * .030, -.450), (-s * .012, -.480), (s * .024, -.462), (s * .110, -.300)], s * .009, .016, 'stahl', .004)
        band([(s * .010, -.440, s * .012), (s * .012, -.500, -s * .040), (s * .012, -.555, -s * .075)], .030, .022, 'gold', quer=X, fase=.004); ring((s * .012, -.640, -s * .108), (.066, .092), .030, 'gold', quer=(0, 0, 1), hoch=(0, 1, 0), n=14); kette(s * .135, -.01, -.165, s * .009)
    beide(lambda s: niet((s * .018, -.452, 0), .026, s=s)); [setattr(d, 'uv', (SCHICHT.index('messing'), d.uv[1])) for o in teile[-2:] for d in o.data.uv_layers['art'].data]
def z_uhr():
    dreh([(-.070, .205), (-.092, .218), (-.088, .240), (-.050, .250), (-.040, .236), (.040, .236), (.050, .250), (.088, .240), (.092, .218), (.070, .205)], (0, -.42, 0), 'messing', 24)
    for s in (-1, 1):
        flach([(s * .074, -.42 + .210 * math.cos(math.tau * k / 24), .210 * math.sin(math.tau * k / 24)) for k in range(24)], 'uhr', [(.5 + s * -.450 * math.sin(math.tau * k / 24), .5 + .450 * math.cos(math.tau * k / 24)) for k in range(24)], (s, 0, 0))
        for w, l, b in ((-.96, .110, .024), (1.05, .165, .018)): a = -s * w; c, d = math.cos(a), math.sin(a); tafel([(d * p - c * q, -.42 + c * p + d * q) for p, q in ((-.035, -b / 2), (l * .7, -b * .7), (l, 0), (l * .7, b * .7), (-.035, b / 2))], s * .080, .006, 'metall', 0)
        niet((s * .082, -.42, 0), .020, s=s); schnecke((-.700, s * .060), .040, math.pi / 2, -s * 5., .028, .016)
    band([(0, -.655, -.10), (0, -.690, 0), (0, -.655, .10)], .040, .022, 'metall', quer=X, fase=.004); dreh([(-.70, .012), (-.735, .026), (-.76, .018), (-.79, .001)], (0, 0, 0), 'messing', 6, 'y', offen=True); dreh([(-.18, .038), (-.155, .034), (-.145, .014), (-.120, .012)], (0, 0, 0), 'messing', 8, 'y', offen=True); kette(0, -.01, -.125)
def brett(rand, mitte, halb, dick=.05, rahmen=.075):   # Tafel mit gemaltem Motiv auf beiden Seiten und Eisenrand
    k = len(rand); netz([(s * dick / 2, y, z) for s in (-1, 1) for z, y in rand], [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'holz')
    for s in (-1, 1): flach([(s * dick / 2, y, z) for z, y in rand], 'motiv', [(.5 - s * (z - mitte[0]) / halb[0] / 2, .5 + (y - mitte[1]) / halb[1] / 2) for z, y in rand], (s, 0, 0))
    for i in range(k):
        a, b = Vector((0, rand[i][1], rand[i][0])), Vector((0, rand[(i + 1) % k][1], rand[(i + 1) % k][0])); d = (b - a).normalized() * .005; band([a - d, b + d], rahmen, .026, 'metall', quer=X, fase=.004)
def z_schild():
    r = [(0, -.170), (.115, -.175), (.165, -.205), (.262, -.205), (.255, -.480), (.190, -.610), (0, -.735)]; brett(r + [(-a, b) for a, b in r[-2:0:-1]], (0, -.445), (.300, .300)); [niet((s * .040, y, t * z), .013, s=s) for s in (-1, 1) for t in (-1, 1) for z, y in ((.235, -.215), (.245, -.44), (.12, -.655))]; [kette(z, -.01, -.180) for z in (-.105, .105)]
def ausleger():
    arm(.45, .98); fest = len(teile); r = [(.230 * math.sin(math.tau * k / 18) + .72, .030 + .275 * math.cos(math.tau * k / 18)) for k in range(18)]; brett(r, (.72, .030), (.262, .302), .045, .068); [kette(.72 + z, .44, .275) for z in (-.095, .095)]; return fest
FAHNEN = dict(fahne_a=[(.86, .63, .22), (.68, .21, .17), (.16, .15, .17)], fahne_b=[(.90, .87, .80), (.87, .67, .24)], fahne_c=[(.90, .87, .80), (.16, .15, .17)], fahne_stadt=[(.87, .65, .23), (.16, .15, .17)])   # Schwarz-Rot-Gold, Provinz Hannover, Preußen, Göttingen. Von der Wand zur Spitze
def fahne(farben):
    a = math.radians(40); e = Vector((0, math.sin(a), math.cos(a))); platte([(-.07, -.12), (0, -.17), (.07, -.12), (.07, .12), (0, .17), (-.07, .12)], .012, .030, 'metall', .006); [niet((0, y, .028), .014, 'z') for y in (-.11, .11)]
    band([e * .0, e * .22], .085, .085, 'metall', ecken=8); band([e * .05, e * .9, e * 1.7, e * 2.5], lambda t: .062 - .016 * t, lambda t: .062 - .016 * t, 'holz', ecken=7, krumm=.004); dreh([(-.075, .001), (-.055, .045), (0, .070), (.055, .045), (.075, .001)], tuple(e * 2.55), 'gold', 10, 'y', offen=True); dreh([(0, .034), (.03, .044), (.05, .030)], tuple(e * 2.42), 'messing', 8, 'y')
    n = len(farben); S0, S1, L = .78, 2.38, 1.75; sp = []
    for i in range(n):   # Nähte zwischen den Bahnen sind schmale dunklere Streifen
        A, B = S0 + (S1 - S0) * i / n, S0 + (S1 - S0) * (i + 1) / n; m = max(4, round(14 / n)); sp += [(A, i, .70)] + [(A + .022 + (B - A - .044) * k / m, i, 1.) for k in range(m + 1)] + [(B, i, .70)]
    zeilen = [0, .012, .06, .16, .28, .42, .56, .70, .84, .965, .985, 1.]
    def ort(s, t): g = (s - S0) / (S1 - S0); zug = 1 - .24 * t; q = S0 + (S1 - S0) * (.5 + (g - .5) * zug); fz = .022 + .125 * t ** .7; return e * q + Vector((fz * (math.sin(g * 19 + 1.3 * t) + .55 * math.sin(g * 33 + 2 - 2.2 * t)), -(L - .07 * math.sin(g * 9)) * t, .10 * t * t * math.sin(g * 3 + .5)))
    p = [ort(s, t) for t in zeilen for s, _, _ in sp]; k = len(sp); f = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(len(zeilen) - 1) for i in range(k - 1) if sp[i][1] == sp[i + 1][1]]
    m = bpy.data.meshes.new('t'); m.from_pydata([V(*q) for q in p], [], f); l = m.uv_layers.new(name='uv')
    for g in m.polygons:
        for c in g.loop_indices: v = m.loops[c].vertex_index; l.data[c].uv = ((sp[v % k][0] - S0) / .6, 1 - zeilen[v // k])
    m.update(); o = fertig(m, 'leinen', uv=True); tuch = o.data.color_attributes.new('Tuch', 'FLOAT_COLOR', 'CORNER')
    for g in o.data.polygons:
        x = [sp[o.data.loops[c].vertex_index % k] for c in g.loop_indices]; naht = min(q[2] for q in x) * (.78 if max(o.data.loops[c].vertex_index // k for c in g.loop_indices) == len(zeilen) - 1 else 1)
        for c in g.loop_indices: tuch.data[c].color = (*[(a * naht) ** 2.2 for a in farben[x[0][1]]], 1)
    [band([ort(s, 0) + Vector((.0, .0, .0)) + (Vector((1, 0, 0)) * math.cos(w) + Vector((1, 0, 0)).cross(e) * math.sin(w)) * .036 for w in (math.tau * i / 8 for i in range(9))], .030, .010, 'metall', quer=e) for s in (S0 + .03, (S0 + S1) / 2, S1 - .03)]

fertige = []
for nr, bauen in enumerate((zunftarm, z_brezel, z_stiefel, z_schluessel, z_buch, z_traube, z_schere, z_uhr, z_schild, ausleger, *FAHNEN)):
    name = bauen if isinstance(bauen, str) else bauen.__name__; neu(name); fest = fahne(FAHNEN[bauen]) if isinstance(bauen, str) else bauen(); weg = {'zunftarm': lambda i: 100, 'ausleger': lambda i: 100 if i < fest else 200}.get(name, lambda i: 100 if name[0] == 'f' else 0)
    for i, o in enumerate(teile):
        for d in o.data.uv_layers['art'].data: d.uv[0] += weg(i)
        if 'Tuch' not in o.data.color_attributes: [setattr(d, 'color', (1, 1, 1, 1)) for d in o.data.color_attributes.new('Tuch', 'FLOAT_COLOR', 'CORNER').data]
    fertige.append(verbinden(name, .006, nr * 7.3, eben=False, rund=('traube', 'brezel', 'leinen'))); zeigen(fertige[-1])
backen(fertige, boden=False, weit=.35)
for o in fertige:   # Schatten ins zweite UV, die Farbe gehört dem Fahnentuch
    f = o.data.color_attributes['Farbe']; z = o.data.uv_layers['art'].data
    for i, d in enumerate(z): d.uv[1] = (2 if d.uv[1] > .5 else 0) + min(.99, f.data[i].color[0])
    o.data.color_attributes.remove(f); o.data.color_attributes['Tuch'].name = 'Farbe'
speichern(fertige, os.path.join(KARTE, 'stadt', 'zunft.glb'))
