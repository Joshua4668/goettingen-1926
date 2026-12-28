# Der gemalte Kleinkram der Stadt nach zielbilder/kram/kram_vorlage.png: Eimer, Körbe, Fahrräder, Koffer, Säcke, Kannen, Schemel, Pumpen und mehr.
# stadt.gd ersetzt damit beim Start die einfachen Formen gleichen Namens aus module.glb, Blumen und Wasser bleiben. Maße und Ursprung sind dieselben: auf Schemeln und Truhen stehen andere Dinge.
# Bilder: python karte/werkstatt/gen/kleinkram.py bilder <kram_blatt.png> -> karte/material/kleinkram.webp und kleinkram_n.webp, 26 Bilder untereinander (SCHICHT), ein Teil aus wagen.webp und zunft.webp
# Bauen: blender -b --factory-startup -P karte/werkstatt/gen/kleinkram.py -> karte/stadt/kleinkram.glb (unter einer Minute). Der Baukasten steht in wagner.py.
# Gebaut wird wie in Godot: x an der Wand entlang, y oben, z von der Wand weg, Maße in Metern.
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); KARTE = os.path.join(HIER, '..', '..')
SCHICHT = ['zink', 'korb', 'koffer', 'blau', 'tafel1', 'tafel2', 'ton', 'kohle', 'kartoffel', 'gruen', 'rinde', 'reisig', 'lauge', 'scheit', 'apfel', 'post', 'holz', 'metall', 'messing', 'sack', 'brot', 'buch', 'stirn', 'leinen', 'stein', 'bretter']
REIHEN = ('blau', 'bretter')   # vier gemalte Bretter untereinander
if 'bilder' in sys.argv:
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    lade = lambda *p: Image.open(os.path.join(*p)).convert('RGB'); b = lade(sys.argv[sys.argv.index('bilder') + 1]); F = b.width // 4; G = 512; farben, reliefs = [], []
    alt = dict(holz=('wagen', 0), metall=('wagen', 2), sack=('wagen', 7), brot=('wagen', 8), buch=('wagen', 10), stirn=('wagen', 11), bretter=('wagen', 1), messing=('zunft', 17), leinen=('zunft', 12)); B = {n: lade(KARTE, 'material', n + '.webp') for n in ('wagen', 'zunft')}
    fest = ('tafel1', 'tafel2', 'lauge', 'apfel', 'post'); rand = dict(koffer=.09, ton=.05, gruen=.10, zink=.03)   # fest: ganze Bilder, der Rest wiederholt sich
    def nahtlos(a, achse):   # die Stelle suchen, an der sich das Bild am besten wiederholt, und dort überblenden
        a = np.moveaxis(a, achse, 0); n = len(a); u = n // 10; L = min(range(int(n * .74), n - u), key=lambda l: np.abs(a[:u] - a[l:l + u]).mean()); q = a[:L].copy(); t = np.linspace(0, 1, u)[:, None, None]; q[:u] = a[L:L + u] * (1 - t) + a[:u] * t; return np.moveaxis(q, 0, achse)
    for i, n in enumerate(SCHICHT):
        if n in alt: q = B[alt[n][0]]; w = q.width; q = q.crop((0, alt[n][1] * w, w, (alt[n][1] + 1) * w)); a = np.asarray(q.resize((G, G), Image.LANCZOS), 'float32')
        else:
            if n == 'stein': q = lade(KARTE, 'material', 'sandstein.png').crop((880, 1770, 1130, 2010)).resize((F, F), Image.LANCZOS); r = 0
            else: r = int(rand.get(n, .008) * F); q = b.crop((i % 4 * F + r, i // 4 * F + r, i % 4 * F + F - r, i // 4 * F + F - r))
            a = np.asarray(q, 'float32')
            if n not in fest:
                if n not in ('korb', 'kohle', 'kartoffel', 'blau'): l = a.mean(2); g = gaussian_filter(l, len(l) * .18, mode='nearest')[..., None]; a = a * (g.mean() / g) ** .8   # große Flecken ausgleichen
                a = nahtlos(a, 1); a = a if n in REIHEN else nahtlos(a, 0)
            a = np.asarray(Image.fromarray(a.clip(0, 255).astype('uint8')).resize((G, G), Image.LANCZOS), 'float32')
        farben.append(a.astype('uint8')); l = a.mean(2) / 255; k = dict(zink=1.5, gruen=1.5, post=1.5, tafel1=.4, tafel2=.4, apfel=.5, leinen=1.5).get(n, 2.5); h = sum(v * gaussian_filter(l, o, mode='wrap') for v, o in ((.5, 1), (1.2, 2.5), (1.2, 6)))
        v = np.stack([-(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, np.ones_like(h)], 2); v /= np.linalg.norm(v, axis=2, keepdims=True); reliefs.append(np.asarray(Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).resize((256, 256), Image.LANCZOS)))
    for l, n in ((farben, 'kleinkram'), (reliefs, 'kleinkram_n')): Image.fromarray(np.concatenate(l)).save(os.path.join(KARTE, 'material', n + '.webp'), quality=90, method=6)
    sys.exit()

sys.path.insert(0, HIER); sys.dont_write_bytecode = True
import wagner; wagner.einrichten(SCHICHT, dict.fromkeys(SCHICHT, 1) | dict(zink=.45, korb=.3016, koffer=.5, blau=1., ton=.35, kohle=.50, kartoffel=.36, gruen=.5, rinde=.55, reisig=.26, scheit=.42, holz=.62, metall=.40, messing=.4, sack=.5, brot=.35, leinen=.5, stein=.7, bretter=1.1), REIHEN)   # Meter je Bild
from wagner import *
cos, sin, pi, tau = math.cos, math.sin, math.pi, math.tau
def ab(f, *a, **k): vor = len(teile); f(*a, **k); return teile[vor:]   # was f baut, als Liste
def anders(o, stoff):   # ein anderes Bild auf dieselbe Form
    for o_ in o if isinstance(o, list) else [o]:
        for d in o_.data.uv_layers['art'].data: d.uv = (SCHICHT.index(stoff), d.uv[1])
    return o
def drehen(o, winkel, um_=(0, 0, 0), achse='y'):   # Grad
    c, s = cos(math.radians(winkel)), sin(math.radians(winkel)); a, b, d = um_
    return um(o, {'y': lambda x, y, z: (a + (x - a) * c + (z - d) * s, y, d - (x - a) * s + (z - d) * c), 'x': lambda x, y, z: (x, b + (y - b) * c - (z - d) * s, d + (y - b) * s + (z - d) * c), 'z': lambda x, y, z: (a + (x - a) * c - (y - b) * s, b + (x - a) * s + (y - b) * c, z)}[achse])
def schieben(o, *d): return um(o, lambda x, y, z: (x + d[0], y + d[1], z + d[2]))
def beulen(o, mitte, r, tief):   # eine Beule im Blech
    m = Vector(mitte)
    def f(x, y, z): p = Vector((x, y, z)); d = (p - m).length; q = max(0, 1 - (d / r) ** 2); n = Vector((x, 0, z)).normalized() * tief * q; return tuple(p - n)
    return um(o, f)
def bogen(mitte, r, a0, a1, n, quer=(1, 0, 0), hoch=(0, 1, 0)): m, q, h = Vector(mitte), Vector(quer), Vector(hoch); r1, r2 = r if isinstance(r, tuple) else (r, r); return [m + q * r1 * cos(math.radians(a0 + (a1 - a0) * i / n)) + h * r2 * sin(math.radians(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def reif(mitte, r, dick, stoff, n=16, ecken=6, quer=(1, 0, 0), hoch=(0, 1, 0)): return band(bogen(mitte, r, 0, 360, n, quer, hoch), dick, dick, stoff, quer=Vector(quer).cross(Vector(hoch)), ecken=ecken, zu=False)
def zopf(weg, dick, stoff='holz', drall=1.4, hell=1.):   # zwei umeinander gedrehte Weidenruten
    for s in (0, pi):
        p = []
        for i, a in enumerate(weg): t = (weg[min(i + 1, len(weg) - 1)] - weg[max(i - 1, 0)]).normalized(); q = t.orthogonal().normalized() if abs(t.y) > .9 else t.cross(Vector((0, 1, 0))).normalized(); h = t.cross(q); w = i * drall + s; p.append(a + (q * cos(w) + h * sin(w)) * dick * .42)
        farbe(band(p, dick, dick, stoff, ecken=5, krumm=.001, zu=False), hell * 1.5, hell * 1.35, hell * .95)
def blob(m, r, stoff, feld=None, n=8, ringe=4, dreht=0., blick=(0, .55, .83)):   # Knolle, Apfel, Brot. feld: (Mitte u, v, Radius) im Bild, von vorn oben aufgelegt
    r = r if isinstance(r, tuple) else (r, r, r); o = dreh([(-cos(pi * j / ringe), max(.001, sin(pi * j / ringe))) for j in range(ringe + 1)], (0, 0, 0), stoff, n, 'y', offen=True); b = Vector(blick).normalized(); q = Vector((1, 0, 0)); h = b.cross(q)
    if feld:
        d = o.data.uv_layers['uv'].data
        for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; p = Vector((c.x, c.z, -c.y)); d[l.index].uv = (feld[0] + p.dot(q) * feld[2], feld[1] + p.dot(h) * feld[2])
    c, s = cos(dreht), sin(dreht); return um(o, lambda x, y, z: (m[0] + x * r[0] * c - z * r[2] * s, m[1] + y * r[1], m[2] + x * r[0] * s + z * r[2] * c))
KNOLLEN = [(.52, .486, .15), (.277, .266, .15), (.757, .766, .15), (.763, .263, .14)]
def kartoffel(m, r=.045): return blob(m, (r * 1.25, r * .9, r), 'kartoffel', w_.choice(KNOLLEN), 7, 4, w_.uniform(0, 6))
def brocken(m, r):   # Kohle, kantig
    o = dreh([(-r * .7, r * .5), (-r * .1, r), (r * .6, r * .7), (r * .75, .001)], (0, 0, 0), 'kohle', 5, 'y', offen=True); a = w_.uniform(0, 6); return um(o, lambda x, y, z: (m[0] + (x * cos(a) - z * sin(a)) * w_.uniform(.92, 1.08), m[1] + y * w_.uniform(.9, 1.1), m[2] + x * sin(a) + z * cos(a)))
def haufen(r, h, stoff, mitte=(0, 0, 0), n=12, f=lambda a: 1): return um(dreh([(h * y, r * q) for y, q in ((-.12, 1.02), (.10, .93), (.42, .66), (.74, .38), (.95, .14), (1., .001))], (0, 0, 0), stoff, n, 'y', offen=True), lambda x, y, z: (mitte[0] + x * f(math.atan2(z, x)), mitte[1] + y * (1 + .10 * sin(9 * x + 7 * z)), mitte[2] + z * f(math.atan2(z, x))))
def kreis(r, y, stoff, n=14, zug=(1, 1), m=(0, 0), rr=.47): return flach([(m[0] + r * zug[0] * cos(tau * k / n), y, m[1] + r * zug[1] * sin(tau * k / n)) for k in range(n)], stoff, [(.5 + rr * cos(tau * k / n), .5 + rr * sin(tau * k / n)) for k in range(n)], (0, 1, 0))
def kuebel(r0, r1, h, n=16, stoff='zink'): return dreh([(0, r0), (h * .05, r0 * 1.05), (h * .08, r0 * 1.01), (h * .55, r0 + (r1 - r0) * .52), (h * .58, r0 + (r1 - r0) * .56 + .004), (h * .62, r0 + (r1 - r0) * .58), (h * .93, r1 * .955), (h * .95, r1), (h, r1 * 1.005), (h, r1 * .93), (h * .1, r0 * .93), (h * .09, .001)], (0, 0, 0), stoff, n, 'y', kante=(1, 4, 7, 8), offen=True)

def eimer():
    o = kuebel(.10, .147, .282); beulen(o, (.09, .10, .10), .09, .016); beulen(o, (-.13, .20, .02), .08, .013); beulen(o, (.02, .18, -.13), .08, .012)
    farbe(kreis(.093, .030, 'zink', 12), .55); beide(lambda s: kasten((s * .140, s * .152), (.235, .275), (-.018, .018), 'metall', .003)); p = [(-.153 * cos(t), .256 - .125 * sin(t), .158 * sin(t)) for t in (pi * i / 14 for i in range(15))]; band(p, .008, .008, 'metall', ecken=5, zu=False); band(p[6:9], .026, .026, 'holz', ecken=7)
def flechtkorb(r, h, n=20):
    dreh([(0, r * .74), (h * .05, r * .77), (h * .5, r * .92), (h * .97, r), (h * .97, r * .92), (h * .5, r * .84), (h * .3, r * .78)], (0, 0, 0), 'korb', n, 'y', offen=True); w = bogen((0, h * .98, 0), r * .965, 0, 360, 30, (1, 0, 0), (0, 0, 1)); zopf(w, .024); zopf(bogen((0, .014, 0), r * .76, 0, 360, 20, (1, 0, 0), (0, 0, 1)), .020, hell=.8)
def korb():
    flechtkorb(.24, .24); zopf(bogen((0, .235, 0), (.228, .235), 0, 180, 22), .026, hell=1.05); farbe(kreis(.20, .19, 'reisig', 12), .45)
    for x, z in ((0, .02), (.105, .03), (-.10, .05), (.05, -.09), (-.06, -.09), (.02, .125), (.13, -.06), (-.145, -.03), (.10, .12), (-.08, .14)): r = w_.uniform(.052, .060); y = .262 - .9 * (x * x + z * z); blob((x, y, z), (r, r * .92, r), 'apfel', (.5, .52, .46), 8, 4, w_.uniform(-.6, .6)); band([(x, y + r * .75, z), (x + .006, y + r * 1.25, z + .004)], .007, .007, 'holz', zu=True)
def bein(a, b, d=.036): band([a, Vector(a).lerp(Vector(b), .5), b], lambda t: d * (1 + .22 * sin(pi * t)), lambda t: d * (1 + .22 * sin(pi * t)), 'holz', ecken=6)
def schemel():
    dreh([(.405, .150), (.415, .168), (.440, .172), (.449, .160)], (0, 0, 0), 'holz', 18, 'y', kante=(1, 2), offen=True); kreis(.161, .449, 'stirn', 18); q = [(pi / 2 + tau * k / 3) for k in range(3)]; [bein((cos(a) * .105, .415, sin(a) * .105), (cos(a) * .160, 0, sin(a) * .160)) for a in q]
    e = [Vector((cos(a) * .138, .17 + .02 * i, sin(a) * .138)) for i, a in enumerate(q)]; [band([e[i], e[(i + 1) % 3]], .022, .022, 'holz', ecken=5) for i in range(3)]
def stuhl(m=(0, 0, 0), grad=0., hell=.72):
    def f():
        platte([(-.19, -.20), (-.15, -.215), (.15, -.215), (.19, -.20), (.215, .16), (.18, .21), (-.18, .21), (-.215, .16)], 0, .040, 'holz', .012); um(teile[-1:], lambda x, y, z: (x, .452 + z - .010 * max(0, 1 - (x * x + y * y) / .03), y))
        beide(lambda s: (bein((s * .155, .44, .155), (s * .195, 0, .195)), bein((s * .150, .44, -.155), (s * .185, 0, -.205)), band([(s * .165, .45, -.175), (s * .175, .68, -.205), (s * .185, .84, -.235)], .034, .030, 'holz', ecken=6), band([(s * .178, .17, .178), (s * .172, .19, -.185)], .022, .022, 'holz', ecken=5)))
        band([(-.17, .21, .172), (.17, .21, .172)], .022, .022, 'holz', ecken=5); [band([(x * .85, .46, -.180), (x, .82, -.232)], .017, .017, 'holz', ecken=5) for x in (-.09, -.03, .03, .09)]; band([(-.225, .845, -.215), (-.12, .860, -.240), (0, .865, -.247), (.12, .860, -.240), (.225, .845, -.215)], .030, lambda t: .080 + .030 * sin(pi * t), 'holz', quer=(0, 0, 1), fase=.010)
    o = farbe(ab(f), hell, hell * .92, hell * .86); drehen(o, grad); schieben(o, *m)
def tisch():
    n = 28; p = []; ring_ = [(.752, .001), (.752, .34), (.745, .405), (.66, .425), (.56, .445), (.53, .450), (.505, .455)]
    for j, (y, r) in enumerate(ring_):
        for k in range(n): a = tau * k / n; w = min(1, max(0, j - 2) / 2.5); p.append(((r + w * .030 * sin(7 * a + .4) + w * .012 * sin(13 * a)) * cos(a), y + w * .018 * sin(4 * a), (r + w * .030 * sin(7 * a + .4) + w * .012 * sin(13 * a)) * sin(a)))
    netz(p, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(ring_) - 1) for k in range(n)], 'leinen'); farbe(teile[-1], .98, .93, .84); d = teile[-1].data
    for g in d.polygons:
        if len(ring_) - 2 == g.index // n: [setattr(d.color_attributes['Farbe'].data[l], 'color', (.62, .10, .08, 1)) for l in g.loop_indices]
    band([(0, 0, 0), (0, .73, 0)], .055, .055, 'metall', ecken=8); [band([(cos(a) * .03, .16, sin(a) * .03), (cos(a) * .13, .10, sin(a) * .13), (cos(a) * .24, .015, sin(a) * .24)], .035, .03, 'metall', quer=(0, 1, 0), fase=.006) for a in (0, tau / 3, 2 * tau / 3)]; dreh([(.752, .030), (.775, .044), (.81, .040), (.835, .026), (.850, .032), (.848, .022), (.80, .001)], (.12, 0, -.05), 'leinen', 9, 'y', offen=True); farbe(teile[-1], .55, .72, .85)
    for a in (20, 140, 260): r = math.radians(a); stuhl((cos(r) * .74, 0, -sin(r) * .74), a + 90 + 180, .80)

def truhe():
    for s in (-1, 1):
        for i in range(2): band([(x, .1235 + .183 * i, s * .230) for x in (-.44, -.385, -.345, -.235, 0, .235, .345, .385, .44)], .030, .177, 'blau', quer=(0, 0, 1), fase=.007); band([(s * .431, .1235 + .183 * i, z) for z in (-.225, -.175, 0, .175, .225)], .032, .177, 'blau', quer=(1, 0, 0), fase=.007)
        kasten((s * .30, s * .45), (0, .045), (.13, .25), 'metall', .010); kasten((s * .30, s * .45), (0, .045), (-.25, -.13), 'metall', .010); e = [(-.245, .400)] + [(-.245 * cos(pi * k / 8), .400 + .130 * sin(pi * k / 8)) for k in range(1, 8)] + [(.245, .400)]; o = platte(e, 0, .032, 'blau', .006); um(o, lambda x, y, z: (s * .431 + z, y, x))
        band(bogen((s * .462, .27, 0), (.055, .055), 180, 360, 7, (0, 0, 1)), .016, .016, 'metall', ecken=5); [niet((s * .447, .272, z), .020, s=s) for z in (-.055, .055)]
    for k in range(5): a, b = pi * k / 5, pi * (k + 1) / 5; m = (a + b) / 2; q = Vector((0, .130 * cos(m), .245 * sin(m))).normalized(); band([(-.452, .402 + .131 * sin(m), -.246 * cos(m)), (.452, .402 + .131 * sin(m), -.246 * cos(m))], .026, .158 if k in (0, 4) else .150, 'blau', quer=Vector((0, .245 * sin(m), -.130 * cos(m))).normalized(), fase=.006)
    for x in (-.29, .29): band([(x, .02, .252), (x, .39, .254)] + [(x, .405 + .146 * sin(t), .262 * cos(t)) for t in (pi * k / 9 for k in range(10))] + [(x, .39, -.254), (x, .02, -.252)], .060, .014, 'metall', quer=(1, 0, 0), fase=.003); [niet((x, y, .260), .014, 'z') for y in (.08, .20, .33)]; niet((x, .404 + .152 * sin(.9), .272 * cos(.9)), .012, 'z')
    beide(lambda s: [kasten((s * .418, s * .458), (.03, .40), (z - .022, z + .022), 'metall', .005) for z in (-.235, .235)]); band([(-.445, .392, .252), (.445, .392, .252)], .030, .012, 'metall', quer=(0, 1, 0)); platte([(-.055, .27), (0, .245), (.055, .27), (.055, .40), (.035, .425), (-.035, .425), (-.055, .40)], .262, .022, 'messing', .006); farbe(teile[-1], .72); kasten((-.008, .008), (.295, .345), (.266, .276), 'metall', 0); farbe(teile[-1], .25)
def koffer():
    kasten((-.30, .30), (.004, .395), (-.095, .095), 'koffer', .030, .003); l = [(-.302, .03), (-.302, .37), (-.275, .397), (.275, .397), (.302, .37), (.302, .03), (.275, .002), (-.275, .002), (-.302, .03)]; [farbe(band([(x, y, z) for x, y in l], .010, .012, 'koffer', quer=(0, 0, 1), zu=False), .55) for z in (-.074, .020, .034, .074)]
    for s in (-1, 1):
        x = s * .165; farbe(band([(x, .008, -.101), (x, .39, -.101), (x, .402, -.085), (x, .402, .085), (x, .39, .101), (x, .008, .101)], .038, .010, 'koffer', quer=(1, 0, 0), fase=.002), .62, .55, .5); [band([(x - .028, y, .110), (x + .028, y, .110)], .009, .009, 'messing') for y in (.265, .315)]; [band([(x + d, .260, .110), (x + d, .320, .110)], .009, .009, 'messing') for d in (-.028, .028)]; kasten((x - .004, x + .004), (.275, .325), (.106, .116), 'messing', 0)
        for z in (-1, 1): [kasten((s * .252, s * .307), (y0, y1), (z * .050, z * .101), 'messing', .018, .002) for y0, y1 in ((-.001, .052), (.348, .402))]
    band([(-.095, .398, 0), (-.088, .435, 0), (-.05, .456, 0), (.05, .456, 0), (.088, .435, 0), (.095, .398, 0)], .030, .022, 'koffer', quer=(0, 0, 1), fase=.005); farbe(teile[-1], .6, .52, .48); beide(lambda s: reif((s * .094, .404, 0), .017, .008, 'messing', 7, 4, quer=(1, 0, 0), hoch=(0, 1, 0)))
RUECKEN = [(.005, .165, (.62, .20, .17)), (.172, .325, (.22, .32, .46)), (.332, .458, (.72, .48, .24)), (.470, .672, (.30, .42, .24)), (.690, .825, (.42, .28, .18)), (.835, .990, (.34, .22, .15))]
def buecherstapel():
    y = 0.
    for i, (k, h, b, t, w) in enumerate(((5, .050, .29, .205, 4), (0, .044, .27, .195, -11), (3, .038, .255, .185, 9), (1, .048, .26, .19, -5), (4, .032, .24, .17, 17), (2, .036, .22, .165, -8))):   # liegen mit dem Rücken nach vorn
        u0, u1, c = RUECKEN[k]; vor = len(teile); [farbe(kasten((-b / 2, b / 2), (z, z + .006), (-t / 2, t / 2), 'leinen', .002, .001), *(q ** 1.6 for q in c)) for z in (y, y + h - .006)]; farbe(kasten((-b / 2 + .008, b / 2 - .008), (y + .005, y + h - .005), (-t / 2 + .009, t / 2 - .004), 'leinen', 0, 0), .86, .76, .56); n = 5; p = [(x, y + h / 2 - h / 2 * cos(pi * q / n), t / 2 - .004 + .014 * sin(pi * q / n)) for x in (-b / 2, b / 2) for q in range(n + 1)]
        netz(p, [(q, q + 1, n + 2 + q, n + 1 + q) for q in range(n)], 'buch', uv=[[(u0 + (u1 - u0) * q / n, .06), (u0 + (u1 - u0) * (q + 1) / n, .06), (u0 + (u1 - u0) * (q + 1) / n, .94), (u0 + (u1 - u0) * q / n, .94)] for q in range(n)]); drehen(teile[vor:], w); schieben(teile[vor:], w_.uniform(-.012, .012), 0, w_.uniform(-.012, .012)); y += h

def offensack(m, r, h, dreht, inhalt, *ton):
    ph = w_.uniform(0, 9); o = [dreh([(0, r * .80), (h * .02, r * .92), (h * .16, r * 1.04), (h * .42, r * 1.0), (h * .68, r * .92), (h * .84, r * .94), (h * .93, r * 1.02), (h * .985, r * 1.07), (h * 1.0, r * 1.0), (h * .95, r * .88), (h * .84, r * .82)], (0, 0, 0), 'sack', 14, 'y', offen=True)]; farbe(o, *ton)
    um(o, lambda x, y, z: (x * (1 + .06 * sin(3 * math.atan2(z, x) + ph) * (1 - y / h) + .035 * sin(7 * math.atan2(z, x))), y + (.018 * sin(3 * math.atan2(z, x) + ph) if y > .8 * h else 0), z * .92 * (1 + .05 * sin(4 * math.atan2(z, x) + ph)))); vor = len(teile); inhalt(r * .86, h * .86); o += teile[vor:]; drehen(o, dreht); schieben(o, *m)
def knollen(r, y): haufen(r, .055, 'kartoffel', (0, y, 0), 11); [kartoffel((r * .72 * q * cos(a), y + .062 - .03 * q, r * .72 * q * sin(a) * .9), w_.uniform(.038, .048)) for q, a in ((0, 0), (.75, .3), (.7, 1.5), (.75, 2.6), (.75, 3.8), (.7, 5.1))]
def kohlen(r, y): haufen(r, .05, 'kohle', (0, y, 0), 10); [brocken((r * .7 * q * cos(a), y + .055 - .03 * q, r * .7 * q * sin(a)), w_.uniform(.035, .050)) for q, a in ((0, 0), (.7, .4), (.8, 1.7), (.7, 2.9), (.8, 4.1), (.75, 5.3))]
def saecke(): offensack((-.225, 0, -.01), .205, .58, 20, knollen, 1.); sack((.235, 0, -.02), .205, .62, 1.2, .05); kartoffel((.02, .035, .20), .044); kartoffel((-.06, .034, .235), .040)
def mehlsaecke(): a = ab(sack, (-.205, 0, 0), .205, .68, .4, 0.); b = ab(sack, (.225, 0, -.03), .205, .63, 2.1, .06); [anders(o, 'leinen') for o in (a[0], b[0])]; farbe(a[0], .74, .66, .50); farbe(b[0], .68, .60, .45)
def kohlensaecke(): t = (.50, .44, .42); farbe(ab(sack, (-.25, 0, 0), .21, .76, .3, 0.), *t); farbe(ab(sack, (.26, 0, -.03), .21, .79, 2., .03), .44, .39, .37); offensack((.02, 0, .34), .20, .62, 15, kohlen, .52, .46, .44)
def kohlenhaufen(): haufen(.44, .24, 'kohle', (0, 0, 0), 14, lambda a: 1 + .08 * sin(3 * a)); [brocken((q * cos(a), max(.02, .25 - .58 * q), q * .82 * sin(a)), w_.uniform(.03, .058)) for q, a in ((w_.uniform(.02, .46), w_.uniform(0, tau)) for _ in range(20))]
def sandhaufen():
    o = haufen(1.08, .60, 'stein', (0, 0, 0), 20, lambda a: 1 + .06 * sin(3 * a + 1) + .03 * sin(7 * a)); farbe(o, .74, .64, .50); um(o, lambda x, y, z: (x * 1.12, y + .012 * sin(26 * y + 5 * x) * (y > .05), z * .92)); farbe(blob((-.75, .05, .55), (.20, .09, .15), 'stein'), .74, .64, .50)
    o = ab(schippe); schieben(o, 0, 0, -.33); drehen(o, 24, achse='z'); drehen(o, -30); schieben(o, .42, .22, .30)
def schippe():   # steht senkrecht, Blatt unten, vorn ist +z
    p = [(x, y, .012 * (x / .13) ** 2 * 2 - .010 * (y < .02)) for y in (0, .05, .30) for x in ((-.09, 0, .09) if y == 0 else (-.13, 0, .13))]; v = [(a, b, c - .012) for a, b, c in p]; netz([(a, b, c + .33) for a, b, c in p + v], [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(2) for i in range(2)] + [(9 + j * 3 + i, 9 + j * 3 + i + 3, 9 + j * 3 + i + 4, 9 + j * 3 + i + 1) for j in range(2) for i in range(2)] + [(0, 9, 10, 1), (1, 10, 11, 2), (2, 11, 14, 5), (5, 14, 17, 8), (8, 17, 16, 7), (7, 16, 15, 6), (6, 15, 12, 3), (3, 12, 9, 0)], 'metall', .003)
    band([(0, .22, .345), (0, .30, .345), (0, .44, .330)], .046, .040, 'metall', ecken=7); band([(0, .40, .330), (.004, .78, .333), (0, 1.17, .330)], .032, .032, 'holz', ecken=7); band([(-.055, 1.265, .33), (-.050, 1.20, .33), (0, 1.16, .33), (.050, 1.20, .33), (.055, 1.265, .33)], .018, .016, 'metall', quer=(0, 0, 1), ecken=5); band([(-.062, 1.265, .33), (.062, 1.265, .33)], .030, .030, 'holz', ecken=7)
def schaufel(): drehen(ab(schippe), -15, (0, 0, .33), 'x')
def besen():
    def f():
        band([(0, .30, .32), (.008, .8, .324), (-.004, 1.15, .318), (0, 1.45, .32)], .030, .030, 'holz', ecken=7); o = dreh([(0, .135), (.05, .130), (.20, .092), (.32, .046), (.42, .034), (.45, .026), (.45, .001)], (0, 0, .32), 'reisig', 14, 'y', offen=True); um(o, lambda x, y, z: (x * (1 + .10 * sin(5 * math.atan2(z - .32, x))), y + (.022 * sin(6 * math.atan2(z - .32, x)) if y < .03 else 0), .32 + (z - .32) * .66)); farbe(o, 1.15); farbe(kreis(.125, .012, 'reisig', 12, (1, .66), (0, .32)), .4)
        [strick((0, y, .32), r, (0, 1, 0), .013) for y, r in ((.325, .046), (.385, .038))]; [band([(.03 * cos(a), .30, .32 + .02 * sin(a)), (.10 * cos(a), .14, .32 + .065 * sin(a)), (q * cos(a), -.004 + .03 * w_.random(), .32 + .72 * q * sin(a))], .009, .009, 'reisig', ecken=4) for a, q in ((tau * k / 11 + .2, w_.uniform(.135, .165)) for k in range(11))]
    drehen(ab(f), -13, (0, 0, .32), 'x')
def leiter():
    def f():
        beide(lambda s: band([(s * .21, 0, .95), (s * .205, 1.2, .958), (s * .185, 2.5, .945), (s * .17, 3.7, .95)], .052, .060, 'holz', ecken=6)); [band([(-.235 + .0100 * i / 3, .3 + .28 * i, .95), (.235 - .010 * i / 3, .3 + .28 * i + w_.uniform(-.012, .012), .95)], .032, .032, 'holz', ecken=6) for i in range(12)]
    drehen(ab(f), -15, (0, 0, .95), 'x')
def hackklotz():
    n = 14; o = dreh([(0, .275), (.05, .252), (.15, .236), (.30, .228), (.46, .230), (.48, .222)], (0, 0, 0), 'rinde', n, 'y', offen=True); wulst = lambda x, z: 1 + .045 * sin(3 * math.atan2(z, x) + 1) + .025 * sin(5 * math.atan2(z, x)); um(o, lambda x, y, z: (x * wulst(x, z), y, z * wulst(x, z))); um(kreis(.224, .479, 'stirn', n), lambda x, y, z: (x * wulst(x, z), y, z * wulst(x, z))); farbe(teile[-1], 1.15)
    band([(-.055, .565, 0), (.10, .650, 0), (.25, .700, .004), (.40, .775, 0), (.43, .80, 0)], .030, lambda t: .040 + .012 * (t > .9), 'holz', quer=(0, 0, 1), fase=.008); platte([(-.075, .610), (-.020, .650), (.020, .560), (.050, .465), (-.020, .440), (-.085, .462), (-.062, .545)], 0, .034, 'metall', .005); um(teile[-1], lambda x, y, z: (x, y, z * (1.15 if y > .55 else .30 if y < .5 else .8)))
    for x, z, g, l in ((-.50, .10, 20, .34), (-.36, .38, -35, .32), (.44, .34, 60, .36), (.60, -.05, 100, .33), (-.55, -.26, -70, .30), (.10, .46, 8, .28)):   # Scheite: vorn gespalten, hinten Rinde
        vor = len(teile); b = w_.uniform(.10, .13)
        p = [(0, b * .80), (0, -b * .62), (b * .45, -b * .82), (b * .95, -b * .30)]; e = [(a * l / 2, y, c) for a in (-1, 1) for y, c in p]; netz(e, [(0, 4, 5, 1), (0, 3, 7, 4)], 'scheit', uv=[[(0, .1), (0, .1 + l), (b * 1.4, .1 + l), (b * 1.4, .1)], [(.12, 0), (.12 + b * 1.4, 0), (.12 + b * 1.4, l), (.12, l)]]); netz(e, [(1, 5, 6, 2), (2, 6, 7, 3)], 'rinde', uv=[[(0, 0), (0, l), (b * .5, l), (b * .5, 0)], [(b * .5, 0), (b * .5, l), (b * 1.2, l), (b * 1.2, 0)]])
        [flach([e[k] for k in q], 'stirn', [(.52 + c * 3.2, .5 + y * 3.2) for y, c in p], (s, 0, 0)) for s, q in ((-1, (0, 1, 2, 3)), (1, (4, 5, 6, 7)))]; m = [o for o in teile[vor:]]
        for o in m[:2]: d = bmesh.new(); d.from_mesh(o.data); mitte = V(0, b * .4, -b * .1); [bmesh.ops.reverse_faces(d, faces=[t]) for t in list(d.faces) if t.normal.dot(t.calc_center_median() - mitte) < 0]; d.to_mesh(o.data); d.free()
        drehen(m, g); schieben(m, x, 0, z)

def kanne(x, z, deckel, grad, h=1.):
    def f():
        o = dreh([(0, .138), (.012, .150), (.035, .150), (.045, .144), (.36, .146), (.372, .152), (.392, .150), (.44, .128), (.485, .094), (.50, .088), (.54, .090), (.552, .104), (.572, .108), (.575, .094), (.52, .078)], (0, 0, 0), 'zink', 14, 'y', kante=(1, 5, 12), offen=True); farbe(o, .84, .87, .92); beulen(o, (.10, .17, .11), .11, .016); beulen(o, (-.14, .28, .02), .09, .012); beide(lambda s: band([(s * .140, .36, 0), (s * .180, .375, 0), (s * .188, .43, 0), (s * .150, .465, 0), (s * .108, .47, 0)], .020, .014, 'metall', quer=(0, 0, 1), ecken=5))
        if deckel: hut(0, .565, 0)
        else: farbe(kreis(.086, .54, 'leinen', 10), 1.05, 1.0, .92)
    o = ab(f); drehen(o, grad); schieben(o, x, 0, z)
def hut(x, y, z): farbe(dreh([(0, .108), (.010, .120), (.028, .118), (.042, .085), (.052, .035), (.060, .018), (.068, .030), (.084, .028), (.090, .001)], (x, y, z), 'zink', 12, 'y', kante=(1, 6), offen=True), .62, .66, .74)
def milchkannen(): kanne(0, 0, True, 20); kanne(.36, .10, True, -35); kanne(.14, .36, False, 65); hut(.44, 0, .42)
def zinkwanne():
    vor = len(teile); o = dreh([(0, .300), (.012, .312), (.022, .306), (.14, .338), (.147, .346), (.156, .342), (.255, .362), (.262, .380), (.282, .380), (.282, .352), (.10, .318)], (0, 0, 0), 'zink', 24, 'y', kante=(1, 4, 7, 8), offen=True); beulen(o, (.20, .12, .28), .12, .018); beulen(o, (-.26, .16, .22), .10, .014); farbe(kreis(.350, .232, 'lauge', 20), 1.5); ph = 1.3
    for x, z, r, c in ((.13, -.08, .14, (.95, .90, .80)), (.0, .12, .11, (.80, .36, .33)), (.24, .10, .09, (.55, .68, .85))): t = blob((x, .232, z), (r * 1.25, .050, r), 'leinen', None, 18, 7); farbe(t, *c); um(t, lambda a, b, d: (a * (1 + .10 * sin(23 * d + ph)), b + (.014 * sin(47 * a + 29 * d + ph) + .010 * sin(61 * d - 23 * a)) * (b > .236), d * (1 + .12 * sin(27 * a))))
    weg = [(.12, .245), (.26, .262), (.345, .292), (.388, .294), (.400, .26), (.385, .17), (.378, .085)]; m = 10; q = [((.02 + .30 * i / m) + .010 * sin(5 * j), y - (.008 * sin(1.1 * i) if j == 6 else 0), z * math.sqrt(1 - ((.02 + .30 * i / m) / .46) ** 2) + (.009 * sin(2.4 * i) * min(1, j / 3) if j > 3 else 0) + (.006 if j > 3 else 0)) for j, (z, y) in enumerate(weg) for i in range(m + 1)]
    farbe(netz(q, [(j * (m + 1) + i, (j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1, j * (m + 1) + i + 1) for j in range(6) for i in range(m)], 'leinen'), .92, .90, .86)
    um(teile[vor:], lambda x, y, z: (x, y, z * .66)); beide(lambda s: band(bogen((s * .372, .225, 0), (.030, .055), -90, 90, 6, (s, 0, 0), (0, 0, 1)), .014, .014, 'metall', ecken=5))
    o = ab(lambda: (beide(lambda s: band([(s * .105, 0, 0), (s * .105, .40, 0)], .030, .024, 'holz', fase=.005)), kasten((-.115, .115), (.30, .41), (-.013, .013), 'holz', .005), kasten((-.115, .115), (.03, .07), (-.012, .012), 'holz', .004), [band([(-.095, y, 0), (.095, y, 0)], .014, .020, 'zink', quer=(0, 1, 0), krumm=0, ecken=4) for y in (.09 + .023 * i for i in range(9))])); drehen(o, 28, achse='z'); drehen(o, 62); schieben(o, -.16, .06, -.02)
def blumentoepfe():
    for x, z, r, h in ((-.14, -.08, .14, .24), (.16, -.05, .11, .19), (.02, .16, .085, .14)):
        o = dreh([(0, r * .70), (h * .03, r * .74), (h * .74, r * .98), (h * .745, r * 1.10), (h * .97, r * 1.13), (h, r * 1.08), (h, r * .94), (h * .88, r * .90)], (x, 0, z), 'ton', 14, 'y', kante=(3, 4), offen=True); farbe(kreis(r * .93, h * .90, 'rinde', 10, m=(x, z)), .45, .36, .30)
def topf(): o = kuebel(.12, .168, .30, 14); beulen(o, (.10, .12, .11), .10, .015); farbe(kreis(.152, .265, 'rinde', 10), .45, .36, .30); beide(lambda s: band(bogen((s * .158, .215, 0), (.020, .035), -90, 90, 5, (s, 0, 0), (0, 0, 1)), .010, .010, 'metall', ecken=4))
def brotkorb():
    vor = len(teile); dreh([(0, .172), (.012, .178), (.115, .245), (.115, .228), (.05, .190), (.045, .001)], (0, 0, 0), 'korb', 20, 'y', offen=True); zopf(bogen((0, .118, 0), .238, 0, 360, 26, (1, 0, 0), (0, 0, 1)), .020)
    p = [((.215 + .035 * (i % 2)) * cos(a) if j else 0, (.100 if j == 1 else .108) + (.024 * sin(5 * a) + .01 if j == 1 else 0), (.215 + .035 * (i % 2)) * sin(a) if j else 0) for j in (0, 1) for i, a in enumerate(tau * k / 16 for k in range(16))]; farbe(netz(p, [(i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i) for i in range(16)], 'leinen'), 1., .96, .88); um(teile[vor:], lambda x, y, z: (x, y, z * .7))
    for x, y, z, g, l in ((-.10, .150, .02, 70, .115), (.0, .150, .0, 95, .12), (.10, .150, -.01, 80, .115), (-.045, .205, .01, 100, .11), (.06, .205, 0, 75, .11)):
        o = ab(lambda: (farbe(blob((0, 0, 0), (l, .046, .052), 'brot', (.5, .5, .42), 10, 6), .80, .62, .46), [farbe(band([(q + .5 * z, .0465 * math.sqrt(max(0, 1 - ((q + .5 * z) / l) ** 2 - (z / .052) ** 2)) - .0015, z) for z in (-.034, -.018, 0, .018, .034)], lambda t: .004 + .016 * sin(pi * t), .006, 'brot', quer=(1, 0, 0), zu=False), 1.45, 1.25, .95) for q in (-.060, -.020, .020, .060)])); drehen(o, g); schieben(o, x, y, z)
    um(teile[vor:], lambda x, y, z: (x, y, max(-.172, min(.172, z))))

def rad():
    def f():
        for x in (-.55, .55):
            reif((x, .36, 0), .333, .054, 'leinen', 26, 6, quer=(1, 0, 0), hoch=(0, 1, 0)); farbe(teile[-1], .075, .062, .055); reif((x, .36, 0), .306, .020, 'zink', 24, 4, quer=(1, 0, 0), hoch=(0, 1, 0)); [band([(x + .02 * cos(a + .8 * s), .36 + .02 * sin(a + .8 * s), s * .022), (x + .302 * cos(a), .36 + .302 * sin(a), 0)], .0055, .0055, 'zink', ecken=3, zu=False, krumm=0) for a, s in ((tau * k / 14, 1 if k % 2 else -1) for k in range(14))]
            dreh([(-.045, .010), (-.040, .022), (-.012, .018), (.012, .018), (.040, .022), (.045, .010)], (0, 0, 0), 'metall', 7, offen=True); um(teile[-1], lambda a, b, c: (x + c, .36 + b, a))
            b = bogen((x, .36, 0), .378, 20 if x > 0 else 35, 165 if x > 0 else 205, 12); farbe(band(b, .064, .013, 'metall', quer=(0, 0, 1), krumm=.002), .30, .30, .32); [farbe(band([(x, .36, s * .030), tuple(b[2 if x > 0 else 10] + Vector((0, 0, s * .022)))], .007, .007, 'metall', ecken=4), .4) for s in (-1, 1)]
        sw = lambda w, d=.042: farbe(band(w, d, d, 'metall', ecken=7), .30, .30, .33); sw([(-.05, .33, 0), (-.215, .90, 0)]); sw([(-.05, .33, 0), (.18, .60, 0), (.375, .82, 0)], .046); sw([(-.20, .865, 0), (.10, .885, 0), (.365, .90, 0)]); sw([(.345, 1.01, 0), (.375, .90, 0), (.405, .78, 0)], .050)
        beide(lambda s: (sw([(-.55, .36, s * .040), (-.30, .345, s * .045), (-.05, .33, s * .030)], .020), sw([(-.55, .36, s * .040), (-.36, .64, s * .035), (-.205, .86, s * .018)], .018), sw([(.405, .79, s * .030), (.455, .62, s * .040), (.55, .36, s * .040)], .024)))
        dreh([(-.040, .001), (-.038, .092), (-.030, .098), (-.026, .092), (-.026, .050)], (0, 0, 0), 'metall', 16, kante=(2,), offen=True); um(teile[-1], lambda a, b, c: (-.05 + c, .33 + b, -a)); farbe(teile[-1], .8); band([(-.05, .426, .034), (-.30, .415, .046), (-.55, .398, .046)], .008, .012, 'metall'); band([(-.05, .236, .034), (-.30, .29, .046), (-.55, .322, .046)], .008, .012, 'metall')
        for s, a in ((1, -.9), (-1, 2.24)): e = Vector((-.05 + .165 * cos(a), .33 + .165 * sin(a), s * .060)); band([(-.05, .33, s * .045), e], .018, .014, 'metall', ecken=5); kasten((e.x - .045, e.x + .045), (e.y - .012, e.y + .012), (s * .068, s * .130), 'metall', .005); farbe(teile[-1], .45)
        band([(-.215, .88, 0), (-.225, .97, 0)], .022, .022, 'zink', ecken=6); q = [(-.39, .075), (-.37, .095), (-.30, .100), (-.20, .050), (-.10, .022), (-.085, .001)]; umr = q + [(x, -z) for x, z in q[-2::-1]]; o = platte([(x, z) for x, z in umr], 0, .044, 'koffer', .014); um(o, lambda x, y, z: (x, 1.005 + z + .10 * (x + .20) ** 2 * 4 - .012 * (abs(y) > .06), y)); farbe(o, .78, .62, .52); [reif((x_, .955, z), .020, .008, 'zink', 7, 4) for x_, z in ((-.33, .05), (-.33, -.05))]
        band([(.345, 1.0, 0), (.335, 1.06, 0)], .026, .026, 'zink', ecken=6); band([(.12, .985, .285), (.22, 1.035, .285), (.315, 1.065, .20), (.345, 1.06, 0), (.315, 1.065, -.20), (.22, 1.035, -.285), (.12, .985, -.285)], .021, .021, 'zink', quer=(0, 1, 0), ecken=6); beide(lambda s: farbe(band([(.105, .978, s * .285), (.215, 1.032, s * .285)], .034, .034, 'koffer', ecken=7), .55, .45, .40))
        dreh([(-.045, .012), (-.030, .042), (.010, .056), (.030, .058), (.034, .050)], (.42, .955, 0), 'messing', 10, kante=(3,), offen=True); farbe(flach([(.451, .955 + .051 * sin(tau * k / 10), .051 * cos(tau * k / 10)) for k in range(10)], 'leinen', [(.5 + .3 * cos(tau * k / 10), .5 + .3 * sin(tau * k / 10)) for k in range(10)], (1, 0, 0)), 1.2, 1.1, .85); dreh([(0, .030), (.012, .028), (.022, .016), (.024, .001)], (.27, 1.055, -.22), 'messing', 8, 'y', offen=True); dreh([(0, .030), (.0, .001)], (.27, 1.055, -.22), 'messing', 8, 'y', offen=True)
        kasten((-.335, -.245), (.815, .905), (-.045, .045), 'koffer', .014); farbe(teile[-1], .55, .45, .40); farbe(band([(-.42, .795, 0), (-.68, .80, 0)], .11, .012, 'metall', quer=(0, 0, 1)), .4); beide(lambda s: farbe(band([(-.66, .80, s * .045), (-.555, .37, s * .046)], .009, .009, 'metall', ecken=4), .4)); farbe(band([(-.43, .30, .05), (-.40, .012, .17)], .018, .018, 'metall', ecken=5), .5)
    drehen(ab(f), -9, achse='x')
def fahrradstaender():
    [band([(-1.2, y, z), (0, y + .006, z), (1.2, y, z)], .085, .085, 'holz', fase=.014, krumm=.005) for y, z in ((.05, .13), (.05, -.13), (.30, -.10))]
    for x in (-1., -.5, 0, .5, 1.): [band([(x + s * .052, .06, .13), (x + s * .052, .24, .06), (x + s * .052, .33, -.06), (x + s * .052, .30, -.11)], .026, .016, 'metall', fase=.003) for s in (-1, 1)]; [band([(x + s * .052, .05, -.13), (x + s * .052, .31, -.10)], .030, .030, 'holz', ecken=6) for s in (-1, 1)]
    beide(lambda s: kasten((s * 1.10, s * 1.18), (0, .06), (-.18, .18), 'holz', .010))
def klapptafel():
    def seite(s):
        def f():
            beide(lambda q: kasten((q * .245, q * .300), (-.965, 0), (-.018, .018), 'holz', .007)); [kasten((-.25, .25), y, (-.016, .016), 'holz', .006) for y in ((-.075, -.010), (-.86, -.79))]; kasten((-.25, .25), (-.80, -.06), (-.012, -.007), 'holz', 0); flach([(-.247, -.795, .006), (.247, -.795, .006), (.247, -.070, .006), (-.247, -.070, .006)], 'tafel1' if s > 0 else 'tafel2', [(.10, .01), (.90, .01), (.90, .99), (.10, .99)], (0, 0, 1)); farbe(teile[-1], 1.25)
            kasten((-.10, .10), (-.800, -.788), (.012, .042), 'holz', .003); farbe(band([(-.03, -.780, .030), (.03, -.780, .028)], .012, .012, 'leinen', ecken=5), 1.3)
        o = ab(f); farbe(o[:-3], .72, .64, .58)
        if s < 0: drehen(o, 180)
        drehen(o, -s * 13, achse='x'); schieben(o, 0, .945, s * .022)
    beide(seite); [band([(x, .925, -.03), (x, .955, 0), (x, .925, .03)], .05, .012, 'metall', quer=(1, 0, 0)) for x in (-.2, .2)]; beide(lambda s: band([(s * .272, .40, -.13), (s * .272, .34, 0), (s * .272, .40, .13)], .010, .010, 'metall', ecken=4))
def pumpe():
    dreh([(0, .205), (.05, .205), (.075, .180), (.09, .150), (.14, .135), (.60, .122), (.61, .140), (.65, .142), (.66, .122), (.90, .118), (.915, .150), (.955, .155), (.97, .122), (1.0, .112), (1.50, .108), (1.515, .150), (1.555, .160), (1.60, .158), (1.66, .125), (1.72, .070), (1.75, .040), (1.77, .052), (1.80, .050), (1.83, .030), (1.86, .012), (1.88, .001)], (0, 0, 0), 'gruen', 16, 'y', kante=(1, 7, 11, 16, 21), offen=True); [niet((.17 * cos(a), .055, .17 * sin(a)), .020, 'y') for a in (tau * k / 6 for k in range(6))]
    band([(0, 1.10, .08), (0, 1.10, .24), (0, 1.075, .36), (0, 1.00, .425), (0, .92, .435)], lambda t: .115 - .02 * t, lambda t: .115 - .02 * t, 'gruen', quer=(1, 0, 0), ecken=9); dreh([(0, .056), (.02, .062), (.04, .056)], (0, .91, .435), 'messing', 9, 'y', offen=True); band([(0, 1.10, .13), (0, 1.10, .165)], .15, .15, 'gruen', quer=(1, 0, 0), ecken=9)
    beide(lambda s: kasten((s * .028, s * .046), (1.42, 1.60), (-.21, -.10), 'gruen', .006)); band([(.0, 1.44, -.04), (.0, 1.53, -.17), (.0, 1.565, -.34), (.0, 1.47, -.47), (.0, 1.22, -.53), (.0, .90, -.545), (.0, .78, -.56)], lambda t: .050 - .012 * t, lambda t: .060 - .020 * t, 'gruen', quer=(1, 0, 0), fase=.008); band([(0, .80, -.555), (0, .66, -.575)], .050, .050, 'holz', quer=(1, 0, 0), ecken=8); dreh([(-.056, .018), (.056, .018)], (0, 1.52, -.155), 'messing', 7)
    def trog():
        for s in (-1, 1): kasten((s * .285, s * .41), (0, .50), (.20, 1.24), 'stein', .050, .012); kasten((-.33, .33), (0, .495), (.72 + s * .43, .72 + s * .535), 'stein', .046, .010)
        kasten((-.30, .30), (.02, .10), (.25, 1.2), 'stein', 0)
    farbe(ab(trog), .46, .56, .68)
def bettzeug():
    for s, c in ((-1, ((.98, .96, .90),) * 2), (1, ((.94, .94, .92), (.50, .62, .80)))):
        weg = [(-.13, .19), (-.02, .255), (.09, .235), (.165, .13), (.185, -.05), (.180, -.25), (.150, -.40), (.10, -.435), (.045, -.40), (.030, -.20), (.028, .02), (-.02, .06), (-.13, .06)]; n = 12; m = len(weg); p = []
        for i in range(n + 1): u = i / n; b = 1 - abs(2 * u - 1) ** 4 * .42; p += [(s * .235 + (u - .5) * .455 + .008 * sin(9 * y), .06 + (y - .06) * (.90 + .10 * b) + .014 * sin(7 * u + 5 * z), .06 + (z - .06) * b + .010 * sin(17 * u + 8 * y)) for z, y in weg]
        o = netz(p, [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n) for k in range(m)] + [tuple(range(m)), tuple(range(n * m, n * m + m))], 'leinen'); d = o.data.color_attributes['Farbe'].data
        for g in o.data.polygons: x = sum(o.data.vertices[v].co.x for v in g.vertices) / len(g.vertices); q = c[int((x - s * .235 + .2275) / .455 * n) % 2]; [setattr(d[l], 'color', (*[a * b for a, b in zip(d[l].color, q)], 1)) for l in g.loop_indices]
        beide(lambda t: farbe(band([(s * .235 + t * .232, -.36, .13), (s * .235 + t * .234, -.1, .12), (s * .235 + t * .232, .16, .08)], .012, .012, 'leinen', ecken=4), .8))
def briefkasten():
    blau = (.045, .125, .56); farbe(kasten((-.17, .17), (.99, 1.505), (.012, .200), 'zink', .020, .002), *blau); flach([(-.155, 1.003, .2025), (.155, 1.003, .2025), (.155, 1.455, .2025), (-.155, 1.455, .2025)], 'post', [(.055, .03), (.945, .03), (.945, 1.), (.055, 1.)], (0, 0, 1)); farbe(teile[-1], 1.4)
    o = farbe(kasten((-.20, .20), (1.505, 1.575), (0, .245), 'zink', .020, .002), *blau); um(o, lambda x, y, z: (x, y + .030 * (1 - (x / .2) ** 2) * (y > 1.54) - .10 * z * (y > 1.54), z))
    farbe(kasten((-.115, .115), (1.425, 1.462), (.196, .2085), 'metall', .002, 0), .16); kasten((-.135, .135), (1.455, 1.490), (.200, .226), 'messing', .006, .001); um(teile[-1], lambda x, y, z: (x, y - .35 * max(0, z - .205), z)); farbe(kasten((-.012, .012), (1.02, 1.045), (.204, .210), 'metall', .002, 0), .5); beide(lambda s: kasten((s * .10, s * .14), (.93, 1.0), (0, .03), 'metall', .004))
def huehnerstall():
    for s in (-1, 1):
        for i in range(4):
            y0, y1 = .225 + .20 * i, .418 + .20 * i
            if s > 0 and i in (0, 1): [kasten(x, (y0, y1), (.375, .405), 'bretter', .007) for x in ((-.65, -.47), (-.17, .65))]   # vorn ist das Schlupfloch
            else: kasten((-.65, .65), (y0, y1), (s * .375, s * .405), 'bretter', .007)
            kasten((s * .622, s * .652), (y0, y1), (-.385, .385), 'bretter', .007)
        o = platte([(-.40, 1.015), (.40, 1.015), (0, 1.325)], 0, .030, 'bretter', .006); um(o, lambda x, y, z: (s * .637 + z, y, x)); [kasten((x - .04, x + .04), (0, 1.02), (s * .30, s * .37), 'holz', .010) for x in (-.60, .60)]
        for i in range(3): a, b = i / 3 - .02, (i + 1) / 3 + .03; q = lambda t, d: (1.355 - .365 * t + d, s * .58 * t); y0, z0 = q(a, .012 + .012 * (2 - i)); y1, z1 = q(b, .012 + .012 * (2 - i) + .016); farbe(band([(-.76 + w_.uniform(-.02, .02), (y0 + y1) / 2, (z0 + z1) / 2), (.76 + w_.uniform(-.02, .02), (y0 + y1) / 2, (z0 + z1) / 2)], .024, math.hypot(y1 - y0, z1 - z0), 'bretter', quer=Vector((0, .58, s * .365)).normalized(), fase=.006), .62, .54, .50)
    farbe(band([(-.77, 1.385, 0), (.77, 1.38, 0)], .10, .05, 'holz', quer=(0, 0, 1), fase=.014), .7); farbe(kasten((-.48, -.16), (.23, .64), (.34, .362), 'holz', 0), .10); [band([(x, .22, .412), (x, .65, .412)], .045, .024, 'holz', fase=.006) for x in (-.485, -.155)]; band([(-.52, .645, .412), (-.12, .645, .412)], .05, .024, 'holz', quer=(0, 1, 0), fase=.006); kasten((-.62, .62), (.20, .24), (-.37, .37), 'holz', 0)
    band([(-.32, .235, .40), (-.32, .015, 1.06)], .24, .026, 'bretter', quer=(1, 0, 0), fase=.006); [band([(-.42, .238 - .333 * t + .022, .40 + t), (-.22, .238 - .333 * t + .022, .40 + t)], .022, .018, 'holz', quer=(0, 1, 0)) for t in (.10, .22, .34, .46, .58)]; kasten((.18, .50), (.52, .56), (.400, .420), 'metall', .003); [band([(x, .54, .41), (x, .82, .41)], .010, .010, 'metall', ecken=4) for x in (.22, .28, .34, .40, .46)]; farbe(kasten((.19, .49), (.55, .82), (.400, .407), 'holz', 0), .12); kasten((.18, .50), (.81, .85), (.400, .420), 'metall', .003)

ALLES = [eimer, korb, schemel, stuhl, tisch, truhe, koffer, buecherstapel, saecke, mehlsaecke, kohlensaecke, kohlenhaufen, sandhaufen, schaufel, besen, leiter, hackklotz, milchkannen, zinkwanne, blumentoepfe, ('blumen_dahlie', topf), ('blumen_aster', topf), ('blumen_sonne', topf), brotkorb, rad, fahrradstaender, klapptafel, pumpe, bettzeug, briefkasten, huehnerstall]
RUND = ('apfel', 'kartoffel', 'brot', 'leinen', 'sack', 'zink', 'korb', 'reisig', 'ton'); fertige = []
for nr, b in enumerate(ALLES):
    name, bauen = b if isinstance(b, tuple) else (b.__name__, b); neu(name); bauen(); fertige.append(verbinden(name, .004 if name in ('rad', 'briefkasten', 'buecherstapel', 'schemel', 'zinkwanne') else .009, nr * 7.3, rund=RUND)); zeigen(fertige[-1])
backen(fertige); farbe(fertige, .625); speichern(fertige, os.path.join(KARTE, 'stadt', 'kleinkram.glb'))
