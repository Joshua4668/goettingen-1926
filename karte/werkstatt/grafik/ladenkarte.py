# Schreibt zu jedem Schaufenster die Warenart in den vierten Farbwert der fertigen Kacheln (Nummer / 32), abgelesen am nächsten Ladenschild derselben Hauswand.
# bauen.sh ruft es nach bauen.py auf. Aufruf im Spielordner: python -X utf8 ladenkarte.py <Ordner mit stadt.json und kacheln>
import json, struct, sys, collections, numpy as np
from wiesenkarte import lies, acc
# Warenart -> Schilder (Nummern aus schilder.json). 0 = ohne Schild, gemischter Laden. Welche Waren dazu gehören, steht in karte/shader/scheiben.gdshaderinc
ARTEN = {1: [12, 13], 2: [0, 1], 3: [11, 36, 37, 38], 4: [14], 5: [39], 6: [40], 7: [5, 6, 25, 26], 8: [24], 9: [42], 10: [23], 11: [3, 4, 17, 18], 12: [9, 44], 13: [15, 16], 14: [30], 15: [19],
         16: [20, 21], 17: [22, 45], 18: [7, 8], 19: [2, 29, 33, 43], 20: [31, 32], 21: [28], 22: [41], 23: [27], 24: [34, 35], 25: [10]}
Z = sys.argv[1]; S2A = {s: a for a, l in ARTEN.items() for s in l}
tafeln = json.load(open('karte/werkstatt/gen/schilder.json', encoding='utf8'))['tafeln']; laden = [(int(k[5:]), v['u'], v['text']) for k, v in tafeln.items() if k.startswith('laden')]
stadt = json.load(open(Z+'/stadt.json', encoding='utf8')); schilder = []; fenster = []
for k in stadt['kacheln']:
    try: j, b, o = lies(f"{Z}/kacheln/{k['n']}.glb")
    except FileNotFoundError: continue
    for x in j['nodes']:
        if 'mesh' not in x: continue
        for p in j['meshes'][x['mesh']]['primitives']:
            if 'material' not in p or j['materials'][p['material']]['name'] != 'schilder2': continue
            P = acc(j, b, o, p['attributes']['POSITION']).astype(float); U = acc(j, b, o, p['attributes']['TEXCOORD_0']).astype(float); I = acc(j, b, o, p['indices']).reshape(-1, 3).astype(int)
            if U.max() > 2: U = U/65535.
            m = U[I].mean(1); c = P[I].mean(1); n = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]])
            for i, u, t in laden:
                s = (m[:, 0] > u[0]) & (m[:, 0] < u[2]) & (m[:, 1] > u[1]) & (m[:, 1] < u[3])
                for q in np.flatnonzero(s): schilder.append([*c[q], *(n[q]/max(np.linalg.norm(n[q]), 1e-9)), i])
    b = open(f"{Z}/kacheln/{k['n']}.bin", 'rb').read(); o = 0
    for t, n, *_ in k['m']:
        n = int(n); a = np.frombuffer(b[o:o+n*64], np.float32).reshape(-1, 16); o += n*64
        if t in ('auslage', 'schauscheibe'): fenster += [(k['n'], t, i, r[[3, 7, 11]], r[[2, 6, 10]]/np.linalg.norm(r[[2, 6, 10]])) for i, r in enumerate(a)]
A = np.array(schilder); print('Schilddreiecke', len(A), 'Schaufenster', len(fenster)); aus = {}; z = collections.Counter(); weit = []
for n, t, i, p, v in fenster:
    d = A[:, :3]-p; h = np.hypot(d[:, 0], d[:, 2]); vor = np.abs(d[:, 0]*v[0]+d[:, 2]*v[2]); gleich = np.abs(A[:, 3]*v[0]+A[:, 5]*v[2]) > .9
    s = gleich & (vor < 1.2) & (np.abs(d[:, 1]) < 6); q = np.where(s, h, 1e9); g = int(q.argmin()); art = S2A.get(int(A[g, 6]), 0) if q[g] < 9 else 0
    weit.append(q[g]); z[art] += 1; aus.setdefault(n, {}).setdefault(t, []).append(art)
w = np.array(weit); print('mit Schild', int((w < 9).sum()), 'Abstand Mitte', round(float(np.median(w[w < 9])), 1), 'Arten', dict(z))
for k in stadt['kacheln']:
    p = f"{Z}/kacheln/{k['n']}.bin"; b = np.fromfile(p, np.float32).reshape(-1, 16); o = 0
    for t, n, *_ in k['m']:
        n = int(n)
        if t in ('auslage', 'schauscheibe'): b[o:o+n, 15] = np.array(aus[k['n']][t])/32
        o += n
    if k['n'] in aus: b.tofile(p)
