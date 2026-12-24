# Flache Farbkleckse als Bilder. Bauen: python spiel/werkstatt/klecks.py -> spiel/bilder/*.png (braucht numpy und pillow)
# klecks_0 bis 2 haben Nasen nach unten (Wand), 3 und 4 sind rund (Boden). Die Farbe kommt erst im Spiel dazu, hier gibt es nur Hell und Dunkel.
# In der Mitte sitzt eine kleine Delle mit Rissen. Sie ist nur dunklere Farbe und passt deshalb auf Putz, Holz, Glas und Pflaster.
import os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
N = 512; ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bilder')
Y, X = np.mgrid[0:N, 0:N]; X = (X + .5) / N * 2 - 1; Y = (Y + .5) / N * 2 - 1; R = np.hypot(X, Y); W = np.arctan2(Y, X)   # -1 bis 1, y nach unten

def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def weich(f, n):
    for _ in range(n): f = (4 * f + np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 8
    return f
def dazu(a, b, k=.03): h = np.clip(k - np.abs(a - b), 0, None) / k; return np.maximum(a, b) + h * h * k / 4   # weich vereinigt, > 0 ist innen
def rauschen(r, zellen):
    return np.asarray(Image.fromarray(r.random((zellen, zellen)).astype('float32')).resize((N, N), 3))
def strahl(w, l, b, x=0., y=0.):   # läuft nach außen spitz zu
    u, v = (X - x) * np.cos(w) + (Y - y) * np.sin(w), -(X - x) * np.sin(w) + (Y - y) * np.cos(w); t = np.clip(u, 0, l)
    return b * (1 - t / l) ** 1.4 + .003 - np.hypot(u - t, v)
def tropfen(w, l, b, lang):   # in Flugrichtung gestreckt
    u, v = X * np.cos(w) + Y * np.sin(w) - l, -X * np.sin(w) + Y * np.cos(w); return b - np.hypot(u / lang, v)
def speichern(name, *k):
    Image.fromarray((np.clip(np.dstack(k), 0, 1) * 255 + .5).astype('uint8')).save(os.path.join(ZIEL, name), optimize=True)

def klecks(nr, nasen):
    r = np.random.default_rng(1926 + nr); rand = sum(r.uniform(.4, 1) / k ** .6 * np.sin(k * W + r.uniform(0, 7)) for k in (2, 3, 5, 7, 11, 16))
    d = .31 + .062 * rand - R
    seite = r.uniform(0, 2 * np.pi)   # auf einer Seite spritzt es weiter
    for i in range(25):
        w = 2 * np.pi * (i + r.uniform(-.9, .9)) / 25; l = .36 + (.42 + .16 * np.cos(w - seite)) * r.random() ** 2
        d = dazu(d, strahl(w, l, r.uniform(.018, .075)), .05)
        if r.random() < .6: b = r.uniform(.006, .017); d = np.maximum(d, tropfen(w + r.uniform(-.03, .03), min(l + r.uniform(.02, .10), .94), b, r.uniform(1.3, 3.2)))
    for _ in range(150):   # feiner Sprühnebel, außen dünner
        d = np.maximum(d, tropfen(r.uniform(0, 2 * np.pi), .36 + .58 * r.random() ** 1.5, .002 + .009 * r.random() ** 3, r.uniform(1, 1.8)))
    if nasen:
        for x in r.permutation(np.linspace(-.24, .24, 5))[:4]:
            x += r.uniform(-.03, .03); l = r.uniform(.50, .93); b = r.uniform(.009, .016); t = np.clip(Y, 0, l); schlag = .008 * np.sin(t * 9 + x * 40)
            d = dazu(d, b * (1.35 - .55 * t / l) - np.hypot(X - x - schlag, Y - t), .02); d = np.maximum(d, b * 1.25 - np.hypot(X - x - .008 * np.sin(l * 9 + x * 40), (Y - l) / 1.5))
    a = stufe(-.0035, .0045, d); grob = rauschen(r, 9); fein = rauschen(r, 60)
    dick = np.sqrt(np.clip(d, 0, .05) / .05) * (.75 + .5 * grob)
    zieh = .5 + .5 * np.sin(W * 23 + grob * 9 + 5 * R)   # Schlieren vom Aufprall nach außen
    hell = .80 + .13 * grob + .05 * zieh * stufe(.05, .3, R) + .05 * fein
    # Delle in der Mitte
    e = .070 + .012 * sum(np.sin(k * W + r.uniform(0, 7)) for k in (3, 5, 8)) / 1.6 - R; tief = stufe(-.008, .035, e); riss = np.zeros((N, N))
    for i in range(5):
        w = 2 * np.pi * (i + r.uniform(-.3, .3)) / 5; l = r.uniform(.12, .23); u, v = X * np.cos(w) + Y * np.sin(w), -X * np.sin(w) + Y * np.cos(w)
        riss = np.maximum(riss, stufe(.0065, .0015, np.abs(v + .010 * np.sin(u * 45 + w * 5))) * (u > .05) * stufe(l, l - .07, u))
    hell = hell * (1 - .62 * tief) * (1 - .6 * riss) * (1 - .25 * np.exp(-(e / .012) ** 2))
    speichern(f'klecks_{nr}.png', *[hell] * 3, a * (.90 + .08 * np.clip(dick, 0, 1)))
    h = weich(dick, 5) * .012 + weich(fein, 2) * .0015 - tief * .030 - riss * .006; gx, gy = np.gradient(h, axis=1) * N / 2, np.gradient(h, axis=0) * N / 2; l = np.sqrt(gx ** 2 + gy ** 2 + 1)
    speichern(f'klecks_{nr}_n.png', -gx / l * .5 + .5, -gy / l * .5 + .5, 1 / l * .5 + .5)

if __name__ == '__main__':
    with ProcessPoolExecutor(5) as p: list(p.map(klecks, range(5), [i < 3 for i in range(5)]))
    speichern('klecks_orm.png', *[np.full((8, 8), v) for v in (1, .34, 0)])
