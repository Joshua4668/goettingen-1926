"""Misst in der fertigen Karte nach, ob Fenster und Schilder richtig vor der Wand sitzen:
  glas     Die Wand steht vor der Scheibe und schaut durchs Fenster
  luecke   Hinter dem Fensterrahmen klafft Luft bis zur Wand
  schild   Balken, Brett, Wand oder andere Bauteile verdecken ein Schild
  weit     Ein Schild steht mehr als nötig vor dem, was hinter ihm ist
  tuer     Sockel, Balken oder die eigene Wand verdecken ein Türblatt
  zugebaut Kein Fehler, nur zur Kenntnis: Ein anderes Haus steht direkt vor dem Fenster oder schneidet mit seiner Wand hinein
Aufruf: python abstaende.py [karte/stadt] [liste.json], braucht numpy. Regeln und Maße: geo_in/abstand.py"""
import collections, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from schweben import netze

KEINE_WAND = {'boden', 'bodensaum', 'schilder2', 'strschild', 'kollision-colonly', 'kollision'}
# Scheibe je Bauteil in dessen eigenen Einheiten: x von/bis, y von/bis, Abstand vor der Wand; Außenkante des Rahmens; Tiefe des Rahmens in der Wand
SCHEIBEN = {'fenster': ((-.476, .476, .03, .97), .012, (-.5, .5, 0, 1)), 'fensterstein': ((-.45, .45, .025, .97), .012, (-.6, .6, -.05, 1.05)),
            'auslage': ((-.48, .48, .02, .98), .012, (-.5, .5, 0, 1)), 'rundfenster': None, 'gotik': None}
# Türblatt je Bauteil: x von/bis, y von/bis (ohne die Stufe davor), Vorderkante vor der Wand
TUEREN = {'tuer': ((-.50, .50, .14, 2.05), .075), 'portal': ((-.62, .62, .10, 2.0), .078)}
# Was ein Schild verdecken kann. Markisen, Ausleger, Zunftzeichen und Laternen stehen mit Absicht davor.
DAVOR = {'balken', 'stein', 'schnitz', 'fenster', 'fensterstein', 'fensterrahmen', 'steinrahmen', 'auslagerahmen', 'tuerrahmen', 'tuerblatt', 'scheibe', 'schauscheibe',
         'tuer', 'auslage', 'laden', 'portal', 'erker', 'erkerfuss', 'rosette', 'putzloch', 'rohr', 'blumen', 'gotik', 'rundfenster', 'bogentuer', 'hoftor', 'reittor'}
TIEF = .60       # so weit vor dem Schild zählt ein Teil noch als Hindernis (Meter)
WEIT = .06       # so viel Luft darf zwischen Schild und dem Teil dahinter sein
KANTE = .03      # Wand, die an einer Stelle so weit aus der übrigen hervortritt, gehört nicht zur Fassade des Fensters
FREMD = .15      # Wand, die weiter vor dem Fenster steht, gehört zu einem anderen Haus (wie in geo_in/abstand.py)


def modulnetze(ordner):
    aus = collections.defaultdict(list)
    for p in (Path(ordner) / 'module.glb', Path(ordner).parent / 'innen' / 'module.glb'):
        for name, D in (netze(p) if p.exists() else {}).items(): aus[name.rsplit('_', 1)[0]].append((name.rsplit('_', 1)[1], D))
    return aus


def tiefen(D, X, Y):
    """Größte und kleinste Tiefe z der Dreiecke D (n,3,3) über den Punkten X, Y. Ohne Treffer: nan"""
    a, b, c = D[:, 0], D[:, 1], D[:, 2]; f = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(f) > 1e-9
    a, b, c, f = a[ok], b[ok], c[ok], f[ok]
    if not len(f): return np.full(len(X), np.nan), np.full(len(X), np.nan)
    px, py = X[:, None] - a[:, 0], Y[:, None] - a[:, 1]; s = (px * (c[:, 1] - a[:, 1]) - py * (c[:, 0] - a[:, 0])) / f; t = (py * (b[:, 0] - a[:, 0]) - px * (b[:, 1] - a[:, 1])) / f
    z = np.where((s > -1e-6) & (t > -1e-6) & (s + t < 1 + 1e-6), a[:, 2] + s * (b[:, 2] - a[:, 2]) + t * (c[:, 2] - a[:, 2]), np.nan); leer = np.isnan(z).all(1)
    return np.where(leer, np.nan, np.where(np.isnan(z), -np.inf, z).max(1)), np.where(leer, np.nan, np.where(np.isnan(z), np.inf, z).min(1))


def schilder(D):
    """Dreiecke eines Netzes zu einzelnen Schildern zusammenfassen (gemeinsame Ecken)"""
    e = np.unique(np.round(D.reshape(-1, 3) * 100).astype(int), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); w = np.arange(e.max() + 1 if len(e) else 0)
    while True:
        m = w[e].min(1); v = w.copy(); np.minimum.at(v, e.ravel(), np.repeat(m, 3)); v = v[v]
        if (v == w).all(): break
        w = v
    g = w[e[:, 0]] if len(e) else np.zeros(0, int); return [D[g == i] for i in np.unique(g)]


def kachel(arg):
    ordner, k, M = arg; N = netze(Path(ordner) / 'kacheln' / f"{k['n']}.glb"); W, H = (np.concatenate([np.zeros((0, 3, 3))] + [D for n, D in N.items() if n not in KEINE_WAND and not n.startswith('deko_') and (n == 'holz') == h]) for h in (False, True))   # holz: Dachunterseiten und Bretter hinter Schildern
    B = np.fromfile(Path(ordner) / 'kacheln' / f"{k['n']}.bin", '<f4').reshape(-1, 16).astype(float)[:, :12].reshape(-1, 3, 4); lo, hi = W.min(1), W.max(1); Hlo, Hhi = H.min(1), H.max(1); i = 0; aus = []; zahl = collections.Counter(); teile = {}
    for typ, n, *_ in k['m']: teile[typ] = B[i:i + int(n)]; i += int(n)
    def nah(p, q): return ((lo <= q) & (hi >= p)).all(1)
    for typ, maße in SCHEIBEN.items():
        if maße is None or typ not in teile: continue
        (x0, x1, y0, y1), vor, (a0, a1, b0, b1) = maße; X, Y = (q.ravel() for q in np.meshgrid(np.linspace(x0, x1, 9), np.linspace(y0, y1, 11))); r = np.linspace(0, 1, 9); RX = np.r_[a0 + (a1 - a0) * r, a0 + (a1 - a0) * r, r * 0 + a0, r * 0 + a1]; RY = np.r_[r * 0 + b0, r * 0 + b1, b0 + (b1 - b0) * r, b0 + (b1 - b0) * r]
        E = np.array([[x, y, z] for x in (a0, a1) for y in (b0, b1) for z in (-.4, .4)])
        for T in teile[typ]:
            zahl['fenster'] += 1; A, o = T[:, :3], T[:, 3]; dick = np.linalg.norm(A[:, 2]); q = (E / [1, 1, dick]) @ A.T + o; j = nah(q.min(0), q.max(0))
            if not j.any(): continue
            L = (W[j] - o) @ np.linalg.inv(A).T; z = L[:, :, 2] * dick; L = np.dstack([L[:, :, :2], z]); L = L[(np.abs(z).min(1) < .4)]; n_ = np.cross(L[:, 1] - L[:, 0], L[:, 2] - L[:, 0]); quer = np.abs(n_[:, 2]) > .3 * np.linalg.norm(n_, axis=1); L = L[quer]   # Wände, die quer anstoßen, zählen nicht
            if not len(L): continue
            t = tiefen(L, X, Y)[0] - vor * dick; t = np.where(np.abs(t) > .4, np.nan, t); fremd = np.isfinite(t) & (t > FREMD - .012); eigen = t[np.isfinite(t) & ~fremd]
            if len(eigen) and np.median(eigen) < 0: fremd |= np.isfinite(t) & (t > KANTE)   # eigene Wand liegt richtig, nur eine andere Wand ragt herein
            if fremd.any(): aus.append(('zugebaut', typ, *np.round(o, 2).tolist(), round(float(np.nanmax(t)), 3), round(float(fremd.mean()), 2)))
            t = np.where(fremd, np.nan, t)
            if np.isfinite(t).any() and np.nanmax(t) > 0: aus.append(('glas', typ, *np.round(o, 2).tolist(), round(float(np.nanmax(t)), 3), round(float((t > 0).mean()), 2)))
            hinten = M[typ + '@tief'] * dick; t = -tiefen(L, RX, RY)[0] - hinten; t = np.where(np.abs(t + hinten) > .4, np.nan, t)
            if np.isfinite(t).any() and np.nanmax(t) > .004: aus.append(('luecke', typ, *np.round(o, 2).tolist(), round(float(np.nanmax(t)), 3), round(float((t > .004).mean()), 2)))
    hind = [(t, T, *(lambda P: (P.min(0), P.max(0)))(M[t].reshape(-1, 3))) for t in teile if t in DAVOR and t in M for T in [teile[t]] if len(T)]
    kasten = []
    for t, T, a, b in hind: E = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); Q = np.einsum('nij,ej->nei', T[:, :, :3], E) + T[:, None, :, 3]; kasten.append((t, T, Q.min(1), Q.max(1)))
    for typ, ((x0, x1, y0, y1), vor) in TUEREN.items():
        X, Y = (q.ravel() for q in np.meshgrid(np.linspace(x0, x1, 9), np.linspace(y0, y1, 24)))
        for T in teile.get(typ, ()):
            zahl['tueren'] += 1; A, o = T[:, :3], T[:, 3]; I = np.linalg.inv(A).T; dick = np.linalg.norm(A[:, 2]); E = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0, .5 / dick)]) @ A.T + o; p, q = E.min(0), E.max(0); C = [('wand', W[nah(p, q)])]
            for t, S, a, b in kasten:
                if t in ('stein', 'balken', 'schnitz'): C += [(t, M[t] @ S[i_, :, :3].T + S[i_, :, 3]) for i_ in np.flatnonzero(((a <= q) & (b >= p)).all(1))]
            decke = np.full(len(X), -9.); schuld = np.full(len(X), '', object)
            for w, D in C:
                g = tiefen((D - o) @ I, X, Y)[0] * dick - vor * dick; g = np.where(np.isnan(g) | (g > (FREMD if w == 'wand' else .5)), -9., g); b_ = g > decke; decke = np.where(b_, g, decke); schuld[b_] = w
            zu = float((decke > .003).mean())
            if zu > .02: aus.append(('tuer', collections.Counter(schuld[decke > .003]).most_common(1)[0][0], *np.round(o, 2).tolist(), round(float(decke.max()), 3), round(zu, 2), typ))
    for mat in ('schilder2', 'strschild'):
        for S in schilder(N.get(mat, np.zeros((0, 3, 3)))):
            zahl['schilder'] += 1; n = np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0]).sum(0); n /= max(np.linalg.norm(n), 1e-9)
            if abs(n[1]) > .5: continue
            P = S.reshape(-1, 3); m = P.mean(0); e = np.cross([0, 1, 0], n); e /= np.linalg.norm(e); h = np.cross(n, e); R = np.array([e, h, n]); L = (S - m) @ R.T; u0, v0 = L[:, :, 0].min(), L[:, :, 1].min(); u1, v1 = L[:, :, 0].max(), L[:, :, 1].max()
            X, Y = (q.ravel() for q in np.meshgrid(np.linspace(u0 + .02, u1 - .02, 25), np.linspace(v0 + .02, v1 - .02, 7))); eigen = tiefen(L, X, Y)[0]; p, q = P.min(0) - .6, P.max(0) + .6; C = [(D - m) @ R.T for D in (W[nah(p, q)], H[((Hlo <= q) & (Hhi >= p)).all(1)]) if len(D)]; wer = ['wand'] * len(C)
            for t, T, a, b in kasten:
                for i_ in np.flatnonzero(((a <= q) & (b >= p)).all(1)): C.append((M[t] @ T[i_, :, :3].T + T[i_, :, 3] - m) @ R.T); wer.append(t)
            decke = np.full(len(X), -9.); schuld = np.full(len(X), '', object)
            for w, D in zip(wer, C):
                g = tiefen(D, X, Y)[0] - eigen; g = np.where(np.isnan(g) | (g > TIEF), -9., g); b_ = g > decke; decke = np.where(b_, g, decke); schuld[b_] = w
            zu = float((decke > .0005).mean()); art = 'tafel' if mat == 'schilder2' else 'strasse'; groß = round(float(u1 - u0), 2)
            if zu > .01: aus.append(('schild', collections.Counter(schuld[decke > .0005]).most_common(1)[0][0], *np.round(m, 2).tolist(), round(float(decke.max()), 3), round(zu, 2), groß, *np.round(n, 2).tolist()))
            elif -decke.max() > WEIT: aus.append(('weit', art, *np.round(m, 2).tolist(), round(float(-decke.max()), 3), 1., groß, *np.round(n, 2).tolist()))
    return dict(zahl), aus


def main():
    t0 = time.time(); ordner = sys.argv[1] if len(sys.argv) > 1 else 'karte/stadt'; K = json.loads((Path(ordner) / 'stadt.json').read_text(encoding='utf-8'))['kacheln']; roh = modulnetze(ordner)
    M = {t: np.concatenate([d for _, d in D]) for t, D in roh.items()}
    for t in SCHEIBEN: M[t + '@tief'] = max(0., -float(M[t][:, :, 2].min())) if t in M else 0.   # so weit reicht der Rahmen hinter die Wandfläche
    M = {t: d for t, d in M.items() if t in DAVOR or t.endswith('@tief')}
    with ProcessPoolExecutor(8) as ex: E = list(ex.map(kachel, [(ordner, k, M) for k in K], chunksize=4))
    zahl = sum((collections.Counter(z) for z, _ in E), collections.Counter()); alle = [a for _, q in E for a in q]
    if len(sys.argv) > 2: Path(sys.argv[2]).write_text(json.dumps(alle))
    print(f"{zahl['fenster']} Fenster, {zahl['schilder']} Schilder und {zahl['tueren']} Haustüren gemessen in {time.time() - t0:.0f} s")
    for art, text in (('glas', 'Fenster mit Wand vor der Scheibe'), ('luecke', 'Fenster mit Luft hinter dem Rahmen'), ('schild', 'Schilder verdeckt'), ('weit', 'Schilder zu weit vor der Wand'), ('tuer', 'Haustüren verdeckt'), ('zugebaut', 'Fenster hinter einem anderen Haus (kein Fehler)')):
        a = sorted((q for q in alle if q[0] == art), key=lambda q: -q[5] * q[6]); t = np.array([q[5] for q in a]) if a else np.zeros(1); f = np.array([q[6] for q in a]) if a else np.zeros(1)
        print(f"{text}: {len(a)}" + (f", im Mittel {100 * np.median(t):.1f} cm, höchstens {100 * t.max():.1f} cm, davon {(f > .5).sum()} zu mehr als der Hälfte. {dict(collections.Counter(q[1] for q in a).most_common(6))}" if a else ''))
        for q in a[:4]: print(f'    {q[1]:13} bei {q[2]:7.1f} {q[3]:5.1f} {q[4]:7.1f}  {100 * q[5]:.1f} cm, {100 * q[6]:.0f} %')
    sys.exit(any(q[0] in ('glas', 'schild', 'luecke', 'tuer') for q in alle))


if __name__ == '__main__': main()
