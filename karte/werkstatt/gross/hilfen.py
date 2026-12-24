# Gemeinsame Hilfen für bau_<name>.py: Rahmen, Wände mit Öffnungen, Kassetten, Lampen, Stühle, Tische, Regale. Einbinden mit
#   exec(open(HIER + '/hilfen.py', encoding='utf8').read())
OCKER, CREME, TON, GRUEN, ROT = (.93, .82, .60), (.95, .91, .80), (.60, .36, .27), (.47, .54, .43), (.50, .15, .13)
EICHE, DUNKEL, EISEN = (.62, .43, .27), (.42, .27, .17), (.17, .17, .16)
def platte(stoff, punkte, richtung, farbe=(1, 1, 1), uv=None, dichte=.6):
    """Vieleck, das sicher nach richtung schaut"""
    P = np.array(punkte, float); n = sum(np.cross(P[i - 1] - P[0], P[i] - P[0]) for i in range(2, len(P))); f = list(range(len(P)))
    if n @ np.array(richtung, float) < 0: f = f[::-1]
    H.netz(stoff, P, [f], farbe, None if uv is None else [[uv[i] for i in f]], dichte=dichte)

def gewaende(ort, m, o, w=.16, d=.07, farbe=STEIN, sohle=True):
    """Steinrahmen um eine Öffnung. ort(u,z,y): Punkt der Wand, y nach hinten, m: Richtung in den Raum"""
    u, z, b, h = o['u'], o['z'], o['b'], o['h']; r = b / 2
    if o.get('art') == 'rund': q = np.linspace(0, math.pi, 13); I = [(u + r, z)] + [(u + math.cos(x) * r, z + h - r + math.sin(x) * r) for x in q] + [(u - r, z)]; A = [(u + r + w, z)] + [(u + math.cos(x) * (r + w), z + h - r + math.sin(x) * (r + w)) for x in q] + [(u - r - w, z)]
    else: I = [(u + r, z), (u + r, z + h), (u - r, z + h), (u - r, z)]; A = [(u + r + w, z), (u + r + w, z + h + w), (u - r - w, z + h + w), (u - r - w, z)]
    n = np.array([*m, 0.])
    for i in range(len(I) - 1):
        a, b_, c, e = I[i], I[i + 1], A[i + 1], A[i]; mi = np.array(ort(u, z + h * .6)) * 1.
        platte('stein', [ort(*a, -d), ort(*b_, -d), ort(*c, -d), ort(*e, -d)], n, farbe)
        k = (np.array(ort(*c)) + ort(*e)) / 2 - mi; platte('stein', [ort(*e, -d), ort(*c, -d), ort(*c, 0), ort(*e, 0)], k, farbe); platte('stein', [ort(*a, -d), ort(*b_, -d), ort(*b_, 0), ort(*a, 0)], -k, farbe)
    if sohle:
        s0, s1 = u - r - w - .06, u + r + w + .06; e = d + .07; K = [ort(s0, z - .12, -e), ort(s1, z - .12, -e), ort(s1, z, -e), ort(s0, z, -e)]; platte('stein', K, n, farbe)
        platte('stein', [ort(s0, z, -e), ort(s1, z, -e), ort(s1, z, .3), ort(s0, z, .3)], (0, 0, 1), farbe); platte('stein', [ort(s0, z - .12, -e), ort(s1, z - .12, -e), ort(s1, z - .12, 0), ort(s0, z - .12, 0)], (0, 0, -1), farbe)
        for x, v in ((s0, -1), (s1, 1)): k = (np.array(ort(1, 0)) - ort(0, 0)) * v; platte('stein', [ort(x, z - .12, -e), ort(x, z, -e), ort(x, z, 0), ort(x, z - .12, 0)], k, farbe)

def waende(ring, z0, z1, farbe, oeff=(), stoff='kalk', sockel=None, gesims=.0, rahmen=True, tiefe=.35):
    """Alle Wände eines Raums. oeff: Liste (Wand v|r|h|l, Stelle a oder b, dict(z, b, h, ...)). sockel=(Höhe, Farbe, Stoff)"""
    a0, b0, a1, b1 = ring; e = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for i, w in enumerate('vrhl'):
        p, q = np.array(e[i], float), np.array(e[(i + 1) % 4], float); L = np.hypot(*(q - p)); t = (q - p) / L; m = np.array([-t[1], t[0]]); O = []
        for wo, x, o in oeff:
            if wo == w: O.append(dict(o, u=float(((x, p[1]) if w in 'vh' else (p[0], x)) @ t - p @ t)))
        H.wand(p, q, z0, z1, stoff, farbe, O, tiefe); ort = lambda u, z, y=0: (*(p + t * u - m * y), z)
        for o in O:
            if rahmen and o.get('rahmen', True): gewaende(ort, m, o, .14 if 'glas' in o else .2, .05 if 'glas' in o else .08, o.get('stein', STEIN), 'glas' in o)
        if sockel:
            x = 0; hs, fs, st = sockel
            for u0, u1 in sorted((o['u'] - o['b'] / 2 - .2, o['u'] + o['b'] / 2 + .2) for o in O if o.get('tuer') and o['z'] < z0 + hs) + [(L, L)]:
                if u0 - x > .05:
                    platte(st, [ort(x, z0, -.03), ort(u0, z0, -.03), ort(u0, z0 + hs, -.03), ort(x, z0 + hs, -.03)], (*m, 0), fs, dichte=1); platte('holz' if st == 'holz' else 'stein', [ort(x, z0 + hs, -.06), ort(u0, z0 + hs, -.06), ort(u0, z0 + hs + .07, -.06), ort(x, z0 + hs + .07, -.06)], (*m, 0), tuple(c * .8 for c in fs)); platte(st, [ort(x, z0 + hs + .07, -.06), ort(u0, z0 + hs + .07, -.06), ort(u0, z0 + hs + .07, 0), ort(x, z0 + hs + .07, 0)], (0, 0, 1), fs)
                    if st == 'holz':
                        n = max(1, round((u0 - x) / .95)); k = (u0 - x) / n
                        for j in range(n): platte('holz', [ort(x + j * k + .12, z0 + .2, -.045), ort(x + (j + 1) * k - .12, z0 + .2, -.045), ort(x + (j + 1) * k - .12, z0 + hs - .12, -.045), ort(x + j * k + .12, z0 + hs - .12, -.045)], (*m, 0), tuple(c * .78 for c in fs))
                x = u1
    if gesims: g = gesims; H.leiste([(*x, z1) for x in e], [(0, -g), (g * .2, -g * .95), (g * .28, -g * .6), (g * .7, -g * .3), (g * .85, -.02), (g * .85, 0), (0, 0)], 'stuck', CREME, zu=True)

ring4 = lambda r: [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
fe = lambda z, h, b=1.3, **k: dict(z=z, b=b, h=h, art='rund', glas='scheibe', tiefe=.3, **k)
bogen = lambda z, b, h, tiefe=.02, **k: dict(z=z, b=b, h=h, art='rund', tuer=True, tiefe=tiefe, **k)
tuer = lambda z, b, h, tiefe=.02, **k: dict(z=z, b=b, h=h, tuer=True, tiefe=tiefe, **k)

def kassetten(ring, z, na, nb, farbe=CREME, balken=CREME, h=.22, b=.16, stoff='stuck'):
    a0, b0, a1, b1 = ring; H.decke(ring4(ring), z, 'stuck', farbe)
    for i in range(1, na): x = a0 + (a1 - a0) * i / na; H.quader(x - b, b0, z - h, x + b, b1, z - .002, stoff, balken, unten=True)
    for i in range(1, nb): y = b0 + (b1 - b0) * i / nb; H.quader(a0, y - b, z - h + .012, a1, y + b, z - .004, stoff, balken, unten=True)

def ampel(a, b, zd, z, kraft=90, r=.19):
    """Milchglaskugel an einer Stange"""
    H.dreh(a, b, z, [(.012, r), (.012, zd - z)], 'metall', (.62, .48, .26), 6, dichte=.1); H.dreh(a, b, z, [(r * .3, r * .84), (r * .55, r * .84), (r * .6, r * 1.05), (.02, r * 1.25)], 'gold', GOLD, 12, dichte=.1); H.dreh(a, b, z, [(r * math.cos(x), r * math.sin(x)) for x in np.linspace(-1.571, 1.2, 10)], 'lampe', (1, 1, 1), 20, dichte=.1); H.lampe((a, b, z - r - .12), kraft, r=r)

def stuhl(a, b, w, farbe=EICHE):
    """Stuhl, Blick nach +b bei w=0"""
    k = dict(um=(a, b), dreh=w); q = lambda *x, f=farbe: H.quader(a + x[0], b + x[1], z + x[2], a + x[3], b + x[4], z + x[5], 'holz', f, dichte=.3, **k); z = stuhl.z
    q(-.21, -.2, .43, .21, .22, .47); [q(x - .02, y - .02, 0, x + .02, y + .02, .43 if y > 0 else .95) for x in (-.19, .19) for y in (-.19, .2)]; q(-.19, -.205, .72, .19, -.18, .93); q(-.19, -.2, .55, .19, -.185, .60)

def tisch(a0, b0, a1, b1, z, h=.78, farbe=EICHE, platte_=None):
    H.quader(a0, b0, z + h - .06, a1, b1, z + h, 'holz', platte_ or farbe, unten=True); H.quader(a0 + .1, b0 + .1, z + h - .18, a1 - .1, b1 - .1, z + h - .06, 'holz', farbe); H.klotz(a0, b0, a1, b1, z, z + h)
    [H.quader(x - .05, y - .05, z, x + .05, y + .05, z + h - .1, 'holz', farbe) for x in (a0 + .16, a1 - .16) for y in (b0 + .16, b1 - .16)]

def lampenschirm(a, b, z, kraft=14):
    H.dreh(a, b, z, [(.10, 0), (.10, .02), (.02, .05), (.015, .36)], 'gold', GOLD, 10, dichte=.2); H.dreh(a, b, z, [(.17, .30), (.10, .42), (.03, .46)], 'stuck', (.16, .42, .28), 14, dichte=.2); H.dreh(a, b, z, [(.03, .455), (.10, .415), (.165, .30)], 'lampe', (1, .95, .8), 14, dichte=.1); H.lampe((a, b, z + .27), kraft, r=.05)

def regal(a, b, n, w, z, h=2.8, t=.34, farbe=DUNKEL):
    """Bücherregal an der Wand: Mitte (a,b) an der Wand, n = Richtung in den Raum"""
    n = np.array(n, float); s = np.array([-n[1], n[0]]); p = np.array([a, b]); o = lambda x, y, z_: (*(p + s * x + n * y), z_); u = H.r.uniform(0, 1.4)
    e = [o(-w / 2, t - .05, z + .32), o(w / 2, t - .05, z + .32), o(w / 2, t - .05, z + h), o(-w / 2, t - .05, z + h)]; platte('buecher', e, (*n, 0), (1, 1, 1), [(u, .02), (u + w, .02), (u + w, h - .30), (u, h - .30)], 1)
    k = lambda x0, y0, z0, x1, y1, z1, f=farbe: H.quader(*(p + s * x0 + n * y0), z0, *(p + s * x1 + n * y1), z1, 'holz', f, unten=True)
    k(-w / 2 - .07, 0, z, -w / 2, t, z + h); k(w / 2, 0, z, w / 2 + .07, t, z + h); k(-w / 2, 0, z, w / 2, t + .03, z + .32, tuple(c * 1.15 for c in farbe)); k(-w / 2 - .12, 0, z + h, w / 2 + .12, t + .07, z + h + .14)
    q0, q1 = p - s * (w / 2 + .1), p + s * (w / 2 + .1) + n * t; H.klotz(min(q0[0], q1[0]), min(q0[1], q1[1]), max(q0[0], q1[0]), max(q0[1], q1[1]), z, z + h)


def bankreihe(a0, a1, b, z, farbe=EICHE, tief=.95, hinten=False):
    """Pult und Sitzbank, Blick nach -b"""
    H.quader(a0, b + .03, z, a1, b + .07, z + .74, 'holz', tuple(c * .8 for c in farbe)); H.quader(a0 - .02, b, z + .74, a1 + .02, b + .36, z + .785, 'holz', farbe, unten=True); H.quader(a0, b + .56, z + .41, a1, b + .87, z + .455, 'holz', DUNKEL, unten=True)
    n = max(1, round((a1 - a0) / 2.)); [H.quader(x - .025, b + .1, z, x + .025, b + .86, z + .41, 'holz', DUNKEL) for x in np.linspace(a0 + .03, a1 - .03, n + 1)]
    if hinten: H.quader(a0, b + tief + .03, z, a1, b + tief + .07, z + .85, 'holz', tuple(c * .8 for c in farbe))

def plattenboden(a0, b0, a1, b1, z, g=.72, farben=((.93, .90, .84), (.86, .84, .82), (.95, .90, .80), (.82, .80, .78)), stoff='marmor', fuge=(.52, .48, .42), kol=True):
    """Geschliffene Steinplatten mit feinen Fugen"""
    na, nb = max(1, round((a1 - a0) / g)), max(1, round((b1 - b0) / g)); da, db = (a1 - a0) / na, (b1 - b0) / nb; H.boden(ring4((a0, b0, a1, b1)), z - .004, 'stuck', fuge, kol=False); e = .004; P, F, U = [], [], []; C = []
    for i in range(na):
        for j in range(nb): k = len(P); x, y = a0 + i * da, b0 + j * db; P += [(x + e, y + e, z), (x + da - e, y + e, z), (x + da - e, y + db - e, z), (x + e, y + db - e, z)]; F.append([k, k + 1, k + 2, k + 3]); u = H.r.uniform(0, 2, 2); U.append([(u[0], u[1]), (u[0] + da, u[1]), (u[0] + da, u[1] + db), (u[0], u[1] + db)]); C.append(farben[(i + j * 2 + int(H.r.integers(0, 2))) % len(farben)])
    H.netz(stoff, P, F, C, U)
    if kol: q = [(a0, b0, z), (a1, b0, z), (a1, b1, z), (a0, b1, z)]; H.kol += [np.array([q[0], q[1], q[2]]), np.array([q[0], q[2], q[3]])]

BILDER = dict(dorf=(0, 1), rektor=(1, 1), blumen=(2, 1), dame=(3, 1), meer=(0, 0), uhr=(1, 0), wald=(2, 0), gasse=(3, 0))
def gemaelde(name, p, n, g=1.4, breite=.10):
    """Quadratisches Gemälde nach Namen, p = Mitte (a,b,z), n = Blick in den Raum, g = Kante"""
    i, j = BILDER[name]; H.bild('gemaelde', p, n, g, g, (i / 4 + .002, j / 2 + .003, i / 4 + .248, j / 2 + .497), breite=breite)
