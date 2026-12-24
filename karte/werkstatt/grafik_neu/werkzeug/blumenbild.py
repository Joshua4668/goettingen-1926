# Baut blumen.png (2048 x 2048, durchsichtig, 4 x 4 Felder zu 512) aus blatt6, blatt7, pflanzen.png und kies.png. Kostet nichts.
# Reihe 1: Geranie rot, rosa, weiß, Wildblumen / 2: Blattbusch, Zwiebeln, Kohl, Salat / 3: Dahlie, Aster, Sonnenblume, Bohne oben / 4: Kern, Erde, Tagetes, Bohne unten
# python -X utf8 blumenbild.py <texturen_neu> <vorschau.jpg>
import sys, math, numpy as np
from PIL import Image, ImageFilter
T = sys.argv[1]; rng = np.random.default_rng(26); f = 4096/1400
G = Image.open(T+'/blatt7_graeser.png').convert('RGBA'); L = Image.open(T+'/blatt6_laub.png').convert('RGBA'); PF = Image.open(T+'/pflanzen.png').convert('RGBA')
def klar(i): a = np.asarray(i).astype(float); a[..., 3] = np.clip((a[..., 3]-10)/235, 0, 1)*255; return Image.fromarray(a.astype(np.uint8), 'RGBA')
def feld(x, y, s=624): return klar(G.crop([int(round(v*f)) for v in (x, y, x+s, y+s)])).resize((512, 512), Image.LANCZOS)
def faerben(i, ziel, staerke=1.):   # nur die roten Blüten umfärben
    a = np.asarray(i).astype(float); m = np.clip((a[..., 0]-1.45*a[..., 1]-20)/40, 0, 1)[..., None]; h = np.clip(a[..., :1]/232, 0, 1.08)**staerke; d = np.clip((a[..., 1:2]-60)/150, 0, 1)
    a[..., :3] = a[..., :3]*(1-m)+np.clip(h*(np.array(ziel)+d*30), 0, 255)*m; return Image.fromarray(a.astype(np.uint8), 'RGBA')
def drauf(z, i, x, y): e = Image.new('RGBA', z.size); e.paste(i, (int(x-i.width/2), int(y-i.height/2))); z.alpha_composite(e)
N = 768; yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
class Mal:   # gemalte Blätter: jedes Blatt mit Verlauf, Adern und dunklem Rand
    def __init__(s): s.c = np.zeros((N, N, 3)); s.a = np.zeros((N, N))
    def blatt(s, x, y, w, lang, breit, innen, aussen, form=.75, welle=0., adern=0, rippe=None, rand=.62, bieg=0., stumpf=.75):
        dx, dy = math.cos(w), -math.sin(w); q = breit*1.2+abs(bieg)*lang+4; ex, ey = x+dx*lang, y+dy*lang   # nur der Ausschnitt um das Blatt wird gerechnet
        S = np.s_[int(max(0, min(y, ey)-q)):int(min(N, max(y, ey)+q)), int(max(0, min(x, ex)-q)):int(min(N, max(x, ex)+q))]; X = xx[S]-x; Y = yy[S]-y
        u = (X*dx+Y*dy)/lang; k = np.clip(u, 0, 1); v = (-X*dy+Y*dx)-bieg*lang*k**2; b = breit*np.maximum(np.sin(np.pi*k**form), 0)**stumpf; ph = rng.uniform(0, 6)
        if welle: b = b*(1+welle*np.sin(k*21+ph+np.sign(v)*1.3)+welle*.6*np.sin(k*47+ph))
        d = b-np.abs(v); m = np.clip(d+.5, 0, 1)*((u > 0) & (u < 1)); e = k[..., None]; c = np.array(innen)*(1-e)+np.array(aussen)*e; h = 1-.20*np.clip(v/np.maximum(b, 1), -1, 1)
        if adern: h = h*(1-.13*np.exp(-((np.abs(np.sin((k*adern-np.abs(v)/np.maximum(breit, 1)*1.6)*np.pi)))/.16)**2))
        c = c*h[..., None]
        if rippe is not None: g = (np.exp(-(v/(breit*.05+1))**2)*(1-k)**.5)[..., None]; c = c*(1-g)+np.array(rippe)*g
        c = c*(rand+(1-rand)*np.clip(d/4.5, 0, 1))[..., None]; m3 = m[..., None]; s.c[S] = s.c[S]*(1-m3)+c*m3; s.a[S] = np.maximum(s.a[S], m)
    def mitte(s, r, farbe, punkte, pf, x=N/2, y=N/2):
        q = np.hypot(xx-x, yy-y); m = np.clip(r-q+.5, 0, 1)[..., None]; s.c = s.c*(1-m)+np.array(farbe)*(1.05-.35*(q/r)[..., None])*m; s.a = np.maximum(s.a, m[..., 0])
        for i in range(punkte): a = i*2.39996; e = r*.95*math.sqrt(i/punkte); px, py = int(x+math.cos(a)*e), int(y+math.sin(a)*e); S = np.s_[py-14:py+15, px-14:px+15]; p = np.clip(r*.062-np.hypot(xx[S]-px, yy[S]-py)+.5, 0, 1)[..., None]; s.c[S] = s.c[S]*(1-p)+np.array(pf)*rng.uniform(.7, 1.25)*p
    def bild(s, g=512): return Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a*255]).astype(np.uint8), 'RGBA').resize((g, g), Image.LANCZOS)
def kopf(ringe, innen, aussen, form, mitte=None, dreh=0, **k):
    m = Mal()
    for j, (n, r0, lang, breit, h) in enumerate(ringe):
        for i in range(n): a = 2*math.pi*(i+.5*(j % 2))/n+rng.uniform(-.05, .05)+dreh; g = h*rng.uniform(.9, 1.08); m.blatt(N/2+math.cos(a)*r0, N/2-math.sin(a)*r0, a, lang*rng.uniform(.93, 1.05), breit, np.array(innen)*g, np.array(aussen)*g, form, **k)
    if mitte: m.mitte(*mitte)
    return m
A = Image.new('RGBA', (2048, 2048)); setz = lambda i, c, r: A.paste(i, (c*512, r*512))
ger = feld(38, 776); setz(ger, 0, 0); setz(faerben(ger, (226, 118, 150)), 1, 0); setz(faerben(ger, (242, 234, 224), .6), 2, 0); setz(feld(726, 690), 3, 0)
setz(klar(L.crop((2048, 0, 4096, 2048))).resize((512, 512), Image.LANCZOS), 0, 1)
z = Mal()
for i in range(44): x = N*(.12+.76*rng.random()); a = math.pi/2+rng.normal(0, .20)+(x/N-.5)*-.5; h = rng.uniform(.62, 1.1); z.blatt(x, N*.95, a, N*rng.uniform(.55, .88), N*.017, np.array((190, 206, 150))*h, np.array((86, 138, 84))*h, .55, bieg=rng.uniform(-.16, .16))
setz(z.bild(), 1, 1)
setz(kopf([(9, 40, 325, 150, .74), (8, 26, 270, 135, .90), (7, 14, 205, 112, 1.06), (5, 2, 140, 88, 1.2), (4, 0, 88, 62, 1.32)], (168, 192, 140), (112, 156, 122), .95, stumpf=.42, welle=.03, adern=5, rippe=(214, 224, 184)).bild(), 2, 1)
setz(kopf([(11, 40, 325, 135, .72), (10, 26, 275, 122, .88), (9, 14, 212, 100, 1.02), (7, 2, 150, 78, 1.14), (5, 0, 96, 56, 1.24)], (196, 212, 118), (112, 168, 58), .95, stumpf=.42, welle=.09, adern=6, rippe=(222, 230, 160)).bild(), 3, 1)
dahlie = kopf([(17, 90, 275, 46, .66), (16, 66, 240, 44, .82), (14, 44, 195, 40, .96), (11, 26, 145, 34, 1.08), (8, 10, 95, 27, 1.18), (5, 0, 55, 20, 1.28)], (178, 34, 26), (226, 74, 48), .8)
aster = kopf([(30, 70, 290, 24, .80), (28, 60, 245, 22, 1.02)], (122, 84, 168), (176, 142, 214), .9, (92, (226, 176, 56), 90, (246, 208, 96)))
sonne = kopf([(22, 120, 235, 44, .80), (20, 110, 205, 40, 1.02)], (222, 140, 28), (246, 200, 62), .85, (150, (92, 58, 34), 190, (136, 88, 48)))
setz(dahlie.bild(), 0, 2); setz(aster.bild(), 1, 2); setz(sonne.bild(), 2, 2)
# Tagetes: orange Köpfe auf Blattbusch
ta = Image.new('RGBA', (512, 512)); busch = klar(L.crop((0, 2048, 2048, 4096))).resize((430, 430), Image.LANCZOS); drauf(ta, busch, 256, 300)
tk = kopf([(14, 80, 250, 58, .74), (12, 55, 205, 54, .92), (9, 30, 150, 44, 1.06), (6, 5, 90, 32, 1.18)], (214, 112, 22), (246, 184, 52), .7, welle=.08)
tb = tk.bild()
for x, y, s in ((120, 190, 112), (390, 200, 116), (255, 118, 122), (190, 270, 118), (330, 290, 124), (108, 330, 98), (412, 330, 100), (240, 385, 108)): drauf(ta, tb.resize((s, s), Image.LANCZOS).rotate(rng.uniform(0, 360), resample=Image.BICUBIC), x, y)
setz(ta, 2, 3)
# Feuerbohne an der Stange, 512 x 1024: herzförmiges Laub, rote Blüten, Hülsen
bo = Image.new('RGBA', (512, 1024)); li = klar(L.crop((0, 0, 2048, 2048)))
for lage, h in ((0, .66), (1, .98)):
    for i in range(9): s = int(rng.uniform(250, 320)*(1.08-.35*i/8)); a = np.asarray(li.resize((s, s), Image.LANCZOS).rotate(rng.uniform(0, 360), resample=Image.BICUBIC)).astype(float); a[..., :3] *= h; drauf(bo, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), 256+rng.uniform(-62, 62)*(1.05-.5*i/8), 1024-125-i*98)
huelse = Mal()
for i in range(3): huelse.blatt(N*(.35+.15*i), N*.1, -math.pi/2+rng.uniform(-.15, .15), N*.8, 30, (150, 186, 84), (96, 146, 58), .8, bieg=.10*(i-1))
hb = huelse.bild(110)
for i in range(7): drauf(bo, hb, 256+rng.uniform(-105, 105)*(1-i*.05), 900-i*88)
rot = PF.crop((1024, 1024, 1536, 1536))
for i in range(13): s = int(rng.uniform(46, 66)); drauf(bo, rot.resize((s, s), Image.LANCZOS), 256+rng.uniform(-125, 125)*(1-i*.045), 930-i*68)
A.paste(bo, (1536, 1024))
kern = PF.crop((2048+200, 1024+200, 2048+712, 1024+712)); setz(kern, 0, 3)
k = np.asarray(Image.open(T+'/kies.png').convert('L').resize((128, 128), Image.LANCZOS)).astype(float); k = np.tile(k, (4, 4)); k = k/k.mean(); fur = 1+.16*np.sin(np.arange(512)/512*2*np.pi*3)[:, None]; e = np.clip((.55+.45*k)*fur, .3, 1.7)[..., None]*np.array([112, 80, 56.]); setz(Image.fromarray(np.dstack([np.clip(e, 0, 255), np.full((512, 512), 255)]).astype(np.uint8), 'RGBA'), 1, 3)
# Farbe unter den durchsichtigen Rand ziehen, je Feld getrennt
a = np.asarray(A).astype(np.float32)/255; aus = a.copy()
def fuell(z):
    al = z[..., 3:]; st = [(z[..., :3]*al, al)]
    while st[-1][0].shape[0] > 1: c, d = st[-1]; m = c.shape[0]//2; st.append((c.reshape(m, 2, m, 2, 3).mean((1, 3)), d.reshape(m, 2, m, 2, 1).mean((1, 3))))
    g = st[-1][0]/np.maximum(st[-1][1], 1e-5)
    for c, d in st[-2::-1]: g = g.repeat(2, 0).repeat(2, 1); w = np.clip(d*4, 0, 1); g = c/np.maximum(d, 1e-5)*w+g*(1-w)
    return np.concatenate([g, al], 2)
for r in range(4):
    for c in range(4): s = np.s_[r*512:r*512+512, c*512:c*512+512]; aus[s] = fuell(a[s])
P = Image.fromarray((np.clip(aus, 0, 1)*255+.5).astype(np.uint8), 'RGBA'); P.save(T+'/blumen.png')
v = Image.new('RGBA', P.size, (225, 222, 214, 255)); v.alpha_composite(P); v.convert('RGB').resize((1400, 1400), Image.LANCZOS).save(sys.argv[2], quality=88); print(P.size)
