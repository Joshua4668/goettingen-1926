# Schneidet rahmen/spielarten.webp zu: die drei Zeichen für Karte und Menü.
# Bauen: python spiel/werkstatt/zeichen.py -> spiel/bilder/zeichen_*.png (braucht numpy, scipy, pillow)
import os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
HIER = os.path.dirname(os.path.abspath(__file__)); ROH = os.path.join(HIER, 'rahmen'); ZIEL = os.path.join(HIER, '..', 'bilder')
blatt = Image.open(os.path.join(ROH, 'spielarten.webp')).convert('RGB'); K = blatt.width / 1500
def feld(x, y, b, h): return blatt.crop([round(v * K) for v in (x, y, x + b, y + h)])
def maske(b):   # der Hintergrund hängt mit dem Rand zusammen, Farbkleckse im Bild bleiben so stehen
    a = np.asarray(b, 'float32') / 255; m = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]; n, _ = ndimage.label(m > .22); rand = np.unique(np.concatenate([n[0], n[-1], n[:, 0], n[:, -1]])); return ndimage.binary_dilation(np.isin(n, rand[rand > 0]), iterations=2)
for name, x in (('gans', 62), ('misterx', 547), ('paintball', 1033)):
    b = feld(x, 56, 404, 404); w = maske(b); a = Image.fromarray(((~w) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)); b.putalpha(a); q = np.asarray(a); y, x_ = np.where(q > 128)
    b.crop((x_.min() - 2, y.min() - 2, x_.max() + 3, y.max() + 3)).resize((192, 192), Image.LANCZOS).save(os.path.join(ZIEL, 'zeichen_%s.png' % name), optimize=True)
