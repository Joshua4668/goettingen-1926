# Baut pflanzen.png (3072 x 2048, durchsichtig) aus blatt6_laub.png und blatt7_graeser.png. Kostet nichts.
# Felder zu 1024, Spalte x Reihe: Linde, Oval, Strauch / Efeu, Blüten (4 Stück zu 512: rot, Flieder, Apfel, frei), Kern (dichtes Laub)
# python -X utf8 pflanzenbild.py <texturen_neu> <vorschau.jpg>
import sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
T = sys.argv[1]; rng = np.random.default_rng(1926)
L = Image.open(T+'/blatt6_laub.png').convert('RGBA'); H = L.width//2
def sauber(i):
    a = np.asarray(i).astype(float); a[..., 3] = np.clip((a[..., 3]-10)/235, 0, 1)*255; return Image.fromarray(a.astype(np.uint8), 'RGBA')
feld = [sauber(L.crop((x*H, y*H, x*H+H, y*H+H))) for y in (0, 1) for x in (0, 1)]   # Linde, Oval, Strauch, Efeu
def mal(i, rgb):
    a = np.asarray(i).astype(float); a[..., :3] = np.clip(a[..., :3]*np.array(rgb), 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA')
def drauf(ziel, i, x, y):   # Mitte bei x, y; Teile außerhalb fallen weg
    e = Image.new('RGBA', ziel.size); e.paste(i, (int(x-i.width/2), int(y-i.height/2))); ziel.alpha_composite(e)
A = Image.new('RGBA', (3072, 2048))
for k, (c, r) in ((0, (0, 0)), (1, (1, 0)), (2, (2, 0)), (3, (0, 1))): A.paste(feld[k].resize((1024, 1024), Image.LANCZOS), (c*1024, r*1024))
# rote Blütendolde aus der Geranie, nur die roten Bildpunkte
f = 4096/1400; G = Image.open(T+'/blatt7_graeser.png').convert('RGBA').crop([int(v*f) for v in (200, 842, 324, 962)])
g = np.asarray(G).astype(float); rot = np.clip((g[..., 0]-1.35*g[..., 1]-12)/30, 0, 1)
yk, xk = np.mgrid[0:g.shape[0], 0:g.shape[1]]/f; rot *= np.hypot(xk-61, yk-59) < 57+0*xk; rot *= ~((xk > 86) & (yk > 80))   # nur diese eine Dolde
g[..., 3] *= np.asarray(Image.fromarray((rot*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)))/255.
dolde = Image.fromarray(g.astype(np.uint8), 'RGBA'); dolde = dolde.crop(dolde.getbbox()); q = 440/max(dolde.size)
rote = dolde.resize((int(dolde.width*q), int(dolde.height*q)), Image.LANCZOS)
B = Image.new('RGBA', (1024, 1024)); drauf(B, rote, 256, 256)
# Fliederrispe: viele kleine Dolden in Lila, Kegel nach oben
d = np.asarray(dolde).astype(float); hell = d[..., 0:1]/255*.75+d[..., 1:2]/255*.6; li = d.copy(); li[..., :3] = np.clip(hell**.8*np.array([196, 158, 226]), 0, 255); li = Image.fromarray(li.astype(np.uint8), 'RGBA')
rispe = Image.new('RGBA', (512, 512)); kl = li.resize((150, int(150*li.height/li.width)), Image.LANCZOS)
for lage, (n, h0, br) in enumerate(((70, .42, .92), (90, .78, 1.0), (60, 1.06, .86))):
    for i in range(n):
        t = i/(n-1); y = 452-t*392+rng.uniform(-8, 8); b = (112*(1-t)**.7+6)*br; x = 256+rng.uniform(-b, b); s = int(rng.uniform(56, 80)*(1-.35*t)); h = h0+.10*t+.10*(256-x)/118+rng.uniform(-.07, .07)
        drauf(rispe, mal(kl.resize((s, int(s*kl.height/kl.width)), Image.LANCZOS).rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC), (h, h*.97, h)), x, y)
B.paste(rispe, (512, 0))
# Apfel: deckende Farbfläche, rot mit gelber Backe und Streifen
yy, xx = np.mgrid[0:512, 0:512]/512.; ra = np.asarray(Image.fromarray((rng.random((3, 60))*255).astype(np.uint8)).resize((512, 512), Image.BICUBIC))/255.; st = ra; back = np.clip(1-np.hypot(xx-.32, yy-.40)/.42, 0, 1)
ap = np.array([188, 44, 30.])[None, None]*(1-back[..., None])+np.array([226, 176, 72.])*back[..., None]; ap *= (.84+.26*st)[..., None]; ap += np.clip(1-np.hypot(xx-.36, yy-.24)/.10, 0, 1)[..., None]*60
ma = np.ones((512, 512)); ma[:24] = ma[-24:] = 0; ma[:, :24] = ma[:, -24:] = 0
B.paste(Image.fromarray(np.dstack([np.clip(ap, 0, 255), ma*255]).astype(np.uint8), 'RGBA'), (0, 512)); A.paste(B, (1024, 1024))
# Kern: dichtes Laub, deckend, dunkler in der Tiefe
K = Image.new('RGBA', (1024, 1024), (26, 40, 18, 255))
for lage, h in ((0, .50), (1, .68), (2, .88)):
    for i in range(20):
        k = feld[(2, 1, 2)[lage]]; s = int(rng.uniform(420, 560)); drauf(K, mal(k.resize((s, s), Image.LANCZOS).rotate(rng.uniform(0, 360), resample=Image.BICUBIC), (h,)*3), rng.uniform(0, 1024), rng.uniform(0, 1024))
K = np.asarray(K).copy(); K[:24] = 0; K[-24:] = 0; K[:, :24] = 0; K[:, -24:] = 0; A.paste(Image.fromarray(K, 'RGBA'), (2048, 1024))
# Farbe unter den durchsichtigen Rand ziehen, je Feld getrennt
aus = np.asarray(A).astype(np.float32)/255
def fuell(z):
    al = z[..., 3:]; st = [(z[..., :3]*al, al)]
    while st[-1][0].shape[0] > 1:
        c, d = st[-1]; m = c.shape[0]//2; st.append((c.reshape(m, 2, m, 2, 3).mean((1, 3)), d.reshape(m, 2, m, 2, 1).mean((1, 3))))
    g = st[-1][0]/np.maximum(st[-1][1], 1e-5)
    for c, d in st[-2::-1]: g = g.repeat(2, 0).repeat(2, 1); w = np.clip(d*4, 0, 1); g = c/np.maximum(d, 1e-5)*w+g*(1-w)
    return np.concatenate([g, al], 2)
aus = aus.copy()
for r in (0, 1):
    for c in (0, 1, 2):
        if (c, r) == (1, 1):
            for y in (0, 1):
                for x in (0, 1): s = np.s_[1024+y*512:1536+y*512, 1024+x*512:1536+x*512]; aus[s] = fuell(aus[s])
        else: s = np.s_[r*1024:r*1024+1024, c*1024:c*1024+1024]; aus[s] = fuell(aus[s])
P = Image.fromarray((np.clip(aus, 0, 1)*255+.5).astype(np.uint8), 'RGBA'); P.save(T+'/pflanzen.png')
v = Image.new('RGBA', P.size, (225, 222, 214, 255)); v.alpha_composite(P); v.convert('RGB').resize((1536, 1024), Image.LANCZOS).save(sys.argv[2], quality=88); print(P.size)
