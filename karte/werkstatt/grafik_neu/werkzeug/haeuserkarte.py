# Baut haeuser.bin und haeuser.json: je Ecke der Kachelwände und je Bauteil ein Byte, das sagt, was das Haus trägt.
# Byte = Holz * 64 + Wand * 8 + Dach (siehe haeuser_wand.gdshader), 255 = kein Haus. Nur für den Test nötig: Beim Einbau schreibt bauen.py das Byte als Deckkraft.
# Aufruf im Spielordner: python -X utf8 haeuserkarte.py <texturen_neu> <ordner mit ids.pkl und haeuser_ids.pkl> <ordner mit ecken.bin, ecken.json aus haeuser_ecken.gd>
import sys, json, pickle, zlib, collections, numpy as np, shapely
from shapely import STRtree
from scipy.spatial import cKDTree
Z, B, E = sys.argv[1:4]
H = pickle.load(open(B+'/haeuser_ids.pkl', 'rb')); IDS = pickle.load(open(B+'/ids.pkl', 'rb'))
DACH = {'alt': {2: .27, 0: .20, 3: .20, 4: .20, 1: .13}, 'neu': {1: .45, 2: .25, 0: .15, 4: .10, 3: .05}}
WAND = {'fach': {1: .32, 5: .20, 6: .28, 7: .20}, 'verputzt': {2: .27, 5: .20, 0: .20, 1: .20, 3: .24}, 'klein': {2: .30, 3: .22, 5: .24, 0: .24}, 'edel': {4: .38, 1: .40, 5: .12, 0: .10}, 'stein': {1: .28, 0: .22, 2: .22, 4: .20, 3: .07}}
HOLZ = {'alt': {0: .45, 1: .40, 2: .10, 3: .05}, 'neu': {0: .10, 1: .12, 2: .40, 3: .38}}
haus = {}
for t in H:
    if t['nr']: haus.setdefault(t['id'], []).append(t)
fp = [t['fp'] for t in H]; baum = STRtree(fp); byte = {}; zahl = collections.Counter()
def wahl(r, tab, schon):   # wie die Nachbarn nur im Notfall
    k = list(tab); w = np.array([tab[x]*(.06 if x in schon else 1) for x in k]); return k[int(r.choice(len(k), p=w/w.sum()))]
for i, l in haus.items():
    t = max(l, key=lambda q: q['area']); r = np.random.default_rng(zlib.crc32(('h'+i).encode())); typ = t['typ']
    n = {H[j]['id'] for q in l for j in baum.query(q['fp'].buffer(1.5), predicate='intersects')}-{i}; n = [byte[q] for q in n if q in byte]
    if t['kirche'] or t['plan'] or i in ('REITSTALL', 'SYNAGOGE'): b = 0+8*1+64*0
    else:
        fach = t['art'] == 'fach'; art = 'fach' if fach else 'stein' if t['mat'] or typ == 'backstein' else 'edel' if typ in ('klassik', 'stuck') else 'klein' if t['klein'] else 'verputzt'
        tab = dict(WAND[art])
        if t['name'] or t['area'] > 330: tab.pop(3, 0)          # bekannte und große Häuser sind gepflegt: kein Schlämmputz, keine abgefallenen Stellen
        d = wahl(r, DACH['neu' if typ in ('klassik', 'stuck', 'backstein') else 'alt'], {q & 7 for q in n}); w = wahl(r, tab, {q >> 3 & 7 for q in n}); h = wahl(r, HOLZ['alt' if fach and typ != 'heimat' else 'neu'], {q >> 6 for q in n})
        b = d+8*w+64*h; zahl[('Wand', art, w)] += 1; zahl[('Dach', d)] += 1; zahl[('Holz', h)] += 1
    byte[i] = b
nr = np.full(max(t['nr'] for t in H)+1, 255, np.uint8)
for i, l in haus.items(): nr[l[0]['nr']] = byte[i]
nr[0] = 255
lin = lambda c: np.clip(np.asarray(c, float), 0, 1)**2.2
ton = np.array([lin(t['holz'])/max(lin(t['holz']).sum(), 1e-3) for t in H]); tb = np.array([byte.get(t['id'], 255) if t['nr'] else 255 for t in H], np.uint8)
TYPEN = ['balken', 'first', 'gaube', 'zwerch', 'erker', 'fenster', 'fensterstein', 'rundfenster', 'scheibe', 'schnitz']
liste = json.load(open(E+'/ecken.json')); ecken = open(E+'/ecken.bin', 'rb'); aus = bytearray(); ver = {}; fern = []; leer = collections.Counter()
for k in json.load(open('karte/stadt/stadt.json', encoding='utf8'))['kacheln']:
    n = k['n']; kk = tuple(map(int, n[2:].split('_'))); v = ver[n] = dict(flaechen={}, teile={})
    for m, z, i, name, form, eins in liste.get(n, []):
        a = [np.frombuffer(ecken.read(z*4*s), np.float32).reshape(-1, s) for s in (3, 3, 2, 3)]; q = IDS.get((kk, m))
        if q is None: b = np.full(z, 255, np.uint8); leer[m] += z
        else:
            g = np.array([1, 1, 1, .3, .3, .3, .3, .3, .5, .5, .5]); d, j = cKDTree(q[:, :11]*g).query(np.c_[a[0], a[1], a[2], a[3]]*g, workers=-1)
            b = nr[q[j, 11].astype(int)].copy(); b[d > .6] = 255; fern.append(d)
        v['flaechen'][name] = [len(aus), z]; aus += b.tobytes()
    bl = open(f'karte/stadt/kacheln/{n}.bin', 'rb').read(); o = 0
    for typ, z, *_ in k['m']:
        z = int(z); x = np.frombuffer(bl[o:o+z*64], np.float32).reshape(-1, 16); o += z*64
        if typ not in TYPEN: continue
        p = np.c_[x[:, 3], -x[:, 11]]; c = x[:, 12:15]/np.maximum(x[:, 12:15].sum(1, keepdims=True), 1e-3); pt = shapely.points(p); a, j = baum.query(pt, predicate='dwithin', distance=1.3)
        w = shapely.distance(pt[a], np.array(fp, object)[j])+(2.5*np.abs(ton[j]-c[a]).sum(1) if typ == 'balken' else 0)+np.where(tb[j] == 255, 5, 0); b = np.full(z, 255, np.uint8); r = np.argsort(-w); b[a[r]] = tb[j[r]]
        v['teile'][typ] = [len(aus), z]; aus += b.tobytes()
open(Z+'/haeuser.bin', 'wb').write(aus); json.dump(ver, open(Z+'/haeuser.json', 'w'), separators=(',', ':'))
f = np.concatenate(fern); print('Häuser', len(byte), 'KB', len(aus)//1024, 'Abstand Mitte', np.median(f).round(4), '99,9 %', np.quantile(f, .999).round(3), 'nicht gefunden', int((f > .6).sum()), dict(leer)); print(sorted(zahl.items(), key=str))
