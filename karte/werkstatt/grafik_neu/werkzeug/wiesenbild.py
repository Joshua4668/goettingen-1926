# Baut wiese.png (1024, durchsichtig, 2 x 2): Wildblumen, Gänseblümchen / hohes Gras, gelbe Wildblumen. Aus blatt7, kostet nichts.
# Jedes Feld ist randvoll gezogen, das wahre Seitenverhältnis steht in wiese_blumen.gdshader. python -X utf8 wiesenbild.py <texturen_neu> <vorschau.jpg>
import sys, numpy as np
from PIL import Image
T = sys.argv[1]; G = Image.open(T+'/blatt7_graeser.png').convert('RGBA'); f = G.width/1100
def feld(x0, y0, x1, y1):
    a = np.asarray(G.crop([int(v*f) for v in (x0, y0, x1, y1)])).astype(np.float32)/255; al = np.clip((a[..., 3:]-.04)/.92, 0, 1); p = np.concatenate([a[..., :3]*al, al], 2)
    p = np.dstack([np.asarray(Image.fromarray(p[..., i]).resize((512, 512), Image.LANCZOS)) for i in range(4)]); p = np.clip(p, 0, 1); p[..., :3] /= np.maximum(p[..., 3:], 1e-3); return np.clip(p, 0, 1)
def fuell(z):   # Farbe unter den durchsichtigen Rand ziehen
    al = z[..., 3:]; st = [(z[..., :3]*al, al)]
    while st[-1][0].shape[0] > 1: c, d = st[-1]; m = c.shape[0]//2; st.append((c.reshape(m, 2, m, 2, 3).mean((1, 3)), d.reshape(m, 2, m, 2, 1).mean((1, 3))))
    g = st[-1][0]/np.maximum(st[-1][1], 1e-5)
    for c, d in st[-2::-1]: g = g.repeat(2, 0).repeat(2, 1); w = np.clip(d*4, 0, 1); g = c/np.maximum(d, 1e-5)*w+g*(1-w)
    return np.concatenate([g, al], 2)
wild = feld(580, 655, 1045, 970); gelb = wild[:, ::-1].copy(); r = gelb[..., :1]; m = np.clip((r-1.5*gelb[..., 1:2]-.05)/.12, 0, 1); gelb[..., :3] = gelb[..., :3]*(1-m)+np.clip(r*np.array([1.06, .84, .16]), 0, 1)*m
b = np.clip((gelb[..., 2:3]-1.25*gelb[..., 1:2])/.12, 0, 1)*(1-m); gelb[..., :3] = gelb[..., :3]*(1-b)+np.clip(gelb[..., 2:3]*np.array([.86, .52, .80]), 0, 1)*b
A = np.vstack([np.hstack([fuell(wild), fuell(feld(570, 270, 1072, 434))]), np.hstack([fuell(feld(32, 82, 520, 434)), fuell(gelb)])]); P = Image.fromarray((np.clip(A, 0, 1)*255+.5).astype(np.uint8), 'RGBA'); P.save(T+'/wiese.png')
v = Image.new('RGBA', P.size, (120, 140, 90, 255)); v.alpha_composite(P); v.convert('RGB').resize((900, 900)).save(sys.argv[2], quality=88)
