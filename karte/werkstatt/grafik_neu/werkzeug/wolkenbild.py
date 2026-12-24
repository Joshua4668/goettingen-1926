"""Schneidet die sechs gemalten Wolken aus blatt9_wolken.png und packt sie in himmel_wolken.png (2048 x 1536, 2 x 3 Felder zu 1024 x 512).
Rot = Helligkeit der Malerei (0 Schattenseite, 1 Lichtseite), Deckkraft = Wolke. Die Farbe kommt je Tageszeit aus dem Shader.
Aufruf: python -X utf8 wolkenbild.py <texturen_neu>"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
t = sys.argv[1]
bild = Image.open(t + "/blatt9_wolken.png").resize((2048, 2048), Image.LANCZOS)
a = np.array(bild).astype(np.float32)
h = np.clip((a[..., :3] @ [0.299, 0.587, 0.114] - 152) / 96, 0, 1)
d = np.clip((a[..., 3] - 10) / 235, 0, 1)
# Teile finden, lose Fetzen gehören zur nächsten großen Wolke
teile, n = nd.label(nd.binary_dilation(d > 0.03, iterations=3))
menge = np.bincount(teile.ravel())
gross = sorted(np.argsort(-menge[1:])[:6] + 1)
gross[4], gross[5] = gross[5], gross[4]   # der Schleier kommt ins letzte Feld
nah = nd.distance_transform_edt(~np.isin(teile, gross), return_distances=False, return_indices=True)
teile = teile[nah[0], nah[1]]
blatt = np.zeros((1536, 2048, 2), np.float32)
for i, k in enumerate(gross):
    m = d * (teile == k)
    y, x = np.where(m > 0.03)
    s = slice(y.min(), y.max() + 1), slice(x.min(), x.max() + 1)
    b, hh = s[1].stop - s[1].start, s[0].stop - s[0].start
    f = min(976 / b, 488 / hh)
    g = (round(b * f), round(hh * f))
    # Helligkeit unter dem Rand auffüllen, sonst entstehen Säume
    q = nd.distance_transform_edt(m[s] < 0.6, return_distances=False, return_indices=True)
    hell = Image.fromarray(h[s][q[0], q[1]]).resize(g, Image.LANCZOS)
    deck = Image.fromarray(m[s]).resize(g, Image.LANCZOS)
    x0, y0 = i % 2 * 1024 + (1024 - g[0]) // 2, i // 2 * 512 + 500 - g[1]
    feld = slice(i // 2 * 512, i // 2 * 512 + 512), slice(i % 2 * 1024, i % 2 * 1024 + 1024)
    blatt[feld][..., 0] = 0.5
    blatt[y0:y0 + g[1], x0:x0 + g[0], 0] = np.array(hell)
    blatt[y0:y0 + g[1], x0:x0 + g[0], 1] = np.array(deck)
    print("Wolke", i, "Breite", b, "Höhe", hh, "Faktor", round(f, 2))
v = (np.clip(blatt, 0, 1) * 255).astype(np.uint8)
Image.fromarray(np.dstack([v[..., 0]] * 3 + [v[..., 1]])).save(t + "/himmel_wolken.png")
