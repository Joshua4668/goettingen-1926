# Außenmaße der großen Gebäude in Hausmaßen (a rechts, b hinein, z über Nullpunkt) als Vorlage für bau_<name>.py.
# Braucht ~/.cache/goettingen-1926/geo_in/dump.pkl (einmaliger Abzug aus dem Kartenbau) und karte/innen/gross/orte.json. Ergebnis: grundriss/<name>.txt und .png
import pickle, json, os, sys, numpy as np, cv2
import shapely
from shapely import wkt, geometry, affinity
H = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zugang.py'), encoding='utf8').read().split('O = json')[0]); O = json.load(open(H + '/../../innen/gross/orte.json', encoding='utf8')); D = pickle.load(open(os.path.expanduser('~/.cache/goettingen-1926/geo_in/dump.pkl'), 'rb')); os.makedirs(H + '/grundriss', exist_ok=True)
T = [(t, wkt.loads(t['fp']) if isinstance(t['fp'], str) else t['fp']) for t in D['teile']]
for n, o in O.items():
    o0 = np.array([o['o'][0], -o['o'][2]]); z0 = o['o'][1]; e1 = np.array([o['e1'][0], -o['e1'][1]]); e2 = np.array([-e1[1], e1[0]]); lok = lambda P: np.c_[(np.asarray(P)[:, :2] - o0) @ e1, (np.asarray(P)[:, :2] - o0) @ e2]
    mitte = geometry.Point(o0 + e2 * 2); nah = next((l for r in (1.5, 4, 8) if (l := [(t, g) for t, g in T if g.distance(mitte) < r and g.area > 40])), []); rest = [x for x in T if x[1].distance(mitte) < 60]
    while True:   # alles, was zum selben Haus gehört (gleicher Kopf der Kennung) oder die Kirche berührt
        neu = [x for x in rest if not any(x[0] is y[0] for y in nah) and any(x[0]['nr'][:16] == y[0]['nr'][:16] and x[1].distance(y[1]) < .5 for y in nah)]
        if not neu: break
        nah += neu
    Z = [f'{o["name"]}: Teile (Umriss in Metern, a rechts, b hinein), z über dem Nullpunkt; Nullpunkt liegt auf {z0:.2f} m\n']; L = []
    for t, g in sorted(nah, key=lambda x: -x[1].area):
        w = np.concatenate([np.asarray(x).reshape(-1, 3) for x in t['wall']]) if len(t['wall']) else np.zeros((1, 3)); r = np.concatenate([np.asarray(x).reshape(-1, 3) for x in t['roof']]) if len(t['roof']) else w
        for p in getattr(g, 'geoms', [g]):
            q = lok(p.simplify(.05).exterior.coords)[:-1]; L.append((q, w[:, 2].min() - z0, w[:, 2].max() - z0)); Z.append(f'{t["nr"][-8:]} {t["name"] or ""} {p.area:.0f} m², Wand {w[:, 2].min() - z0:.1f} bis {t["ztop"] - z0:.1f}, Dach bis {r[:, 2].max() - z0:.1f}: ' + ' '.join(f'({a:.1f},{b:.1f})' for a, b in q) + '\n')
    # Gelände unter dem Haus: der Boden innen muss überall darüber liegen
    Q = [x for dx in (-1, 0, 1) for dy in (-1, 0, 1) if os.path.exists(f := f'{R}/stadt/kacheln/k_{int(o["o"][0] // 80) + dx}_{int(-o["o"][2] // 80) + dy}.glb') for x in glb(f, 'kollision')]; Q = np.array(Q); m3 = Q.mean(1); g3 = shapely.union_all([g for _, g in nah]) if nah else geometry.Point(o0).buffer(1)
    nz = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); eb = np.abs(nz[:, 1]) > .8 * np.linalg.norm(nz, axis=1); inn = eb & shapely.contains_xy(g3, m3[:, 0], -m3[:, 2]) & (np.abs(m3[:, 1] - z0) < 4)
    if inn.any(): h = Q[inn].reshape(-1, 3); q = lok(np.c_[h[:, 0], -h[:, 2]]); zz = h[:, 1] - z0; b_ = np.linspace(q[:, 1].min(), q[:, 1].max(), 6); Z.append('\nGelände unter dem Haus (höchster Punkt je Streifen, der Innenboden muss darüber liegen): ' + ', '.join(f'b {u:.0f} bis {v:.0f}: {zz[k].max():.2f}' for u, v in zip(b_, b_[1:]) if (k := (q[:, 1] >= u) & (q[:, 1] <= v)).any()) + '\n')
    al = np.concatenate([q for q, _, _ in L]) if L else np.zeros((1, 2)); lo, hi = al.min(0) - 2, al.max(0) + 2; F = {}
    for k, v in D['ins'].items():
        for x in v:
            if not any(s in x['typ'] for s in ('fenster', 'gotik', 'rosette', 'tuer', 'tor', 'portal', 'masswerk')) or 'laden' in x['typ']: continue
            a = np.asarray(x['a'], float); q = lok(a[:, 9:11]); m = ((q > lo) & (q < hi)).all(1)
            for r, w in zip(q[m], a[m]): F.setdefault((x['typ'], round(float(w[11] - z0), 1), round(float(np.hypot(*w[:2])), 2), round(float(w[8]), 2)), []).append((round(float(r[0]), 1), round(float(r[1]), 1)))
    Z.append('\nFenster und Türen außen (Bauteil, z unten, Maßstab Breite x Höhe: Stellen a,b)\n'); [Z.append(f'{k[0]} z {k[1]} ({k[2]} x {k[3]}): ' + ' '.join(f'({a},{b})' for a, b in sorted(set(v))) + '\n') for k, v in sorted(F.items())]
    open(f'{H}/grundriss/{n}.txt', 'w', encoding='utf8', newline='\n').writelines(Z)
    s = min(900 / max(hi - lo), 24); B = np.full((int((hi - lo)[1] * s), int((hi - lo)[0] * s), 3), 255, np.uint8); px = lambda q: np.stack([(q[:, 0] - lo[0]) * s, B.shape[0] - (q[:, 1] - lo[1]) * s], 1).astype(np.int32)
    for i, (q, u, v) in enumerate(L): cv2.polylines(B, [px(q)], True, (90, 60 + 40 * (i % 4), 30), 2); c = px(q.mean(0)[None])[0]; cv2.putText(B, f'{u:.1f}/{v:.1f}', (int(c[0]) - 40, int(c[1])), 0, .5, (0, 0, 0), 1)
    for v in F.values(): [cv2.circle(B, tuple(int(e) for e in c), 3, (0, 0, 220), -1) for c in px(np.array(v))]
    for t in o['tueren']: c = px(np.array([[t['a'], t['b']]]))[0]; cv2.circle(B, tuple(int(e) for e in c), 7, (0, 160, 0), -1)
    for m in range(int(np.ceil(lo[0] / 5) * 5), int(hi[0]), 5): c = px(np.array([[m, lo[1]]]))[0]; cv2.putText(B, str(m), (int(c[0]), B.shape[0] - 4), 0, .4, (120, 120, 120), 1)
    for m in range(int(np.ceil(lo[1] / 5) * 5), int(hi[1]), 5): c = px(np.array([[lo[0], m]]))[0]; cv2.putText(B, str(m), (2, int(c[1])), 0, .4, (120, 120, 120), 1)
    cv2.imencode('.png', B)[1].tofile(f'{H}/grundriss/{n}.png'); print(n, len(L), 'Teile')
