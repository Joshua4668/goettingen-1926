# Schmiedeeiserne Rahmen der Anzeige und der Spielerpfeil auf dem Stadtplan. Bauen: python spiel/werkstatt/rahmen.py -> spiel/bilder/plan_rahmen.png, plan_pfeil.png, balken_rahmen.png, strassenschild.png (braucht numpy und pillow)
# Schneidet die gekauften Bilder in rahmen/ frei.
# Die Öffnung des runden Rahmens steht am Ende da, sie gehört als OEFFNUNG in spiel/minimap.gd. Die drei Fenster des Balkens stehen in spiel/lebensleiste.gd.
import os, numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); ZIEL = os.path.join(HIER, '..', 'bilder')
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def farbe(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], 'float32') / 255
def frei(name):   # der Hintergrund ist magenta, auch sein Widerschein auf dem Eisen soll weg
    a = np.asarray(Image.open(os.path.join(HIER, 'rahmen', name)).convert('RGB'), 'float32') / 255
    m = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; d = np.clip(1 - m / np.median(m[:20, :20]) * 1.06, 0, 1)
    d = np.where(d > .75, 1, d / .75); d[d < .06] = 0; weg = np.maximum(m, 0) * .95; a[..., 0] -= weg; a[..., 2] -= weg
    return Image.fromarray((np.dstack([a.clip(0, 1), d]) * 255 + .5).astype('uint8'), 'RGBA'), d

b, d = frei('schmiedeeisen.webp'); b.resize((600, 600), Image.LANCZOS).save(os.path.join(ZIEL, 'plan_rahmen.png'), optimize=True); n = len(d)
w = np.linspace(0, 2 * np.pi, 180, endpoint=False); r = np.arange(200, n // 2 - 1)
strahl = d[(n / 2 + np.outer(np.sin(w), r)).astype(int), (n / 2 + np.outer(np.cos(w), r)).astype(int)] > .5
print('OEFFNUNG %.3f' % (r[strahl.argmax(1)].max() / (n / 2)))

balken = frei('balken.webp')[0]; balken.crop((40, 4, 985, 160)).resize((840, 139), Image.LANCZOS).save(os.path.join(ZIEL, 'balken_rahmen.png'), optimize=True)

# Straßenschild: blaues Emaille im selben Rahmen. Die beiden Enden und dazwischen ein Stück ohne Steg, das sich in die Länge ziehen lässt
stueck = balken.crop((200, 0, 290, 160)); eisen = Image.new('RGBA', (446, 160)); x = 0
for t in (balken.crop((66, 0, 200, 160)), stueck, stueck.transpose(Image.FLIP_LEFT_RIGHT), balken.crop((830, 0, 962, 160))): eisen.paste(t, (x, 0)); x += t.width
y, x = np.mgrid[0:160, 0:446].astype('float32'); innen = (x > 94) & (x < 352) & (y > 42) & (y < 120); r = np.random.default_rng(1926)
f = farbe('1d3f73') * (1.22 - .5 * stufe(46, 116, y))[..., None] * (1 + .03 * (r.random((160, 1, 1)) - .5)); f *= (1 - .5 * stufe(60, 46, y))[..., None]   # oben liegt der Schatten des Rahmens
schild = Image.fromarray((np.dstack([f.clip(0, 1), innen]) * 255).astype('uint8'), 'RGBA'); schild.alpha_composite(eisen)
schild.resize((401, 144), Image.LANCZOS).save(os.path.join(ZIEL, 'strassenschild.png'), optimize=True)

y, x = np.mgrid[0:420, 0:420].astype('float32') - 210; b = np.zeros((420, 420, 3), 'float32'); deck = np.zeros((420, 420), 'float32')
d = np.maximum(np.abs(x) - (y + 150) * .5, y - 110 + .55 * (150 - np.abs(x)))   # Pfeil nach oben, unten eingekerbt
for f, s in ((farbe('fff3d0'), stufe(26, 20, d)), (farbe('3a2418'), stufe(8, 2, d)), (np.where((x < 0)[..., None], farbe('b3261e'), farbe('7d1714')), stufe(-10, -16, d))):
    b += (f - b) * s[..., None]; deck = np.maximum(deck, s)
Image.fromarray((np.dstack([b, deck]) * 255 + .5).astype('uint8'), 'RGBA').resize((64, 64), Image.LANCZOS).save(os.path.join(ZIEL, 'plan_pfeil.png'))
