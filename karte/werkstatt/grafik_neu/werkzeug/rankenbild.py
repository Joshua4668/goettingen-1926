# Baut ranken.png (5 x 4 Felder zu 768) aus den fünf WaveSpeed-Blättern. Farbe unter dem durchsichtigen Rand aufgefüllt, sonst gibt es Säume.
# python werkzeug/rankenbild.py   (im Ordner texturen_neu)
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
Q = 768; R = 16
B = ['efeu', 'wein', 'rosen', 'reben', 'beiwerk']
# Feldnummer -> Blatt, Viertel (0 oben links, 1 oben rechts, 2 unten links, 3 unten rechts)
F = [(0,0),(0,1),(0,2),(0,3),(1,0), (1,1),(1,2),(1,3),(2,0),(2,1), (2,2),(2,3),(3,0),(3,1),(3,2), (3,3),(4,0),(4,1),(4,2),(4,3)]
UNTEN = {2, 7, 11, 16, 17}   # stehen auf der Unterkante; hängende (3, 18) hängen an der Oberkante
OBEN = {3, 14, 18}
FLACH = {0, 1, 4, 5, 6, 10, 12, 13, 15}   # gemalte Rundung (oben hell, unten dunkel) herausrechnen, sonst sieht eine bewachsene Wand nach lauter Kugeln aus
blatt = [np.asarray(Image.open(f'ranken_blatt{i+1}_{n}.png').convert('RGBA')).astype(np.float32)/255 for i, n in enumerate(B)]
aus = np.zeros((4*Q, 5*Q, 4), np.float32)
for i, (b, v) in enumerate(F):
    a = blatt[b][(v//2)*2048:(v//2)*2048+2048, (v % 2)*2048:(v % 2)*2048+2048]; al = a[..., 3]; ys = np.flatnonzero((al > .3).sum(1) > 3); xs = np.flatnonzero((al > .3).sum(0) > 3)
    y0, y1, x0, x1 = ys[0], ys[-1]+1, xs[0], xs[-1]+1; g = max(y1-y0, x1-x0); s = (Q-2*R)/g; w, h = round((x1-x0)*s), round((y1-y0)*s); c = a[y0:y1, x0:x1]
    p = np.concatenate([c[..., :3]*c[..., 3:], c[..., 3:]], 2); p = np.stack([np.asarray(Image.fromarray(p[..., k]).resize((w, h), Image.LANCZOS)) for k in range(4)], 2).clip(0, 1)
    if i in FLACH:
        w_ = gaussian_filter(p[..., 3], 62)+1e-3; L = p[..., :3].mean(2); hell = gaussian_filter(L, 62)/w_; ziel = L.sum()/p[..., 3].sum(); p[..., :3] = np.minimum(p[..., :3]*np.clip(ziel/np.maximum(hell, .02), .6, 2.2)[..., None]**.8, p[..., 3:])
    fx = (i % 5)*Q+(Q-w)//2; fy = (i//5)*Q+(Q-R-h if i in UNTEN else R if i in OBEN else (Q-h)//2); aus[fy:fy+h, fx:fx+w] = p
A = aus[..., 3:]; C = aus[..., :3]; st = [(C, A)]
while st[-1][0].shape[0] % 2 == 0 and st[-1][0].shape[1] % 2 == 0:
    c, d = st[-1]; f = lambda x: x.reshape(x.shape[0]//2, 2, x.shape[1]//2, 2, -1).mean((1, 3)); st.append((f(c), f(d)))
g = st[-1][0]/np.maximum(st[-1][1], 1e-5)
for c, d in st[-2::-1]: g = g.repeat(2, 0).repeat(2, 1); w = np.clip(d*4, 0, 1); g = c/np.maximum(d, 1e-5)*w+g*(1-w)
A = np.clip((A-.04)/.92, 0, 1); Image.fromarray((np.concatenate([g, A], 2).clip(0, 1)*255+.5).astype(np.uint8), 'RGBA').save('ranken.png')
for i in range(20): z = np.s_[(i//5)*Q:(i//5+1)*Q, (i % 5)*Q:(i % 5+1)*Q]; print(i, 'Farbe', (g[z]*A[z]).sum((0, 1))/A[z].sum(), 'Anteil', round(float(A[z].mean()), 2))
