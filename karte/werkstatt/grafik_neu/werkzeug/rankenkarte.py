# Lässt Ranken an den Hauswänden wachsen und schreibt ranken.json (Kopf, Standorte) und ranken.bin (fertige MultiMesh-Puffer) für ranken.gd.
# Je Wand entsteht ein Raster (10 cm): Wand, Balkentiefe und alles, was frei bleiben muss (Fenster, Türen, Schilder, Rohre, Lampen, Nachbarhäuser).
# Die Pflanze sucht sich vom Boden aus ihren Weg durch die freien Felder, danach werden Blattballen passender Größe gesetzt.
# Nach jedem Neubau der Kacheln noch einmal laufen lassen. Im Spielordner: python -X utf8 ../texturen_neu/werkzeug/rankenkarte.py ../texturen_neu [kachel ...]
import json, struct, sys, os, math, functools, collections, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import label, distance_transform_edt, maximum_filter, gaussian_filter, zoom
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components, dijkstra
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wiesenkarte import lies, acc, raster, S
D = .1; UP = np.array([0., 1, 0])
WAND = ('putz', 'backstein', 'klinker', 'bruchstein', 'stein', 'sandstein')
FLACH = ('schilder2', 'strschild', 'rh_glas', 'rh_holz', 'rh_stein', 'rh_metall', 'rh_licht', 'rh_platten', 'rh_sandstein')
RELIEF = ('balken', 'stein', 'schnitz')
EGAL = {'efeu', 'putzloch', 'baum', 'linde', 'obstbaum', 'rauch', 'vogel', 'wirbel', 'tauben', 'huehner', 'laubhaufen', 'huepfkaesten', 'draht', 'leine', 'first', 'gaube', 'zwerch', 'schornstein', *RELIEF}
GARTEN = ('beet', 'obstbaum', 'huehnerstall', 'hecke', 'kompost', 'waeschepfahl')
# Bausteine wie in ranken_formen.py
TEILE = ('ballen_a', 'ballen_b', 'ballen_c', 'trieb_a', 'trieb_b', 'franse', 'stamm_a', 'stamm_b', 'wurzel', 'fuss', 'kasten', 'ampel')
# Pflanze: Felder in ranken.png (dicht, locker/zweite Farbe, Trieb), Wuchs: Weite in m, Seitwärts-Kosten, Höchsthöhe, Anteil zweites Feld, Ballengröße
ART = {
 'efeu':      dict(f=(0, 1, 2), weit=(7, 12), seit=1.7, hoch=12., gr=1., franse=3),
 'wein':      dict(f=(4, 5, 7), weit=(8, 13), seit=1.25, hoch=12., gr=1.05),
 'weinrot':   dict(f=(5, 6, 7), weit=(7, 11), seit=1.3, hoch=11., gr=1.05),
 'rose_rosa': dict(f=(10, 8, 11), weit=(4.5, 7), seit=1.4, hoch=5., gr=.92),
 'rose_creme': dict(f=(10, 9, 11), weit=(4.5, 7), seit=1.4, hoch=5., gr=.92),
 'rebe':      dict(f=(13, 12, 11), weit=(7, 10), seit=.8, hoch=4.4, gr=1.05),
 'blauregen': dict(f=(15, 14, 11), weit=(8, 11), seit=.85, hoch=6., gr=1.1),
}
def huellen():
    r = {}
    for d in ('karte/stadt/module.glb', 'karte/innen/module.glb'):   # Fenster und Türen begehbarer Häuser stehen in der zweiten Datei
        j, b, o = lies(d)
        for n in j['nodes']:
            if 'mesh' not in n: continue
            t = n['name'].rsplit('_', 1)[0]
            for p in j['meshes'][n['mesh']]['primitives']:
                P = acc(j, b, o, p['attributes']['POSITION']); a, c = P.min(0), P.max(0)
                r[t] = (np.minimum(r[t][0], a), np.maximum(r[t][1], c)) if t in r else (a, c)
    return r
@functools.lru_cache(maxsize=40)
def netz(n):   # Dreiecke einer Kachel: Name -> (m, 3, 3)
    j, b, o = lies(f'karte/stadt/kacheln/{n}.glb'); r = collections.defaultdict(list)
    for x in j['nodes']:
        if 'mesh' not in x or x['name'].startswith('kollision'): continue
        for p in j['meshes'][x['mesh']]['primitives']: r[x['name'].split('.')[0]].append(acc(j, b, o, p['attributes']['POSITION']).astype(float)[acc(j, b, o, p['indices']).ravel().astype(int)].reshape(-1, 3, 3))
    if n == 'k_0_0':   # das Alte Rathaus steht in markt.glb, Lage wie in karte.gd
        j, b, o = lies('karte/stadt/markt.glb')
        for x in j['nodes']:
            if 'mesh' not in x or not x['name'].startswith('rathaus'): continue
            w = x['name'].split('_')[1]; w = w if w in ('putz', 'bruchstein') else 'rh_'+w
            for p in j['meshes'][x['mesh']]['primitives']: P = acc(j, b, o, p['attributes']['POSITION']).astype(float)[acc(j, b, o, p['indices']).ravel().astype(int)]; r[w].append(np.c_[P[:, 2]+47.3, P[:, 1]+.05, -P[:, 0]+5.2].reshape(-1, 3, 3))
    return {k: np.concatenate(v) for k, v in r.items()}
def start():
    global ST, ALLE, INST, HU; ST = json.load(open('karte/stadt/stadt.json', encoding='utf8')); ALLE = {k['n']: k for k in ST['kacheln']}; HU = huellen(); INST = {}
    for n, k in ALLE.items():
        b = open(f'karte/stadt/kacheln/{n}.bin', 'rb').read(); o = 0; d = INST[n] = {}
        for t, c, *_ in k['m']: c = int(c); d[t] = np.frombuffer(b, np.float32, c*16, o).reshape(-1, 16).astype(float); o += c*64
def nachbarn(k): return [n for n, l in ALLE.items() if abs(l['x']-k['x']) < 1.5*S and abs(l['z']-k['z']) < 1.5*S]
def punkte(T, ds):   # Dreiecke dicht abtasten
    if not len(T): return np.zeros((0, 3))
    e = np.maximum(np.linalg.norm(T[:, 1]-T[:, 0], axis=1), np.maximum(np.linalg.norm(T[:, 2]-T[:, 0], axis=1), np.linalg.norm(T[:, 2]-T[:, 1], axis=1))); m = np.clip(np.ceil(e/ds), 1, 400).astype(int); m = np.where(m > 12, np.ceil(m/8)*8, m).astype(int); aus = []
    for g in np.unique(m):
        w = T[m == g]; a, c = np.meshgrid(np.arange(g+1)/g, np.arange(g+1)/g); s = a+c <= 1.0001; a, c = a[s], c[s]
        aus.append((w[:, None, 0]*(1-a-c)[None, :, None]+w[:, None, 1]*a[None, :, None]+w[:, None, 2]*c[None, :, None]).reshape(-1, 3))
    return np.concatenate(aus)
WUERFEL = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (0, 1)], float); FL = np.array([(1, 3, 7), (1, 7, 5), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 2, 6), (0, 6, 4)])
def ecken(a, lo, hi):   # Hüllquader der Bauteile im Raum (n, 8, 3)
    M = a[:, :12].reshape(-1, 3, 4); q = np.array([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return np.einsum('nij,kj->nki', M[:, :, :3], q)+M[:, None, :, 3]
class Wand:
    def __init__(s, O, t, n, u1, y0, y1, h): s.O = O; s.t = t; s.n = n; s.b = u1; s.y0 = y0; s.y1 = y1; s.h = h   # O: linke Unterkante, t: nach rechts (von außen gesehen)
    def lok(s, P): d = P-s.O; return d@s.t, P[..., 1], d@s.n
    def welt(s, u, y, w): p = s.O+s.t*u+s.n*w; return np.array([p[0], y, p[2]])
def waende(n):   # Hauswände einer Kachel: zusammenhängende Dreiecke, dann nach Richtung und Ebene getrennt
    N = netz(n); T = [N[w] for w in WAND if w in N]
    if not T: return []
    T = np.concatenate(T); c = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(c, axis=1); ok = a > 1e-5; T, c, a = T[ok], c[ok], a[ok]; c = c/a[:, None]; a = a/2; ok = np.abs(c[:, 1]) < .2; T, c, a = T[ok], c[ok], a[ok]
    e = np.unique(np.round(T.reshape(-1, 3)*25).astype(int), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); m = e.max()+1; g = connected_components(coo_matrix((np.ones(e.size), (e.ravel(), np.roll(e, 1, 1).ravel())), (m, m)), False)[1][e[:, 0]]
    aus = []
    for h in np.unique(g):
        i = np.flatnonzero(g == h)
        if a[i].sum() < 6: continue
        rest = np.ones(len(i), bool)
        while rest.any():
            k = i[rest][a[i[rest]].argmax()]
            if a[k] < .4: break
            nn = np.array([c[k, 0], 0, c[k, 2]]); nn /= np.linalg.norm(nn); s = rest & (c[i]@nn > .985) & (np.abs((T[i].mean(1)-T[k, 0])@nn) < .32)
            q = i[s]; rest[s] = False; rest[i == k] = False
            if a[q].sum() < 5: continue
            nn = (c[q]*a[q, None]).sum(0); nn[1] = 0; nn /= np.linalg.norm(nn); t = np.cross(UP, nn); P = T[q].reshape(-1, 3); u = P@t; o = np.argsort(u.reshape(-1, 3).min(1)); lo = u.reshape(-1, 3).min(1)[o]; hi = np.maximum.accumulate(u.reshape(-1, 3).max(1)[o]); br = np.r_[0, np.flatnonzero(lo[1:] > hi[:-1]+.25)+1, len(o)]
            for x, y in zip(br[:-1], br[1:]):
                w = q[o[x:y]]; P = T[w].reshape(-1, 3); u = P@t
                if a[w].sum() < 5 or np.ptp(u) < 1.6: continue
                w0 = np.average(T[w].mean(1)@nn, weights=a[w]); O = t*u.min()+nn*w0; O[1] = 0; F = Wand(O, t, nn, np.ptp(u), P[:, 1].min(), P[:, 1].max(), int(h)); F.T = T[w]; aus.append(F)
    for i, f in enumerate(aus): f.nr = i; f.name = n
    return aus
@functools.lru_cache(maxsize=30)
def hoehen(n):   # Boden und höchstes Bauwerk je halbem Meter
    k = ALLE[n]; x0, z0 = k['x']-S/2, k['z']-S/2; B = []; H = []
    for l in nachbarn(k):
        for m, T in netz(l).items():
            lo, hi = T.min(1), T.max(1); T = T[(hi[:, 0] > x0-1) & (lo[:, 0] < x0+S+1) & (hi[:, 2] > z0-1) & (lo[:, 2] < z0+S+1)]
            (B if m in ('boden', 'bodensaum') else H).append(T)
    r = []
    for q in (B, H): q = np.concatenate(q) if q else np.zeros((0, 3, 3)); r.append(raster(q.reshape(-1, 3), np.arange(len(q)*3).reshape(-1, 3), np.zeros((len(q)*3, 1)), x0, z0)[0] if len(q) else np.full((161, 161), np.nan))
    return r
def hoch(P, was):   # Höhe an Punkten, nan ohne Fläche
    aus = np.full(len(P), np.nan)
    for i, p in enumerate(P):
        x, z = p[0], p[2]; n = f'k_{math.floor(x/S)}_{math.floor(-z/S)}'
        if n not in ALLE or abs(ALLE[n]['x']-x) > S/2+.01 or abs(ALLE[n]['z']-z) > S/2+.01: n = next((m for m, l in ALLE.items() if abs(l['x']-x) <= S/2 and abs(l['z']-z) <= S/2), None)
        if n is None: continue
        H = hoehen(n)[was]; a, b = int(round((x-ALLE[n]['x']+S/2)/.5)), int(round((z-ALLE[n]['z']+S/2)/.5)); q = H[b, a]
        if was == 0 and np.isnan(q): w = H[max(0, b-1):b+2, max(0, a-1):a+2]; q = np.nanmean(w) if (~np.isnan(w)).any() else np.nan
        aus[i] = q
    return aus
def feld(F):   # Raster der Wand: frei, Abstand zum Hindernis, Tiefe
    k = ALLE[F.name]; F.nu, F.nv = int(np.ceil(F.b/D))+1, int(np.ceil((F.y1-F.y0)/D))+1; W = np.full((F.nv, F.nu), -9.); sp = np.zeros_like(W, bool)
    def ein(P):
        u, y, w = F.lok(P); i = np.round(u/D).astype(int); j = np.round((y-F.y0)/D).astype(int); s = (i >= 0) & (i < F.nu) & (j >= 0) & (j < F.nv); return i[s], j[s], w[s]
    i, j, w = ein(punkte(F.T, .07)); np.maximum.at(W, (j, i), w); wand = W > -5; wand = maximum_filter(wand, 3) & wand
    R = np.where(wand, W, 0.); M = F.welt(F.b/2, (F.y0+F.y1)/2, 0); weit = math.hypot(F.b, F.y1-F.y0)/2+3
    for l in nachbarn(k):
        for t, a in INST[l].items():
            if t in EGAL and t not in RELIEF: continue
            a = a[np.hypot(np.hypot(a[:, 3]-M[0], a[:, 11]-M[2]), a[:, 7]-M[1]) < weit+2]
            if not len(a): continue
            if t in RELIEF:
                E = ecken(a, (-.5, -.5, 0), (.5, .5, 1)); w = F.lok(E)[2]; E = E[(w.min(1) > -.6) & (w.min(1) < .45)]
                if len(E): i, j, w = ein(punkte(E[:, FL].reshape(-1, 3, 3), .07)); s = w < .9; np.maximum.at(R, (j[s], i[s]), w[s])
                continue
            if t not in HU: raise KeyError(t)
            u, y, w = F.lok(ecken(a, *HU[t])); s = (w.min(1) < .42) & (w.max(1) > -.25)
            for uu, yy in zip(u[s], y[s]):
                r = .04; a0, a1 = int(np.floor((uu.min()-r)/D)), int(np.ceil((uu.max()+r)/D)); b0, b1 = int(np.floor((yy.min()-r-F.y0)/D)), int(np.ceil((yy.max()+r-F.y0)/D))
                if a1 >= 0 and b1 >= 0: sp[max(0, b0):b1+1, max(0, a0):a1+1] = True
        for m, T in netz(l).items():   # Schilder, Dächer, Nachbarwände vor dieser Wand
            if m in ('boden', 'bodensaum'): continue
            lo, hi = T.min(1), T.max(1); s = (hi[:, 1] > F.y0) & (lo[:, 1] < F.y1) & (np.hypot((lo[:, 0]+hi[:, 0])/2-M[0], (lo[:, 2]+hi[:, 2])/2-M[2]) < weit+4); T = T[s]
            if not len(T): continue
            u, y, w = F.lok(T); s = (w.max(1) > .005 if m in FLACH else w.max(1) > .16) & (w.min(1) < .5) & (u.max(1) > -.1) & (u.min(1) < F.b+.1); i, j, w = ein(punkte(T[s], .07)); r = W[j, i]
            q = (w > r+(.004 if m in FLACH else .14)) & (w < .6); sp[j[q], i[q]] = True
    sp |= R-np.where(wand, W, 0) > .46; F.S = maximum_filter(R, 3)
    uu = np.arange(F.nu)*D; auf = uu[::4]; g = hoch([F.welt(u, 0, .4) for u in auf], 0); d = hoch([F.welt(u, 0, 1.25) for u in auf], 1)
    if np.isnan(g).mean() > .5: return False
    g = np.interp(uu, auf[~np.isnan(g)], g[~np.isnan(g)]); d = np.nan_to_num(d, nan=-99)[np.minimum(np.arange(F.nu)//4, len(auf)-1)]; F.g = g; V = F.y0+np.arange(F.nv)[:, None]*D
    sp |= V < g[None]-.02; sp |= (V < d[None]+.35) & (d[None] > g[None]+1.); F.sp = sp; F.frei = wand & ~sp
    q = np.pad(~F.frei, ((1, 1), (0, 0)), constant_values=True); C = distance_transform_edt(~q)[1:-1]*D; rand = np.minimum(uu+.05, F.b-uu+.05)/.72
    unten = (V-g[None])   # am Boden darf der Ballen aufsitzen
    q2 = F.frei | (V < g[None]+.12); C2 = distance_transform_edt(np.pad(q2, ((0, 1), (0, 0)), constant_values=False))[:-1]*D; C = np.where(unten < 1.2, np.minimum(C2, unten+.12), C); F.C = np.where(F.frei, np.minimum(C, np.maximum(rand, 0)[None]), 0); return True
def rausch(rng, sh, w):
    q = rng.random((int(sh[0]*D/w)+3, int(sh[1]*D/w)+3)); z = zoom(q, (sh[0]/(q.shape[0]-1)+1, sh[1]/(q.shape[1]-1)+1), order=1)[:sh[0], :sh[1]]; return (z-z.min())/max(np.ptp(z), 1e-6)
def wege(F, rng, art, saat):   # günstigste Wege von der Wurzel aus
    a = ART[art]; nv, nu = F.nv, F.nu; V = F.y0+np.arange(nv)[:, None]*D-F.g[None]; ok = F.frei & (F.C >= .13) & (V < a['hoch']); K = .7+3.2*rausch(rng, (nv, nu), 1.1)**2+1.2*rausch(rng, (nv, nu), .4)+1.5*np.clip(.35-F.C, 0, 1); id = np.arange(nv*nu).reshape(nv, nu); r, c, w = [], [], []
    for dv, du in ((0, 1), (1, 0), (1, 1), (1, -1)):
        A = np.s_[0:nv-dv, max(0, -du):nu-max(0, du)]; B = np.s_[dv:nv, max(0, du):nu-max(0, -du)]; s = ok[A] & ok[B]; se = np.where((V[A] > 2.3) | (art not in ('rebe', 'blauregen')), a['seit'], 2.4)
        l = np.hypot(dv, du*se)*D*(K[A]+K[B])/2/1.9; r.append(id[A][s]); c.append(id[B][s]); w.append(l[s])
    G = coo_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), (nv*nu,)*2).tocsr(); d, p, q = dijkstra(G, False, [id[s] for s in saat], return_predecessors=True, min_only=True); return d.reshape(nv, nu), p
def saatplatz(F, u):   # tiefste freie Stelle nahe u
    i0 = int(u/D)
    for di in sorted(range(-6, 7), key=abs):
        i = i0+di
        if not 0 <= i < F.nu: continue
        j = int(np.ceil((F.g[i]-F.y0)/D))+1
        if 0 <= j < F.nv-12 and F.frei[j:j+12, i].all() and F.C[j+4:j+12, i].min() >= .13: return j, i
def leer(): return collections.defaultdict(list)
def setzen(aus, F, teil, u, y, w, sx, sy, sz, rng, felder, roll=0., n=None, ton=None, neig=0., farbe=(1., 1., 1.)):
    n = F.n if n is None else n; t = np.cross(UP, n); X = t*math.cos(roll)+UP*math.sin(roll); Y = UP*math.cos(roll)-t*math.sin(roll)
    if neig: Z_ = n*math.cos(neig)-Y*math.sin(neig); Y = Y*math.cos(neig)+n*math.sin(neig)
    else: Z_ = n
    p = F.welt(u, y, w); M = np.c_[X*abs(sx), Y*sy, Z_*sz, p]; h = rng.uniform(.90, 1.08) if ton is None else ton; warm = (1.10, .97, .72) if felder[0] in (0, 1, 2, 3, 17) else farbe; f = (h*rng.uniform(.95, 1.07)*warm[0], h*warm[1], h*rng.uniform(.93, 1.05)*warm[2], 1.)
    aus[teil].append([*M.ravel(), *f, felder[0], felder[1], rng.random(), float(sx < 0)])
def wachsen(aus, F, rng, art, saat, weit, staerke=1.):
    a = ART[art]; d, p = wege(F, rng, art, saat); drin = np.isfinite(d) & (d < weit)
    if drin.sum()*D*D < 1.2: return 0, d
    P = np.clip(1-d/weit, 0, 1); P[~drin] = 0; gedeckt = np.zeros_like(d); V = F.y0+np.arange(F.nv)*D; jj, ii = np.nonzero(drin); n = 0; yy, xx = np.mgrid[-9:10, -9:10]; dist = np.hypot(yy, xx)*D; f = a['f']; luecke = .65*rausch(rng, d.shape, .75)+.35*rausch(rng, d.shape, .3); kahl = {'efeu': 0., 'wein': .7, 'weinrot': .7}.get(art, 1.1)
    for r in (.62, .50, .38, .28):
        r0 = r; r = r*a['gr']; s = np.flatnonzero((F.C[jj, ii] >= r*.86) & (P[jj, ii] > (.10 if r0 > .3 else .02)) & (r0 < .30+.55*P[jj, ii])); rng.shuffle(s); s = s[:9000]
        for q in s:
            j, i = jj[q], ii[q]
            if gedeckt[j, i] >= .42 or luecke[j, i] > .34+.55*P[j, i]*staerke: continue
            if V[j]-F.g[i] < kahl and rng.random() < .85: continue   # unten sieht man den alten Stamm
            sch = dist < r*.95; Y, X = j+yy[sch], i+xx[sch]; k = (Y >= 0) & (Y < F.nv) & (X >= 0) & (X < F.nu); gedeckt[Y[k], X[k]] += 1-dist[sch][k]/(r*.95)*.72
            k = np.s_[max(0, j-int(r*5)):j+int(r*5)+1, max(0, i-int(r*5)):i+int(r*5)+1]; tief = np.where(F.frei[k], F.S[k], -9).max(); y = V[j]; b = rng.random()
            fl = rng.random(); zweit = {'efeu': .40+.5*(1-P[j, i]), 'wein': .15+.40*(1-P[j, i]), 'weinrot': .30+.4*(1-P[j, i]), 'rebe': .30, 'blauregen': .30}.get(art, .62); felder = ((f[1], f[0]) if fl < .4 else (f[1], f[1]) if fl < .6 else (f[0], f[1])) if rng.random() < zweit*1.3 else (f[0], f[0]); ton = (.80+.24*min(1, (y-F.g[i])/3.5))*rng.uniform(.93, 1.07)
            setzen(aus, F, 'ballen_'+'abc'[int(rng.integers(3))], i*D, y+rng.uniform(-.04, .04), max(tief, F.S[j, i])-.015, 2*r*rng.uniform(.94, 1.06)*(1 if b < .5 else -1), 2*r*rng.uniform(.94, 1.08), (.45+1.1*r)*rng.uniform(.85, 1.3), rng, felder, rng.uniform(-.38, .38), None, ton); n += 1
    # Triebe an der Wuchsfront, sie zeigen dahin, wo die Pflanze hin will
    if f[2] is not None:
        vor = np.flatnonzero((P[jj, ii] < .55) & (P[jj, ii] > .01) & ((P[jj, ii] < .28) | (luecke[jj, ii] > .5)) & (F.C[jj, ii] >= .14)); rng.shuffle(vor); frisch = np.zeros_like(d); gy, gx = np.gradient(np.where(np.isfinite(d), d, weit*1.5)); m = 0
        for q in vor[:1500]:
            j, i = jj[q], ii[q]
            if frisch[j, i] or m > 22: continue
            v = np.array([gx[j, i], gy[j, i]+.35*abs(gx[j, i])+.02]); v /= max(np.linalg.norm(v), 1e-6)
            if v[1] < -.1: continue
            l = rng.uniform(.6, 1.15); wegp = [(j+int(round(v[1]*x/D)), i+int(round(v[0]*x/D))) for x in np.arange(0, l, D)]
            if not all(0 <= y < F.nv and 0 <= x < F.nu and F.C[y, x] >= .11 for y, x in wegp): continue
            frisch[max(0, j-4):j+5, max(0, i-4):i+5] = 1; tief = max(F.S[y, x] for y, x in wegp)
            setzen(aus, F, 'trieb_'+'ab'[m % 2], i*D-v[0]*.12, V[j]-v[1]*.12, tief, l*(1 if m % 3 else -1), l, .8, rng, (f[2], f[2]), math.atan2(-v[0], v[1]), None, rng.uniform(.98, 1.15)); n += 1; m += 1
    # hängende Fransen unter breiten Stellen
    if a.get('franse'):
        s = np.flatnonzero((P[jj, ii] > .12) & (P[jj, ii] < .6)); rng.shuffle(s); m = 0
        for q in s[:250]:
            j, i = jj[q], ii[q]; h = int(.8/D)
            if m >= a['franse'] or j-h < 0 or i < 5 or i+5 >= F.nu or not F.frei[j-h:j+1, i-4:i+5].all() or gedeckt[j-h:j-3, i].mean() > .4: continue
            g = rng.uniform(.75, .95); setzen(aus, F, 'franse', i*D, V[j]+.12, F.S[j-h:j+1, i-4:i+5].max(), g, g, 1., rng, (3, 3)); m += 1; n += 1
    # Stämme: Wege von einigen Enden zurück zur Wurzel, dicker, wo mehrere zusammenlaufen
    last = collections.Counter(); ziel = np.flatnonzero((P[jj, ii] > .22) & (P[jj, ii] < .72)); rng.shuffle(ziel); kette = []
    # jeder abgesetzte Laubfleck bekommt seine sichtbare Ranke, sonst schiene er zu schweben
    fl, anz = label(gedeckt > 0, np.ones((3, 3))); haupt = {fl[max(0, j-3):j+8, max(0, i-3):i+4].max() for j, i in saat}; einzel = []
    for c in range(1, anz+1):
        q = np.flatnonzero((fl[jj, ii] == c) & np.isfinite(d[jj, ii]))
        if c not in haupt and len(q): einzel.append(q[d[jj[q], ii[q]].argmin()])
    pflicht = set()
    for q in [*einzel, *ziel[:7]]:
        k = jj[q]*F.nu+ii[q]; w = [k]
        while p.ravel()[k] >= 0: k = p.ravel()[k]; w.append(k); last[k] += 1
        kette.append(w[::-1])
        if len(kette) <= len(einzel): pflicht.update(zip(w[1:], w[:-1]))
    belegt = set()
    for w in kette:
        kn = w[::5]+([w[-1]] if (len(w)-1) % 5 else [])
        for x, y in zip(kn[:-1], kn[1:]):
            if (x, y) in belegt: continue
            belegt.add((x, y)); (j0, i0), (j1, i1) = divmod(x, F.nu), divmod(y, F.nu); hb = V[j0]-F.g[i0]
            if hb > 4.5 and rng.random() < .5 and len(pflicht) == 0: continue
            rad = min(.075, .016*math.sqrt(last[y]+1.))*(1.25 if hb < .8 else 1); A = F.welt(i0*D, V[j0]-(.15 if hb < .3 else 0), F.S[j0, i0]+.03); B = F.welt(i1*D, V[j1], F.S[j1, i1]+.03); v = B-A; l = np.linalg.norm(v)
            if l < .05: continue
            Y = v/l; Z_ = F.n-Y*(F.n@Y); Z_ /= np.linalg.norm(Z_); X = np.cross(Y, Z_); M = np.c_[X*rad*2, Y*l*1.08, Z_*rad*2, A]; h = rng.uniform(.8, 1.1); aus['stamm_'+'ab'[int(rng.integers(2))]].append([*M.ravel(), h, h, h, 1., 0, 0, rng.random(), 0.])
    for j, i in saat:   # Wurzelstock und Grün am Mauerfuß
        wa = F.S[j:j+8, max(0, i-3):i+4].max(); g = F.g[i]; b = rng.uniform(.85, 1.25)
        if F.C[j+3:j+9, i].min() > .22: setzen(aus, F, 'wurzel', i*D, g-.06, wa+.02, b*(1 if rng.random() < .5 else -1), b*rng.uniform(1., 1.3), 1., rng, (16, 16)); n += 1
        for du in (rng.uniform(-.25, .2), rng.uniform(.5, .8), -rng.uniform(.5, .8)):
            x = i+int(du/D)
            if 5 < x < F.nu-5 and not F.sp[j+1:j+4, x-4:x+5].any() and rng.random() < .8: q = rng.uniform(.75, 1.15); setzen(aus, F, 'fuss', x*D, F.g[x]-.05, wa, q*(1 if rng.random() < .5 else -1), q*rng.uniform(.8, 1.05), 1., rng, (17, 17), 0., None, rng.uniform(.8, 1.)); n += 1
    F.fertig = getattr(F, 'fertig', 0)+n; return n, np.where(drin, d, np.inf)
def ecke(aus, F, G, seite, dF, rng, art, weit):   # Ballen genau um die Hausecke
    n = F.n+G.n; n /= np.linalg.norm(n); i = 2 if seite < 0 else F.nu-3; y = F.g[i]+.35; f = ART[art]['f']
    while y < F.y1-.3:
        j = int((y-F.y0)/D); r = rng.uniform(.26, .40)
        if j < F.nv and np.isfinite(dF[j, i]) and F.frei[max(0, j-2):j+3, i].all(): setzen(aus, F, 'ballen_'+'abc'[int(rng.integers(3))], 0. if seite < 0 else F.b, y, F.S[j, i]*.7-.03, 2*r, 2*r, 1.1, rng, (f[0], f[1] if rng.random() < .3 else f[0]), rng.uniform(-.25, .25), n, rng.uniform(.88, 1.02))
        y += r*rng.uniform(.9, 1.3)
def partner(F, W, seite):   # Wand desselben Hauses, die an der Ecke anschließt (nur Außenecken)
    E = F.welt(0 if seite < 0 else F.b, 0, 0)
    for G in W:
        if G.h != F.h or G is F or abs(G.n@F.n) > .6: continue
        q = G.welt(G.b if seite < 0 else 0, 0, 0)
        if np.hypot(q[0]-E[0], q[2]-E[2]) < .5 and G.n@F.t*seite > 0: return G
def nah(k, p, typen, r):
    return sum(int((np.hypot(a[:, 3]-p[0], a[:, 11]-p[2]) < r).sum()) for l in nachbarn(k) for t, a in INST[l].items() if t in typen)
BESONDERS = json.load(open('karte/stadt/orte.json', encoding='utf8')) if os.path.exists('karte/stadt/orte.json') else {}
def kachel(n):
    k = ALLE[n]; W = waende(n); aus = leer(); orte = []; rng = np.random.default_rng([1926, int(k['x'])+9000, int(k['z'])+9000]); haus = collections.defaultdict(list); [haus[f.h].append(f) for f in W]; zuletzt = []; bes = {}
    for name in ('Aula', 'Altes Rathaus'):
        o = BESONDERS[name]['fassade']; d = [(abs((np.array([o[0], 0, o[1]])-f.O)@f.n) if -2 < (np.array([o[0], 0, o[1]])-f.O)@f.t < f.b+2 else 99, f) for f in W]
        if d and min(x[0] for x in d) < 6: bes[min(d, key=lambda x: x[0])[1].h] = name
    ef = INST[n].get('efeu', np.zeros((0, 16)))
    def pflanze(F, u, art=None, weit=None, mit_ecke=True, zwei=True, staerke=1.):
        if not hasattr(F, 'C') and not feld(F): return 0
        s = saatplatz(F, u)
        if s is None: return 0
        p = F.welt(u, 0, 0); garten = nah(k, p, GARTEN, 11)
        if art is None:
            g = {'efeu': 4., 'wein': 2.4, 'weinrot': 1.2, 'rose_rosa': 1.5, 'rose_creme': 1.3, 'rebe': 1.2, 'blauregen': 1.}
            if garten: g['rebe'] *= 1.8; g['rose_rosa'] *= 1.5; g['efeu'] *= .8
            for q, a_ in zuletzt:
                if np.hypot(q[0]-p[0], q[2]-p[2]) < 28: g[a_] *= .12
            x = np.array(list(g.values())); art = list(g)[int(rng.choice(len(x), p=x/x.sum()))]
        weit = weit or rng.uniform(*ART[art]['weit'])*(1.12 if garten else 1.); saat = [s]
        if zwei and F.b > 5.5 and rng.random() < .45:
            t = saatplatz(F, F.b*rng.uniform(.1, .9))
            if t and abs(t[1]-s[1]) > 18: saat.append(t)
        m, d = wachsen(aus, F, rng, art, saat, weit, staerke)
        if m < 5: return m
        for seite in (-1, 1):
            if not mit_ecke or min(u, F.b-u) > 1.6 or (u < F.b/2) != (seite < 0): continue
            G = partner(F, W, seite)
            if G is None or (not hasattr(G, 'C') and not feld(G)): continue
            t = saatplatz(G, G.b-.6 if seite < 0 else .6)
            if t: m += wachsen(aus, G, rng, art, [t], weit*rng.uniform(.6, .9))[0]; ecke(aus, F, G, seite, d, rng, art, weit)
        zuletzt.append((p, art)); orte.append([art, round(p[0], 1), round(p[2], 1), round(float(F.n[0]), 2), round(float(F.n[2]), 2), round(F.b, 1), round(F.y1-F.y0, 1), int(garten), m]); return m
    st = collections.Counter(haeuser=len(haus))
    for h, L in haus.items():
        if h in bes:
            name = bes[h]; o = BESONDERS[name]['stehen']; v = sorted((f for f in L if f.b > 3 and (np.array([o[0], 0, o[1]])-f.O)@f.n > 2), key=lambda f: -f.b); st[name] = len(v)
            if name != 'Aula': v += sorted((f for f in L if f.b > 3 and f not in v), key=lambda f: -f.b)
            for f in v[:6]: orte.append(['?'+name, round(f.O[0], 1), round(f.O[2], 1), round(float(f.n[0]), 2), round(float(f.n[2]), 2), round(f.b, 1), round(f.y1-f.y0, 1), 0, 0])
            bes[h] = (name, v); continue
        P = [f for f in L if f.b > 2.2]
        if not P: continue
        mauer = max(f.y1-f.y0 for f in P) < 2.8; alt = []
        for f in P:
            if len(ef): u, y, w = f.lok(ef[:, [3, 7, 11]]); s = (u > 0) & (u < f.b) & (np.abs(w) < .5) & (ef[:, [2, 6, 10]]@f.n > .5); alt += [(f, x) for x in u[s]]
        if alt:
            st['alt'] += 1; ok = 0
            for f, u in alt:
                u = [u, .5, f.b-.5][int(rng.choice(3, p=[.5, .25, .25]))]
                for x in (u, .5, f.b-.5, f.b*.35, f.b*.65):
                    ok = pflanze(f, x)
                    if ok >= 5: break
                if ok >= 5: break
            st['alt_neu'] += ok >= 5; st['bewachsen'] += ok >= 5; continue
        f = P[int(rng.integers(len(P)))]; m = f.welt(f.b/2, 0, 1.); garten = nah(k, m, GARTEN, 11); laden = nah(k, m, ('auslage', 'schauscheibe'), f.b/2+3)
        if rng.random() < (.05 if mauer else .012 if laden else .085 if garten else .04):
            for x in ((.6, f.b-.6, f.b*.5) if rng.random() < .5 else (f.b-.6, .6, f.b*.4)):
                ok = pflanze(f, x)
                if ok >= 5: st['bewachsen'] += 1; break
    for h, L in haus.items():
        if h in bes or rng.random() > .25: continue
        f = max(L, key=lambda f: nah(k, f.welt(f.b/2, 0, 0), ('tuer', 'tuerrahmen'), f.b/2)-abs(f.b-8)*.01)
        if f.b > 3 and (hasattr(f, 'C') or feld(f)): ampeln(f, n, aus, rng)
    for h, q in bes.items():
        if isinstance(q, tuple): besonders(q[0], q[1], pflanze, W)
    # Hänger unter Blumenkästen, damit nicht jeder Kasten gleich aussieht
    for r in INST[n].get('blumen', []):
        if rng.random() < .16:
            M = r[:12].reshape(3, 4); l = np.linalg.norm(M[:, 0]); z = M[:, 2]/np.linalg.norm(M[:, 2]); X = M[:, 0]/l; p = M[:, 3]+z*.24-UP*.62; h = rng.uniform(.5, .62); aus['kasten'].append([*np.c_[X*l*.96, UP*h, z*.8, p+UP*(.66-h)].ravel(), 1, 1, 1, 1, 18, 18, rng.random(), 0])
    st['nachgebessert'] = putzen(k, aus); st['orte'] = len([o for o in orte if o[0][0] != '?']); return n, {t: np.array(v, np.float32) for t, v in aus.items()}, orte, st
OFFEN = ('fenster', 'fensterstein', 'tuer', 'tuerblatt', 'auslage', 'schauscheibe', 'scheibe', 'portal', 'kellerfenster', 'gotik', 'rundfenster', 'wandlampe', 'rohr', 'zunftarm', 'ausleger', 'markise')
def putzen(k, aus):   # Endkontrolle: Laub, das doch vor einer Öffnung oder weit weg von jeder Wand sitzt, fällt weg
    n = 0; MITTE = dict(b=0, t=.5, f=-.45); RAD = dict(b=.40, t=.16, f=.38); teile = [t for t in aus if t[:6] in ('ballen', 'trieb_', 'franse') and aus[t]]
    if not teile: return 0
    A = {t: np.array(aus[t])[:, :12].reshape(-1, 3, 4) for t in teile}; alle = np.concatenate([a[:, :, 3] for a in A.values()]); KA = cKDTree(alle); W = []
    for l in nachbarn(k):
        for w, T in netz(l).items():
            if w in WAND or w == 'holz' or w.startswith('rh_'): T = T[KA.query(T.mean(1), distance_upper_bound=30)[0] < 1+np.linalg.norm(T-T.mean(1)[:, None], axis=2).max(1)]; W.append(punkte(T, .25))   # nur Dreiecke nahe am Laub
    W = np.concatenate(W); W = cKDTree(W)
    for t in teile:
        M = A[t]; g = np.linalg.norm(M[:, :, 1], axis=1); C = M[:, :, 3]+M[:, :, 1]*MITTE[t[0]]; R = g*RAD[t[0]]; weg = W.query(C)[0] > .55; K = cKDTree(C)
        for l in nachbarn(k):
            for o in OFFEN:
                a = INST[l].get(o)
                if a is None: continue
                lo, hi = HU[o]; m = a[:, :12].reshape(-1, 3, 4); G = np.linalg.norm(m[:, :, :3], axis=1)
                for i, q in enumerate(K.query_ball_point(m[:, :, 3]+m[:, :, 1]*.5, 2.6)):
                    for j in q: d = (C[j]-m[i, :, 3])@m[i, :, :3]/G[i]**2; x = np.maximum(np.maximum(lo-d, d-hi), 0)*G[i]; weg[j] |= x[2] < .35 and np.hypot(x[0], x[1]) < R[j]-.10
        n += int(weg.sum()); aus[t] = [v for v, w in zip(aus[t], weg) if not w]
        if not aus[t]: del aus[t]
    return n
def besonders(name, v, pflanze, W):
    if name == 'Aula':   # wie auf dem Zielbild: linke Ecke hoch bewachsen, rechts eine kleinere
        t = v[0].t; links = min(v, key=lambda f: f.O@t); rechts = max(v, key=lambda f: f.O@t+f.b); pflanze(links, .7, 'efeu', 12.5, zwei=False, staerke=.72); pflanze(rechts, rechts.b-.7, 'efeu', 8., zwei=False, staerke=.8)
    else:   # Altes Rathaus dezent: höchstens zwei schmale Stellen
        n = 0
        for f in v:
            for x in sorted(np.arange(.6, f.b-.5, 1.1), key=lambda x: min(x, f.b-x)):
                if n < 2 and f.b > 3 and pflanze(f, x, 'efeu', 6.5, False, False) >= 5: n += 1; break
def ampeln(F, n, aus, rng):   # Blumenampel neben einer Haustür
    a = np.concatenate([INST[n].get(t, np.zeros((0, 16))) for t in ('tuer', 'tuerrahmen')]); u, y, w = F.lok(a[:, [3, 7, 11]])
    for x, h in zip(u[(np.abs(w) < .5) & (u > 0) & (u < F.b)], y[(np.abs(w) < .5) & (u > 0) & (u < F.b)]):
        for d in rng.permutation([-1.15, 1.15]):
            i, j = int((x+d)/D), int((h+2.75-F.y0)/D)
            if i < 4 or i > F.nu-5 or j < 10 or j+2 >= F.nv or not F.frei[j-10:j+2, i-3:i+4].all(): continue
            if (x+d) > 0: setzen(aus, F, 'ampel', x+d, h+2.75, F.S[j-3:j+1, i-1:i+2].max()-.01, 1., 1., 1., rng, (19, 19)); return
if __name__ == '__main__':
    start(); T = sys.argv[1]; nur = sys.argv[2:] or list(ALLE)
    with ProcessPoolExecutor(6, initializer=start) as ex: E = list(ex.map(kachel, nur, chunksize=1))
    kopf = {}; roh = b''; orte = []; st = collections.Counter(); z = collections.Counter()
    for n, a, o, s in E:
        st.update(s); orte += o; q = []
        for t, v in sorted(a.items()): q.append([t, len(v), len(roh)]); roh += v.astype('<f4').tobytes(); z[t] += len(v)
        if q: kopf[n] = q
    open(T+'/ranken.bin', 'wb').write(roh); json.dump(dict(kacheln=kopf, orte=orte), open(T+'/ranken.json', 'w'), separators=(',', ':'))
    print(dict(st)); print(dict(z), sum(z.values()), 'MB', round(len(roh)/1e6, 1)); print(collections.Counter(o[0] for o in orte)); print([o for o in orte if o[0][0] == '?' or 'k_' in str(sys.argv[2:])][:40])
