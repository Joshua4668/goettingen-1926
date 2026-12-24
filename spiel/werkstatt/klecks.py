# Farbkleckse und abgeplatzter Putz als Bilder. Bauen: python spiel/werkstatt/klecks.py -> spiel/bilder/*.png (braucht numpy und pillow)
# klecks_0 bis 2 haben Nasen nach unten (Wand), 3 und 4 sind rund (Boden). In der Mitte ist ein Loch, dort sitzt der Schaden.
import os, numpy as np
from PIL import Image
N = 256; ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder'); LOCH = 0.13
Y, X = np.mgrid[0:N, 0:N]; X = (X + .5) / N * 2 - 1; Y = (Y + .5) / N * 2 - 1   # -1 bis 1, y nach unten

def weich(f, n=1):
    for _ in range(n):
        f = (f + np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 5
    return f
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rand(r, stufen, staerke):
    """Unrunder Rand: Abweichung je Winkel als Summe weniger Wellen"""
    w = np.arctan2(Y, X); s = 0
    for k in stufen: s = s + r.uniform(.4, 1) / k ** .5 * np.sin(k * w + r.uniform(0, 7))
    return s * staerke
def normale(h, kraft):
    nx = -np.gradient(h, axis=1) * N / 2 * kraft; ny = -np.gradient(h, axis=0) * N / 2 * kraft
    l = np.sqrt(nx ** 2 + ny ** 2 + 1); return np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5
def speichern(name, *k):
    Image.fromarray((np.clip(np.dstack(k), 0, 1) * 255 + .5).astype('uint8')).save(os.path.join(ZIEL, name), optimize=True)

def tropfen(d, x, y, r):   # vereinigt einen Kreis mit dem Fleck, d > 0 ist innen
    return np.maximum(d, r - np.hypot(X - x, Y - y))
def klecks(nr, nasen):
    r = np.random.default_rng(1926 + nr); R = np.hypot(X, Y)
    d = .45 + rand(r, [3, 4, 5, 7], .05) - R
    for _ in range(9):   # Spritzer nach außen: Arm und Tropfen am Ende
        w = r.uniform(0, 2 * np.pi); l = r.uniform(.52, .84); b = r.uniform(.03, .07)
        t = np.clip(X * np.cos(w) + Y * np.sin(w), 0, l); q = np.hypot(X - t * np.cos(w), Y - t * np.sin(w))
        d = np.maximum(d, b * (1.25 - t / l) - q); d = tropfen(d, l * np.cos(w), l * np.sin(w), b * r.uniform(.8, 1.3))
    for _ in range(16):   # lose Tropfen
        w = r.uniform(0, 2 * np.pi); l = r.uniform(.5, .92); d = tropfen(d, l * np.cos(w), l * np.sin(w), r.uniform(.01, .032))
    if nasen:
        for _ in range(4):
            x = r.uniform(-.28, .28); l = r.uniform(.55, .90); b = r.uniform(.022, .036); t = np.clip(Y, 0, l)
            d = np.maximum(d, b * (1.1 - .4 * t / l) - np.hypot(X - x, Y - t)); d = tropfen(d, x, l, b * 1.35)
    d = np.minimum(d, R - LOCH - rand(r, [3, 5, 8], .016))
    a = stufe(-.006, .008, d); h = weich(np.sqrt(np.clip(d, 0, .07) / .07), 3)
    speichern(f'klecks_{nr}.png', *[.86 + .14 * h] * 3, a * .97)
    n = normale(h * .05, 1); speichern(f'klecks_{nr}_n.png', n[..., 0], n[..., 1], n[..., 2])

def schaden(nr):
    """Abgeplatzter Putz: heller Bruchrand, dunkler Grund, ein paar Risse"""
    r = np.random.default_rng(77 + nr); R = np.hypot(X, Y)
    d = .62 + rand(r, [3, 5, 8, 13], .07) - R; innen = stufe(0, .20, d)
    korn = weich(r.random((N, N)), 2); korn = (korn - korn.mean()) / korn.std()
    grund = np.array([.40, .33, .27]); bruch = np.array([.80, .74, .64])
    f = bruch + (grund - bruch) * innen[..., None] + korn[..., None] * .045
    f *= (1 - .45 * np.exp(-((d - .06) / .05) ** 2) * stufe(.25, -.35, Y))[..., None]   # Schatten unter der oberen Kante
    a = stufe(-.01, .02, d)
    for _ in range(4):   # Risse
        w = r.uniform(0, 2 * np.pi); l = r.uniform(.78, .97); t = X * np.cos(w) + Y * np.sin(w)
        q = np.abs(-X * np.sin(w) + Y * np.cos(w) + .03 * np.sin(t * 17 + w))
        riss = stufe(.016, .006, q) * (t > .5) * stufe(l, l - .2, t); riss = riss * (d < 0)
        f = f * (1 - riss[..., None]) + np.array([.24, .20, .17]) * riss[..., None]; a = np.maximum(a, riss * .8)
    speichern(f'schaden_{nr}.png', f[..., 0], f[..., 1], f[..., 2], a)
    h = -stufe(0, .16, d) * .09 + korn * .0025; n = normale(weich(h, 2), 1); speichern(f'schaden_{nr}_n.png', n[..., 0], n[..., 1], n[..., 2])

for i in range(5): klecks(i, i < 3)
for i in range(3): schaden(i)
speichern('klecks_orm.png', *[np.full((8, 8), v) for v in (1, .22, 0)]); speichern('schaden_orm.png', *[np.full((8, 8), v) for v in (.8, .95, 0)])
