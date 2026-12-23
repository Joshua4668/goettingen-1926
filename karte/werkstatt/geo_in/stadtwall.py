"""Der Stadtwall aus echten Daten: Verlauf der Krone, Profil, Brücken, Grenze des Spielfelds.

Verlauf: die benannten Fußwege auf der Krone (OSM). Höhen: Geländemodell DGM1, 1 m Raster. Zwischen den Wallstücken
(Groner Tor, Geismartor, Theaterplatz bis Albaniplatz) ist der Wall abgetragen, dort schließt eine gerade Linie den Ring.
Alle Listen laufen im Uhrzeigersinn, links vom Weg liegt also draußen.
"""
import numpy as np, cv2
from shapely import prepare
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import linemerge, unary_union
from scipy.ndimage import gaussian_filter1d, grey_closing, median_filter, map_coordinates
from scipy.spatial import cKDTree

NAMEN = ('Mittelschulwall', 'Bismarckwall', 'Albaniwall', 'Grotefend-Wall', 'Bahnhofswall', 'Ernst-Honig-Wall', 'Schacke-Wall', 'Wall')
KRONE_HALB = 2.9    # halbe Breite der ebenen Krone in Metern
KRONE_RAND = 4.8    # ab hier gilt wieder das gemessene Gelände
# Vorplätze vor den Toren, die zum Spielfeld gehören: Auditorium am Weender Tor, Deutsches Theater
VORPLAETZE = [Polygon([(-34, 515), (-34, 604), (14, 604), (24, 565), (20, 535)]), Polygon([(395, 335), (398, 388), (424, 396), (450, 380), (452, 335)])]


def _probe(raster, x, y):
    return map_coordinates(raster, [np.asarray(1500 - np.asarray(y, float) - .5).ravel(), np.asarray(np.asarray(x, float) + 800 - .5).ravel()], order=1, mode='nearest').reshape(np.shape(x))


class Stueck:
    """Ein zusammenhängendes Wallstück: Punkte alle Meter, Richtung, Normale nach draußen, Kronenhöhe, Brücken"""
    def __init__(s, linie, A07):
        n = int(linie.length); p = np.array([linie.interpolate(q).coords[0][:2] for q in np.linspace(0, linie.length, n + 1)])
        q = np.stack([gaussian_filter1d(p[:, i], 3., mode='nearest') for i in (0, 1)], 1); w = np.minimum(np.minimum(np.arange(n + 1), np.arange(n + 1)[::-1]) / 6., 1)[:, None]
        s.p = p * (1 - w) + q * w; d = np.gradient(s.p, axis=0); s.d = d / np.linalg.norm(d, axis=1)[:, None]; s.n = np.stack([-s.d[:, 1], s.d[:, 0]], 1); s.linie = LineString(s.p)
        roh = np.max([_probe(A07, *(s.p + s.n * o).T) for o in (-1., 0., 1.)], axis=0); zu = grey_closing(roh, 27)
        tief = zu - roh > 1.3; s.bruecken = []; i = 0
        while i < len(tief):
            if tief[i]:
                j = i
                while j + 1 < len(tief) and tief[j + 1]: j += 1
                if j - i >= 3: s.bruecken.append((i, j))
                i = j
            i += 1
        s.roh = roh; s.zu = zu

    def krone(s, echte):
        """Kronenhöhe. Nur echte Brücken werden überspannt, sonst geht der Weg hinunter und wieder hinauf."""
        z = s.roh.copy(); s.bruecken = [b for b in s.bruecken if any(Point(s.p[(b[0] + b[1]) // 2]).distance(Point(e)) < 14 for e in echte)]
        for a, b in s.bruecken: a_, b_ = max(a - 3, 0), min(b + 3, len(z) - 1); z[a_:b_ + 1] = np.linspace(s.zu[a_], s.zu[b_], b_ - a_ + 1)
        s.z = gaussian_filter1d(z, 4., mode='nearest'); s.auf_bruecke = np.zeros(len(z), bool)
        for a, b in s.bruecken: s.auf_bruecke[a - 1:b + 2] = True


def lesen(W, A):
    """Wallstücke im Uhrzeigersinn ab Groner Tor und der geschlossene Ring als Polygon"""
    m = linemerge([LineString(g) for t, g, i in W if t.get('highway') == 'footway' and t.get('name') in NAMEN and len(g) > 1])
    L = sorted((l for l in m.geoms if l.length > 100), key=lambda l: -l.length); A07 = cv2.GaussianBlur(A, (0, 0), .7)
    west_nord, west_sued, ost = L[0], LineString(L[1].coords[::-1]), L[2]
    S = [Stueck(l, A07) for l in (west_nord, ost, west_sued)]
    bruecken = [np.mean(g, 0)[:2] for t, g, i in W if t.get('bridge') and t.get('name') in NAMEN]
    for s in S: s.krone(bruecken)
    return S, Polygon(np.concatenate([s.p for s in S])).buffer(0)


def gelaende(A, As, S, W):
    """Am Wall schärferes Gelände (sonst verschwimmen Böschung und Stützmauern), ebene Krone, glatte Wasserflächen"""
    Ps = np.concatenate([s.p for s in S]); Zs = np.concatenate([s.z for s in S]); br = np.concatenate([s.auf_bruecke for s in S])
    x0, y0 = np.floor(Ps.min(0)) - 45; x1, y1 = np.ceil(Ps.max(0)) + 45; r0, r1, c0, c1 = int(1500 - y1), int(1500 - y0), int(x0 + 800), int(x1 + 800)
    R, C = np.mgrid[r0:r1, c0:c1]; X, Y = C + .5 - 800, 1500 - .5 - R; d, i = cKDTree(Ps).query(np.stack([X.ravel(), Y.ravel()], 1)); d = d.reshape(X.shape); i = i.reshape(X.shape)
    weich = lambda a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((b - d) / (b - a), 0, 1))
    w = weich(26., 40.); z = As[r0:r1, c0:c1] * (1 - w) + cv2.GaussianBlur(A, (0, 0), .85)[r0:r1, c0:c1] * w
    k = np.where(br[i], 0, weich(KRONE_HALB, KRONE_RAND)); z = z * (1 - k) + Zs[i] * k; aus = As.copy(); aus[r0:r1, c0:c1] = z
    for t, g, _ in W:   # Teiche: eine waagerechte Fläche etwas unter dem Ufer
        if t.get('natural') == 'water' and len(g) > 3 and Polygon(g).is_valid and Polygon(g).area > 250 and 12.6 * Polygon(g).area > .25 * Polygon(g).length ** 2:   # rundlich, also kein Kanal
            m = np.zeros(A.shape, np.uint8); q = np.array(g)[:, :2]; cv2.fillPoly(m, [np.round(np.c_[q[:, 0] + 800 - .5, 1500 - q[:, 1] - .5]).astype(np.int32)], 255); aus[m > 0] = np.percentile(A[m > 0], 10) - .15
    return aus


def mauern(A, S, W):
    """Stützmauern: Stellen, an denen das Gelände auf 2 m Breite mehr als 2,75 m abfällt. Steile Grasböschungen bleiben Böschung."""
    haus = unary_union([Polygon(g).buffer(.8) for t, g, i in W if 'building' in t and len(g) > 3 and Polygon(g).is_valid]); prepare(haus); o = np.arange(2.5, 26, .5); aus = []
    for s in S:
        for sg in (1, -1):
            P = s.p[:, None] + s.n[:, None] * (sg * o)[None, :, None]; z = _probe(A, P[..., 0], P[..., 1]); D = z[:, :-4] - z[:, 4:]; j = D.argmax(1); m = D.max(1)
            ok = np.array([m[i] > 1.9 and not haus.contains(Point(P[i, j[i] + 2])) for i in range(len(j))]); i = 0
            while i < len(ok):
                if ok[i]:
                    k = l = i
                    while k + 1 < len(ok) and (ok[k + 1] and abs(o[j[k + 1]] - o[j[l]]) <= 1.6 or k + 1 - l < 3):
                        k += 1
                        if ok[k] and abs(o[j[k]] - o[j[l]]) <= 1.6: l = k
                    if l - i >= 10 and np.median(m[i:l + 1]) > 2.75:
                        q = np.arange(i, l + 1); g = q[ok[q]]; off = gaussian_filter1d(median_filter(np.interp(q, g, o[j[g]] + 1), 9, mode='nearest'), 2.5, mode='nearest')
                        pk = s.p[q] + s.n[q] * (sg * off)[:, None]; h = lambda e: gaussian_filter1d(median_filter(_probe(A, *(s.p[q] + s.n[q] * (sg * (off + e))[:, None]).T), 5, mode='nearest'), 2., mode='nearest')
                        aus.append(dict(p=pk, n=s.n[q] * sg, oben=h(-1.4), unten=h(1.6)))
                    i = l
                i += 1
    return aus


def treppen(As, S, W, ring):
    """Treppen am Wall (OSM) mit Höhe unten und oben, immer von unten nach oben sortiert"""
    aus = []
    for t, g, i in W:
        if t.get('highway') == 'steps' and len(g) > 1:
            l = LineString([q[:2] for q in g])
            if l.length < 2.4 or ring.exterior.distance(l) > 22: continue
            q = np.array(l.coords); z0, z1 = _probe(As, *q[0]), _probe(As, *q[-1])
            if z0 > z1: q = q[::-1]; z0, z1 = z1, z0
            if 1.0 < z1 - z0 < 1.05 * l.length: aus.append(dict(l=LineString(q), z0=float(z0), z1=float(z1)))
    return aus


def einschneiden(As, M, T):
    """Gelände an Stützmauern senkrecht versetzen und unter Treppen als Rampe formen"""
    aus = As.copy()
    def feld(P, r):
        x0, y0 = np.floor(P.min(0)) - r; x1, y1 = np.ceil(P.max(0)) + r; R, C = np.mgrid[int(1500 - y1):int(1500 - y0), int(x0 + 800):int(x1 + 800)]
        d, i = cKDTree(P).query(np.stack([C.ravel() + .5 - 800, 1500 - .5 - R.ravel()], 1)); return R, C, d.reshape(R.shape), i.reshape(R.shape)
    for m in M:
        u = np.arange(0, len(m['p']) - 1 + 1e-6, .25); f = lambda v: np.interp(u, np.arange(len(m['p'])), v); P = np.stack([f(m['p'][:, 0]), f(m['p'][:, 1])], 1); N = np.stack([f(m['n'][:, 0]), f(m['n'][:, 1])], 1); ho, hu = f(m['oben']), f(m['unten'])
        R, C, d, i = feld(P, 5); X = np.stack([C + .5 - 800, 1500 - .5 - R], -1); seite = ((X - P[i]) * N[i]).sum(-1); laengs = np.sqrt(np.maximum(d ** 2 - seite ** 2, 0)); w = np.clip((3.2 - d) / 1.6, 0, 1) * (laengs < .8)
        z = aus[R, C]; aus[R, C] = z * (1 - w) + np.where(seite > 0, hu[i], ho[i]) * w
    for t in T:
        n = int(t['l'].length / .2) + 1; P = np.array([t['l'].interpolate(q, normalized=True).coords[0] for q in np.linspace(0, 1, n)]); H_ = np.linspace(t['z0'], t['z1'], n)
        R, C, d, i = feld(P, 4); w = np.clip((2.6 - d) / 1.2, 0, 1); aus[R, C] = aus[R, C] * (1 - w) + (H_[i] - .10) * w
    return aus


# Hügel, die es nur im Geländemodell gibt: Unter abgerissenen modernen Blöcken ist der Boden dort nur geschätzt.
# Rechtecke (x0, y0, x1, y1) und die Höhe über NN, ab der ein Randpunkt selbst noch zum Hügel gehört. Solche Punkte und die
# Westseite geben keine Höhe vor, sie liegen unter Häusern.
HUEGEL = [(377, -121, 390, -104, 156.5)]   # am Albaniwall, sonst 2 m hoher Pflasterbuckel vor der Hauswand


def einebnen(As):
    """Boden in den Rechtecken HUEGEL glatt zwischen den Rändern spannen"""
    aus = As.copy()
    for x0, y0, x1, y1, hoch in HUEGEL:
        z = aus[1500 - y1:1500 - y0, x0 + 800:x1 + 800].astype(float); fest = np.zeros(z.shape, bool); fest[0] = fest[-1] = fest[:, -1] = True; fest &= z < hoch
        z[~fest] = z[fest].mean()
        for _ in range(3000): p = np.pad(z, 1, mode='edge'); z = np.where(fest, z, (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
        aus[1500 - y1:1500 - y0, x0 + 800:x1 + 800] = z
    return aus


def _fuss(As, s, sg):
    """Abstand der Krone zum Fuß der Böschung, sg 1 nach draußen, -1 nach innen"""
    o = np.arange(0, 26, .5); P = s.p[:, None] + s.n[:, None] * (sg * o)[None, :, None]; z = _probe(As, P[..., 0], P[..., 1]); w = np.full(len(s.p), 14.)
    for i in range(len(s.p)):
        hoch = z[i, 0] - z[i, 16:].min()
        if hoch < 1.3: continue
        f = np.where((o[:-4] > 5) & (z[i, :-4] - z[i, 4:] < .22) & (z[i, 0] - z[i, :-4] > .72 * hoch))[0]
        w[i] = o[f[0]] if len(f) else 17
    return np.clip(gaussian_filter1d(median_filter(w, 31, mode='nearest'), 5., mode='nearest'), 8, 19) + 1.2


def grenze(As, S, ring):
    """So weit darf der Spieler: bis zum äußeren Fuß der Böschung"""
    aus = []
    for s in S: s.fuss = _fuss(As, s, 1); s.fuss_innen = _fuss(As, s, -1); aus.append(s.p + s.n * s.fuss[:, None])
    q = Polygon(np.concatenate(aus)).buffer(0).union(ring)
    for v in VORPLAETZE: q = q.union(v)
    return q.buffer(4).buffer(-4)
