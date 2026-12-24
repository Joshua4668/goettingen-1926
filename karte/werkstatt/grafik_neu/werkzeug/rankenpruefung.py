# Prüft ranken.bin unabhängig von rankenkarte.py: Deckt Laub Fenster, Türen, Schilder, Lampen zu? Steckt etwas im Boden oder hängt es frei in der Luft?
# Im Spielordner: python -X utf8 ../texturen_neu/werkzeug/rankenpruefung.py ../texturen_neu
import sys, os, json, collections, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rankenkarte as r
OFFEN = ('fenster', 'fensterstein', 'tuer', 'tuerblatt', 'auslage', 'schauscheibe', 'scheibe', 'portal', 'kellerfenster', 'gotik', 'rundfenster', 'wandlampe', 'rohr', 'zunftarm', 'ausleger', 'markise')
def kachel(n):
    kopf = json.load(open(sys.argv[1]+'/ranken.json'))['kacheln'].get(n); z = collections.Counter(); schlimm = []
    if not kopf: return z, schlimm
    roh = open(sys.argv[1]+'/ranken.bin', 'rb').read(); L = []
    for t, c, o in kopf:
        if t[:6] in ('ballen', 'trieb_', 'franse'): a = np.frombuffer(roh, '<f4', c*20, o).reshape(-1, 20).astype(float); L += [(t, x) for x in a]
    if not L: return z, schlimm
    A = np.array([x for _, x in L]); M = A[:, :12].reshape(-1, 3, 4); g = np.linalg.norm(M[:, :, 1], axis=1); off = np.array([dict(b=0, t=.5, f=-.45)[t[0]] for t, _ in L]); C = M[:, :, 3]+M[:, :, 1]*off[:, None]; R = g*np.array([dict(b=.40, t=.16, f=.38)[t[0]] for t, _ in L]); nach = r.nachbarn(r.ALLE[n]); z['Laub'] += len(L)
    for l in nach:
        for t, a in r.INST[l].items():
            if t not in OFFEN: continue
            lo, hi = r.HU[t]; m = a[:, :12].reshape(-1, 3, 4); k = cKDTree(C); G = np.linalg.norm(m[:, :, :3], axis=1)
            for i, q in enumerate(k.query_ball_point(m[:, :, 3]+m[:, :, 1]*.5, 2.6)):
                for j in q:
                    d = (C[j]-m[i, :, 3])@m[i, :, :3]/G[i]**2; e = np.maximum(np.maximum(lo-d, d-hi), 0)*G[i]
                    if e[2] < .35 and np.hypot(e[0], e[1]) < R[j]-.10: z['über '+t] += 1; schlimm.append([t, *C[j].round(1).tolist()])
    W = np.concatenate([r.punkte(T[np.abs((T.mean(1)-C.mean(0))[:, [0, 2]]).max(1) < 75], .25) for l in nach for w, T in r.netz(l).items() if w in r.WAND or w == 'holz' or w.startswith('rh_')]); d = cKDTree(W).query(C)[0]; z['frei in der Luft (>0,6 m)'] += int((d > .6).sum()); schlimm += [['luft', *c.round(1).tolist()] for c in C[d > .6][:3]]
    b = r.hoch(C[::7], 0); z['im Boden'] += int((C[::7, 1] < b-.1).sum()); return z, schlimm
if __name__ == '__main__':
    with ProcessPoolExecutor(6, initializer=r.start) as ex: E = list(ex.map(kachel, json.load(open(sys.argv[1]+'/ranken.json'))['kacheln']))
    print(dict(sum((e[0] for e in E), collections.Counter()))); s = [x for e in E for x in e[1]]; print(s[::max(1, len(s)//25)][:25])
