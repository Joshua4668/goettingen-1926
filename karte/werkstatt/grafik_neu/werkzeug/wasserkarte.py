# Baut wasser_wellen.png (nahtlose Wellen: rg = Neigung, b = Höhe) und wasser_fluss.png (2 m je Bildpunkt: rg = Strömung, b = Abstand vom Ufer) aus den Bodenkacheln.
# Nach einem Neubau der Kacheln noch einmal laufen lassen. Aufruf im Spielordner: python -X utf8 ../texturen_neu/werkzeug/wasserkarte.py ../texturen_neu
import json, sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from wiesenkarte import lies, acc
Z = sys.argv[1]; g = np.random.default_rng(7); n = 512; x, y = np.meshgrid(np.arange(n)/n, np.arange(n)/n); h = np.zeros((n, n))
for i in range(70):   # ganzzahlige Wellenzahlen, dadurch nahtlos
    k = 2+28*g.random()**1.7; a = g.normal(.4, .75); kx, ky = round(k*np.cos(a)), round(k*np.sin(a)); l = np.hypot(kx, ky)
    if l: p = np.sin(2*np.pi*(kx*x+ky*y)+g.uniform(0, 7)); h += (p+.25*p*abs(p))/l**1.05
h = (h-h.mean())/h.std(); gx = (np.roll(h, -1, 1)-np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0)-np.roll(h, 1, 0)); s = 3.2*gx.std()
Image.fromarray((np.stack([gx/s*.5+.5, gy/s*.5+.5, h/6+.5], 2).clip(0, 1)*255).astype(np.uint8)).save(Z+'/wasser_wellen.png')
pl = json.load(open('karte/stadt/stadt.json', encoding='utf8')); P = []
for k in pl['kacheln']:
    j, b, o = lies(f"karte/stadt/kacheln/{k['n']}.glb")
    for q in j['nodes']:
        if 'mesh' in q and q['name'].split('.')[0] == 'boden':
            for p in j['meshes'][q['mesh']]['primitives']: P.append(np.c_[acc(j, b, o, p['attributes']['POSITION']), acc(j, b, o, p['attributes']['COLOR_0'])[:, 2]/65535.])
P = np.concatenate(P); x0, z0 = np.floor(P[:, 0].min()), np.floor(P[:, 2].min()); N = 1400; S = np.zeros((N, N)); C = np.zeros((N, N)); i = np.round(P[:, 2]-z0).astype(int); j = np.round(P[:, 0]-x0).astype(int); np.add.at(S, (i, j), P[:, 3]); np.add.at(C, (i, j), 1)
B = nd.gaussian_filter(S, 1.2)/np.maximum(nd.gaussian_filter(C, 1.2), 1e-3); m = B > .42; L, k = nd.label(nd.binary_dilation(m, iterations=7)); D = nd.distance_transform_edt(m); F = np.zeros((N, N, 2))
for q in range(1, k+1):
    w = (L == q) & m; a = w.sum()
    if a < 40: continue
    X, Y = np.nonzero(w)[1]+x0, np.nonzero(w)[0]+z0; dick = D[w].max(); lang = np.hypot(np.ptp(X), np.ptp(Y)); fluss = lang > 30 and X.max() < -50; print('Gewässer', q, 'Fläche', a, 'Mitte', round(X.mean()), round(Y.mean()), 'Länge', round(lang), 'halbe Breite', round(dick, 1), 'fließt' if fluss else 'steht')
    if fluss:   # Richtung = Hauptachse der Umgebung, nach Norden (-z)
        W = nd.gaussian_filter(w.astype(float), 9); yy, xx = np.mgrid[0:N, 0:N]; mx = nd.gaussian_filter(w*xx*1., 9)/np.maximum(W, 1e-6); my = nd.gaussian_filter(w*yy*1., 9)/np.maximum(W, 1e-6)
        cxx = nd.gaussian_filter(w*xx*xx*1., 9)/np.maximum(W, 1e-6)-mx**2; cyy = nd.gaussian_filter(w*yy*yy*1., 9)/np.maximum(W, 1e-6)-my**2; cxy = nd.gaussian_filter(w*xx*yy*1., 9)/np.maximum(W, 1e-6)-mx*my; t = .5*np.arctan2(2*cxy, cxx-cyy); dx, dy = np.cos(t), np.sin(t); v = np.where(dy > 0, -1, 1); z = nd.binary_dilation(w, iterations=5); F[z] = np.stack([dx*v, dy*v], 2)[z]
A = np.concatenate([F*.5+.5, np.clip(D/4, 0, 1)[..., None]], 2)[::2, ::2]
Image.fromarray((A*255).round().astype(np.uint8)).save(Z+'/wasser_fluss.png'); json.dump(dict(x=float(x0), z=float(z0), breite=N), open(Z+'/wasser.json', 'w')); print(x0, z0, N)
