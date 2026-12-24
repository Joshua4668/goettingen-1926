# Bauteile für Kirchen. Einbinden nach hilfen.py:  exec(open(HIER + '/kirche.py', encoding='utf8').read())
# Maße: x nach rechts, y zum Altar hin, z hoch. Läuft die Kirche quer zur Haustür, am Schluss quer(da, db) aufrufen (danach erst haustuer).
SAND, WAND, ZINN = (.86, .84, .80), (.97, .97, .95), (.86, .85, .80)
STEINART = 'werkstein'
spitz = lambda u: math.sqrt(max(0, 4 - (min(1, abs(u)) + 1) ** 2)) / math.sqrt(3)
rundb = lambda u: math.sqrt(max(0, 1 - u * u))

def quer(da, db):
    """Alles bisher Gebaute so drehen, dass die Kirche nach rechts (+a) läuft: (a, b) = (y + da, db - x)"""
    d = lambda p: (p[1] + da, db - p[0], *p[2:]); D = lambda P: np.c_[np.asarray(P)[:, 1] + da, db - np.asarray(P)[:, 0], np.asarray(P)[:, 2]]
    for g in H.gruppen: g.teile = [(s, D(P), *r) for s, P, *r in g.teile]; g.zonen = [[z[1] + da, db - z[3], z[2], z[4] + da, db - z[0], z[5]] for z in g.zonen]
    H.kol = [D(k) for k in H.kol]; H.lampen = [(d(p), *r) for p, *r in H.lampen]; H.fuell = [(d(p), *r) for p, *r in H.fuell]; H.wege = [list(d(p)) for p in H.wege]; H.kameras = [(n, d(v), d(z), w) for n, v, z, w in H.kameras]
    for u in H.umrisse: u['ring'] = [[round(p[1] + da, 2), round(db - p[0], 2)] for p in u['ring']]

def band(ort, P, w, y0, y1, farbe=SAND, zu=False, stoff=STEINART):
    """Steinband in einer Wandebene entlang (u,z)-Punkten: Vorderseite auf y0 (zum Raum), beide Kanten bis y1"""
    P = np.array(P, float); n = len(P); A, B = [], []
    for i in range(n):
        v, h = P[i] - P[i - 1], P[(i + 1) % n] - P[i]
        if not zu and i == 0: v = h
        if not zu and i == n - 1: h = v
        v, h = v / np.linalg.norm(v), h / np.linalg.norm(h); t = v + h; t /= max(np.linalg.norm(t), 1e-6); q = np.array([-t[1], t[0]]) * w / 2 / max(.5, abs(v @ t)); A.append(P[i] - q); B.append(P[i] + q)
    v0 = np.array(ort(0, 0, 0)) - ort(0, 0, 1); M = np.array(ort(0, 0, 0))
    for i in range(n if zu else n - 1):
        j = (i + 1) % n; platte(stoff, [ort(*A[i], y0), ort(*A[j], y0), ort(*B[j], y0), ort(*B[i], y0)], v0, farbe); d = np.array(ort(*B[i], 0)) - ort(*A[i], 0)
        platte(stoff, [ort(*A[i], y0), ort(*A[j], y0), ort(*A[j], y1), ort(*A[i], y1)], -d, farbe); platte(stoff, [ort(*B[i], y0), ort(*B[j], y0), ort(*B[j], y1), ort(*B[i], y1)], d, farbe)

def masswerk(ort, o, glas, tiefe, farbe=SAND):
    """Scheiben in zwei Bahnen, Mittelstab, zwei kleine Bögen und ein Kreis. glas: ein Stoff oder zwei"""
    u, z, b, h = o['u'], o['z'], o['b'], o['h']; r = b / 2; ar = o.get('art', 'spitz'); hb = b * math.sqrt(3) / 2 if ar == 'spitz' else r; zk = z + h - hb; g = [glas, glas] if isinstance(glas, str) else glas; y = tiefe - .04; n_ = np.array(ort(0, 0, 0)) - ort(0, 0, 1)
    f = (lambda x: math.sqrt(max(0, b * b - (abs(x) + r) ** 2))) if ar == 'spitz' else (lambda x: math.sqrt(max(0, r * r - x * x)))
    if b < 1.25 and isinstance(glas, str):
        X = np.linspace(-r, r, 17); L = [(u - r, z), (u + r, z)] + [(u + x, zk + f(x)) for x in X[::-1]]; platte(glas, [ort(*q, y) for q in L], n_, (1, 1, 1), [((q[0] - u) / b + .5, (q[1] - z) / h) for q in L], .2); return
    for s_, gl in zip((-1, 1), g):
        X = np.linspace(0, r, 9); L = [(u, z), (u + s_ * r, z)] + [(u + s_ * x, zk + f(x)) for x in X[::-1]]; platte(gl, [ort(*q, y) for q in L], n_, (1, 1, 1), [(abs(q[0] - u) / r if s_ > 0 else 1 - abs(q[0] - u) / r, (q[1] - z) / h) for q in L], .2)
    k = r * .5; q = np.linspace(0, math.pi / 3, 6); zs = zk - .1; c = zk + hb * .42; R = r * .40; H_ = r * .866
    band(ort, [(u, z), (u, zs + H_ * .9)], .10, y - .14, y, farbe)
    for s_ in (-1, 1): L = [(u + s_ * r * (.5 - .5 + (1 - math.cos(x))), zs + r * math.sin(x)) for x in q]; band(ort, L, .08, y - .12, y, farbe); band(ort, [(u + s_ * (r - r * (1 - math.cos(x))), zs + r * math.sin(x)) for x in q], .08, y - .115, y, farbe)
    band(ort, [(u + math.cos(x) * R, c + math.sin(x) * R) for x in np.linspace(0, 2 * math.pi, 21)[:-1]], .08, y - .13, y, farbe, zu=True)

def mauer(p, q, z0, z1, fenster=(), tueren=(), farbe=WAND, stoff='kalk', sockel=None, tiefe=.45, art='spitz', laib=SAND, **k):
    """Wand von p nach q (Raum links) mit Maßwerkfenstern [(x, y, z, b, h, glas)] und Öffnungen [(x, y, dict(z,b,h,art,tiefe))]"""
    p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); t = (q - p) / L; m = np.array([-t[1], t[0]]); u = lambda x, y: float((np.array([x, y]) - p) @ t); ort = lambda a, z, y=0: (*(p + t * a - m * y), z)
    F = [dict(u=u(x, y), z=z, b=b, h=h, art=art, tiefe=tiefe, laib=laib, laibstoff=STEINART) for x, y, z, b, h, _ in fenster]; T = [dict(dict(art='spitz', tuer=True, tiefe=.5, laib=laib, laibstoff=STEINART), **o, u=u(x, y)) for x, y, o in tueren]
    H.wand(p, q, z0, z1, stoff, farbe, F + T, tiefe, **k)
    for o, f in zip(F, fenster): masswerk(ort, o, f[5], tiefe)
    if sockel:
        x = 0
        for a, e in sorted((o['u'] - o['b'] / 2 - .02, o['u'] + o['b'] / 2 + .02) for o in T if o['z'] < z0 + .3) + [(L, L)]:
            if a - x > .05: platte(STEINART, [ort(x, z0, -.05), ort(a, z0, -.05), ort(a, z0 + sockel, -.05), ort(x, z0 + sockel, -.05)], (*m, 0), SAND, None, 1); platte(STEINART, [ort(x, z0 + sockel, -.05), ort(a, z0 + sockel, -.05), ort(a, z0 + sockel + .06, 0), ort(x, z0 + sockel + .06, 0)], (0, 0, 1), SAND)
            x = e
    return ort

# ---------- Gewölbe
def gurt(p, q, z0, stich, b=.34, h=.30, farbe=SAND, f=spitz):
    """Bogen von Pfeiler p nach q"""
    p, q = np.array(p, float), np.array(q, float); H.leiste([(*(p + (q - p) * (u + 1) / 2), z0 + stich * f(u) - .01) for u in np.linspace(-1, 1, 19)], [(b / 2, .05), (-b / 2, .05), (-b * .3, -h), (b * .3, -h)], STEINART, farbe)

def joche(xs, ys, z0, stich, farbe=WAND, rippe=SAND, stoff='kalk', f=spitz):
    """Kreuzgewölbe über einem Raster. stich je Schiff. Gurte und Scheidbögen dazu, Zwickelwand, wo ein Schiff höher ist"""
    stich = list(stich) if np.ndim(stich) else [stich] * (len(xs) - 1)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1): H.gewoelbe(xs[i], ys[j], xs[i + 1], ys[j + 1], z0, stich[i], 'kreuz', stoff, farbe, 14, rippe)
        for j in range(1, len(ys) - 1): gurt((xs[i], ys[j]), (xs[i + 1], ys[j]), z0, stich[i], farbe=rippe)
    for i in range(1, len(xs) - 1):
        a, b = stich[i - 1], stich[i]
        for j in range(len(ys) - 1):
            gurt((xs[i], ys[j]), (xs[i], ys[j + 1]), z0, min(a, b), .62, .42, rippe)
            if abs(a - b) > .05:
                U = np.linspace(-1, 1, 17); y = lambda u: ys[j] + (ys[j + 1] - ys[j]) * (u + 1) / 2
                for u, v in zip(U, U[1:]):
                    P = [(xs[i], y(u), z0 + min(a, b) * f(u)), (xs[i], y(v), z0 + min(a, b) * f(v)), (xs[i], y(v), z0 + max(a, b) * f(v)), (xs[i], y(u), z0 + max(a, b) * f(u))]; P = [k for n, k in enumerate(P) if n == 0 or np.linalg.norm(np.subtract(k, P[n - 1])) > 1e-6]
                    if len(P) > 2 and np.linalg.norm(np.subtract(P[0], P[-1])) < 1e-6: P = P[:-1]
                    if len(P) > 2: platte(stoff, P, (1 if b > a else -1, 0, 0), farbe)

def chorschluss(R, z0, stich, farbe=WAND, rippe=SAND, stoff='kalk', f=spitz):
    """Vieleckiger Chorschluss: R = Ecken von rechts vorn gegen den Uhrzeigersinn bis links vorn"""
    R = [np.array(r, float) for r in R]; c = (R[0] + R[-1]) / 2; q = [math.sin(k / 8 * math.pi / 2) for k in range(9)]; U = np.linspace(-1, 1, 11)
    for A, B in zip(R, R[1:]):
        P = [(*c, z0 + stich)] + [(*(c + (A + (B - A) * (u + 1) / 2 - c) * r), z0 + stich * f(u * r)) for r in q[1:] for u in U]; m = len(U); F = [[0, 2 + i, 1 + i] for i in range(m - 1)] + [[1 + k * m + i, 2 + k * m + i, 2 + (k + 1) * m + i, 1 + (k + 1) * m + i] for k in range(len(q) - 2) for i in range(m - 1)]
        H.netz(stoff, P, F, farbe, [[P[i][:2] for i in x] for x in F], True)
    for A in R[1:-1]: H.leiste([(*(c + (A - c) * r), z0 + stich * f(r) - .02) for r in np.linspace(0, 1, 13)], [(.09, .05), (-.09, .05), (-.05, -.13), (.05, -.13)], 'stein', rippe)
    gurt(R[-1], R[0], z0, stich, farbe=rippe); H.dreh(*c, z0 + stich, [(0, -.22), (.16, -.2), (.22, -.1), (.22, 0)], 'gold', GOLD, 14)

def pfeiler(x, y, z0, z1, r=.55, art='acht', farbe=SAND):
    """acht: Achteck, rund, buendel: Rundpfeiler mit vier Diensten, bunt: gemaltes Zickzack"""
    if art == 'rund': H.saeule(x, y, z0, z1, r, 'rund', STEINART, farbe); return
    n = 8 if art == 'acht' else 24; h = z1 - z0; k = dict(bogen=(math.pi / n, math.pi / n + 2 * math.pi), weich=False) if n == 8 else {}
    H.dreh(x, y, z0, [(r * 1.45, 0), (r * 1.45, .3), (r * 1.2, .48), (r * 1.05, .56)], STEINART, farbe, n, 0, **k); H.dreh(x, y, z1, [(r, -.62), (r * 1.12, -.56), (r * 1.05, -.48), (r * 1.35, -.14), (r * 1.4, -.12), (r * 1.4, 0)], STEINART, farbe, n, 0, **k); H.klotz(x - r, y - r, x + r, y + r, z0, z1, 0)
    if art != 'bunt': H.dreh(x, y, z0, [(r, .5), (r, h - .6)], STEINART, farbe, n, 0, **k)
    if art == 'buendel': [H.dreh(x + a * r, y + b * r, z0, [(r * .34, .3), (r * .34, h - .3)], STEINART, farbe, 10) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if art == 'bunt':
        a, e = z0 + .5, z1 - .6; hb = .36; F, P, C = [], [], []; ro, we, gr = (.72, .36, .29), (.96, .94, .88), (.50, .55, .60); z = lambda i, k: min(e, max(a, a + (k - 2) * hb + (abs((i % 6) - 3) / 3) * hb * 1.6)); w = lambda i: (x + r * math.cos(i / n * 2 * math.pi), y + r * math.sin(i / n * 2 * math.pi))
        for i in range(n):
            for j in range(int((e - a) / hb) + 4):
                q = [(*w(i), z(i, j)), (*w(i + 1), z(i + 1, j)), (*w(i + 1), z(i + 1, j + 1)), (*w(i), z(i, j + 1))]
                if q[2][2] - q[1][2] < .004: q.pop(2)
                if q[-1][2] - q[0][2] < .004: q.pop(-1)
                if len(q) > 2: F.append(list(range(len(P), len(P) + len(q)))); P += q; C.append((ro, we, gr, we)[j % 4])
        H.netz('kalk', P, F, C)

def bogenwand(x, ys, z0, st, zo, r=.0, farbe=WAND, stoff='kalk', d=.3, f=rundb, laib=SAND):
    """Wand über einer Säulenreihe längs y bei x: Bögen von z0 mit Höhe st, oben gerade bei zo. r: halbe Kapitellbreite"""
    for a, b in zip(ys, ys[1:]):
        U = np.linspace(-1, 1, 19); a, b = a + r, b - r; Y = [a + (b - a) * (u + 1) / 2 for u in U]; Zb = [z0 + st * f(u) for u in U]
        for s_ in (-1, 1): L = [(y, z) for y, z in zip(Y, Zb)]; H.vieleck(stoff, [[(a - r, zo), (a - r, z0)] + ([] if r == 0 else [(a, z0)]) + L[1:-1] + ([] if r == 0 else [(b, z0)]) + [(b + r, z0), (b + r, zo)]], lambda u, z, s_=s_: (x + s_ * d / 2, u, z), farbe, wenden=s_ < 0)
        for i in range(18): platte(STEINART, [(x - d / 2, Y[i], Zb[i]), (x + d / 2, Y[i], Zb[i]), (x + d / 2, Y[i + 1], Zb[i + 1]), (x - d / 2, Y[i + 1], Zb[i + 1])], (0, (a + b) / 2 - Y[i], z0 - Zb[i] - .01), laib)

def malfries(p, q, z, h, n, stoff='k_ranken', asp=5.15):
    """Gemalter Streifen vor der Wand, n = Blickrichtung"""
    n = np.array(n, float); p, q = np.array(p, float) + n * .015, np.array(q, float) + n * .015; u = max(1, round(np.hypot(*(q - p)) / h / asp * 4)) / 4
    if n @ np.array([-(q - p)[1], (q - p)[0]]) > 0: p, q = q, p
    platte(stoff, [(*p, z), (*q, z), (*q, z + h), (*p, z + h)], (*n, 0), (1, 1, 1), [(0, 0), (u, 0), (u, 1), (0, 1)], .8)

def dienst(x, y, z0, z1, r=.15, farbe=SAND): H.dreh(x, y, z0, [(r * 1.5, 0), (r * 1.5, .3), (r, .42), (r, z1 - z0 - .4), (r * 1.7, z1 - z0 - .08), (r * 1.7, z1 - z0)], STEINART, farbe, 12)

# ---------- Einbauten
def bankblock(x0, x1, y0, y1, z, farbe=EICHE, abstand=.98):
    """Kirchenbänke, Blick zum Altar (+y)"""
    du = tuple(c * .78 for c in farbe); n = int((y1 - y0) / abstand); H.boden(ring4((x0 - .1, y0 - .15, x1 + .1, y0 + n * abstand - .1)), z + .012, 'dielen', (.80, .66, .50), kol=False)
    for i in range(n):
        y = y0 + i * abstand; H.quader(x0, y, z + .12, x1, y + .045, z + .93, 'holz', farbe); H.quader(x0, y - .13, z + .85, x1, y - .002, z + .885, 'holz', farbe, unten=True); H.quader(x0, y + .045, z + .42, x1, y + .42, z + .465, 'holz', farbe, unten=True)
        for x in (x0 - .055, x1): H.quader(x, y - .14, z, x + .055, y + .44, z + .52, 'holz', du); H.quader(x, y - .14, z + .52, x + .055, y + .08, z + 1.02, 'holz', du, fase=.02); H.dreh(x + .027, y - .03, z + 1.02, [(.03, 0), (.05, .04), (.035, .08), (0, .10)], 'holz', du, 8, dichte=.1)
    H.klotz(x0 - .06, y0 - .15, x1 + .06, y0 + (n - 1) * abstand + .44, z, z + 1.0)

def bruestung(p, q, z, h=1.02, stoff='k_gruen', farbe=(.42, .50, .38), beide=True, kol=True):
    """Bemalte Emporenbrüstung von p nach q, Schauseite rechts der Laufrichtung"""
    p, q = np.array(p, float), np.array(q, float); L = np.hypot(*(q - p)); t = (q - p) / L; n = np.array([t[1], -t[0]]); u = max(1, round(L / (h * .80))) / 4; e = lambda y: [(*(p + n * y), z), (*(q + n * y), z), (*(q + n * y), z + h), (*(p + n * y), z + h)]
    platte(stoff, e(.05), (*n, 0), (1, 1, 1), [(0, 0), (u, 0), (u, 1), (0, 1)], .8); platte('holz', e(-.03), (*-n, 0), farbe); a, b = p - n * .08, q + n * .10
    H.leiste([(*p, z + h), (*q, z + h)], [(-.10, -.02), (.08, -.02), (.08, .05), (-.10, .05)][::1], 'holz', farbe)
    if kol: o = (0, 0, 1.2); P, Q = np.array([*p, z]), np.array([*q, z]); H.kol += [np.array([P, Q, Q + o]), np.array([P, Q + o, P + o])]

def empore(x0, x1, y0, y1, z, ze, stuetzen=(), farbe=EICHE, stoff='k_gruen', luecke=None, brfarbe=(.42, .50, .38), dicke=.32):
    """Westempore über die ganze Breite, vorn Brüstung mit Lücke (x von, x bis) für die Treppe"""
    H.boden(ring4((x0, y0, x1, y1)), ze, 'dielen', (.86, .68, .48)); H.decke(ring4((x0, y0, x1, y1)), ze - dicke, 'holz', (.74, .54, .36)); H.quader(x0, y1 - .02, ze - dicke - .1, x1, y1 + .06, ze - .004, 'holz', farbe, unten=True)
    [H.quader(x - .11, y0, ze - dicke - .2, x + .11, y1 - .03, ze - dicke - .001, 'holz', farbe, unten=True) for x in np.arange(x0 + .9, x1 - .4, 1.7)]
    for x, y in stuetzen:
        H.quader(x - .13, y - .13, z + .3, x + .13, y + .13, ze - dicke - .2, 'holz', farbe, fase=0); H.quader(x - .18, y - .18, z, x + .18, y + .18, z + .3, STEINART, SAND); H.quader(x - .5, y - .12, ze - dicke - .42, x + .5, y + .12, ze - dicke - .19, 'holz', farbe, unten=True); H.klotz(x - .18, y - .18, x + .18, y + .18, z, ze - .5)
    a, b = luecke or (x1, x1)
    if a - x0 > .1: bruestung((a, y1), (x0, y1), ze, stoff=stoff, farbe=brfarbe)
    if x1 - b > .1: bruestung((x1, y1), (b, y1), ze, stoff=stoff, farbe=brfarbe)

def emporentreppe(x, y1, z, ze, breite=1.5, farbe=EICHE, seiten=(-1,), auftritt=.3):
    """Holztreppe an der Wand, läuft vom Schiff zurück zur Emporenkante y1. Gibt den Fußpunkt y zurück"""
    n = math.ceil((ze - z) / .172); L = n * auftritt; H.treppe((x, y1 + L), (0, -1), breite, z, ze, auftritt, n, 'holz', farbe, tuple(c * .85 for c in farbe))
    for s_ in seiten: H.gelaender([(x + s_ * (breite / 2 - .06), y1 + L - .1, z + .1), (x + s_ * (breite / 2 - .06), y1 + .05, ze)], .92, 'holz', farbe, (.80, .62, .42), .24)
    return y1 + L

def pfeife(x, y, z, r, h, farbe=ZINN):
    H.dreh(x, y, z, [(r * .3, 0), (r, r * 3.4), (r, h)], 'gold', farbe, 10, dichte=.35); platte('stuck', [(x - r * .55, y + r * .99, z + r * 3.6), (x + r * .55, y + r * .99, z + r * 3.6), (x + r * .4, y + r * 1.01, z + r * 5.2), (x - r * .4, y + r * 1.01, z + r * 5.2)], (0, 1, 0), (.16, .13, .10), None, .1)

def orgel(x, y, z, b=6., h=7., tief=1.2, farbe=(.50, .32, .20), stil='spitz', gold=GOLD):
    """Orgel mit Schauseite nach +y: Unterbau, drei Türme, zwei Felder, Spieltisch. y = Rückwand"""
    v = y + tief; q = lambda x0, y0, z0, x1, y1, z1, f=farbe, s='holz': H.quader(x + x0, y0, z + z0, x + x1, y1, z + z1, s, f, unten=True); zu = h * .30; B = b / 2; du = tuple(c * .55 for c in farbe)
    q(-B * .92, y, 0, B * .92, v, zu); q(-B, y, zu, B, v + .12, zu + .16); n = max(4, round(b / .9)); w = b * .92 / n
    [q(-B * .92 + i * w + .10, v, .25, -B * .92 + (i + 1) * w - .10, v + .03, zu - .15, tuple(c * 1.25 for c in farbe)) for i in range(n)]
    felder = [(-1., -.66, .82, 1), (-.66, -.24, .62, 0), (-.24, .24, 1., 1), (.24, .66, .62, 0), (.66, 1., .82, 1)]; ho = h - zu - .16
    for a, e, k, turm in felder:
        x0, x1 = a * B, e * B; zt = zu + .16 + ho * k * (.80 if stil == 'spitz' else .90); vor = v + (.16 if turm else -.05); q(x0 + .02, y, zu + .16, x1 - .02, vor - .42, zt, du); [q(c - .07, vor - .45, zu + .16, c + .07, vor - .02, zt) for c in (x0 + .05, x1 - .05)]; q(x0 - .06, y, zt, x1 + .06, vor + .08, zt + .16); q(x0 - .02, vor + .08, zt + .04, x1 + .02, vor + .1, zt + .12, gold, 'gold')
        q(x0 + .1, vor - .42, zu + .16, x1 - .1, vor - .0, zu + .34); m = max(3, round((x1 - x0 - .26) / (.27 if turm else .17))); d = (x1 - x0 - .26) / m
        for i in range(m):
            t = (i + .5) / m * 2 - 1; l = (zt - zu - .5) * ((.94 - .16 * abs(t)) if turm else (.62 + .30 * (t if a < 0 else -t) * (1 if a < 0 else 1) * (1 if a > 0 else -1) * -1)); r = d * .44; pfeife(x + x0 + .13 + (i + .5) * d, vor - .22, z + zu + .34, r, l)
        if stil == 'spitz':
            mi, br, hh = (x0 + x1) / 2, (x1 - x0) / 2, ho * k * .20 if turm else ho * .09; o = lambda u, zz, yy=0: (x + mi + u, vor - .06 - yy, z + zz)
            platte('holz', [o(-br, zt + .16), o(br, zt + .16), o(0, zt + .16 + hh * 1.25)], (0, 1, 0), farbe); [band(lambda u, zz, yy=0: o(u, zz, yy - .06), [(s_ * br, zt + .16), (0, zt + .16 + hh * 1.25)], .09, 0, .06, gold, stoff='gold') for s_ in (-1, 1)]
            if turm: [H.dreh(x + mi + c, vor - .1, z + zt + .16, [(.07, 0), (.07, .3), (.10, .34), (0, hh * .9 + .3)], 'holz', farbe, 4) for c in (-br, br)]; H.dreh(x + mi, vor - .08, z + zt + .16 + hh * 1.2, [(.05, 0), (.13, .12), (.05, .22), (0, .34)], 'gold', gold, 8)
        else:
            if turm: H.dreh(x + (x0 + x1) / 2, (y + vor) / 2, z + zt + .16, [((x1 - x0) * .42, 0), ((x1 - x0) * .40, .16), ((x1 - x0) * .18, .42), (.06, .5), (.13, .66), (.05, .8), (0, .84)], 'gold', gold, 16)
    q(-.85, v + .55, 0, .85, v + 1.15, .95); q(-.78, v + 1.0, .95, .78, v + 1.12, 1.35); q(-.7, v + .58, .95, .7, v + .8, 1.0, (.94, .92, .84), 'stuck'); q(-.6, v + .12, .5, .6, v + .42, .56); [q(s_ * .55 - .03, v + .14, 0, s_ * .55 + .03, v + .4, .5) for s_ in (-1, 1)]
    H.klotz(x - B, y, x + B, v + .05, z, z + h); H.klotz(x - .85, v + .1, x + .85, v + 1.15, z, z + 1.2)

def kerze(x, y, z, h=.5, licht=True):
    H.dreh(x, y, z, [(.09, 0), (.09, .02), (.025, .05), (.035, h * .3), (.02, h * .5), (.06, h * .56), (.06, h * .58)], 'gold', GOLD, 10, dichte=.2); H.dreh(x, y, z + h * .58, [(.026, 0), (.026, h * .6), (0, h * .6)], 'stuck', (.98, .95, .86), 8, dichte=.2); H.dreh(x, y, z + h * 1.18, [(0, 0), (.014, .02), (0, .07)], 'lampe', (1, .9, .7), 6, dichte=.1)
    if licht: H.lampe((x, y, z + h * 1.18 + .1), 5, r=.03)

def mensa(x, y, z, b=2.6, t=1.0, h=1.0, stoff=STEINART, farbe=SAND, tuch=True, kreuz=True):
    """Altartisch, vorn = -y"""
    H.quader(x - b / 2, y - t / 2, z, x + b / 2, y + t / 2, z + h - .1, stoff, farbe); H.quader(x - b / 2 - .1, y - t / 2 - .1, z + h - .1, x + b / 2 + .1, y + t / 2 + .05, z + h, stoff, farbe, unten=True); H.klotz(x - b / 2 - .1, y - t / 2 - .1, x + b / 2 + .1, y + t / 2, z, z + h)
    if tuch: H.quader(x - b / 2 - .11, y - t / 2 - .115, z + h - .30, x + b / 2 + .11, y + t / 2 - .1, z + h + .006, 'stoff', (.97, .95, .90)); H.quader(x - .45, y - t / 2 - .125, z + .28, x + .45, y - t / 2 - .02, z + h + .01, 'stoff', (.46, .12, .13))
    [kerze(x + s_ * b * .38, y + .15, z + h) for s_ in (-1, 1)]
    if kreuz: H.quader(x - .025, y + .1, z + h, x + .025, y + .14, z + h + .75, 'gold', GOLD); H.quader(x - .19, y + .1, z + h + .46, x + .19, y + .14, z + h + .51, 'gold', GOLD); H.quader(x - .12, y + .04, z + h, x + .12, y + .2, z + h + .05, 'gold', GOLD)

def fluegelaltar(x, y, z, h=3.4, winkel=.45):
    """Geschnitzter Flügelaltar, Schauseite -y, unten Predella"""
    hp = h * .17; k = h / 563; w = 352 * k; f = 172 * k; z1 = z + hp; ro = (.42, .14, .12); H.quader(x - w / 2 - .15, y - .02, z, x + w / 2 + .15, y + .3, z + hp, 'holz', ro); platte('k_predella', [(x - w / 2 - .15, y - .026, z), (x + w / 2 + .15, y - .026, z), (x + w / 2 + .15, y - .026, z + hp), (x - w / 2 - .15, y - .026, z + hp)], (0, -1, 0), (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], 1)
    H.quader(x - w / 2, y, z1, x + w / 2, y + .3, z1 + h, 'holz', ro); a, b = 176 / 695, 526 / 695; platte('k_altar', [(x - w / 2, y - .006, z1), (x + w / 2, y - .006, z1), (x + w / 2, y - .006, z1 + h), (x - w / 2, y - .006, z1 + h)], (0, -1, 0), (1, 1, 1), [(a, 0), (b, 0), (b, 1), (a, 1)], 1)
    for s_, u0, u1 in ((-1, 0, a), (1, b, 1)):
        p = np.array([x + s_ * w / 2, y - .01]); q = p + np.array([s_ * math.cos(winkel), -math.sin(winkel)]) * f; e = [(*p, z1), (*q, z1), (*q, z1 + h), (*p, z1 + h)]; uv = [(u1, 0), (u0, 0), (u0, 1), (u1, 1)] if s_ < 0 else [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]; n = np.array([-s_ * math.sin(winkel), -math.cos(winkel), 0]); platte('k_altar', e, n, (1, 1, 1), uv, 1); platte('holz', [np.array(c) - n * .05 for c in e], -n, ro)
        platte('gold', [np.array(e[1]) - n * .05, e[1], e[2], np.array(e[2]) - n * .05], (s_, 0, 0), GOLD); platte('gold', [e[3], e[2], np.array(e[2]) - n * .05, np.array(e[3]) - n * .05], (0, 0, 1), GOLD)
    zo = z1 + h; H.quader(x - w / 2 - .08, y - .06, zo, x + w / 2 + .08, y + .3, zo + .12, 'gold', GOLD, unten=True)
    for u, g in ((-.42, .5), (-.21, .75), (0, 1.1), (.21, .75), (.42, .5)): H.dreh(x + u * w, y + .1, zo + .12, [(.07, 0), (.07, .3 * g), (.12, .36 * g), (.05, .55 * g), (0, 1.0 * g)], 'gold', GOLD, 6)
    H.klotz(x - w / 2 - f, y - .2, x + w / 2 + f, y + .3, z, z + 2)

def barockaltar(x, y, z, b=3.2, h=5.2, bild='k_michael', farbe=(.62, .34, .28), n=(0, -1), feld=(0, 0, 1, 1), kol=True, asp=2.):
    """Säulenaltar mit Gemälde, Schauseite n (0,-1) oder (±1,0)"""
    n = np.array(n, float); s = np.array([-n[1], n[0]]); p = np.array([x, y], float); q = lambda x0, y0, z0, x1, y1, z1, st, f: H.quader(*(p + s * x0 + n * y0), z + z0, *(p + s * x1 + n * y1), z + z1, st, f, unten=True); r = b * .055; hs = h * .66; zs = h * .10
    q(-b / 2, 0, 0, b / 2, .5, zs, 'marmor', (.90, .86, .80)); q(-b / 2 + .05, 0, zs, b / 2 - .05, .22, zs + hs, 'stuck', (.93, .88, .76))
    for u in (-.42, -.29, .29, .42): c = p + s * u * b + n * .36; H.saeule(*c, z + zs, z + zs + hs, r, 'korinthisch', 'marmor', farbe, GOLD, kol=False, n=16)
    q(-b / 2 - .05, 0, zs + hs, b / 2 + .05, .52, zs + hs + .3, 'stuck', (.95, .91, .80)); q(-b / 2 - .14, 0, zs + hs + .3, b / 2 + .14, .62, zs + hs + .40, 'gold', GOLD); bb = b * .42; hh = min(hs * .92, bb * asp); H.bild(bild, (*(p + n * .24), z + zs + hs * .5), n, bb, hh, feld, GOLD, .10)
    zg = z + zs + hs + .40; hg = h * .22; o = lambda u, zz, yy=0: (*(p + s * u + n * (.3 - yy)), zz); L = [(-b * .40, zg), (b * .40, zg)] + [(b * .40 * math.cos(w), zg + hg * math.sin(w)) for w in np.linspace(0, math.pi, 15)[1:-1]]; platte('stuck', [o(*c) for c in L], (*n, 0), (.95, .90, .78)); band(lambda u, zz, yy=0: o(u, zz, yy - .1), [(b * .40 * math.cos(w), zg + hg * math.sin(w)) for w in np.linspace(0, math.pi, 15)], .12, 0, .1, GOLD, stoff='gold')
    c = o(0, zg + hg * .45, -.03); K = [o(math.cos(w) * hg * .22, zg + hg * .45 + math.sin(w) * hg * .22, -.03) for w in np.linspace(0, 2 * math.pi, 17)[:-1]]; platte('gold', K, (*n, 0), GOLD)
    for i in range(16): w = i / 16 * 2 * math.pi; e = (.72 if i % 2 else .5) * hg * .75; platte('gold', [o(math.cos(w - .09) * hg * .2, zg + hg * .45 + math.sin(w - .09) * hg * .2, -.02), o(math.cos(w + .09) * hg * .2, zg + hg * .45 + math.sin(w + .09) * hg * .2, -.02), o(math.cos(w) * e, zg + hg * .45 + math.sin(w) * e, -.02)], (*n, 0), GOLD)
    if kol: a, c = p - s * b / 2, p + s * b / 2 + n * .55; H.klotz(min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1]), z, z + 3)

def kanzel(x, y, z, farbe=(.52, .33, .20), g=1., stufen=0, r=.72):
    """Achteckige Kanzel mit Schalldeckel"""
    k = dict(bogen=(math.pi / 8, math.pi / 8 + 2 * math.pi), weich=False); zk = z + 1.7 * g; H.dreh(x, y, z, [(.34, 0), (.34, .15), (.16, .25), (.14, 1.0 * g), (.30, 1.15 * g), (r * .7, 1.42 * g), (r, 1.62 * g), (r, 1.7 * g + 1.0), (r * 1.1, 1.7 * g + 1.02), (r * 1.1, 1.7 * g + 1.12), (r * .9, 1.7 * g + 1.12)], 'holz', farbe, 8, .45, **k)
    for i in range(8):   # Apostelbilder rundum
        w = (i + .5) * math.pi / 4 + math.pi / 8; c, s_ = math.cos(w), math.sin(w); R = r * math.cos(math.pi / 8) + .012; e = r * .30; o = lambda u, zz: (x + c * R - s_ * u, y + s_ * R + c * u, zz); j = i % 4; platte('k_apostel', [o(-e, zk + .14), o(e, zk + .14), o(e, zk + .88), o(-e, zk + .88)], (c, s_, 0), (1, 1, 1), [(j / 4 + .035, .18), (j / 4 + .215, .18), (j / 4 + .215, .84), (j / 4 + .035, .84)], 1)
    zd = zk + 2.5; H.dreh(x, y, zd, [(0, .02), (r * 1.25, 0), (r * 1.32, .05), (r * 1.32, .2), (r * 1.1, .26), (r * .4, .62), (r * .2, .9), (.05, 1.3), (0, 1.35)], 'holz', farbe, 8, **k); H.dreh(x, y, zd, [(r * 1.34, .06), (r * 1.34, .12)], 'gold', GOLD, 8, **k); H.dreh(x, y, zd + 1.3, [(0, 0), (.07, .07), (0, .14)], 'gold', GOLD, 10)
    H.dreh(x, y, zk, [(r * .95, .96), (0, .961)], 'holz', farbe, 8, **k); return zk

def taufstein(x, y, z, farbe=SAND): H.dreh(x, y, z, [(.62, 0), (.62, .14), (.36, .2), (.26, .32), (.26, .5), (.5, .74), (.54, .8), (.54, 1.0), (.44, 1.0), (.40, .9), (0, .88)], STEINART, farbe, 8, .5, weich=False); H.dreh(x, y, z + .92, [(.40, 0), (0, .001)], 'metall', (.55, .60, .62), 8)

def opferstock(x, y, z): H.quader(x - .16, y - .16, z, x + .16, y + .16, z + .95, 'holz', DUNKEL, kol=True); H.quader(x - .18, y - .18, z + .95, x + .18, y + .18, z + 1.0, 'metall', (.4, .4, .4))
