# Gezeichneter Stadtplan für die Minimap. Bauen: python spiel/werkstatt/plan.py -> spiel/bilder/plan.webp (braucht numpy und pillow)
# Liest die fertige Stadt nur aus: Dächer, Boden und Bäume aus karte/stadt/kacheln, offene Häuser aus karte/innen. Nach einem Neubau der Karte noch einmal laufen lassen.
# Ausschnitt und Maßstab stehen auch oben in spiel/minimap.gd.
import glob, json, os, struct, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HIER = os.path.dirname(os.path.abspath(__file__)); KARTE = os.path.join(HIER, '..', '..', 'karte'); ZIEL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, '..', 'bilder')
X0, Z0, WEIT, N, F = -542, -683, 1152, 2304, 2   # linke obere Ecke und Seitenlänge in m, Bildpunkte, Überabtastung
M = N * F / WEIT; r = np.random.default_rng(1926)
def lies(p): return json.load(open(os.path.join(KARTE, p), encoding='utf8'))
def px(p): return ((np.asarray(p, 'float64') - (X0, Z0)) * M)
def bild(art='L'): b = Image.new(art, (N * F, N * F)); return b, ImageDraw.Draw(b)
def f32(b): return np.asarray(b, 'float32')
def klein(b): return f32(b.resize((N, N), Image.BOX)) / 255
def weich(a, s): return f32(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(s))) / 255
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rauschen(z): return f32(Image.fromarray(r.random((z, z)).astype('float32')).resize((N, N), 3))
def farbe(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], 'float32') / 255

ART = {5126: 'f4', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5121: 'u1'}; ZAHL = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def netze(p, namen):   # Dreiecke je Material: Ort, Farbe, UV
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); b = b[28 + n:]
    def feld(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; d = np.dtype('<' + ART[a['componentType']]); k = ZAHL[a['type']]; s = v.get('byteStride', d.itemsize * k); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        w = np.ndarray((a['count'], k), d, b, o, (s, d.itemsize)); return w / np.iinfo(d).max if a.get('normalized') else w
    for kn in j['nodes']:
        if 'mesh' not in kn: continue
        w, x_, y_, z_ = (lambda q: (q[3], *q[:3]))(kn.get('rotation', [0, 0, 0, 1])); s_, t_ = np.array(kn.get('scale', [1, 1, 1])), np.array(kn.get('translation', [0, 0, 0]))
        dreh = np.array([[1 - 2 * (y_ * y_ + z_ * z_), 2 * (x_ * y_ - z_ * w), 2 * (x_ * z_ + y_ * w)], [2 * (x_ * y_ + z_ * w), 1 - 2 * (x_ * x_ + z_ * z_), 2 * (y_ * z_ - x_ * w)], [2 * (x_ * z_ - y_ * w), 2 * (y_ * z_ + x_ * w), 1 - 2 * (x_ * x_ + y_ * y_)]])
        for q in j['meshes'][kn['mesh']]['primitives']:
            name = j['materials'][q['material']]['name'] if 'material' in q else ''
            if name in namen: i = feld(q['indices'])[:, 0].reshape(-1, 3); a = q['attributes']; yield name, (feld(a['POSITION'])[i] * s_) @ dreh.T + t_, *(feld(a[k])[i] if k in a else None for k in ('COLOR_0', 'TEXCOORD_0'))

haus, zh = bild(); nr, zn = bild(); gross_, zg = bild(); gras, zr = bild(); wasser, zw = bild(); haupt, zs = bild(); kies, zk = bild(); da, zd = bild()
for p in sorted(glob.glob(os.path.join(KARTE, 'stadt/kacheln/*.glb'))) + [os.path.join(KARTE, 'stadt/markt.glb')]:
    eigen = os.path.basename(p).startswith(('h_', 'markt'))   # im Markt: das Alte Rathaus
    for name, o, c, uv in netze(p, ('ziegel', 'schiefer', 'boden')):
        if p.endswith('markt.glb'): o = np.stack([47.3 + o[..., 2], o[..., 1], 5.2 - o[..., 0]], -1)   # steht gedreht in der Welt, siehe karte.gd
        e = px(o[:, :, [0, 2]]); normale = np.cross(o[:, 1] - o[:, 0], o[:, 2] - o[:, 0]); flach = np.abs(normale[:, 1]) > .12 * np.linalg.norm(normale, axis=1)
        if name == 'boden':
            cm, um = c.mean(1), uv.mean(1)[:, 0]
            for q, g, w, u in zip(e, cm[:, 0], cm[:, 2], um):
                q = [tuple(t) for t in q]; zd.polygon(q, 255); zr.polygon(q, int(255 * g)); zw.polygon(q, int(255 * w)); zs.polygon(q, int(255 * min(max(u, 0), 1))); zk.polygon(q, int(255 * min(max(-u, 0), 1)))
        else:
            kode = (c[:, 0, 3] * 255).round().astype(int) if c is not None else np.zeros(len(e), int)
            for q, k in zip(e[flach], kode[flach]):
                q = [tuple(t) for t in q]; zh.polygon(q, 255); zn.polygon(q, int(20 + k * 97 % 230))
                if eigen: zg.polygon(q, 255)
haus = haus.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # Löcher von Schornsteinen und Gauben
# Türme der Kirchen liegen in der gewöhnlichen Kachel und gehören doch dazu
rein, ze = bild()
for n, g in lies('innen/gross/orte.json').items():
    o, e = np.array(g['o'])[[0, 2]], np.array(g['e1'])
    ringe = [np.array(u['ring']) for u in lies('innen/gross/%s.json' % n)['umrisse']]
    # e1 zeigt am Haus entlang, die zweite Achse steht senkrecht darauf und zeigt ins Haus: die Seite, auf der die Dächer liegen
    def lage(s): b, z = bild(); [z.polygon([tuple(p) for p in px(o + q[:, :1] * e + q[:, 1:] * s * np.array([-e[1], e[0]]))], 255) for q in ringe]; return b
    a = max((lage(1), lage(-1)), key=lambda b: (f32(b.resize((N // 4, N // 4))) * f32(gross_.resize((N // 4, N // 4)))).sum()); rein.paste(255, mask=a.filter(ImageFilter.MaxFilter(9)))
gross_.paste(255, mask=Image.fromarray(np.minimum(np.asarray(rein), np.asarray(haus)))); nr.paste(10, mask=gross_)
print('Kacheln gelesen')
offen, zo = bild()
for h in lies('innen/haeuser.json').values(): zo.polygon([tuple(p) for p in px(h['umriss'])], 255)
offen = f32(offen.filter(ImageFilter.MaxFilter(5))) * (f32(haus) > 0)
baum = []
for k in lies('stadt/stadt.json')['kacheln']:
    a = np.fromfile(os.path.join(KARTE, 'stadt/kacheln', k['n'] + '.bin'), '<f4').reshape(-1, 16); i = 0
    for typ, zahl in k['m']:
        if typ in ('baum', 'linde', 'obstbaum'): baum += [(x, z, 1.7 if typ == 'obstbaum' else 2.7) for x, z in a[i:i + zahl][:, [3, 11]]]
        i += zahl

# Umrisse: überall, wo ein Dach aufhört oder eine andere Hausnummer beginnt
hk = klein(haus); kante = np.zeros((N * F, N * F), 'uint8'); a = np.asarray(nr.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MedianFilter(11))).astype(int) * (f32(haus) > 0)
kante[:, 1:] |= (np.abs(np.diff(a, axis=1)) > 0).astype('uint8') * 255; kante[1:] |= (np.abs(np.diff(a, axis=0)) > 0).astype('uint8') * 255
kante[:, 1:] |= (np.abs(np.diff(offen, axis=1)) > 0).astype('uint8') * 255; kante[1:] |= (np.abs(np.diff(offen, axis=0)) > 0).astype('uint8') * 255
strich = klein(Image.fromarray(kante).filter(ImageFilter.MaxFilter(3))); aussen = klein(Image.fromarray(np.asarray(haus.filter(ImageFilter.MaxFilter(5))) - np.minimum(np.asarray(haus.filter(ImageFilter.MinFilter(3))), np.asarray(haus.filter(ImageFilter.MaxFilter(5))))))

g1, g2, g3, g4 = rauschen(6), rauschen(40), rauschen(300), rauschen(1100); TINTE = farbe('3a2418')
def misch(a, b, t): return a + (b - a) * t[..., None]
def voll(h): return np.broadcast_to(farbe(h), (N, N, 3))
papier = misch(misch(voll('ecd9ad'), voll('d9bb82'), np.clip(.9 * g1 - .15 + .35 * (g2 - .5), 0, 1)), voll('b98f58'), .25 * stufe(.62, .95, g2)) * (.965 + .07 * g4)[..., None]
def lasur(b, h, a, stark): return misch(b, b * farbe(h) * 1.12, np.clip(a * (stark + .28 * (g3 - .5)), 0, 1))   # wie dünne Wasserfarbe, am Rand etwas satter
def rand(a): return a * (1 + .9 * (1 - weich(a, 3)))
gr, wa, ha, ki, bo = stufe(.35, .6, weich(klein(gras), .8)), stufe(.35, .6, weich(klein(wasser), .8)), weich(klein(haupt), .8), weich(klein(kies), .8), klein(da)
b = papier; b = lasur(b, 'a9b77e', rand(gr) * (1 - wa), .62); b = lasur(b, '86aab0', rand(wa), .95); b = misch(b, voll('f8ebc6'), .55 * np.clip(bo - gr - wa - hk, 0, 1)); b = misch(b, voll('fff6d9'), .45 * ha * (1 - hk)); b = lasur(b, 'e2c796', ki, .5)
ufer = np.clip(weich(wa, .6) * (1 - weich(wa, .6)) * 4, 0, 1); b = misch(b, voll('4a6468'), ufer * .6)
bz, zb = bild(); bs, zt = bild()
for x, z, g in baum:
    (u, v), g = px((x, z)), g * M
    zt.ellipse((u - g * .8, v - g * .6, u + g * 1.25, v + g * 1.4), 255); zb.ellipse((u - g, v - g, u + g, v + g), 255)
bs, bz = klein(bs), klein(bz); b = misch(b, b * .72, bs * (1 - hk) * .7); b = misch(b, misch(voll('8d9c62'), voll('6f8350'), g3), bz * (1 - hk) * .85); b = misch(b, voll('46502f'), np.clip(weich(bz, .7) * (1 - weich(bz, .7)) * 3.4, 0, 1) * (1 - hk) * .55)
# Häuser: geschlossen in blassem Braun mit Schraffur, offene ziegelrot, die großen Gebäude dunkelrot
schatten = np.roll(hk, (3, 3), (0, 1)); b = misch(b, b * .6, np.clip(schatten - hk, 0, 1) * .8)
y, x = np.mgrid[0:N, 0:N]; schraff = stufe(.2, .9, np.sin((x + y) * 1.15 + 3 * g2)); of, gb = klein(Image.fromarray(offen.astype('uint8'))), klein(gross_)
ton = misch(voll('c3a47c'), voll('ad8a63'), np.clip(.55 * schraff + .5 * (g3 - .3), 0, 1)); ton = misch(ton, misch(voll('d9693c'), voll('c04f2c'), g3), stufe(.3, .7, of)); ton = misch(ton, misch(voll('9c3a2e'), voll('842a26'), g3), stufe(.3, .7, gb))
b = misch(b, ton * (.94 + .1 * g4)[..., None], hk); b = misch(b, np.broadcast_to(TINTE, b.shape), np.clip(strich * .5 * hk + aussen * .85, 0, 1) * (.8 + .3 * (g3 - .5)))
# Das Gänseliesel: ein kleines Becken mit Rand
u, v = (np.array((63.54, 7.2)) - (X0, Z0)) * N / WEIT; d = np.hypot(x - u, y - v); b = misch(b, np.broadcast_to(TINTE, b.shape), stufe(9.6, 8.6, d)); b = misch(b, voll('efe0b8'), stufe(7.8, 7, d)); b = misch(b, voll('5f97a5'), stufe(5.6, 4.6, d)); b = misch(b, np.broadcast_to(TINTE, b.shape), stufe(2.6, 1.6, d))
# Hinter dem gebauten Rand läuft die Zeichnung ins leere Papier aus
b = misch(papier, b, stufe(.25, .75, weich(np.maximum(bo, hk), 7) + .3 * (g2 - .5))); Image.fromarray((b.clip(0, 1) * 255 + .5).astype('uint8')).save(os.path.join(ZIEL, 'plan.webp'), quality=90, method=6)
print('Plan fertig, %d Bäume' % len(baum))
