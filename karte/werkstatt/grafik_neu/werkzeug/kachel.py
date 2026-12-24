# Schneidet ein Feld aus dem Blatt, macht es nahtlos (Schnitt entlang der kleinsten Abweichung) und rechnet das Relief dazu.
import sys, numpy as np
from PIL import Image, ImageFilter
blatt, name, fx, fy, ziel, vorschau, staerke = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6], float(sys.argv[7])
import os as _o
h = 2048; r = int(_o.environ.get('RAND', '8'))
bild = Image.open(blatt).convert('RGB').crop((fx*h+r, fy*h+r, (fx+1)*h-r, (fy+1)*h-r))

def pfad(k):
    # guenstigster Weg von oben nach unten durch die Kostenmatrix
    H, B = k.shape; c = k.copy(); weg = np.zeros((H, B), np.int8)
    for y in range(1, H):
        o = c[y-1]; l = np.r_[1e9, o[:-1]]; re = np.r_[o[1:], 1e9]
        w = np.argmin(np.stack([l, o, re]), 0); weg[y] = w-1
        c[y] += np.choose(w, [l, o, re])
    x = int(c[-1].argmin()); p = np.zeros(H, int); wert = c[-1].min()/H
    for y in range(H-1, -1, -1):
        p[y] = x; x = min(max(x+int(weg[y, x]), 0), B-1)
    return p, wert

WEGE = []
WEG = None
if _o.environ.get('WEG') and _o.path.exists(_o.environ['WEG']): WEG = list(np.load(_o.environ['WEG'], allow_pickle=True))
def nahtlos_x(a, bis=150):
    if WEG: return schnitt(a, *WEG.pop(0))
    if _o.environ.get('GENAU'): return a, 0., 0   # Feld ist schon nahtlos gemalt, nichts überlappen
    kl = np.asarray(Image.fromarray(a.astype(np.uint8)).resize((a.shape[1]//4, a.shape[0]//4), Image.BOX)).astype(float)
    best = None
    for m in range(int(_o.environ.get('AB', '3')), bis, 1):   # AB: kleinste Überlappung in 4 Pixeln, für Muster mit festem Abstand
        d = ((kl[:, -m:]-kl[:, :m])**2).sum(2)**.5
        w = pfad(d)[1]
        if best is None or w < best[0]: best = (w, m)
    m = best[1]*4; W = a.shape[1]
    A, B = a[:, W-m:], a[:, :m]
    d = ((A-B)**2).sum(2)**.5
    p, w = pfad(d)
    return schnitt(a, m, p, w)

def schnitt(a, m, p, w):
    WEGE.append((m, p, w)); W = a.shape[1]; A, B = a[:, W-m:], a[:, :m]
    x = np.arange(m)[None]; t = np.clip((x-p[:, None])/6+.5, 0, 1)[..., None]
    aus = a[:, :W-m].copy(); aus[:, :m] = A*(1-t)+B*t
    return aus, w, m

a = np.asarray(bild).astype(float)
import os
ALT = os.environ.get('ALT')
# grossflaechige Helligkeitsunterschiede ausgleichen, sonst sieht man das Raster aus der Ferne
g = np.asarray(bild.resize((128, 128), Image.BOX).filter(ImageFilter.GaussianBlur(float(_o.environ.get("GLATT", "22")))).resize(bild.size, Image.BICUBIC)).astype(float)
a = np.clip(a*(1+float(_o.environ.get("STARK", ".7"))*(g.mean((0, 1))/g-1)), 0, 255)
a, w1, m1 = nahtlos_x(a, int(sys.argv[8]) if len(sys.argv) > 8 else 150)
a, w2, m2 = nahtlos_x(a.transpose(1, 0, 2), int(sys.argv[9]) if len(sys.argv) > 9 else 150); a = a.transpose(1, 0, 2)
if ALT:
    m0 = a.mean((0, 1)); a = np.clip(m0+(a-m0)*float(os.environ.get('KON', '1')), 0, 255)
    zi = np.asarray(Image.open(ALT).convert('RGB')).astype(float).mean((0, 1))
    for _ in range(4): a = np.clip(a*(zi/a.mean((0, 1))), 0, 255)
f = Image.fromarray(a.astype(np.uint8)).resize((2048, 2048), Image.LANCZOS)
f.save(f'{ziel}/{name}.png')
# Relief aus der Helligkeit, mit Umlauf an den Raendern
l = np.asarray(f.convert('L')).astype(float)/255
def weich(x, s):
    k = np.exp(-np.arange(-3*s, 3*s+1)**2/(2*s*s)); k /= k.sum()
    F = np.fft.rfft2(x); n = x.shape[0]; v = np.zeros(n); v[np.arange(-3*s, 3*s+1) % n] = k
    V = np.fft.fft(v)
    return np.fft.irfft2(F*V[:, None]*V[None, :F.shape[1]], x.shape)
hoehe = .5*weich(l, 3)+1.2*weich(l, 9)+1.6*weich(l, 22)
dx = (np.roll(hoehe, -1, 1)-np.roll(hoehe, 1, 1))*staerke; dy = (np.roll(hoehe, -1, 0)-np.roll(hoehe, 1, 0))*staerke
n = np.stack([-dx, dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(f'{ziel}/{name}_n.png')
k = f.resize((460, 460), Image.LANCZOS); v = Image.new('RGB', (920, 920))
for i in range(2):
    for j in range(2): v.paste(k, (i*460, j*460))
v.save(f'{vorschau}/kachel_{name}.png')
print(name, 'Nahtabweichung', round(w1, 1), round(w2, 1), 'Ueberlappung', m1, m2)

if _o.environ.get('WEGAUS'):
    o = np.empty(2, object); o[0], o[1] = WEGE; np.save(_o.environ['WEGAUS'], o, allow_pickle=True)
