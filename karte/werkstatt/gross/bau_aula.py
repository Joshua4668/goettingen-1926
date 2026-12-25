# Aula am Wilhelmsplatz (Otto Praël, 1837): Vestibül, zwei Seitentreppen, dorische Säulenhalle, Akademiesaal, Kleine Aula, Große Aula mit Emporen.
# Nachgebaut nach Text und Bildern der Broschüre der Universität; was belegt und was geschätzt ist, steht in notiz_aula.md.
exec(open(HIER + '/hilfen.py', encoding='utf8').read())
T = H.ort['tueren'][0]; Z = T['z']; Z1 = 5.95                      # Vestibül, Hauptgeschoss
ZA, ZG, ZB, ZC, ZD = Z1 + 3.7, Z1 + 4.55, Z1 + 8.15, Z1 + 9.0, Z1 + 10.25   # Gebälk unten, Empore, Gebälk oben, Beginn der Voute, Decke
A = 7.3; WEISS, MARMOR, GELB, APR = (.97, .94, .86), (1., .95, .86), (.98, .85, .58), (1., .98, .92)
WEIN, BLAU, PORPHYR, GUSS, TUER = (.44, .11, .14), (.24, .50, .68), (.58, .34, .30), (.44, .52, .62), (.70, .52, .32)


# ---------- eigene Bauteile
def fries(p, q, z0, z1, k, n, lang=None):
    """Gemalter Fries Nr. k von p nach q (a,b), n = Blickrichtung. Die Wiederholung geht immer glatt auf"""
    h = z1 - z0; L = math.hypot(q[0] - p[0], q[1] - p[1]); u = max(1, round(L / (h * 5.33) * 8)) / 8 if lang is None else lang; v1 = 1 - k / 8 - .003; v0 = 1 - (k + 1) / 8 + .003
    if n[0] * -(q[1] - p[1]) + n[1] * (q[0] - p[0]) > 0: p, q = q, p
    platte('fries', [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], (*n, 0), (1, 1, 1), [(0, v0), (u, v0), (u, v1), (0, v1)], .8)

def kiste(p, n, x0, y0, z0, x1, y1, z1, stoff, farbe, **k):
    """Kasten vor einer Wand: x nach rechts beim Blick auf die Wand, y aus ihr heraus"""
    n = np.array(n, float); s = np.array([n[1], -n[0]]) * -1; p = np.array(p[:2], float); H.quader(*(p + s * x0 + n * y0), z0, *(p + s * x1 + n * y1), z1, stoff, farbe, unten=True, **k)

def kannelur(a, b, z0, z1, r, art='dorisch', farbe=MARMOR, blick=(1, 0), sockel=PORPHYR):
    """Säule mit zwanzig Kanneluren. blick: Richtung, in die die Schnecken zeigen"""
    h = z1 - z0; ks = .62 * r if art == 'dorisch' else 1.75 * r; u0 = .16 * r; zs = z0 + u0
    H.quader(a - r * 1.25, b - r * 1.25, z0, a + r * 1.25, b + r * 1.25, zs, 'hellmarmor', sockel)
    if art != 'dorisch': H.dreh(a, b, zs, [(r * 1.3, 0), (r * 1.34, .12 * r), (r * 1.12, .24 * r), (r * 1.2, .42 * r), (r * 1.02, .52 * r)], 'hellmarmor', farbe, 24); zs += .5 * r
    n = 80; w = np.arange(n) / n * 2 * math.pi; tief = np.array([0, .055, .075, .055] * 20) * r; P = []
    for t in (0, .35, 1): x = r * (1 - .15 * t ** 1.3) - tief; z = zs + (z1 - ks - zs) * t; P += [(a + q * math.cos(v), b + q * math.sin(v), z) for q, v in zip(x, w)]
    H.netz('hellmarmor', P, [[k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i] for k in (0, 1) for i in range(n)], farbe, [[(i / n * 1.7 + a, P[k * n][2]), ((i + 1) / n * 1.7 + a, P[k * n][2]), ((i + 1) / n * 1.7 + a, P[k * n + n][2]), (i / n * 1.7 + a, P[k * n + n][2])] for k in (0, 1) for i in range(n)]); H.klotz(a - r * 1.05, b - r * 1.05, a + r * 1.05, b + r * 1.05, z0, z1, .785); o = .85 * r
    if art == 'dorisch':
        H.dreh(a, b, z1 - ks, [(o, -.02), (o * 1.04, .02), (o * 1.04, .07 * r), (r * 1.22, .30 * r), (r * 1.24, .34 * r)], 'hellmarmor', farbe, 28); H.quader(a - r * 1.3, b - r * 1.3, z1 - .28 * r, a + r * 1.3, b + r * 1.3, z1, 'hellmarmor', farbe, unten=True); return
    zh = z1 - ks; m = 24; v0, v1 = 1 - 6 / 8 + .004, 1 - 5 / 8 - .004; w = np.linspace(0, 2 * math.pi, m + 1)   # blaues Halsband
    P = [(a + (o + .01 + .05 * r * k) * math.cos(v), b + (o + .01 + .05 * r * k) * math.sin(v), zh + .85 * r * k) for k in (0, 1) for v in w]; H.netz('fries', P, [[i, i + 1, m + 2 + i, m + 1 + i] for i in range(m)], (1, 1, 1), [[(i / m * 1.25, v0), ((i + 1) / m * 1.25, v0), ((i + 1) / m * 1.25, v1), (i / m * 1.25, v1)] for i in range(m)])
    H.dreh(a, b, zh + .85 * r, [(o * 1.06, 0), (r * 1.12, .12 * r), (r * 1.12, .3 * r)], 'hellmarmor', farbe, 24); f = np.array([*blick, 0.]); s = np.array([-f[1], f[0], 0]); M = np.array([a, b, z1 - .62 * r]); e = 1.08 * r
    H.quader(a - r * (1.0 if f[0] else 1.2), b - r * (1.2 if f[0] else 1.0), z1 - .42 * r, a + r * (1.0 if f[0] else 1.2), b + r * (1.2 if f[0] else 1.0), z1 - .16 * r, 'hellmarmor', farbe, unten=True); H.quader(a - r * 1.22, b - r * 1.22, z1 - .16 * r, a + r * 1.22, b + r * 1.22, z1, 'hellmarmor', tuple(c * .93 for c in farbe), unten=True)
    for v in (-1, 1):   # Schnecken: liegende Rolle, vorn und hinten eine Spirale
        c = M + s * v * 1.12 * r; w = np.linspace(0, 2 * math.pi, 17)[:-1]; R = .46 * r; P = [c + f * y * e + s * math.cos(q) * R + np.array([0, 0, math.sin(q) * R]) for y in (-1, 1) for q in w]; mi = c
        for i in range(16): j = (i + 1) % 16; platte('hellmarmor', [P[i], P[j], P[16 + j], P[16 + i]], P[i] - (c - f * e), farbe, None, .3)
        for y in (-1, 1):
            platte('hellmarmor', P[:16] if y < 0 else P[16:], f * y, tuple(x * .86 for x in farbe), None, .3); t = np.linspace(0, 4.4 * math.pi, 34); q = R * (.93 - .75 * t / t[-1]); k = [c + f * y * (e + .02 * r) + s * v * math.sin(x) * g + np.array([0, 0, math.cos(x) * g]) for x, g in zip(t, q)]; br = .055 * r
            for i in range(33):
                d = k[i + 1] - k[i]; l = np.cross(d, f); l /= np.linalg.norm(l); platte('hellmarmor', [k[i] - l * br, k[i] + l * br, k[i + 1] + l * br, k[i + 1] - l * br], f * y, farbe, None, .3)

def pilaster(p, n, z0, z1, b=.5, d=.09, blau=False, farbe=MARMOR):
    kiste(p, n, -b / 2, 0, z0, b / 2, d, z1, 'hellmarmor', farbe); kiste(p, n, -b / 2 - .05, 0, z0, b / 2 + .05, d + .05, z0 + .16, 'hellmarmor', farbe); kiste(p, n, -b / 2 - .06, 0, z1 - .09, b / 2 + .06, d + .06, z1, 'hellmarmor', farbe); n_ = np.array(n, float); s = np.array([-n_[1], n_[0]]); q = np.array(p[:2], float) + n_ * (d + .006)
    if blau: fries(tuple(q - s * b / 2), tuple(q + s * b / 2), z1 - .36, z1 - .10, 5, n, .375)
    else: kiste(p, n, -b / 2 - .03, 0, z1 - .20, b / 2 + .03, d + .03, z1 - .15, 'hellmarmor', farbe)

def gitter(p, q, holz=True, abstand=.27, h=.92):
    """Gusseisernes Geländer der Aula: blaugraue Stäbe mit Knospen, oben kleine Bögen, Handlauf aus Holz"""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm((q - p)[:2]); n = max(1, round(L / abstand)); X = [p + (q - p) * (i + .5) / n for i in range(n)]
    for x in X: H.dreh(x[0], x[1], x[2], [(.034, 0), (.034, .05), (.014, .09), (.017, .24), (.045, .34), (.014, .44), (.018, .56), (.05, .66), (.018, .78), (.018, h)], 'metall', GUSS, 6, dichte=.2)
    for x, y in zip(X, X[1:]):   # Bogen zwischen zwei Stäben
        m = (x + y) / 2; H.leiste([x + (0, 0, h - .22), x * .75 + m * .25 + (0, 0, h - .09), m + (0, 0, h - .03), y * .75 + m * .25 + (0, 0, h - .09), y + (0, 0, h - .22)], [(-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012)], 'metall', GUSS, dichte=.2)
    H.leiste([p + (0, 0, .03), q + (0, 0, .03)], [(-.03, -.03), (.03, -.03), (.03, .0), (-.03, .0)], 'metall', GUSS); H.leiste([p + (0, 0, h), q + (0, 0, h)], [(-.05, 0), (.05, 0), (.05, .035), (.02, .06), (-.02, .06), (-.05, .035)], 'holz', EICHE); o = np.array([0, 0, 1.2]); H.kol += [np.array([p, q, q + o]), np.array([p, q + o, p + o])]

def fluegeltuer(p, n, z, b, h, fluegel=2, reihen=5, rahmen=MARMOR, verdach=False):
    """Geschlossene Kassettentür vor der Wand"""
    if rahmen: [kiste(p, n, *x, 'hellmarmor', rahmen) for x in ((-b / 2 - .2, 0, z, -b / 2, .09, z + h + .2), (b / 2, 0, z, b / 2 + .2, .09, z + h + .2), (-b / 2, 0, z + h, b / 2, .09, z + h + .2))]
    kiste(p, n, -b / 2, 0, z, b / 2, .03, z + h, 'tuerholz', TUER); f = b / fluegel; k = h / (reihen * 2 - 1 + .6) if reihen > 4 else h / (reihen + .4)
    for i in range(fluegel):
        x = -b / 2 + i * f; y = z + .14
        for j in range(reihen):
            hh = (h - .16) * (.10 if j % 2 else .30) / (1. if reihen == 5 else 1) if reihen == 5 else (h - .16) / reihen; kiste(p, n, x + .10, .03, y + .03, x + f - .10, .05, y + hh - .03, 'tuerholz', tuple(c * .80 for c in TUER)); kiste(p, n, x + .15, .05, y + .08, x + f - .15, .062, y + hh - .08, 'tuerholz', tuple(c * 1.06 for c in TUER)) if hh > .35 else None; y += hh
        if i: kiste(p, n, x - .03, .03, z, x + .03, .07, z + h, 'tuerholz', tuple(c * .85 for c in TUER))
    if verdach: kiste(p, n, -b / 2 - .34, 0, z + h + .32, b / 2 + .34, .26, z + h + .44, 'hellmarmor', MARMOR); n_ = np.array(n, float); s = np.array([-n_[1], n_[0]]); q = np.array(p[:2], float) + n_ * .12; kiste(p, n, -b / 2 - .28, 0, z + h + .2, b / 2 + .28, .11, z + h + .32, 'hellmarmor', MARMOR); fries(tuple(q - s * (b / 2 + .28)), tuple(q + s * (b / 2 + .28)), z + h + .205, z + h + .315, 7, n)

def bueste(a, b, z, h=1.15, farbe=(.95, .92, .86), sockel=MARMOR, g=1., klotz=True, blick=0):
    """Marmorbüste auf Stele"""
    if h: H.quader(a - .24, b - .24, z, a + .24, b + .24, z + .1, 'hellmarmor', sockel); H.quader(a - .18, b - .18, z + .1, a + .18, b + .18, z + h - .06, 'hellmarmor', sockel); H.quader(a - .22, b - .22, z + h - .06, a + .22, b + .22, z + h, 'hellmarmor', sockel, unten=True)
    c, s = math.cos(blick), math.sin(blick); o = lambda x, y, u: (a + (x * c - y * s) * g, b + (x * s + y * c) * g, z + h + u * g)
    H.dreh(a, b, z + h, [(.10 * g, 0), (.10 * g, .03 * g), (.05 * g, .07 * g), (.05 * g, .10 * g)], 'stuck', farbe, 14); m = 16; P = []
    lagen = [(.10, .07, .09, 0), (.20, .115, .16, 0), (.245, .13, .26, -.005), (.21, .12, .34, -.005), (.085, .08, .385, .0), (.062, .068, .43, .008), (.066, .078, .47, .02), (.082, .098, .53, .022), (.090, .108, .60, .012), (.080, .098, .67, .002), (.045, .055, .72, -.005), (.004, .004, .735, -.005)]   # (halbe Breite, halbe Tiefe, Höhe, vor)
    for x, y, u, v in lagen: P += [o(x * math.cos(w), v + y * math.sin(w), u) for w in np.arange(m) / m * 2 * math.pi]
    H.netz('stuck', P, [[k * m + i, k * m + (i + 1) % m, k * m + m + (i + 1) % m, k * m + m + i] for k in range(len(lagen) - 1) for i in range(m)], farbe, weich=True, dichte=.9)
    H.netz('stuck', [o(-.014, .112, .60), o(.014, .112, .60), o(.02, .125, .535), o(-.02, .125, .535), o(0, .152, .548), o(0, .122, .605)], [[1, 0, 5], [0, 3, 4, 5], [2, 1, 5, 4], [3, 2, 4]], farbe, dichte=.9)   # Nase
    if klotz: H.klotz(a - .24, b - .24, a + .24, b + .24, z, z + h + .6)

def medaillon(p, n, r, stoff='raute', um=(.5, .5), ur=.155, rand=WEISS):
    n = np.array([*n, 0.]); s = np.array([-n[1], n[0], 0]); w = np.linspace(0, 2 * math.pi, 33)[:-1]; p = np.array(p, float); k = lambda R, y: [p + n * y + s * math.cos(q) * R + np.array([0, 0, math.sin(q) * R]) for q in w]
    platte(stoff, k(r * .9, .03), n, (1, .97, .9), [(um[0] + math.cos(q) * ur, um[1] + math.sin(q) * ur) for q in w]); a_, b_, c_ = k(r * .9, .03), k(r, .05), k(r, 0)
    for i in range(32): j = (i + 1) % 32; platte('stuck', [a_[i], a_[j], b_[j], b_[i]], n, rand, None, .3); platte('stuck', [b_[i], b_[j], c_[j], c_[i]], b_[i] - p, rand, None, .3)

def rotfeld(p, q, z0, z1, n, rand=.15):
    """Weinrotes Wandfeld mit Mäanderrahmen"""
    n_ = np.array(n, float); p, q = np.array(p, float) + n_ * .02, np.array(q, float) + n_ * .02; t = (q - p) / np.linalg.norm(q - p); platte('kalk', [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], (*n, 0), WEIN, None, 1); L = np.linalg.norm(q - p); v0, v1 = 1 - 7 / 8 + .003, 1 - 6 / 8 - .003; p, q = p + n_ * .012, q + n_ * .012; e = .10
    fries(tuple(p + t * e), tuple(q - t * e), z0 + e, z0 + e + rand, 6, n); fries(tuple(p + t * e), tuple(q - t * e), z1 - e - rand, z1 - e, 6, n)
    for x in (e, L - e - rand): u = round((z1 - z0 - 2 * e) / (rand * 5.33) * 9) / 9; a_, b_ = p + t * x, p + t * (x + rand); platte('fries', [(*a_, z0 + e + rand), (*b_, z0 + e + rand), (*b_, z1 - e - rand), (*a_, z1 - e - rand)], (*n, 0), (1, 1, 1), [(0, v0), (0, v1), (u, v1), (u, v0)])

def felddecke(ring, z, na, nb, stoff='deckenfeld', balken=WEISS, h=.2, br=.17, farbe=(1, 1, 1), rand=.1, grund=WEISS):
    """Decke mit gemalten Feldern zwischen Balken"""
    kassetten(ring, z, na, nb, grund, balken, h, br); a0, b0, a1, b1 = ring; da, db = (a1 - a0) / na, (b1 - b0) / nb
    for i in range(na):
        for j in range(nb):
            x0, x1, y0, y1 = a0 + i * da + br + rand, a0 + (i + 1) * da - br - rand, b0 + j * db + br + rand, b0 + (j + 1) * db - br - rand; platte(stoff, [(x0, y0, z - .012), (x1, y0, z - .012), (x1, y1, z - .012), (x0, y1, z - .012)], (0, 0, -1), farbe, [(0, 0), (1, 0), (1, 1), (0, 1)], 1)

def lyra(p, n, z, g, farbe=GOLD):
    n_ = np.array([*n, 0.]); s = np.array([-n_[1], n_[0], 0]); o = lambda x, u, y=.02: np.array([p[0], p[1], z]) + s * x * g + n_ * y + np.array([0, 0, u * g]); pr = [(-.018 * g, -.018 * g), (.018 * g, -.018 * g), (.018 * g, .018 * g), (-.018 * g, .018 * g)]
    for v in (-1, 1): H.leiste([o(v * x, u) for x, u in ((.04, .04), (.20, .06), (.27, .22), (.18, .42), (.16, .62), (.27, .80))], pr, 'gold', farbe); H.leiste([o(v * x, u) for x, u in ((.34, .06), (.62, .02), (.78, .20), (.62, .34), (.50, .22), (.60, .14))], pr, 'gold', farbe)
    [H.leiste([o(x, .10), o(x, .62)], [(-.006 * g, -.006 * g), (.006 * g, -.006 * g), (.006 * g, .006 * g), (-.006 * g, .006 * g)], 'gold', farbe) for x in (-.08, 0, .08)]; H.leiste([o(-.22, .62), o(.22, .62)], pr, 'gold', farbe); H.leiste([o(-.12, .0), o(.12, .0)], pr, 'gold', farbe)

def schale(a, b, zd, kraft=30):
    """Kleine Glasschale unter dem Balken"""
    H.dreh(a, b, zd - .13, [(.03, .0), (.05, .07), (.05, .13)], 'gold', GOLD, 10, dichte=.1); H.dreh(a, b, zd - .13, [(.02, -.15), (.09, -.13), (.15, -.07), (.17, 0), (.03, .01)], 'lampe', (1, 1, 1), 14, dichte=.1); H.lampe((a, b, zd - .42), kraft, r=.12)

fen = lambda z, b, h: dict(z=z, b=b, h=h, glas='scheibe', tiefe=.62)
S0, S1, K0, K1, G0, G1, N0, N1 = .75, 8.5, 9.0, 15.55, 16.15, 39.15, 39.75, 44.4      # Säulenhalle, Kleine Aula, Große Aula, Treppenraum dahinter
H.umriss([(-8.1, .3), (8.1, .3), (8.1, 44.6), (-7.9, 44.6), (-8.1, 11)], Z - .3, 15.0); H.umriss([(-5, 18.4), (5, 18.4), (5, 39.4), (-5, 39.4)], 14.5, 16.6); H.umriss([(-21.6, 2.3), (-8, 2.3), (-8, 8.7), (-21.6, 8.7)], Z1 - .3, 11)

# ================= 1. Vestibül und Säulenhalle
R = (-A, S0, A, S1); H.gruppe('halle', [(-7.8, -1, Z - 1, 7.8, 8.75, 11)], ['kleine', 'saal', 'akademie'], px=4096, tag=1.1)
vf = (-6.2, -3.1, 3.1, 6.2); HK = 10.2
waende(R, Z, Z1 - .001, (.90, .95, .95), [('v', 0, tuer(Z, T['breite'], T['hoehe'], .6))] + [('v', a, fen(Z + .9, 1.25, 2.6)) for a in vf], 'stuckmarmor', (.9, PORPHYR, 'hellmarmor'))
waende(R, Z1, HK, APR, [('v', a, fen(Z1 + 1.05, 1.3, 2.75)) for a in (-6.2, -3.1, 0, 3.1, 6.2)] + [('l', 3.3, tuer(Z1, 1.7, 2.9, 1.25)), ('h', 0, tuer(Z1, 1.8, 2.9, .5))], 'stuckmarmor', None, .3)
ST = 5.35; loch = [[(s_ * 1.5, ST), (s_ * A, ST), (s_ * A, S1), (s_ * 1.5, S1)][::s_] for s_ in (-1, 1)]; ob = [(-A, S0), (A, S0), (A, ST), (1.5, ST), (1.5, S1), (-1.5, S1), (-1.5, ST), (-A, ST)]
plattenboden(*R, Z); plattenboden(-A, S0, A, ST, Z1); plattenboden(-1.5, ST, 1.5, S1, Z1); H.decke(ob, Z1 - .34, 'stuck', CREME)
for x0, y0, x1, y1 in ((-A, ST - .3, -1.5, ST), (1.5, ST - .3, A, ST), (-1.5, ST, -1.2, S1), (1.2, ST, 1.5, S1)): H.quader(x0, y0, Z1 - .62, x1, y1, Z1 - .002, 'stuck', CREME, unten=True)
for x in (-5.2, -1.75, 1.75, 5.2):
    H.quader(x - .22, S0, Z1 - .6, x + .22, ST - .3, Z1 - .335, 'stuck', CREME, unten=True); kannelur(x, 2.75, Z, Z1 - .6, .27, 'dorisch', GELB); kannelur(x, 2.75, Z1, HK - .42, .27, 'dorisch', (1., .90, .68), sockel=(.6, .6, .6))
for x in (-1.75, 1.75): kannelur(x, 5.08, Z, Z1 - .62, .27, 'dorisch', GELB); kannelur(x, 5.08, Z1, HK - .42, .27, 'dorisch', (1., .90, .68), sockel=(.6, .6, .6))
H.decke(ring4(R), HK, 'stuck', (.90, .82, .66)); [H.quader(x - .24, S0, HK - .42, x + .24, S1, HK - .002, 'stuck', WEISS, unten=True) for x in (-5.2, -1.75, 1.75, 5.2)]; [H.quader(-A, y - .24, HK - .408, A, y + .24, HK - .003, 'stuck', WEISS, unten=True) for y in (2.75, 5.08)]
for x0, x1 in ((-A, -5.44), (-4.96, -1.99), (-1.51, 1.51), (1.99, 4.96), (5.44, A)):
    for y0, y1 in ((S0, 2.51), (2.99, 4.84), (5.32, S1)):
        m, l, g = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) * .30; platte('raute', [(m - g, l - g, HK - .012), (m + g, l - g, HK - .012), (m + g, l + g, HK - .012), (m - g, l + g, HK - .012)], (0, 0, -1), (.95, .80, .72), [(0, 0), (1, 0), (1, 1), (0, 1)])
# Seitentreppen: von der Mitte nach außen auf ein Podest, dann zurück zur Mitte
hs = (Z1 - Z) / 29; ZP = Z + 15 * hs
for s_ in (-1, 1):
    H.treppe((s_ * 1.2, 6.13), (s_, 0), 1.5, Z, ZP, .3, 15, 'hellmarmor', (.90, .86, .78)); H.treppe((s_ * 5.7, 7.72), (-s_, 0), 1.5, ZP, Z1, .3, 14, 'hellmarmor', (.90, .86, .78))
    P0 = [(s_ * 5.7, ST), (s_ * A, ST), (s_ * A, S1), (s_ * 5.7, S1)][::s_]; H.boden(P0, ZP, 'hellmarmor', (.90, .86, .78)); H.decke(P0, ZP - .3, 'stuck', CREME); H.quader(s_ * 5.7, ST, ZP - .3, s_ * 5.82, S1, ZP - .002, 'hellmarmor', (.90, .86, .78)); H.quader(s_ * 5.7, ST, ZP - .3, s_ * A, ST + .1, ZP - .002, 'hellmarmor', (.90, .86, .78))
    gitter((s_ * 1.25, 5.44, Z + .1), (s_ * 5.65, 5.44, ZP + .0)); gitter((s_ * 5.75, 5.44, ZP), (s_ * (A - .05), 5.44, ZP)); gitter((s_ * 5.6, 6.98, ZP + .1), (s_ * 1.6, 6.98, Z1 - .02))
    gitter((s_ * 2.1, ST - .1, Z1), (s_ * (A - .04), ST - .1, Z1)); gitter((s_ * 1.44, ST + .02, Z1), (s_ * 1.44, 6.9, Z1))
    rotfeld((s_ * 6.95, S1), (s_ * 1.75, S1), Z1 + .55, HK - .75, (0, -1)); rotfeld((s_ * A, 5.7), (s_ * A, 8.2), Z1 + .55, HK - .75, (-s_, 0)); medaillon((s_ * 4.35, S1 - .035, Z1 + 2.2), (0, -1), .45); H.wandleuchte((s_ * A, 7.0, ZP + 2.1), (-s_, 0), 45)
    for x in (1.6, 6.9): pass
[pilaster((x, S1), (0, -1), Z1, HK - .42, .34, .08, farbe=(1., .90, .68)) for x in (-1.32, 1.32)]
fluegeltuer((A, 3.3), (-1, 0), Z1, 1.7, 2.9, 2, 5); fluegeltuer((0, S1), (0, -1), Z, 1.7, 2.7, 2, 5); [fluegeltuer((s_ * A, 3.3), (-s_, 0), Z, 1.4, 2.5, 2, 5) for s_ in (-1, 1)]
bueste(-6.75, 1.3, Z, 1.2, blick=-.6); bueste(6.75, 1.3, Z, 1.2, blick=.6)
for x in (-3.5, 0, 3.5): ampel(x, 1.75, HK - .0, Z1 + 3.0, 60, .19); ampel(x, 1.75, Z1 - .34, Z + 3.2, 60, .19)
for x in (-3.5, 3.5): ampel(x, 3.95, HK, Z1 + 3.0, 60, .19)
ampel(0, 6.6, HK, Z1 + 3.0, 60, .19); ampel(0, 6.4, Z1 - .34, Z + 3.2, 60, .19); [H.fuelllicht((x, 6.9, Z1 + 2.4), 55) for x in (-4.3, 4.3)]; H.fuelllicht((0, 4.2, Z + 3.4), 70); [H.fuelllicht((x, 4.2, Z + 3.4), 45) for x in (-4.6, 4.6)]
H.haustuer(0, 2, 'tuerholz', (.36, .25, .17), 3)

# ================= 2. Akademiesaal im linken Flügel, pompejanisch ausgemalt
AK = (-21.2, 2.55, -8.5, 8.3); HA = 10.4; H.gruppe('akademie', [(-21.6, 2.3, 5.5, -7.8, 8.75, 11)], ['halle', 'kleine'], px=2048, tag=1.1); af = (-18.9, -15.2, -11.5); OK = (.90, .62, .32)
waende(AK, Z1, HA, OK, [('v', a, fen(Z1 + 1.0, 1.3, 2.7)) for a in af] + [('r', 3.3 + .25, tuer(Z1, 1.7, 2.9, .02))], 'kalk')
platte('kalk', [(-8.5, 2.40, Z1), (-8.5, 2.75, Z1), (-8.5, 2.75, Z1 + 2.95), (-8.5, 2.40, Z1 + 2.95)], (1, 0, 0), OK)   # der Durchgang aus der Säulenhalle ist 25 cm versetzt
def musen(p, q, n, felder):
    """Bemalte Wandfelder: ganze Zahl von Feldern zwischen p und q"""
    n_ = np.array(n, float) * .015; p, q = np.array(p, float) + n_, np.array(q, float) + n_
    if n[0] * -(q[1] - p[1]) + n[1] * (q[0] - p[0]) > 0: p, q = q, p
    u0 = musen.u; musen.u += felder / 3; platte('musen', [(*p, Z1), (*q, Z1), (*q, HA - .3), (*p, HA - .3)], (*n, 0), (1, 1, 1), [(u0, .004), (u0 + felder / 3, .004), (u0 + felder / 3, .996), (u0, .996)], 1)
musen.u = 0
musen((AK[0], AK[3]), (AK[2], AK[3]), (0, -1), 9); musen((AK[0], AK[1]), (AK[0], AK[3]), (1, 0), 4); musen((AK[2], 4.75), (AK[2], AK[3]), (-1, 0), 2)
for x0, x1, f in ((AK[0], -19.75, 1), (-18.05, -16.05, 1), (-14.35, -12.35, 1), (-10.65, AK[2], 1)): musen((x0, AK[1]), (x1, AK[1]), (0, 1), f)
H.boden(ring4(AK), Z1, 'parkett', (.98, .86, .72)); H.boden([(-A - 1.3, 2.45), (-A, 2.45), (-A, 4.15), (-A - 1.3, 4.15)], Z1 + .002, 'holz', EICHE); felddecke(AK, HA, 4, 2, rand=.05, br=.14, h=.16)
e = ring4(AK)
for p, q, n in ((e[0], e[1], (0, 1)), (e[1], e[2], (-1, 0)), (e[2], e[3], (0, -1)), (e[3], e[0], (1, 0))): n_ = np.array(n) * .05; fries(tuple(np.array(p) + n_), tuple(np.array(q) + n_), HA - .3, HA - .04, 1, n)
H.quader(-18.6, 4.75, Z1 + .70, -10.9, 6.15, Z1 + .78, 'holz', (.50, .22, .14), unten=True, fase=.02); H.quader(-18.4, 4.95, Z1 + .58, -11.1, 5.95, Z1 + .70, 'holz', (.42, .19, .12)); [H.dreh(x, 5.45, Z1, [(.30, 0), (.30, .06), (.10, .14), (.13, .36), (.08, .5), (.2, .58)], 'holz', (.42, .19, .12), 14) for x in (-17.3, -14.75, -12.2)]; H.klotz(-18.6, 4.75, -10.9, 6.15, Z1, Z1 + .78)
def armstuhl(a, b, w):
    """Runder Armlehnstuhl mit blauem Leder, Blick nach +b bei w=0"""
    c, s = math.cos(w), math.sin(w); o = lambda x, y, z: (a + x * c - y * s, b + x * s + y * c, Z1 + z); k = dict(um=(a, b), dreh=w); H.quader(a - .24, b - .22, Z1 + .40, a + .24, b + .24, Z1 + .47, 'stoff', (.24, .40, .56), dichte=.4, **k); [H.quader(a + x - .02, b + y - .02, Z1, a + x + .02, b + y + .02, Z1 + (.66 if y < 0 else .62), 'holz', (.56, .26, .14), dichte=.3, **k) for x in (-.24, .24) for y in (-.2, .2)]
    B = [(math.cos(q) * .27, -math.sin(q) * .25 + .02) for q in np.linspace(-.35, math.pi + .35, 9)]; H.leiste([o(x, y, .66 + (.12 if 2 < i < 6 else .04 if i in (2, 6) else 0)) for i, (x, y) in enumerate(B)][::-1], [(-.02, -.02), (.02, -.02), (.02, .03), (-.02, .03)], 'holz', (.56, .26, .14), dichte=.3); P = [o(x * .92, y * .92, z) for z in (.47, .80) for x, y in B[2:7]]
    for i in range(4): f = [P[i], P[i + 1], P[6 + i], P[5 + i]]; platte('stoff', f, np.array(o(0, 0, .6)) - P[i], (.24, .40, .56), None, .4); platte('stoff', [np.array(x) * 1. + (np.array(P[i]) - o(0, 0, .47)) * .06 * (1, 1, 0) for x in f], np.array(P[i]) - o(0, 0, .47), (.50, .24, .13), None, .4)
for a in np.linspace(-17.9, -11.6, 7): armstuhl(a, 4.45, 0); armstuhl(a, 6.45, math.pi)
H.klotz(-18.25, 4.15, -11.25, 4.75, Z1, Z1 + .8); H.klotz(-18.25, 6.15, -11.25, 6.75, Z1, Z1 + .8); [H.leuchter(a, 5.45, HA, Z1 + 2.75, .75, 8, 260) for a in (-17.0, -12.6)]; [H.fuelllicht((a, 6.4, Z1 + 3.0), 55) for a in (-18.5, -11)]

# ================= 3. Kleine Aula
R = (-A, K0, A, K1); HK2 = 10.25; H.gruppe('kleine', [(-7.8, 8.75, 5.5, 7.8, 15.85, 11)], ['halle', 'saal', 'akademie', 'hinten'], px=2048, tag=1.25)
tk = [-4.9, 0, 4.9]; waende(R, Z1, HK2, APR, [('v', 0, tuer(Z1, 1.8, 2.9)), ('h', 0, tuer(Z1, 1.9, 2.95, .58))] + [(w, 13.55, fen(Z1 + 1.05, 1.25, 2.6)) for w in 'lr'], 'stuckmarmor', (.22, PORPHYR, 'hellmarmor'), .3)
H.boden(ring4(R), Z1, 'parkett', (1., .88, .70)); H.boden([(-.9, S1), (.9, S1), (.9, K0), (-.9, K0)], Z1 + .002, 'holz', EICHE); H.boden([(-.95, K1), (.95, K1), (.95, G0), (-.95, G0)], Z1 + .002, 'holz', EICHE)
def blaufeld(p, q, n, z0=Z1 + .9, z1=HK2 - .75):
    n_ = np.array(n, float) * .02; p, q = np.array(p, float) + n_, np.array(q, float) + n_; platte('stuck', [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], (*n, 0), BLAU, None, 1); t = (q - p) / np.linalg.norm(q - p); L = [(*p, z0), (*q, z0), (*q, z1), (*p, z1)]
    if n[0] * -(q[1] - p[1]) + n[1] * (q[0] - p[0]) < 0: L = L[::-1]
    for i in range(4): c, d = np.array(L[i]), np.array(L[(i + 1) % 4]); g = (d - c) / np.linalg.norm(d - c); m_ = np.cross(np.array([*n, 0.]), g); platte('stuck', [c - g * .07 + m_ * .07, d + g * .07 + m_ * .07, d, c], (*n, 0), WEISS);
for p, q, n in (((-6.9, K0), (-5.9, K0), (0, 1)), ((5.9, K0), (6.9, K0), (0, 1)), ((-3.3, K0), (-1.7, K0), (0, 1)), ((1.7, K0), (3.3, K0), (0, 1)), ((-6.95, K1), (-6.25, K1), (0, -1)), ((6.25, K1), (6.95, K1), (0, -1)), ((-A, 9.5), (-A, 12.2), (1, 0)), ((A, 9.5), (A, 12.2), (-1, 0)), ((-A, 14.55), (-A, 15.2), (1, 0)), ((A, 14.55), (A, 15.2), (-1, 0))): blaufeld(p, q, n)
for x in (-4.6, 4.6): fluegeltuer((x, K0), (0, 1), Z1, 1.6, 2.9, 2, 5); fluegeltuer((x, K1), (0, -1), Z1, 2.3, 2.95, 3, 5)
for x in (-2.35, 2.35): bueste(x, K1 - .35, Z1, 1.2, blick=math.pi); bueste(x * 2.9, 12.75, Z1, 1.2, blick=-np.sign(x) * -1.57)
kassetten(R, HK2, 6, 3, (.86, .74, .52), WEISS, .24, .13); [H.quader(-A + (i + .5) * 2.433 - .55, K0 + (j + .5) * 2.183 - .45, HK2 - .05, -A + (i + .5) * 2.433 + .55, K0 + (j + .5) * 2.183 + .45, HK2 - .002, 'stuck', (.72, .30, .22), unten=True) for i in range(6) for j in range(3)]
for x in (-3.65, 3.65): ampel(x, 12.3, HK2, Z1 + 3.0, 120, .22)
for x in (-1, 1): H.quader(x * 4.0, 9.35, Z1 + .42, x * 6.6, 9.8, Z1 + .48, 'holz', DUNKEL, unten=True) if 0 else None
[H.fuelllicht((x, 11, Z1 + 2.8), 60) for x in (-3, 3)]

# ================= 4. Große Aula
NA, NB = 4.65, 19.0; F = 3.27; BS = [18.75 + 3.4 * i for i in range(6)]; H.gruppe('saal', [(-7.8, 15.85, 5.5, 7.8, 39.45, 18)], ['kleine', 'halle', 'hinten'], px=4096, tag=1.2)
sf = [17.05 + 3.55 * i for i in range(7)]; R = (-A, G0, A, G1); HS, HO = ZG - .3, ZB + .33
waende(R, Z1, HS, APR, [('v', 0, tuer(Z1, 1.9, 2.95)), ('h', -6.1, tuer(Z1, 1.4, 2.7, .58)), ('h', 0, dict(z=Z1 + .5, b=1.9, h=2.95, glas='stuckmarmor', tiefe=.32, rahmen=False))] + [(w, b, fen(Z1 + 1.1, 1.25, 2.4)) for w in 'lr' for b in sf], 'stuckmarmor', (.18, PORPHYR, 'hellmarmor'))
waende(R, ZG, HO, (1., .97, .90), [('h', 6.1, tuer(ZG, 1.4, 2.6, .58))] + [(w, b, fen(ZG + .95, 1.25, 2.3)) for w in 'lr' for b in sf], 'stuckmarmor', (.18, PORPHYR, 'hellmarmor'))
U = [(-A, G0), (A, G0), (A, G1), (NA, G1), (NA, NB), (-NA, NB), (-NA, G1), (-A, G1)]; H.boden(ring4(R), Z1, 'parkett', (1.05, .90, .66)); H.boden(U, ZG, 'dielen', (.96, .76, .52)); H.decke(U, HS, 'stuck', (.93, .86, .70)); H.decke(U, HO, 'stuck', (.93, .86, .70))
H.wand((-NA, G1), (NA, G1), HS, HO, 'stuckmarmor', APR, kol=False) if 0 else None
# Königswand zwischen den Geschossen: Streifen hinter dem Gebälk
platte('hellmarmor', [(-NA - .3, G1 - .001, HS - .02), (NA + .3, G1 - .001, HS - .02), (NA + .3, G1 - .001, ZG + .02), (-NA - .3, G1 - .001, ZG + .02)], (0, -1, 0), WEISS); platte('hellmarmor', [(-NA - .3, G1 - .001, HO - .02), (NA + .3, G1 - .001, HO - .02), (NA + .3, G1 - .001, ZC), (-NA - .3, G1 - .001, ZC)], (0, -1, 0), WEISS)
# Gebälke: Balken über den Säulen, rot gemalte Friese, Gesims
KW = G1 - .13
for z0, z1, k, unten in ((ZA, ZG, 0, True), (ZB, ZC, 1, False)):
    zo = z1 - .003 if unten else z1
    for s_ in (-1, 1): H.quader(s_ * NA, 18.5, z0, s_ * (NA + .5), G1, zo, 'hellmarmor', WEISS, unten=True)
    H.quader(-NA, 18.5, z0 + .002, NA, NB, zo - .001, 'hellmarmor', WEISS, unten=True); H.quader(-NA, KW, z0 + .002, NA, G1 - .002, zo - .001, 'hellmarmor', WEISS, unten=True); ri = [(-NA, NB), (NA, NB), (NA, KW), (-NA, KW)]
    zf0, zf1 = (z0 + .30, z0 + .66) if unten else (z0 + .24, z0 + .60); e = .012
    for i, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))): fries(tuple(np.array(ri[i]) + np.array(n) * e), tuple(np.array(ri[(i + 1) % 4]) + np.array(n) * e), zf0, zf1, k, n)
    H.leiste([(*x, zf0) for x in ri], [(0, -.045), (.035, -.045), (.035, -.01), (.02, 0), (0, 0)], 'stuck', GELB, zu=True); H.leiste([(*x, z1) for x in ri], [(0, z0 + .66 - z1 if unten else z0 + .60 - z1), (.03, zf1 - z1), (.06, -.12), (.13, -.09), (.15, -.0), (0, 0)], 'hellmarmor', WEISS, zu=True)
    if not unten: [fries(tuple(np.array(ri[i]) + np.array(n) * .155), tuple(np.array(ri[(i + 1) % 4]) + np.array(n) * .155), z1 - .02, z1 + .18, 2, n) for i, n in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0)))]
    for s_ in (-1, 1): fries((s_ * (NA + .512), 18.5), (s_ * (NA + .512), G1), z0 + .06, z0 + .22, 4, (s_, 0))
# Säulen: unten dorisch, oben ionisch
for s_ in (-1, 1):
    for i, b in enumerate(BS): kannelur(s_ * 4.9, b, Z1, ZA, .27, 'dorisch'); kannelur(s_ * 4.9, b, ZG, ZB, .22, 'ionisch', blick=(1, 0) if i else (0, 1), sockel=MARMOR)
for x in (-F / 2, F / 2): kannelur(x, 18.75, Z1, ZA, .27, 'dorisch'); kannelur(x, 18.75, ZG, ZB, .22, 'ionisch', blick=(0, 1), sockel=MARMOR)
# Emporen: Geländer, Deckenfelder zwischen Balken
q = [(-4.9, b) for b in BS[::-1]] + [(-F / 2, 18.75), (F / 2, 18.75)] + [(4.9, b) for b in BS]; q = [(-4.9, G1)] + q + [(4.9, G1)]
for x, y in zip(q, q[1:]):
    x, y = np.array(x), np.array(y); t = (y - x) / np.linalg.norm(y - x); a_ = x + t * (0.02 if tuple(x) == q[0] else .28); b_ = y - t * (.02 if tuple(y) == q[-1] else .28); gitter((*a_, ZG + .02), (*b_, ZG + .02))
for z, st in ((HS, ZA), (HO, ZB)):
    br = .13
    for s_ in (-1, 1):
        for i, b in enumerate(BS): H.quader(s_ * (NA + .5), b - br, st, s_ * A, b + br, z - .002, 'hellmarmor', WEISS, unten=True)
        for b0, b1 in zip([G0] + BS, BS + [G1]):
            x0, x1, y0, y1 = s_ * (NA + .62), s_ * (A - .12), b0 + br + .1, b1 - br - .1
            if y1 - y0 > .8: platte('deckenfeld', [(x0, y0, z - .012), (x1, y0, z - .012), (x1, y1, z - .012), (x0, y1, z - .012)], (0, 0, -1), (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], 1)
    for x in (-4.9, -F / 2, F / 2, 4.9): H.quader(x - br, G0, st, x + br, 18.5, z - .003, 'hellmarmor', WEISS, unten=True)
    for x0, x1 in ((-4.9, -F / 2), (-F / 2, F / 2), (F / 2, 4.9)): platte('deckenfeld', [(x0 + .23, G0 + .12, z - .012), (x1 - .23, G0 + .12, z - .012), (x1 - .23, 18.4, z - .012), (x0 + .23, 18.4, z - .012)], (0, 0, -1), (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], 1)
# Voute und Rautendecke
VA, VB0, VB1 = NA - 1.25, NB + 1.25, KW - 1.25; m = 9; q = np.linspace(0, math.pi / 2, m); prof = [(1.25 * (1 - math.cos(x)), .15 + (ZD - ZC - .15) * math.sin(x)) for x in q]; Vf = (.88, .72, .48)
P = [(x, y, ZC + h) for e, h in prof for x, y in ((-NA + e, NB + e), (NA - e, NB + e), (NA - e, KW - e), (-NA + e, KW - e))]
for i in range(4): H.netz('stuck', P, [[4 * k + i, 4 * k + 4 + i, 4 * k + 4 + (i + 1) % 4, 4 * k + (i + 1) % 4] for k in range(m - 1)], Vf, weich=True)
H.decke([(-VA, VB0), (VA, VB0), (VA, VB1), (-VA, VB1)], ZD, 'stuck', WEISS); br = .34
for p, q, n in (((-VA, VB0), (VA, VB0), 0), ((VA, VB0), (VA, VB1), 1), ((VA, VB1), (-VA, VB1), 2), ((-VA, VB1), (-VA, VB0), 3)):   # Mäander rundum
    p, q = np.array(p), np.array(q); t = (q - p) / np.linalg.norm(q - p); i_ = np.array([-t[1], t[0]]) * br; L = np.linalg.norm(q - p); u = round(L / (br * 5.33) * 9) / 9; v0, v1 = 1 - 4 / 8 + .003, 1 - 3 / 8 - .003
    platte('fries', [(*p, ZD - .09), (*q, ZD - .09), (*(q + i_ - t * br), ZD - .09), (*(p + i_ + t * br), ZD - .09)], (0, 0, -1), (1, 1, 1), [(0, v0), (u, v0), (u - br / L * u, v1), (br / L * u, v1)]); platte('stuck', [(*(p + i_ + t * br), ZD - .09), (*(q + i_ - t * br), ZD - .09), (*(q + i_ - t * br), ZD), (*(p + i_ + t * br), ZD)], (*i_, 0), WEISS)
XA, YA, YB = VA - br, VB0 + br, VB1 - br; NY = 6; dx, dy = XA / 2, (YB - YA) / NY / 2                     # halbe Diagonalen: zwei Rauten in der Breite
def stutzen(P, U, x0, y0, x1, y1):
    for ach, w, vz in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        Q, V = [], []
        for i in range(len(P)):
            p, q, a_, b_ = P[i - 1], P[i], U[i - 1], U[i]; dp, dq = (p[ach] - w) * vz, (q[ach] - w) * vz
            if (dp < -1e-9) != (dq < -1e-9): t = dp / (dp - dq); Q.append(tuple(np.array(p) + (np.array(q) - p) * t)); V.append(tuple(np.array(a_) + (np.array(b_) - a_) * t))
            if dq >= -1e-9: Q.append(q); V.append(b_)
        P, U = Q, V
        if not P: break
    return P, U
for j in range(2 * NY + 1):
    for x in ((-2 * dx, 0, 2 * dx) if j % 2 == 0 else (-dx, dx)):
        y = YA + j * dy; g = .90; P, U = stutzen([(x, y - dy * g), (x + dx * g, y), (x, y + dy * g), (x - dx * g, y)], [(0, 0), (1, 0), (1, 1), (0, 1)], -XA, YA, XA, YB)
        if len(P) > 2: platte('raute', [(*p, ZD - .01) for p in P], (0, 0, -1), (1, 1, 1), U, 1)
for vz in (-1, 1):   # Bänder zwischen den Rauten
    d = np.array([dx, vz * dy]); l = np.linalg.norm(d); d /= l; nq = np.array([-d[1], d[0]]) * .105; z = ZD - .07 - (.004 if vz > 0 else 0)
    for j in range(2 * NY + 1):
        for x in ((-dx, dx) if j % 2 == 0 else (-2 * dx, 0)) if 0 else (((-dx, dx)) if j % 2 == 0 else ((-2 * dx, 0, 2 * dx))):
            p = np.array([x, YA + j * dy]); q = p + d * l
            if abs(p[0]) > XA + .01 or abs(q[0]) > XA + .01 or not (YA - .01 <= min(p[1], q[1]) and max(p[1], q[1]) <= YB + .01): continue
            c = [p - nq, q - nq, q + nq, p + nq]; platte('fries', [(*k, z) for k in c], (0, 0, -1), (1, 1, 1), [(0, .503), (3 / 9, .503), (3 / 9, .622), (0, .622)]); [platte('stuck', [(*a_, z), (*b_, z), (*b_, ZD), (*a_, ZD)], (*(v * nq), 0), WEISS, None, .3) for a_, b_, v in ((c[0], c[1], -1), (c[3], c[2], 1))]
for j in range(2 * NY + 1):
    for x in ((-dx, dx) if j % 2 == 0 else (-2 * dx, 0, 2 * dx)):
        if abs(x) < XA - .1 and 0 < j < 2 * NY: H.dreh(x, YA + j * dy, ZD, [(0, -.12), (.10, -.12), (.15, -.09), (.15, 0)], 'stuck', (.62, .70, .78), 14)
# Königswand
for z0, z1, bl in ((Z1, ZA, False), (ZG, ZB, True)): [pilaster((x, G1), (0, -1), z0, z1, .5, .12, bl) for x in (-4.9, -F / 2, F / 2, 4.9)]; [pilaster((x, G0), (0, 1), z0, z1, .46, .10, bl) for x in (-4.9, -F / 2, F / 2, 4.9)]
fe_ = lambda i, k: (i / 3 + .002, (1 - k) / 2 + .002, (i + 1) / 3 - .002, (2 - k) / 2 - .002)
def krone(x, z): H.dreh(x, G1 - .10, z, [(.13, 0), (.14, .05), (.12, .08), (.17, .16), (.15, .25), (.05, .30), (.03, .33), (.05, .36), (0, .39)], 'gold', GOLD, 14, dichte=.4)
for i, x in ((0, -F), (1, 0), (2, F)): H.bild('bildnisse', (x, G1, ZG + 1.82), (0, -1), 1.72, 2.58, fe_(i, 0), GOLD, .17)
for i, x in ((0, -F), (2, F)): H.bild('bildnisse', (x, G1, Z1 + 2.17), (0, -1), 1.66, 2.49, fe_(i, 1), GOLD, .17); H.quader(x - 1.05, G1 - .30, Z1 + .68, x + 1.05, G1, Z1 + .76, 'hellmarmor', MARMOR, unten=True); [H.quader(x + v * .85 - .11, G1 - .26, Z1, x + v * .85 + .11, G1, Z1 + .68, 'hellmarmor', MARMOR) for v in (-1, 1)]; H.klotz(x - 1.05, G1 - .3, x + 1.05, G1, Z1, Z1 + .76)
krone(0, ZG + 3.24); krone(F, Z1 + 3.48)
# Podest, Katheder mit Lyra, Büste Georgs III. davor in der Nische
zp = Z1 + .17; H.quader(-4.4, 36.0, Z1, 4.4, G1, zp, 'dielen', (1., .78, .52)); H.klotz(-4.4, 36.0, 4.4, G1, Z1, zp); H.kol += [np.array([(-4.4, 35.6, Z1), (4.4, 35.6, Z1), (4.4, 36.0, zp)]), np.array([(-4.4, 35.6, Z1), (4.4, 36.0, zp), (-4.4, 36.0, zp)])]
bueste(0, G1 - .30, zp, 1.75, g=1.25, klotz=False); H.klotz(-.3, 38.5, .3, G1, zp, zp + 2.5); [H.quader(-1.35 + .28 * i, 37.62, zp, 1.35 - .28 * i, 38.35 , zp + .16 * (i + 1), 'dielen', (.86, .50, .30)) for i in range(2)]; H.klotz(-1.35, 37.62, 1.35, 38.35, zp, zp + .3)
KH = zp + 1.12; H.quader(-1.05, 36.95, zp, 1.05, 37.62, zp + .12, 'stuck', WEISS); H.quader(-.98, 37.0, zp + .12, .98, 37.6, KH - .1, 'stuck', WEISS); H.quader(-1.1, 36.9, KH - .1, 1.1, 37.65, KH, 'stuck', WEISS, unten=True); fries((-1.0, 36.985), (1.0, 36.985), KH - .24, KH - .11, 7, (0, -1)); H.quader(-.45, 37.0, KH, .45, 37.5, KH + .07, 'holz', DUNKEL); H.klotz(-1.1, 36.9, 1.1, 37.65, zp, KH + .1); lyra((0, 36.985), (0, -1), zp + .22, .75)
for v in (-1, 1): medaillon((v * .78, 36.99, zp + .52), (0, -1), .13, rand=GOLD); H.leiste([(v * .78 + x * .16, 36.985, zp + .22 + y) for x, y in ((-1, 0), (1, 0), (1, .62), (-1, .62))], [(-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012)], 'gold', GOLD, zu=True)
# Türen
for x in (-F, F): fluegeltuer((x, G0), (0, 1), Z1, 2.2, 2.95, 3, 5); fluegeltuer((x, G0), (0, 1), ZG, 2.0, 2.7, 3, 5)
fluegeltuer((0, G0), (0, 1), ZG, 1.45, 2.5, 2, 5, verdach=True); fluegeltuer((6.1, G1), (0, -1), Z1, 1.4, 2.7, 2, 5); fluegeltuer((-6.1, G1), (0, -1), ZG, 1.4, 2.6, 2, 5); [fluegeltuer((s_ * 6.15, G0), (0, 1), ZG, 1.2, 2.5, 2, 5, verdach=True) for s_ in (-1, 1)]
bueste(5.75, 38.7, zp - .17, 1.2, blick=math.pi) if 0 else None
# Gestühl: Stuhlreihen mit Mittelgang, auf den Emporen eine Reihe Bänke
stuhl.z = Z1
for b in np.arange(24.6, 33.3, 1.05):
    for s_ in (-1, 1):
        for i in range(5): stuhl(s_ * (1.15 + i * .60), b, 0, (.56, .33, .18))
        H.klotz(min(s_ * .9, s_ * 3.78), b - .22, max(s_ * .9, s_ * 3.78), b + .24, Z1, Z1 + .95)
for s_ in (-1, 1):
    for b0, b1 in ((22.6, 25.2), (26.0, 28.6), (29.4, 32.0), (32.8, 35.4)): H.quader(s_ * 6.75, b0, ZG + .42, s_ * 7.2, b1, ZG + .47, 'holz', EICHE, unten=True); H.quader(s_ * 7.17, b0, ZG + .47, s_ * 7.22, b1, ZG + .92, 'holz', EICHE); [H.quader(s_ * 6.8, y - .03, ZG, s_ * 7.2, y + .03, ZG + .42, 'holz', DUNKEL) for y in (b0 + .15, b1 - .15)]; H.klotz(min(s_ * 6.75, s_ * 7.25), b0, max(s_ * 6.75, s_ * 7.25), b1, ZG, ZG + .9)
# Licht: kleine Glasschalen unter den Balken, wie heute; davor war es ähnlich, die Form ist geschätzt
for s_ in (-1, 1):
    for b in BS: schale(s_ * 5.6, b, ZA, 24); schale(s_ * 5.6, b, ZB, 24); schale(s_ * 4.45 if 0 else s_ * 4.72, b + 1.7, ZB, 34) if b < 36 else None; schale(s_ * 4.72, b + 1.7, ZA, 34) if b < 36 else None
for x in (-F / 2, F / 2): schale(x, 17.6, ZA, 24); schale(x, 17.6, ZB, 24)
[H.fuelllicht((0, b, ZG + 1.5), 170, r=1.2) for b in (22, 28, 34)]

# ================= 5. Treppe hinter der Königswand auf die Emporen (geschätzt)
R = (-A, N0, A, N1); H.gruppe('hinten', [(-7.8, 39.45, 5.5, 7.8, 45, 14.6)], ['saal', 'kleine'], px=2048, tag=1.2)
waende(R, Z1, HO, (.95, .84, .62), [('v', -6.1, tuer(Z1, 1.4, 2.7)), ('v', 6.1, tuer(ZG, 1.4, 2.6)), ('h', -1.6, fen(Z1 + 1.1, 1.25, 2.5)), ('h', 2.0, fen(Z1 + 1.1, 1.25, 2.5)), ('h', -1.6, fen(ZG + .95, 1.25, 2.2)), ('h', 2.0, fen(ZG + .95, 1.25, 2.2))], 'kalk', (1.1, PORPHYR, 'kalk'))
plattenboden(*R, Z1); H.decke(ring4(R), HO, 'stuck', CREME); [H.boden([(x - .7, G1), (x + .7, G1), (x + .7, N0), (x - .7, N0)], z + .002, 'holz', EICHE) for x, z in ((-6.1, Z1), (6.1, ZG))]
TA = -3.7; TE = TA + 27 * .3; H.treppe((TA, N0 + .87), (1, 0), 1.7, Z1, ZG, .3, 27, 'hellmarmor', (.90, .86, .78)); P0 = [(TE, N0), (A, N0), (A, N1), (TE, N1)]; plattenboden(TE, N0, A, N1, ZG); H.decke(P0, ZG - .3, 'stuck', CREME); H.quader(TE, N0 + 1.72, ZG - .3, TE + .1, N1, ZG - .002, 'stein', STEIN)
gitter((TA + .1, N0 + 1.66, Z1 + .1), (TE - .05, N0 + 1.66, ZG - .02)); gitter((TE + .06, N0 + 1.75, ZG), (TE + .06, N1 - .04, ZG)); ampel(-3.5, 42.6, HO, Z1 + 5.2, 160, .22); ampel(5.8, 42.6, HO, ZG + 2.7, 90, .19); bueste(6.2, 43.6, Z1, 1.2, blick=1.57)

# ================= Rundgang und Bilder
H.weg((0, -2, 0), (0, 1.6, Z), (0, 6.13, Z), (-1.0, 6.13, Z), (-6.5, 6.13, ZP), (-6.5, 7.72, ZP), (-.6, 7.72, Z1), (0, 7.2, Z1), (0, 4.0, Z1), (-3.4, 3.9, Z1), (-6.4, 3.35, Z1), (-9.3, 3.35, Z1), (-9.6, 7.4, Z1), (-20.2, 7.5, Z1), (-20.2, 3.4, Z1), (-9.6, 3.4, Z1), (-6.4, 3.35, Z1), (-3.4, 3.9, Z1), (0, 4.0, Z1),
      (0, 10, Z1), (0, 14.6, Z1), (0, 17.4, Z1), (0, 21, Z1), (0, 34.6, Z1), (-2.4, 35.2, Z1), (-2.4, 36.8, zp), (-2.4, 35.2, Z1), (0, 34.6, Z1), (-4.2, 34.0, Z1), (-6.1, 34.0, Z1), (-6.1, 38.2, Z1), (-6.1, 40.6, Z1), (-4.3, 40.62, Z1), (5.4, 40.62, ZG), (6.1, 40.6, ZG), (6.1, 38.0, ZG), (6.05, 17.4, ZG), (-6.05, 17.4, ZG), (-6.05, 37.8, ZG), (-6.05, 17.4, ZG), (6.05, 17.4, ZG), (6.1, 38.0, ZG), (6.1, 40.6, ZG), (5.4, 40.62, ZG), (-4.3, 40.62, Z1), (-6.1, 40.6, Z1), (-6.1, 34.0, Z1), (-4.2, 34.0, Z1), (0, 34.6, Z1),
      (0, 21, Z1), (0, 14.6, Z1), (0, 10, Z1), (0, 7.72, Z1), (.6, 7.72, Z1), (6.5, 7.72, ZP), (6.5, 6.13, ZP), (1.0, 6.13, Z), (0, 6.0, Z), (0, 1.8, Z))
H.kamera('vestibuel', (-3.4, 1.4, Z + 1.65), (1.6, 7, Z + 2.0), 85); H.kamera('halle', (-6.7, 1.4, Z1 + 1.65), (.5, 6, Z1 + 1.8), 85); H.kamera('akademie', (-9.3, 3.2, Z1 + 1.65), (-17, 6.2, Z1 + 1.9), 82); H.kamera('kleine', (-6.6, 9.6, Z1 + 1.65), (3, 14.5, Z1 + 1.9), 85)
H.kamera('koenigswand', (0, 20.6, ZG + 1.2), (0, 39, ZG + .1), 62); H.kamera('saal', (.0, 20.0, Z1 + 1.65), (.3, 39, Z1 + 3.6), 82); H.kamera('rueckblick', (.0, 35.0, Z1 + 1.65), (0, 18, Z1 + 5.6), 88); H.kamera('empore', (-6.0, 17.2, ZG + 1.65), (3.5, 36, ZG + .2), 80); H.kamera('decke', (3.0, 36.6, Z1 + 1.65), (-1, 26, ZD), 85); H.kamera('hinten', (-6.6, 43.7, Z1 + 1.65), (3, 40.5, Z1 + 3.0), 85)
