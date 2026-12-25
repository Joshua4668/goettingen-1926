# Trennt Flächen, die in derselben Ebene liegen und in dieselbe Richtung schauen: sonst blinken sie im Spiel, weil die Grafikkarte zwischen beiden wechselt.
# bau.py ruft entflackern(H) nach dem Bauskript auf, vor dem Lichtbild. Die kleinere Fläche (Rahmen, Fensterbank, Balken) kommt SCHRITT nach vorn. Verschoben werden
# die Eckpunkte des Bauteils selbst, Nachbarflächen wachsen also mit und es entstehen keine Risse. Nachmessen am fertigen Haus: flaechen.py
import numpy as np
NAH, SCHRITT, KLEIN = .0009, .0025, .002   # Meter, Meter, m2
def _ebenen(H):
    """Ebene Flächenstücke je Bauteil: (Punktfeld, Nummern der Eckpunkte, Normale, Dreiecke (n,3,3), Fläche)"""
    aus = []
    for g in H.gruppen:
        for i, (st, P, F, *_) in enumerate(g.teile):
            if H.stoffe[st].get('art'): continue
            N, A = [], []
            for f in F: q = P[f]; n = sum(np.cross(q[k - 1] - q[0], q[k] - q[0]) for k in range(2, len(q))); l = np.linalg.norm(n); N.append(n / max(l, 1e-12)); A.append(l / 2)
            topf = {}
            for f, n, a in zip(F, N, A):
                if a < 1e-6: continue
                d = P[f[0]] @ n
                for k in topf.setdefault(tuple(np.round(n, 1) + 0.), []):
                    if k[1] @ n > .99999 and abs(k[2] - d) < 1e-4: break
                else: topf[tuple(np.round(n, 1) + 0.)].append(k := [[], n, d, 0.])
                k[0].append(f); k[3] += a
            for l in topf.values():
                for fs, n, d, a in l: aus.append((P, np.unique(np.concatenate(fs)), n, [P[[f[0], f[k], f[k + 1]]] for f in fs for k in range(1, len(f) - 1)], a))
    return aus
def _schneiden(a, b):
    """Überdeckte Fläche zweier Dreiecke in der Ebene (Sutherland-Hodgman)"""
    c = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if c(*b) < 0: b = b[::-1]
    pol = [tuple(p) for p in a]
    for i in range(3):
        p, q = b[i], b[(i + 1) % 3]; neu = []
        for k in range(len(pol)):
            r, s = pol[k - 1], pol[k]; cr, cs = c(p, q, r), c(p, q, s)
            if (cr >= 0) != (cs >= 0): t = cr / (cr - cs); neu.append((r[0] + (s[0] - r[0]) * t, r[1] + (s[1] - r[1]) * t))
            if cs >= 0: neu.append(s)
        pol = neu
        if len(pol) < 3: return 0.
    return abs(sum(pol[k - 1][0] * pol[k][1] - pol[k][0] * pol[k - 1][1] for k in range(len(pol)))) / 2
def _paare(E):
    """Paare überdeckter Ebenen (große, kleine)"""
    T, W, M = [], [], []
    for i, (_, _, n, ts, _) in enumerate(E): T += ts; W += [i] * len(ts); M += [n] * len(ts)
    T, W, M = np.array(T), np.array(W), np.array(M); aus = {}
    for ax in range(3):
        for vz in (1, -1):
            ix = np.where((np.abs(M).argmax(1) == ax) & (M[:, ax] * vz > 0))[0]; u, v = [q for q in range(3) if q != ax]
            if not len(ix): continue
            lo, hi = T[ix].min(1), T[ix].max(1); o = np.argsort(lo[:, u], kind='stable'); ix, lo, hi = ix[o], lo[o], hi[o]; ende = np.searchsorted(lo[:, u], hi[:, u] - 1e-3)
            for k in range(len(ix)):
                j = np.arange(k + 1, ende[k])
                if not len(j): continue
                j = j[(lo[j, v] < hi[k, v] - 1e-3) & (hi[j, v] > lo[k, v] + 1e-3) & (lo[j, ax] < hi[k, ax] + NAH * 2) & (hi[j, ax] > lo[k, ax] - NAH * 2)]
                if not len(j): continue
                a, b = ix[k], ix[j]; b = b[(W[b] != W[a]) & ((M[b] @ M[a]) > .9999) & (np.abs((T[b].mean(1) - T[a].mean(0)) @ M[a]) < NAH)]
                for x in b:
                    p = tuple(sorted((W[a], W[x]), key=lambda i: (-E[i][4], i)))
                    if aus.get(p, 0) < KLEIN: aus[p] = aus.get(p, 0) + _schneiden(T[a][:, [u, v]], T[x][:, [u, v]]) / abs(M[a][ax])
    return [p for p, f in aus.items() if f >= KLEIN]
def entflackern(H, runden=10):
    for r in range(runden):
        E = _ebenen(H); paare = _paare(E); vor = {klein for _, klein in paare}
        if r == 0: anfang = len(paare)
        if not paare: break
        for i in vor: P, nr, n, *_ = E[i]; P[nr] += n * SCHRITT
    print(f'entflackert: {anfang} Paare, übrig {len(paare)} nach {r} Runden')
