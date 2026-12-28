# Taschenuhr für die Lebensanzeige und der Messingring der Minimap, gemalt wie der Rest der Stadt. Bauen: python spiel/werkstatt/uhr.py -> spiel/bilder/uhr*.png (braucht numpy und pillow)
# uhr.png: Kette, Gehäuse und Zifferblatt. uhr_vorn.png: Zeiger und Glas, liegen über der Farbe.
# plan_ring.png: Ring um die Minimap, 420 Punkte breit, Öffnung bis 178 von 210. plan_rose.png: Himmelsrichtungen darauf, drehen sich mit. plan_pfeil.png: der Spieler.
# uhr_farbe_0 bis 2: Farbe auf je einem Drittel. Hell und Dunkel ist die Malerei, die Deckkraft ist die Dicke der Farbe, taschenuhr.gd lässt sie damit eintrocknen.
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
B, H, F = 420, 520, 3   # Breite, Höhe, Überabtastung
MX, MY, RA, RI = 225, 315, 178, 143   # Mitte, Rand außen, Zifferblatt
Y, X = np.mgrid[0:H * F, 0:B * F].astype('float32') / F
dx, dy = X - MX, Y - MY; R = np.hypot(dx, dy); W = np.arctan2(dy, dx)
r = np.random.default_rng(1926)
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def misch(a, b, t): return a + (b - a) * t[..., None]
def farbe(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], 'float32') / 255
def rauschen(z): return np.asarray(Image.fromarray(r.random((int(z * H / B) + 1, z)).astype('float32')).resize((B * F, H * F), 3))
grob, mittel, fein = rauschen(5), rauschen(16), rauschen(70)
strich = np.asarray(Image.fromarray(r.random((26, 150)).astype('float32')).resize((B * F, H * F), 3))   # breite Pinselbahnen
TINTE, GD, GM, GH = farbe('2b1a14'), farbe('6b3f1c'), farbe('c08a35'), farbe('ffe39a')
bild = np.zeros((H * F, B * F, 3), 'float32'); deck = np.zeros((H * F, B * F), 'float32')
def legen(f, a):
    global bild, deck
    n = a + deck * (1 - a); bild = (f * a[..., None] + bild * (deck * (1 - a))[..., None]) / np.maximum(n, 1e-5)[..., None]; deck = n
def gold(licht):   # licht -1 bis 1
    l = np.clip(licht + .22 * (mittel - .5) + .16 * (strich - .5), -1, 1)
    return misch(misch(np.broadcast_to(GD, bild.shape), GM, stufe(-.7, .1, l)), GH, stufe(.25, .95, l))
def ring(x, y, w, a, b, dick, lichtrichtung=-2.2):   # ein Kettenglied oder der Bügel: Ellipse als Draht
    u, v = (X - x) * np.cos(w) + (Y - y) * np.sin(w), -(X - x) * np.sin(w) + (Y - y) * np.cos(w)
    q = np.hypot(u / a, v / b); d = np.abs(q - 1) * min(a, b)
    legen(np.broadcast_to(TINTE, bild.shape), stufe(dick + 2.4, dick + 1.2, d))
    legen(gold((q - 1) * min(a, b) / dick * np.cos(np.arctan2(Y - y, X - x) - lichtrichtung) + .1), stufe(dick + .4, dick - .6, d))
# Kette nach links oben aus dem Bild
for i in range(9, -1, -1):
    t = i / 9; ring(MX - 26 - 190 * t, 84 - 58 * t + 60 * np.sin(t * np.pi), np.arctan2(-58 + 188 * np.cos(t * np.pi), -190), 15, 8.5 if i % 2 else 5, 3.2)
ring(MX, 96, 0, 33, 30, 6)
kr = np.maximum(np.abs(X - MX) - 19, np.abs(Y - 128) - 14)   # Krone mit Rillen
legen(np.broadcast_to(TINTE, bild.shape), stufe(3, 1.5, kr)); legen(gold(.6 * np.sin((X - MX) * 1.05) - (X - MX) / 40), stufe(.5, -.8, kr))
# Gehäuse
buckel = r.uniform(-1, 1, 6); krumm = sum(b * np.sin((k + 2) * W + k * 1.7) for k, b in enumerate(buckel)) * .7
legen(np.broadcast_to(TINTE, bild.shape), stufe(RA + 3.5, RA + 2, R + krumm))
kante = (R - (RA + RI) / 2) / ((RA - RI) / 2); licht = np.cos(W + 2.2)
legen(gold(kante * licht * 1.1 + .25 * np.cos(3 * W + 1) * (np.abs(kante) < .5)), stufe(RA + .6, RA - .8, R + krumm))
legen(np.broadcast_to(GD * .6, bild.shape), stufe(2.4, 1, np.abs(R - (RA + RI) / 2 - 3 + .5 * krumm)) * .75)
legen(np.broadcast_to(TINTE, bild.shape), stufe(RI + 3, RI + 1.5, R))
blatt = misch(np.broadcast_to(farbe('f3e3bd'), bild.shape), farbe('d6b57c'), np.clip(stufe(60, RI, R) * .5 + .7 * (grob - .5) + .25 * (strich - .5), 0, 1))
blatt = misch(blatt, farbe('8a5a3a'), stufe(RI - 16, RI, R + 8 * np.cos(W + 2.2)) * .55); legen(blatt, stufe(RI + .5, RI - .8, R))
# Drittel, Minuten und Ziffern
lage = Image.new('L', (B * F, H * F)); z = ImageDraw.Draw(lage)
def pt(w, d): return (MX + d * np.cos(w)) * F, (MY + d * np.sin(w)) * F
for i in range(60):
    w = i * np.pi / 30; z.line([pt(w, RI - 7), pt(w, RI - (17 if i % 5 == 0 else 12))], fill=230, width=int((3.4 if i % 5 == 0 else 1.6) * F))
for i in range(3): z.line([pt(np.pi * (2 * i / 3 - .5), 24), pt(np.pi * (2 * i / 3 - .5), 86)], fill=120, width=int(2 * F))
schrift = ImageFont.truetype('georgiab.ttf', 27 * F)
for i, s in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
    g = Image.new('L', (120 * F, 50 * F)); ImageDraw.Draw(g).text((60 * F, 25 * F), s, fill=255, font=schrift, anchor='mm'); w = i * np.pi / 6 - np.pi / 2
    g = g.rotate(-np.degrees(w + np.pi / 2), 3, expand=True); x, y = pt(w, RI - 34); lage.paste(255, (int(x - g.width / 2), int(y - g.height / 2)), g)
legen(np.broadcast_to(TINTE, bild.shape), np.asarray(lage, 'float32') / 255 * (.78 + .3 * mittel).clip(0, 1))
def speichern(name, f, a):
    # Farben mit Deckkraft gewichtet verkleinern, sonst gibt es dunkle Säume
    k = np.dstack([f * a[..., None], a]).reshape(H, F, B, F, 4).mean((1, 3)); k[..., :3] /= np.maximum(k[..., 3:], 1e-4)
    Image.fromarray((k.clip(0, 1) * 255 + .5).astype('uint8')).save(os.path.join(ZIEL, name), optimize=True)
speichern('uhr.png', bild, deck)
# Zeiger und Glas
bild[:] = 0; deck[:] = 0
def zeiger(w, l, b):
    u, v = dx * np.cos(w) + dy * np.sin(w), -dx * np.sin(w) + dy * np.cos(w); t = np.clip(u / l, 0, 1); breit = b * (1 - .75 * t) + 4.5 * np.exp(-((u - l * .62) / 9) ** 2)
    d = np.where((u > -20) & (u < l), np.abs(v) - breit, 99); legen(np.broadcast_to(TINTE, bild.shape), stufe(.8, -.4, d)); legen(np.broadcast_to(farbe('6d5040'), bild.shape), stufe(0, -1.2, d + 1.6) * (v < 0) * .8)
zeiger(np.radians(-150), 66, 4.2); zeiger(np.radians(-30), 100, 3.4)
legen(np.broadcast_to(TINTE, bild.shape), stufe(10, 9, R)); legen(gold(-(dx + dy) / 9), stufe(8, 7, R))
glanz = stufe(RI - 6, RI - 12, R) * stufe(-6, 6, np.hypot(dx - 34, dy - 44) - RI * .98) * (.7 + .5 * strich)
legen(np.ones_like(bild), glanz.clip(0, 1) * .34); speichern('uhr_vorn.png', bild, deck)
# Farbe: ein Drittel vom Zifferblatt mit unruhigem Rand, dazu ein paar Spritzer auf dem Gold
for i in range(3):
    n1, n2, n3 = rauschen(9), rauschen(26), rauschen(60); m = np.pi * (2 * i / 3 - .5 + 1 / 3); w = np.angle(np.exp(1j * (W - m)))
    d = np.minimum((np.pi / 3 - np.abs(w)) * np.maximum(R, 25), RI - 2 - R) + 20 * (n1 - .5) + 9 * (n2 - .5) - 3; d = np.minimum(d, RI + 1 - R)
    for _ in range(16):
        q, l, g = m + r.uniform(-.95, .95), r.uniform(RI - 20, RA + 6), r.uniform(1.5, 6.5) ** 1.1
        d = np.maximum(d, g - np.hypot(X - MX - l * np.cos(q), (Y - MY - l * np.sin(q)) * .85))
    dick = np.clip(d / 34, 0, 1) ** .6 * (.72 + .28 * n1) * (d > 0); g1, g0 = np.gradient(np.asarray(Image.fromarray((dick * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(5)), 'float32') / 255 * 40)[::-1]
    hell = np.clip(.83 - .55 * (g1 + g0) + .16 * (n2 - .5) + .12 * (strich - .5), .45, 1)
    speichern(f'uhr_farbe_{i}.png', np.repeat(hell[..., None], 3, 2), dick)

# Ring der Minimap: oben ins Bild gelegt, gespeichert werden nur die oberen 420 Punkte
def quadrat(name, f, a): speichern(name, f, a); p = os.path.join(ZIEL, name); Image.open(p).crop((0, 0, B, B)).save(p, optimize=True)
dx, dy = X - 210, Y - 210; R = np.hypot(dx, dy); W = np.arctan2(dy, dx); licht = np.cos(W + 2.2); bild[:] = 0; deck[:] = 0
legen(np.zeros_like(bild), stufe(150, 180, R) * stufe(182, 180, R) * .38)   # Schatten auf dem Papier
legen(np.broadcast_to(TINTE, bild.shape), stufe(208.5, 207, R + krumm * .5) * stufe(174, 175.5, R))
legen(gold((R - 191.5) / 15 * licht * 1.1), stufe(206, 204.6, R + krumm * .5) * stufe(177, 178.4, R))
legen(np.broadcast_to(GD * .55, bild.shape), stufe(1.8, .8, np.abs(R - 201)) * .7); legen(np.broadcast_to(GD * .55, bild.shape), stufe(1.6, .7, np.abs(R - 181.5)) * .7)
for i in range(4):   # Schrauben
    q = np.hypot(X - 210 - 191 * np.cos(np.pi * (i / 2 + .25)), Y - 210 - 191 * np.sin(np.pi * (i / 2 + .25))); legen(np.broadcast_to(TINTE, bild.shape), stufe(6, 5, q)); legen(gold(.9 - q / 4 + .3 * np.sin((X - Y) * .9)), stufe(4.8, 4, q))
quadrat('plan_ring.png', bild, deck)
bild[:] = 0; deck[:] = 0; lage = Image.new('L', (B * F, H * F)); z = ImageDraw.Draw(lage); schrift = ImageFont.truetype('georgiab.ttf', 24 * F)
for i, s in enumerate('NOSW'):
    g = Image.new('L', (60 * F, 40 * F)); ImageDraw.Draw(g).text((30 * F, 20 * F), s, fill=255, font=schrift, anchor='mm'); w = i * np.pi / 2 - np.pi / 2
    g = g.rotate(-np.degrees(w + np.pi / 2), 3, expand=True); lage.paste(255, (int((210 + 191 * np.cos(w)) * F - g.width / 2), int((210 + 191 * np.sin(w)) * F - g.height / 2)), g)
a = np.asarray(lage, 'float32') / 255; schein = np.asarray(lage.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)), 'float32') / 255
legen(np.broadcast_to(farbe('ffe9b0'), bild.shape), schein * .55); legen(np.where((Y < 60)[..., None], farbe('8e1f1a'), TINTE).astype('float32'), a); quadrat('plan_rose.png', bild, deck)
bild[:] = 0; deck[:] = 0; d = np.maximum(np.abs(dx) - (dy + 150) * .5, dy - 110 + .55 * (150 - np.abs(dx)))   # Pfeil nach oben, unten eingekerbt
legen(np.broadcast_to(farbe('fff3d0'), bild.shape), stufe(26, 20, d)); legen(np.broadcast_to(TINTE, bild.shape), stufe(8, 2, d)); legen(misch(np.broadcast_to(farbe('b3261e'), bild.shape), farbe('7d1714'), stufe(-4, 4, dx)), stufe(-10, -16, d))
quadrat('plan_pfeil.png', bild, deck); p = os.path.join(ZIEL, 'plan_pfeil.png'); Image.open(p).resize((64, 64), Image.LANCZOS).save(p)
