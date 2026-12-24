# Baut texturen_neu/wiese.bin: je Kachel ein Raster (0,5 m) mit Bodenhöhe, Rasenanteil, Wildwuchs und Blumen für wiese.gd.
# Nach jedem Neubau der Kacheln noch einmal laufen lassen, sonst steht das Gras auf dem alten Boden. Aufruf im Spielordner:
# python -X utf8 wiesenkarte.py <texturen_neu> [vorschau.png]
import json, struct, sys, zlib, functools, numpy as np
from concurrent.futures import ProcessPoolExecutor
S = 80.; N = 160; D = S/N; K = N+1; CH = 8.; NC = int(S/CH)
BAEUME = {'baum': 1.0, 'linde': 1.0, 'obstbaum': .7}
# feste Teile auf dem Rasen, unter denen kein Halm stehen soll: halbe Breite, halbe Tiefe
FREI = {'beet': (1.75, .72), 'hecke': (1.05, .42), 'grab_platte': (.55, 1.0), 'kompost': (.7, .7), 'strauch': (.55, .55), 'strauch2': (.55, .55), 'flieder': (.55, .55)}
def lies(p):
    b = open(p, 'rb').read(); l = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+l]), b, 20+l+8
def acc(j, b, o, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    return np.frombuffer(b, t, a['count']*k, o+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, k)
def rauschen(x, z, w, saat):   # weiches Zufallsfeld in Weltmetern, über Kachelgrenzen stetig
    x = x/w; z = z/w; i = np.floor(x).astype(np.int64); j = np.floor(z).astype(np.int64); u = x-i; v = z-j; u = u*u*(3-2*u); v = v*v*(3-2*v)
    def h(a, b): q = (a*374761393+b*668265263+saat*974711) & 0xffffffff; q = ((q ^ (q >> 13))*1274126177) & 0xffffffff; return ((q ^ (q >> 16)) & 0xffff)/65535.
    return (h(i, j)*(1-u)+h(i+1, j)*u)*(1-v)+(h(i, j+1)*(1-u)+h(i+1, j+1)*u)*v
def glatt(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def raster(P, I, W, x0, z0):   # höchstes Dreieck je Rasterpunkt; W = Werte je Ecke
    q = P[I]; g = (q[:, :, [0, 2]]-[x0, z0])/D; lo = np.clip(np.ceil(g.min(1)-1e-3), 0, N).astype(int); hi = np.clip(np.floor(g.max(1)+1e-3), -1, N).astype(int); n = np.maximum(hi-lo+1, 0); c = n[:, 0]*n[:, 1]; t = np.repeat(np.arange(len(I)), c)
    k = np.arange(len(t))-np.repeat(np.cumsum(c)-c, c); ix = lo[t, 0]+k % np.maximum(n[t, 0], 1); iz = lo[t, 1]+k//np.maximum(n[t, 0], 1)
    a, b, d = g[t, 0], g[t, 1], g[t, 2]; det = (b[:, 0]-a[:, 0])*(d[:, 1]-a[:, 1])-(d[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1)
    v = ((ix-a[:, 0])*(d[:, 1]-a[:, 1])-(d[:, 0]-a[:, 0])*(iz-a[:, 1]))/det; w = ((b[:, 0]-a[:, 0])*(iz-a[:, 1])-(ix-a[:, 0])*(b[:, 1]-a[:, 1]))/det; u = 1-v-w; ok &= (u > -.002) & (v > -.002) & (w > -.002)
    t, ix, iz, u, v, w = [x[ok] for x in (t, ix, iz, u, v, w)]; e = np.stack([u, v, w], 1); y = (q[t, :, 1]*e).sum(1); H = np.full((K, K), np.nan); R = np.zeros((K, K)+W.shape[1:]); o = np.argsort(y, kind='stable'); H[iz[o], ix[o]] = y[o]; R[iz[o], ix[o]] = (W[I[t[o]]]*e[o][..., None]).sum(1); return H, R
@functools.lru_cache(maxsize=60)
def netze(n):   # Boden und alle anderen Dreiecke einer Kachel
    j, b, o = lies(f"karte/stadt/kacheln/{n}.glb"); andere = []; boden = None
    for x in j['nodes']:
        if 'mesh' not in x or x['name'].startswith('kollision'): continue
        for p in j['meshes'][x['mesh']]['primitives']:
            P = acc(j, b, o, p['attributes']['POSITION']).astype(float); I = acc(j, b, o, p['indices']).reshape(-1, 3).astype(int)
            if x['name'].split('.')[0] == 'boden': boden = (P, I, acc(j, b, o, p['attributes']['COLOR_0'])[:, :3]/65535.)
            else: andere.append(P[I])
    return boden, np.concatenate(andere) if andere else None
def kachel(k):
    x0, z0 = k['x']-S/2, k['z']-S/2; boden, _ = netze(k['n']); andere = []
    if boden is None: return None
    for l in ALLE:   # Häuser der Nachbarkacheln ragen herüber
        if abs(l['x']-k['x']) < 1.5*S and abs(l['z']-k['z']) < 1.5*S:
            q = netze(l['n'])[1]
            if q is not None: lo = q.min(1); hi = q.max(1); andere.append(q[(hi[:, 0] > x0-1) & (lo[:, 0] < x0+S+1) & (hi[:, 2] > z0-1) & (lo[:, 2] < z0+S+1)])
    P, I, C = boden; H, R = raster(P, I, C, x0, z0); leer = np.isnan(H); gr = R[..., 0]*(R[..., 2] < .4)*~leer
    if (gr > .5).sum()*D*D < 15: return None
    # Lücken mit dem Nachbarn füllen, damit am Rand keine Halme abstürzen
    for _ in range(200):
        l = np.isnan(H)
        if not l.any(): break
        q = np.pad(H, 1, constant_values=np.nan); n = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]); m = ~np.isnan(n); s = np.where(m, n, 0).sum(0)/np.maximum(m.sum(0), 1); H = np.where(l & m.any(0), s, H)
    X, Z = np.meshgrid(x0+np.arange(K)*D, z0+np.arange(K)*D); frei = np.ones((K, K)); hoch = np.zeros((K, K))
    # Mauern, Schuppen, Stufen: alles, was knapp über dem Boden liegt, hält seinen Rasterpunkt frei
    if andere:
        q0 = q = np.concatenate(andere); q = q[(q[:, :, 1].min(1) < H.max()+.6)]; e = np.maximum(np.linalg.norm(q[:, 1]-q[:, 0], axis=1), np.linalg.norm(q[:, 2]-q[:, 0], axis=1)); m = np.clip(np.ceil(e/.3), 1, 40).astype(int)
        for g in np.unique(m):
            w = q[m == g]; a, c = np.meshgrid(np.linspace(0, 1, g+1), np.linspace(0, 1, g+1)); s = (a+c) <= 1.0001; a = a[s]; c = c[s]; p = (w[:, None, 0]*(1-a-c)[None, :, None]+w[:, None, 1]*a[None, :, None]+w[:, None, 2]*c[None, :, None]).reshape(-1, 3)
            ix = np.round((p[:, 0]-x0)/D).astype(int); iz = np.round((p[:, 2]-z0)/D).astype(int); s = (ix >= 0) & (ix <= N) & (iz >= 0) & (iz <= N); ix, iz, y = ix[s], iz[s], p[s, 1]; d = y-H[iz, ix]; s = (d > -.12) & (d < .5); frei[iz[s], ix[s]] = 0
        n = np.cross(q0[:, 1]-q0[:, 0], q0[:, 2]-q0[:, 0]); a = np.linalg.norm(n, axis=1); d = q0[(np.abs(n[:, 1]) > .25*a) & (a > .05)]   # unter Dächern wächst nichts
        if len(d): h, _ = raster(d.reshape(-1, 3), np.arange(len(d)*3).reshape(-1, 3), np.zeros((len(d)*3, 1)), x0, z0); frei[np.nan_to_num(h, nan=-1e9) > H+.3] = 0
    for t, a in INST:
        s = (a[:, 3] > x0-3) & (a[:, 3] < x0+S+3) & (a[:, 11] > z0-3) & (a[:, 11] < z0+S+3)
        for r in a[s]:
            dx, dz = X-r[3], Z-r[11]
            if t in FREI:
                bx = np.array([r[0], r[8]]); sk = np.linalg.norm(bx); bx = bx/max(sk, 1e-6); u = dx*bx[0]+dz*bx[1]; v = -dx*bx[1]+dz*bx[0]; h = FREI[t]; frei[(np.abs(u) < h[0]*sk) & (np.abs(v) < h[1]*sk)] = 0
                if t == 'beet': hoch -= 1.2*(1-glatt(1.2, 2.6, np.hypot(np.maximum(np.abs(u)-1.6, 0), np.maximum(np.abs(v)-.6, 0))))
            else: q = np.hypot(dx, dz); hoch += .75*(1-glatt(.45, 1.25, q))*BAEUME[t]
    gy, gx = np.gradient(H, D); hang = glatt(.22, .55, np.hypot(gx, gy)); rand = np.minimum(1, sum(np.roll(np.pad(gr*frei, 2, mode='edge'), (i, l), (0, 1))[2:-2, 2:-2] for i in (-2, 0, 2) for l in (-2, 0, 2))/9)
    n = .6*rauschen(X, Z, 19, 1)+.4*rauschen(X, Z, 7, 2); wild = np.clip(glatt(.56, .74, n)*.75+hang*.55*glatt(.3, .6, n)+hoch, 0, 1)*glatt(.55, .95, rand)
    f = .55*rauschen(X, Z, 13, 5)+.45*rauschen(X, Z, 4.5, 6); blum = np.clip(glatt(.55, .72, f)+hang*.35*glatt(.4, .6, f)-np.clip(-hoch, 0, 1), 0, 1)*glatt(.6, .98, rand)
    g = gr*frei; felder = []
    for cz in range(NC):
        for cx in range(NC):
            s = np.s_[int(cz*CH/D):int((cz+1)*CH/D)+1, int(cx*CH/D):int((cx+1)*CH/D)+1]; m = g[s] > .35; felder.append([round(float(H[s][m].min()), 2), round(float(H[s][m].max()), 2), int(blum[s][m].max()*100)] if m.any() else 0)
    u0 = float(H.min()); bild = np.dstack([gr*frei, wild, blum]); roh = (H-u0).astype('<f2').tobytes()+(np.clip(bild, 0, 1)*255+.5).astype(np.uint8).tobytes()
    return dict(n=k['n'], x=x0, z=z0, h=u0, f=felder), zlib.compress(roh, 9), (g > .5).sum()*D*D, bild
def laden():
    global INST, ALLE; s = json.load(open('karte/stadt/stadt.json', encoding='utf8')); P = {}
    for k in s['kacheln']:
        b = open(f"karte/stadt/kacheln/{k['n']}.bin", 'rb').read(); o = 0
        for t, n, *_ in k['m']:
            n = int(n); a = np.frombuffer(b[o:o+n*64], np.float32).reshape(-1, 16); o += n*64
            if t in FREI or t in BAEUME: P.setdefault(t, []).append(a)
    ALLE = s['kacheln']; INST = [(t, np.concatenate(l)) for t, l in P.items()]; return s
if __name__ == '__main__':
    s = laden(); T = sys.argv[1]
    with ProcessPoolExecutor(6, initializer=laden) as ex: E = [e for e in ex.map(kachel, s['kacheln'], chunksize=8) if e]
    kopf = []; o = 0
    for i, z, *_ in E: i['o'] = o; i['l'] = len(z); o += len(z); kopf.append(i)
    j = json.dumps(dict(raster=N, meter=S, feld=CH, kacheln=kopf), separators=(',', ':')).encode(); open(T+'/wiese.bin', 'wb').write(struct.pack('<I', len(j))+j+b''.join(z for _, z, *_ in E)); print('Kacheln', len(E), 'Rasen m2', int(sum(e[2] for e in E)), 'MB', round((o+len(j))/1e6, 1))
    if len(sys.argv) > 2:
        from PIL import Image
        x0 = min(i['x'] for i in kopf); z0 = min(i['z'] for i in kopf); w = int((max(i['x'] for i in kopf)-x0)/S+1); h = int((max(i['z'] for i in kopf)-z0)/S+1); B = np.zeros((h*80, w*80, 3), np.uint8)
        for i, _, _, b in E: a, c = int((i['z']-z0)), int((i['x']-x0)); B[a:a+80, c:c+80] = (np.dstack([b[..., 2]*b[..., 0], b[..., 0]*.55, b[..., 1]*b[..., 0]])[:-1:2, :-1:2]*255).astype(np.uint8)
        Image.fromarray(B).save(sys.argv[2])
