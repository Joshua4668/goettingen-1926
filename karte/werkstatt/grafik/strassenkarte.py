# Leitet aus den Kacheln ab, wo auf Straßen, Plätzen und Gehwegen etwas liegt.
# Läuft bei jedem bauen.sh mit. Von Hand im Spielordner: python -X utf8 -W ignore karte/werkstatt/grafik/strassenkarte.py <ordner> [vorschau.png]
# strasse_karte.png (0,5 m): r = Gras in Fugen, g = abgefahrene Fahrspur, b = Pfütze;  strasse_spur.png: r = Abstand zur Straßenmitte, g = Stärke der Wagenspur
# strasse.json: Liste der Kacheln, strasse.bin: Standorte (16 Zahlen je Teil: Lage 3x4, dann Feld im Blatt, Ton, Reichweite, Zufall)
import json, os, struct, sys, time, zlib, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy import ndimage as nd
from PIL import Image
import wiesenkarte as wk
D = .25; N = 320; wk.D = D; wk.N = N; wk.K = N+1; S = 80.
def boden(k):   # Raster einer Kachel: Höhe, 3 Eckfarben, Belag (UV), Sperre (Mauer, Treppe, Dach darüber)
    j, b, o = wk.lies(f"karte/stadt/kacheln/{k['n']}.glb"); x0, z0 = k['x']-S/2, k['z']-S/2
    for x in j['nodes']:
        if 'mesh' in x and x['name'].split('.')[0] == 'boden':
            p = j['meshes'][x['mesh']]['primitives'][0]['attributes']; U = wk.acc(j, b, o, p['TEXCOORD_0']).astype(float); break
    else: return None
    P, I, C = wk.netze(k['n'])[0]; H, R = wk.raster(P, I, np.concatenate([C, U], 1), x0, z0); sp = np.zeros(H.shape, bool); hk = np.nan_to_num(H, nan=-1e9)
    for l in ALLE:
        if abs(l['x']-k['x']) < 1.5*S and abs(l['z']-k['z']) < 1.5*S:
            q = wk.netze(l['n'])[1]
            if q is None: continue
            lo, hi = q.min(1), q.max(1); q = q[(hi[:, 0] > x0-.5) & (lo[:, 0] < x0+S+.5) & (hi[:, 2] > z0-.5) & (lo[:, 2] < z0+S+.5)]
            if not len(q): continue
            n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); a = np.linalg.norm(n, axis=1); f = np.abs(n[:, 1]) > .2*a; d = q[f & (a > .02)]
            if len(d): h, _ = wk.raster(d.reshape(-1, 3), np.arange(len(d)*3).reshape(-1, 3), np.zeros((len(d)*3, 1)), x0, z0); sp |= np.nan_to_num(h, nan=-1e9) > hk+.04
            w = q[~f]; w = w[(w[:, :, 1].max(1) > np.nanmin(H)-.2) & (w[:, :, 1].min(1) < np.nanmax(H)+2)]   # senkrechte Wände als Linien abtasten
            if len(w):
                for a, c in ((0, 1), (1, 2), (2, 0)):
                    L = np.hypot(*(w[:, a]-w[:, c])[:, [0, 2]].T); m = int(min(np.ceil(L.max()/.2), 200))+1; t = np.linspace(0, 1, m)[None, :, None]; p = (w[:, a][:, None]*(1-t)+w[:, c][:, None]*t).reshape(-1, 3)
                    ix = np.round((p[:, 0]-x0)/D).astype(int); iz = np.round((p[:, 2]-z0)/D).astype(int); s = (ix >= 0) & (ix <= N) & (iz >= 0) & (iz <= N); ix, iz, y = ix[s], iz[s], p[s, 1]; dy = y-hk[iz, ix]; s = (dy > -1.5) & (dy < 2); sp[iz[s], ix[s]] = 1
    return k['n'], H[:N, :N].astype(np.float32), R[:N, :N].astype(np.float32), sp[:N, :N]
def start(a): global ALLE; ALLE = a
if __name__ == '__main__':
    T = sys.argv[1]; s = json.load(open('karte/stadt/stadt.json', encoding='utf8')); KA = s['kacheln']; X0 = min(k['x'] for k in KA)-S/2; Z0 = min(k['z'] for k in KA)-S/2; M = int((max(max(k['x'] for k in KA)-X0, max(k['z'] for k in KA)-Z0)+S/2)/D)
    H = np.full((M, M), np.nan, np.float32); F = np.zeros((M, M, 5), np.float32); SP = np.zeros((M, M), bool); lage = {}
    zw = os.environ.get('ZWISCHEN')   # Zwischenstand der Kacheln, spart beim Ausprobieren anderthalb Minuten
    if zw and os.path.exists(zw): q = np.load(zw); H, F, SP = q['H'], q['F'], q['SP']
    else:
        with ProcessPoolExecutor(8, initializer=start, initargs=(KA,)) as ex:
            for k, e in zip(KA, ex.map(boden, KA, chunksize=4)):
                if e: i, l = int((k['z']-S/2-Z0)/D), int((k['x']-S/2-X0)/D); H[i:i+N, l:l+N] = e[1]; F[i:i+N, l:l+N] = e[2]; SP[i:i+N, l:l+N] = e[3]
        if zw: np.savez(zw, H=H, F=F, SP=SP)
    uhr = time.time()
    INST = {}
    for k in KA:
        b = open(f"karte/stadt/kacheln/{k['n']}.bin", 'rb').read(); o = 0
        for t, n, *_ in k['m']: n = int(n); a = np.frombuffer(b[o:o+n*64], np.float32).reshape(-1, 16); o += n*64; INST.setdefault(t, []).append(a[:, [3, 11]])
    def orte(*t): return np.concatenate([np.concatenate(INST[x]) for x in t if x in INST])
    def punkte(p): m = np.ones((M, M), bool); i = np.clip(((p-[X0, Z0])/D).round().astype(int), 0, M-1); m[i[:, 1], i[:, 0]] = 0; return nd.distance_transform_edt(m).astype(np.float32)*D
    def edt(m): return nd.distance_transform_edt(~m).astype(np.float32)*D
    da = ~np.isnan(H); r, g, b, ux, uy = [F[..., i] for i in range(5)]; weg = da & (r < .3) & (b < .15) & ~SP; ki = ux < -.4; geh = weg & (g > .56) & ~ki; fb = weg & (g < .30) & ~ki; rin = weg & (g > .30) & (g < .43) & ~ki; asp = fb & (ux > .6); pfl = fb & (ux < .2)
    Hf = np.where(da, H, 0); gz, gx = np.gradient(nd.gaussian_filter(Hf, 2)); hang = np.hypot(gx, gz)/D
    dw = edt(SP | ~da); dbord = edt(da & (g > .43) & (g < .58) & ~ki); dbaum = punkte(orte('linde', 'baum')); rng = np.random.default_rng(1926)
    print('Abstände fertig s', int(time.time()-uhr))
    def rausch(w, saat): q = np.random.default_rng(saat).random((int(M*D/w)+3,)*2); a = nd.zoom(q, w/D, order=1)[:M, :M]; return nd.gaussian_filter(a, w/D/4)
    r1, r2, r3 = rausch(9, 1), rausch(5, 2), rausch(17, 3)
    # Straßenmitte
    seg = np.concatenate([np.concatenate([np.array(l)[:-1], np.array(l)[1:]], 1) for v in s['strassen'].values() for l in v if len(l) > 1]); seg = seg[np.hypot(*(seg[:, 2:]-seg[:, :2]).T) > .05]
    m = M//2; best = np.full((m, m), 99., np.float32); off = np.zeros((m, m), np.float32); rich = np.zeros((m, m, 2), np.float32)
    for x1, z1, x2, z2 in seg:
        a, c = [int(max((min(p, q)-7-o)*2, 0)) for p, q, o in ((x1, x2, X0), (z1, z2, Z0))]; e, f = [int(min((max(p, q)+7-o)*2, m)) for p, q, o in ((x1, x2, X0), (z1, z2, Z0))]
        if e <= a or f <= c: continue
        X, Z = np.meshgrid(X0+(np.arange(a, e)+.25)*.5, Z0+(np.arange(c, f)+.25)*.5); L = np.hypot(x2-x1, z2-z1); u, v = (x2-x1)/L, (z2-z1)/L
        if u < -1e-6 or (abs(u) < 1e-6 and v < 0): u, v, x1, z1 = -u, -v, x2, z2
        t = np.clip((X-x1)*u+(Z-z1)*v, 0, L); d = np.hypot(X-x1-t*u, Z-z1-t*v); n = (Z-z1)*u-(X-x1)*v; q = d < best[c:f, a:e]
        best[c:f, a:e][q] = d[q]; off[c:f, a:e][q] = (np.sign(n)*d)[q]; rich[c:f, a:e][q] = (u, v)
    gz, gx = np.gradient(off, .5); glatt = np.exp(-((np.hypot(gx, gz)-1)/.35)**2)*(best < 3.6); staerke = nd.gaussian_filter(nd.minimum_filter(np.where(glatt > .5, 1., 0.), 3), 2.5)
    voll = lambda a: a.repeat(2, 0).repeat(2, 1); halb = lambda a: a.reshape(m, 2, m, 2).mean((1, 3)); frb = (fb | (ki & weg)); staerke *= halb(nd.gaussian_filter(frb.astype(np.float32), 2)); mitte = voll(best); RI = rich.repeat(2, 0).repeat(2, 1)
    # Pfützen: wenige, nur wo es fast eben ist, gern an der Rinne und in Senken
    senke = nd.gaussian_filter(Hf, 14)-nd.gaussian_filter(Hf, 3); gut = nd.uniform_filter((fb | rin).astype(np.float32), 7) > .97; drin = np.exp(-np.minimum(dbord, 9)**2/2.5)
    pot = gut*(hang < .03)*(dw > 1)*(.12+1.0*drin+np.clip(senke*25, 0, 1))*np.clip((r3-.42)*6, 0.02, 1); pf = np.zeros((M, M), np.float32); q = np.flatnonzero(pot.ravel() > 0); q = rng.choice(q, 6000, p=pot.ravel()[q]/pot.ravel()[q].sum(), replace=False); da_ = []; 
    for i in q:
        z, x = divmod(int(i), M)
        if da_ and np.min(np.hypot(*(np.array(da_)-[x, z]).T)) < 17/D: continue
        da_.append((x, z)); R = rng.uniform(.5, 1.25)*(1.25 if dbord[z, x] > 2 else 1); u, v = RI[z, x] if RI[z, x].any() else (1, 0)
        for kk in range(3):   # drei überlappende Ovale ergeben eine lebendige Form
            cx, cz = x+(rng.normal(0, .5)*u*R)/D, z+(rng.normal(0, .5)*v*R)/D; e = int(3*R/D); a, c = int(max(cx-e, 0)), int(max(cz-e, 0)); X, Z = np.meshgrid(np.arange(a, min(cx+e, M)), np.arange(c, min(cz+e, M))); dx, dz = (X-cx)*D, (Z-cz)*D
            l = np.hypot((dx*u+dz*v)/1.45, (-dx*v+dz*u)/.75)/(R*rng.uniform(.6, 1)); o = pf[c:c+X.shape[0], a:a+X.shape[1]]; np.maximum(o, np.clip(1-.5*l, 0, 1), out=o)
    pf *= nd.gaussian_filter(gut.astype(np.float32), 1.5)
    kante = np.exp(-(np.minimum(dw, 9)/.8)**2)+.8*np.exp(-(np.minimum(dbord, 9)/.55)**2); ruhig = np.clip((mitte-2.2)/2.5, 0, 1)
    gras = np.clip(kante*(.35+.9*r2)+ruhig*np.clip((r1-.42)*3.4, 0, .9), 0, 1)*np.where(voll(staerke) > .3, .8, 1); gras = np.maximum(gras, pfl*np.clip((r1-.45)*7, 0, .8)); fahrt = np.clip(1.25-mitte/3.2, 0, 1)*np.clip(.45+r1, 0, 1)*frb
    K = np.dstack([halb(nd.gaussian_filter(x.astype(np.float32), 1)) for x in (gras, fahrt)]+[halb(pf)]); Image.fromarray((np.clip(K, 0, 1)*255+.5).astype(np.uint8)).save(T+'/strasse_karte.png')
    Image.fromarray((np.clip(np.dstack([.5+off/8, staerke, 0*off]), 0, 1)*255+.5).astype(np.uint8)).save(T+'/strasse_spur.png')
    # Einzelteile
    E = []; print('Karten fertig s', int(time.time()-uhr))
    def lege(dichte, feld, gr, reich, dreh=None, sperr=0., ton=(.88, 1.08), flach=.012, hub=.012):   # dichte je m2; dreh: None = zufällig, sonst Winkelfeld
        w = np.clip(dichte*D*D, 0, 1).astype(np.float32); iz, ix = np.nonzero(rng.random((M, M), np.float32) < w)
        if sperr:
            o = rng.permutation(len(ix)); besetzt = {}; ok = []
            for i in o:
                c = (int(ix[i]*D/sperr), int(iz[i]*D/sperr))
                if any((np.hypot(ix[i]-a, iz[i]-b)*D < sperr) for x in (-1, 0, 1) for y in (-1, 0, 1) for a, b in [besetzt.get((c[0]+x, c[1]+y), (1e9, 1e9))]): continue
                besetzt[c] = (ix[i], iz[i]); ok.append(i)
            ix, iz = ix[ok], iz[ok]
        n = len(ix); g_ = rng.uniform(*gr, n); a = rng.uniform(0, 2*np.pi, n) if dreh is None else dreh[iz, ix]+rng.normal(0, .06, n)+np.pi*rng.integers(0, 2, n); x = (ix+rng.uniform(-.45, .45, n)); z = (iz+rng.uniform(-.45, .45, n))
        ux_, uz_ = np.cos(a), np.sin(a); h = lambda p, q: nd.map_coordinates(Hf, [q, p], order=1, mode='nearest'); re = np.maximum(g_/2/D, .5); h0 = h(x, z); hx = [h(x+f*ux_*re, z+f*uz_*re) for f in (-1, 1)]; hz = [h(x-f*uz_*re, z+f*ux_*re) for f in (-1, 1)]
        gut_ = np.ones(n, bool)
        for p in (hx, hz): gut_ &= np.abs((p[0]+p[1])/2-h0) < flach
        for f1 in (-1, 1):   # Ecken: gleiche Ebene, frei von Mauern, kein Wasser
            for f2 in (-1, 1): px, pz = x+(f1*ux_-f2*uz_)*re*.9, z+(f1*uz_+f2*ux_)*re*.9; e = h0+f1*(hx[1]-hx[0])/2*.9+f2*(hz[1]-hz[0])/2*.9; gut_ &= np.abs(h(px, pz)-e) < flach*1.6; i, l = np.clip(pz.round().astype(int), 0, M-1), np.clip(px.round().astype(int), 0, M-1); gut_ &= weg[i, l]
        sx, sz = (hx[1]-hx[0])/(2*re*D), (hz[1]-hz[0])/(2*re*D); vx = np.stack([ux_, sx, uz_], 1); vz = np.stack([-uz_, sz, ux_], 1); vy = np.cross(vz, vx); vy /= np.linalg.norm(vy, axis=1)[:, None]
        o = np.stack([X0+x*D, h0+hub, Z0+z*D], 1); B = np.zeros((n, 16), np.float32)
        for c in range(3): B[:, c*4] = vx[:, c]*g_; B[:, c*4+1] = vy[:, c]*g_; B[:, c*4+2] = vz[:, c]*g_; B[:, c*4+3] = o[:, c]
        B[:, 12] = feld if np.isscalar(feld) else rng.choice(feld, n); B[:, 13] = rng.uniform(*ton, n); B[:, 14] = reich; B[:, 15] = rng.random(n); E.append(B[gut_]); return B[gut_]
    dr = np.minimum(dw, dbord); gz, gx = np.gradient(nd.gaussian_filter(dr, 1.5)); laengs = np.arctan2(gx, -gz)   # Richtung an der Kante entlang
    strich = np.arctan2(RI[..., 1], RI[..., 0]); ecke = np.exp(-((dr-.4)/.3)**2); laubn = np.clip((r1-.5)*5, 0, 1); lau = np.exp(-np.maximum(dbaum-1.5, 0)/3.2); fahr = np.where(voll(staerke) > .25, .4, 1.)
    lege(weg*((1.1*lau+.07+.25*laubn)*fahr*(1+2.5*ecke)), [0, 1, 1], (.10, .16), 24., hub=.010)
    lege(weg*((.14*lau+.010+.04*laubn)*fahr*(1+2*ecke)), 2, (.55, .9), 34.)
    lege(weg*ecke*(dr > .1)*(.45*np.exp(-np.maximum(dbaum-3, 0)/5)+.02+.13*laubn), 3, (.6, 1.1), 38., laengs, .8, flach=.02)
    karren = punkte(orte('pritschenwagen', 'leiterwagen', 'stand', 'stand2', 'marktschirm', 'marktschirm2', 'marktschirm3', 'saecke', 'bollerwagen')); ka = np.exp(-np.maximum(karren-1, 0)/1.6)
    lege(weg*(.30*ka+.05*(mitte < 4.5)*np.clip((r2-.45)*5, 0, 1)), 4, (.5, .95), 34., flach=.02); lege(weg*(.06*ka+.006*ecke), 5, (.6, .95), 38., sperr=1.5)
    lege(frb*weg*(mitte < 3)*.0022, 6, (.38, .5), 34., sperr=9); lege(weg*(.03*ecke+.10*(np.abs(ux+.5) < .35)+.02), 7, (.35, .7), 28.)
    gr_ = weg*(uy != 0)*1.; moos = np.exp(-((dr-.33)/.17)**2)*np.clip((r2-.36)*4, 0, 1)
    lege(weg*moos*.9, 9, (.28, .55), 36., laengs); lege(weg*moos*.12, 10, (.22, .34), 30.)
    markt = punkte(orte('stand', 'stand2', 'marktschirm', 'aushang', 'briefkasten')); lege(weg*(.012*np.exp(-markt/5)+.0008*ecke), [12, 13], (.18, .3), 28., sperr=3); lege(geh*(dw > .8)*.0004, 14, (.9, 1.3), 34., sperr=40)
    holz = punkte(orte('holzstapel', 'hackklotz')); lege(weg*(.25*np.exp(-np.maximum(holz-.6, 0)/1.)), 15, (.4, .7), 30.)
    klein = sum(len(e) for e in E)
    # Deckel und geflickte Stellen, Felder ab 20
    achse = np.exp(-((voll(off)-.9)/.35)**2)*(voll(staerke) > .35)
    lege(asp*achse*.12, 21, (.82, .9), 75., strich, 38, flach=.02); lege(pfl*achse*.12, 20, (.95, 1.05), 75., strich, 38, flach=.02)
    lege(rin*.4, 22, (.52, .56), 60., laengs, 26, flach=.02); lege(geh*(dbord > .5)*(dbord < 1.4)*.05, 23, (.52, .6), 55., laengs, 70, flach=.02); lege(geh*(dbord < 2)*.05, 24, (.26, .3), 45., laengs, 34, flach=.02)
    lege(asp*(dbord > 1.6)*.006, 26, (2.0, 3.2), 80., strich, 16, (1.35, 1.5), .025); lege(asp*(dbord > 1.4)*.004, 27, (.9, 1.5), 70., None, 34, (1.25, 1.4), .025); lege(asp*(dbord > .8)*.02, 28, (1.2, 2.2), 45., None, 6, flach=.025); lege(asp*(dbord > 1.4)*.002, 25, (1.0, 1.5), 70., None, 45, (1.35, 1.5), .025)
    # Grasbüschel (echte Halme), Feld 40
    lege((weg*moos*(3.2+.6*(mitte > 4))+pfl*np.clip((gras-.4)*4, 0, 2.2)*(voll(staerke) < .3)), 40, (.11, .27), 32., hub=-.004, flach=.03)
    A = np.concatenate(E); kopf = []; roh = b''
    for k in KA:
        if 'haus' in k: continue   # Außenhülle eines großen Gebäudes: gleicher Platz wie die gewöhnliche Kachel
        x, z = k['x']-S/2, k['z']-S/2; q = A[(A[:, 3] >= x) & (A[:, 3] < x+S) & (A[:, 11] >= z) & (A[:, 11] < z+S)]
        if not len(q): continue
        t = [q[q[:, 12] < 20], q[(q[:, 12] >= 20) & (q[:, 12] < 40)], q[q[:, 12] >= 40]]; y = zlib.compress(np.concatenate(t).astype('<f4').tobytes(), 9); kopf.append(dict(n=k['n'], a=[len(i) for i in t], o=len(roh), l=len(y))); roh += y
    json.dump(dict(lage=[X0, Z0, M*D], kacheln=kopf), open(T+'/strasse.json', 'w'), separators=(',', ':')); open(T+'/strasse.bin', 'wb').write(roh); print('Rechnen s', int(time.time()-uhr), 'Pfützen', len(da_), 'Teile', len(A), 'MB', round(len(roh)/1e6, 1), 'Karte', K.shape)
    if len(sys.argv) > 2:
        def aus(x, z, w=60): i, l, e = int((z-w-Z0)/D), int((x-w-X0)/D), int(2*w/D); B = np.dstack([gras, fahrt*.6+voll(staerke)*.2, pf > .5])[i:i+e, l:l+e]*.8+(geh[i:i+e, l:l+e]*.25+SP[i:i+e, l:l+e]*.6)[..., None]; q = A[(abs(A[:, 3]-x) < w) & (abs(A[:, 11]-z) < w)]; B[((q[:, 11]-z+w)/D).astype(int).clip(0, e-1), ((q[:, 3]-x+w)/D).astype(int).clip(0, e-1)] = [1, 1, 0]; return B
        Image.fromarray((np.clip(np.hstack([aus(75, 30), aus(268, -90)]), 0, 1)*255).astype(np.uint8)).resize((1600, 800), 0).save(sys.argv[2])
