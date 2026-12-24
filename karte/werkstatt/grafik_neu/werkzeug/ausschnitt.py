# Freigestelltes Blatt verkleinern und die Farbe unter den durchsichtigen Rand ziehen, sonst gibt es im Spiel dunkle oder helle Säume.
# python ausschnitt.py blatt.png ziel.png größe
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32)/255
n = int(sys.argv[3]); f = a.shape[0]//n
al = np.clip((a[..., 3]-.03)/.94, 0, 1); rgb = a[..., :3]
# verkleinern mit vorab eingerechneter Deckkraft
b = lambda x: x.reshape(n, f, n, f, -1).mean((1, 3))
A = b(al[..., None]); C = b(rgb*al[..., None])
# Farbe stufenweise aus immer gröberen Bildern auffüllen
stufen = [(C, A)]
while stufen[-1][0].shape[0] > 2:
    c, d = stufen[-1]; m = c.shape[0]//2
    stufen.append((c.reshape(m, 2, m, 2, 3).mean((1, 3)), d.reshape(m, 2, m, 2, 1).mean((1, 3))))
g = stufen[-1][0]/np.maximum(stufen[-1][1], 1e-5)
for c, d in stufen[-2::-1]:
    g = g.repeat(2, 0).repeat(2, 1); w = np.clip(d*4, 0, 1); g = c/np.maximum(d, 1e-5)*w+g*(1-w)
aus = np.concatenate([g, A], 2)
Image.fromarray((np.clip(aus, 0, 1)*255+.5).astype(np.uint8), 'RGBA').save(sys.argv[2])
print(sys.argv[2].split('/')[-1], n, 'gedeckt', round(float((A > .5).mean())*100), '%')
