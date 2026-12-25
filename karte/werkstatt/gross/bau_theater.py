# Stadttheater (1890): Foyer mit zwei Treppen, Saal mit Parkett und hufeisenförmigem Rang, Bühne mit halb offenem Vorhang und gemalter Landschaft.
# Raumfolge und Einrichtung frei erfunden, passend zur Entstehungszeit. Fenster, wo außen welche sind.
exec(open(HIER + '/hilfen.py', encoding='utf8').read())
T = H.ort['tueren'][0]; Z = T['z']; ZH, Z1, Z2 = 5.0, 5.4, 11.0; ZS = Z + 1.0; WE, RO, SA = (.97, .94, .86), (.62, .24, .20), (.52, .11, .12); HO, WG = (.42, .25, .16), (.95, .92, .84)
H.umriss([(-10.6, 1.7), (-5.15, 1.7), (-5.15, .25), (5.15, .25), (5.15, 1.7), (10.6, 1.7), (10.6, 23.4), (12.2, 23.4), (8.2, 27.5), (8.2, 38.8), (-9.2, 38.8), (-9.2, 27.6), (-12.2, 23.4), (-10.6, 23.4)], Z - .3, 11.5)
rf = lambda: dict(z=Z + .35, b=1.3, h=2.6, art='rund', glas='scheibe', tiefe=.5); of = lambda b=1.25: dict(z=Z1 + 1.0, b=b, h=2.6, glas='scheibe', tiefe=.4)
def gehaenge(a, b, n, z, w=1.9, h=3.1, f=SA):
    """Vorhangschals links und rechts eines Fensters mit Schabracke"""
    n = np.array(n, float); s = np.array([-n[1], n[0]]); p = np.array([a, b])
    for v in (-1, 1):
        for i in range(4): q = p + s * v * (w / 2 - i * .11) + n * .09; H.dreh(*q, z, [(.075, 0), (.05, h * .35), (.065, h)], 'stoff', f if i % 2 else tuple(c * .85 for c in f), 7, dichte=.3)
    c0, c1 = p - s * (w / 2 + .1), p + s * (w / 2 + .1) + n * .2; H.quader(min(c0[0], c1[0]), min(c0[1], c1[1]), z + h - .1, max(c0[0], c1[0]), max(c0[1], c1[1]), z + h + .28, 'stoff', f, unten=True); H.quader(min(c0[0], c1[0]), min(c0[1], c1[1]), z + h + .28, max(c0[0], c1[0]), max(c0[1], c1[1]), z + h + .34, 'gold', GOLD, unten=True)

# ---------- Foyer unten und oben
H.gruppe('foyer', [(-10.8, -1, Z - 1, 10.8, 9.6, 11.6)], ['saal', 'buehne'], px=4096, tag=1.7); V, R = (-4.9, .4, 4.9, 1.65), (-10.3, 1.95, 10.3, 9.35)
waende(V, Z, ZH, OCKER, [('v', a, tuer(Z, T['breite'], T['hoehe'], .3)) for a in (-3.2, 0, 3.2)] + [('h', 0, tuer(Z, 8.6, 2.95, .3))], 'kalk'); [H.quader(a + s_ * .39 - .37, .14, Z, a + s_ * .39 + .37, .22, Z + 2.19, 'tuerholz', (.42, .28, .19)) or H.kasten_kol((a - .8, .3), (a + .8, .3), Z, Z + 2.2) for a in (-3.2, 3.2) for s_ in (-1, 1)]
for a in (-3.2, 3.2): H.boden([(a - T['breite'] / 2, .12), (a + T['breite'] / 2, .12), (a + T['breite'] / 2, .44), (a - T['breite'] / 2, .44)], Z + .004, 'stein', STEIN); H.quader(a - .04, .22, Z, a + .04, .24, Z + 2.19, 'tuerholz', (.36, .24, .16))   # Schwelle und Schlagleiste der festen Seitentüren
waende(R, Z, ZH, OCKER, [('v', 0, tuer(Z, 8.6, 2.95)), ('v', -8.9, rf()), ('v', 8.6, rf()), ('r', 4.2, rf()), ('r', 7.0, rf()), ('h', 0, tuer(Z, 2.4, 2.7, .45))], 'kalk', (1.2, HO, 'holz'), .3)
plattenboden(R[0], R[1], R[2], R[3], Z, .72, ((.93, .88, .80), (.66, .36, .30))); H.boden(ring4((V[0], V[1], V[2], R[1])), Z + .001, 'marmor', (.93, .88, .80)); H.boden([(-1.2, 9.35), (1.2, 9.35), (1.2, 9.8), (-1.2, 9.8)], Z + .002, 'marmor', (.93, .88, .80))
LO = [[(3.4, 7.6), (8.9, 7.6), (8.9, 9.35), (3.4, 9.35)], [(-8.9, 7.6), (-3.4, 7.6), (-3.4, 9.35), (-8.9, 9.35)]]; H.decke(ring4(R), ZH, 'stuck', WE, LO); H.decke(ring4(V), ZH, 'stuck', WE)
waende(V, Z1, Z2, RO, [('v', a, of(1.3)) for a in (-3.2, 0, 3.2)] + [('h', 0, tuer(Z1, 8.6, 4.3, .3))], 'tapete'); waende(R, Z1, Z2, RO, [('v', 0, tuer(Z1, 8.6, 4.3)), ('v', -8.9, of()), ('v', 8.6, of()), ('l', 4.9, of()), ('r', 4.2, of()), ('r', 7.0, of())] + [('h', s_ * 9.4, tuer(Z1, 1.1, 2.4, .45)) for s_ in (-1, 1)], 'tapete', (.95, WE, 'stuck'), .5)
H.boden(ring4(R), Z1, 'parkett', (1., .86, .66), LO); H.boden(ring4((V[0], V[1], V[2], R[1])), Z1 + .001, 'parkett', (1., .86, .66)); [H.boden([(s_ * 9.4 - .55, 9.35), (s_ * 9.4 + .55, 9.35), (s_ * 9.4 + .55, 9.8), (s_ * 9.4 - .55, 9.8)], Z1 + .002, 'parkett', (1., .86, .66)) for s_ in (-1, 1)]; kassetten(R, Z2, 6, 2, (.90, .92, .88), WE, .2, .13); H.decke(ring4(V), Z2, 'stuck', WE)
for s_ in (-1, 1):   # zwei Treppen, die nach außen steigen
    H.treppe((s_ * 2.3, 8.5), (s_, 0), 1.6, Z, Z1, .3, 22, 'marmor', (.93, .89, .82), laeufer=SA); H.gelaender([(s_ * 2.35, 7.68, Z + .1), (s_ * 8.9, 7.68, Z1)], .95, 'holz', HO, WG, .19); H.gelaender([(s_ * 8.9, 7.55, Z1), (s_ * 3.35, 7.55, Z1)], .95, 'holz', HO, WG, .19); H.gelaender([(s_ * 3.35, 7.55, Z1), (s_ * 3.35, 9.3, Z1)], .95, 'holz', HO, WG, .19)
    x0, x1 = sorted((s_ * 3.4, s_ * 8.9)); platte('kalk', [(x0, 9.35, ZH - .01), (x1, 9.35, ZH - .01), (x1, 9.35, Z1), (x0, 9.35, Z1)], (0, -1, 0), OCKER); H.quader(x0, 7.5, ZH, x1, 7.6, Z1 - .003, 'stuck', WE); H.quader(min(s_ * 3.3, s_ * 3.4), 7.5, ZH, max(s_ * 3.3, s_ * 3.4), 9.35, Z1 - .003, 'stuck', WE); H.quader(min(s_ * 8.9, s_ * 8.95), 7.5, ZH, max(s_ * 8.9, s_ * 8.95), 9.35, Z1 - .003, 'stuck', WE)
    H.saeule(s_ * 4.7, 4.6, Z, ZH, .2, 'korinthisch', 'marmor', (.70, .40, .33), GOLD); ampel(s_ * 7.2, 4.6, ZH, Z + 2.6, 60, .18)
    gehaenge(s_ * 3.2, .4, (0, 1), Z1 + .6, 1.8, 3.2); gehaenge(-8.9 if s_ < 0 else 8.6, 1.95, (0, 1), Z1 + .6, 1.8, 3.2)
# Kasse links, Garderobe rechts
H.quader(-10.2, 3.0, Z, -8.6, 5.6, Z + 1.05, 'holz', HO, kol=True); H.quader(-10.2, 2.95, Z + 1.05, -8.5, 5.65, Z + 1.1, 'marmor', WE, unten=True); H.quader(-8.72, 3.0, Z + 2.2, -8.6, 5.6, Z + 2.6, 'holz', HO, unten=True); [H.quader(-8.72, b, Z + 1.1, -8.62, b + .1, Z + 2.2, 'holz', HO) for b in (3.0, 4.25, 5.5)]; lampenschirm(-9.4, 3.6, Z + 1.1)
H.bild('s_wolken', (-10.25, 4.3, Z + 2.3), (1, 0), 2.2, .97, (.0, .02, 1, .98))
H.leuchter(0, 4.9, ZH, Z + 2.75, .9, 10, 210); H.leuchter(0, 4.9, Z2 - .1, Z1 + 3.0, 1.2, 12, 330); [H.leuchter(s_ * 6.9, 4.7, Z2 - .1, Z1 + 3.0, .7, 8, 180) for s_ in (-1, 1)]
def polsterbank(a0, b0, a1, b1, z): H.quader(a0, b0, z + .16, a1, b1, z + .46, 'stoff', SA, unten=True, fase=.05, kol=True); [H.dreh(a, b, z, [(.03, 0), (.045, .16)], 'gold', GOLD, 8) for a in (a0 + .1, a1 - .1) for b in (b0 + .1, b1 - .1)]
polsterbank(-1.3, 5.6, 1.3, 6.3, Z1); polsterbank(-7.6, 2.1, -5.4, 2.7, Z1); gemaelde('meer', (-10.3, 7.4, Z1 + 2.6), (1, 0), 1.5); gemaelde('dame', (0, 9.35, Z1 + 2.7), (0, -1), 1.7, .14); [H.wandleuchte((s_ * 1.7, 9.35, z + 2.4), (0, -1), 40) for s_ in (-1, 1) for z in (Z, Z1)]; H.fuelllicht((0, 5, Z + 2.8), 90, r=1.); H.fuelllicht((0, 5, Z1 + 3.5), 80, r=1.); H.haustuer(0, 2, 'tuerholz', (.42, .28, .19), 3)

# ---------- Saal
H.gruppe('saal', [(-11, 9.6, Z - 1, 11, 25.4, 12)], ['foyer', 'buehne'], px=4096, tag=1.6); R = (-10.1, 9.8, 10.1, 25.0); PB, PH = 10.4, 6.3; GR = (.88, .84, .72)
sf = [('r', b, of()) for b in (12.2, 15.1, 17.9, 20.8)] + [('l', b, of()) for b in (11.1, 14.1, 17.2, 21.7)]
waende(R, Z, Z2, SA, [('v', 0, tuer(Z, 2.4, 2.7)), ('h', 0, dict(z=ZS, b=PB, h=PH, tuer=True, tiefe=.9, rahmen=False, laibstoff='stuck', laib=WE))] + sf + [('v', s_ * 9.4, tuer(Z1, 1.1, 2.4)) for s_ in (-1, 1)], 'tapete', (1.15, WE, 'stuck'), .55)
[gehaenge(R[2] if w == 'r' else R[0], b, (-1, 0) if w == 'r' else (1, 0), Z1 + .6, 1.8, 3.2) for w, b, _ in sf]; H.boden(ring4(R), Z, 'parkett', (.95, .78, .58))
# Decke mit gemaltem Himmel
H.decke(ring4(R), Z2, 'stuck', (.93, .90, .82)); FH = 5.0; FM = 17.0
for s_ in (-1, 1): platte('s_wolken', [(-5.6, FM, Z2 - .02), (5.6, FM, Z2 - .02), (5.6, FM + s_ * FH, Z2 - .02), (-5.6, FM + s_ * FH, Z2 - .02)], (0, 0, -1), (1, 1, 1), [(0, .04), (1, .04), (1, .96), (0, .96)])
H.leiste([(-5.6, FM - FH, Z2 - .01), (5.6, FM - FH, Z2 - .01), (5.6, FM + FH, Z2 - .01), (-5.6, FM + FH, Z2 - .01)], [(-.16, 0), (-.12, -.12), (.12, -.12), (.16, 0)], 'gold', GOLD, zu=True); H.dreh(0, FM, Z2 - .02, [(0, -.16), (.5, -.18), (.95, -.08), (1.15, -.14), (1.3, 0)], 'gold', GOLD, 32); H.leuchter(0, FM, Z2 - .1, Z2 - 2.5, 1.7, 18, 900); H.leuchter(0, FM, Z2 - .1, Z2 - 1.9, .95, 10, 300)
# Rang als Hufeisen
RR, RM = 6.3, 18.6; bg = [(RR * math.cos(w), RM + RR * math.sin(w)) for w in np.linspace(0, -math.pi, 25)]; U = [(RR, 24.99)] + bg + [(-RR, 24.99)]
RP = [(R[0], 24.99), (R[0], R[1]), (R[2], R[1]), (R[2], 24.99)] + U; H.boden(RP, Z1, 'dielen', (.80, .60, .42)); H.decke(RP, ZH - .02, 'stuck', WE)
PR = [(-.06, 1.0), (-.14, .94), (-.10, .84), (-.10, .20), (-.20, .08), (-.24, -.10), (-.14, -.40), (.0, -.42), (.0, 1.0)]; H.leiste([(*p, Z1) for p in U], PR, 'stuck', WE); H.leiste([(*p, Z1 + 1.0) for p in U], [(-.17, 0), (.06, 0), (.06, .08), (-.17, .08)], 'stoff', SA); [H.leiste([(*p, Z1 + z) for p in U], [(-.13 - t, 0), (-.09, 0), (-.09, .05), (-.13 - t, .05)], 'gold', GOLD) for z, t in ((.80, .0), (.22, .0), (-.06, .10))]; [H.kasten_kol(p, q, Z1, Z1 + 1.05) for p, q in zip(U, U[1:])]
for i in range(1, len(bg), 2): p, q = np.array(bg[i - 1]), np.array(bg[i]); m = (p + q) / 2; n = np.array([0, RM]) - m; n /= np.hypot(*n); H.dreh(*(m + n * .11), Z1 + .52, [(0, -.17), (.09, -.12), (.12, 0), (.09, .12), (0, .17)], 'gold', GOLD, 8, dichte=.3)
for y in (19.9, 21.6, 23.3): [H.dreh(s_ * (RR - .11), y, Z1 + .52, [(0, -.17), (.09, -.12), (.12, 0), (.09, .12), (0, .17)], 'gold', GOLD, 8, dichte=.3) for s_ in (-1, 1)]
SR = 6.75; ST = [(SR * math.cos(w), RM + SR * math.sin(w)) for w in np.array([-15, -42, -68, -112, -138, -165]) * math.pi / 180] + [(s_ * SR, y) for s_ in (-1, 1) for y in (21.6,)]; [H.saeule(*p, Z, ZH - .02, .11, 'korinthisch', 'marmor', WG, GOLD, n=12) for p in ST]
for i, w in enumerate(np.array([-10, -35, -60, -120, -145, -170]) * math.pi / 180): p = np.array([math.cos(w), math.sin(w)]) * (RR - .24) + (0, RM); H.wandleuchte((*p, Z1 + .35), (-math.cos(w), -math.sin(w)), 28)
def sessel(a, b, w, z, f=SA):
    k = dict(um=(a, b), dreh=w); q = lambda x0, y0, z0, x1, y1, z1, st, fa, **o: H.quader(a + x0, b + y0, z + z0, a + x1, b + y1, z + z1, st, fa, dichte=.3, **k, **o); q(-.25, -.2, .36, .25, .26, .47, 'stoff', f, unten=True); q(-.25, -.28, .36, .25, -.2, .98, 'stoff', f); q(-.27, -.29, .98, .27, -.19, 1.03, 'holz', HO); [q(x - .02, -.26, 0, x + .02, .24, .62, 'holz', HO) for x in (-.27, .27)]
for j, b in enumerate(np.arange(12.9, 22.3, .98)):
    m = 7 if 1 < j else 5
    for s_ in (-1, 1): [sessel(s_ * (.98 + i * .56), b, 0, Z) for i in range(m)]; x = sorted((s_ * .70, s_ * (.98 + m * .56 - .28))); H.klotz(x[0], b - .3, x[1], b + .27, Z, Z + 1.0)
for s_ in (-1, 1): [sessel(s_ * 7.05, y, s_ * math.pi / 2, Z1) for y in np.arange(19.3, 23.9, .66)]; H.klotz(*((6.75, 19.0, 7.4, 23.7) if s_ > 0 else (-7.4, 19.0, -6.75, 23.7)), Z1, Z1 + 1)
for w in np.arange(-165, -14, 6.1) * math.pi / 180: p = np.array([math.cos(w), math.sin(w)]) * (RR + .75) + (0, RM); sessel(*p, w + math.pi / 2, Z1)
# Bühnenrahmen, Rampe, Stufen
zo = ZS + PH
for s_ in (-1, 1): H.quader(min(s_ * 5.2, s_ * 5.75), 24.82, Z, max(s_ * 5.2, s_ * 5.75), 25.0, zo + .55, 'stuck', WE); [H.quader(min(s_ * u, s_ * v), 24.76, ZS, max(s_ * u, s_ * v), 24.82, zo + (.06 if u < 5.3 else .52), 'gold', GOLD) for u, v in ((5.2, 5.28), (5.66, 5.75))]
H.quader(-5.75, 24.82, zo, 5.75, 25.0, zo + .55, 'stuck', WE, unten=True); H.quader(-5.28, 24.76, zo, 5.28, 24.82, zo + .08, 'gold', GOLD, unten=True); H.quader(-5.75, 24.76, zo + .46, 5.75, 24.82, zo + .55, 'gold', GOLD, unten=True); H.dreh(0, 24.8, zo + .30, [(0, -.42), (.30, -.34), (.42, 0), (.30, .34), (0, .42)], 'gold', GOLD, 16)
H.boden([(-PB / 2, 25.0), (PB / 2, 25.0), (PB / 2, 25.9), (-PB / 2, 25.9)], ZS, 'dielen', (.70, .50, .34)); H.quader(-PB / 2, 24.9, ZS - .08, PB / 2, 25.02, ZS + .02, 'holz', HO, unten=True); H.treppe((4.45, 23.2), (0, 1), 1.2, Z, ZS, .3, 6, 'holz', HO, laeufer=SA); [H.dreh(a, 25.25, ZS, [(.09, 0), (.09, .10), (0, .13)], 'metall', EISEN, 8) for a in np.linspace(-4.6, 3.2, 9)]
[H.wandleuchte((s_ * 7.6, 25.0, Z1 + 2.6), (0, -1), 45) for s_ in (-1, 1)]; [ampel(s_ * 8.4, y, ZH - .02, Z + 2.6, 40, .14) for s_ in (-1, 1) for y in (12.5, 18.5)]; [H.fuelllicht((0, y, Z + 5.5), 230, (1., .86, .66), 1.4) for y in (14.5, 20.5)]; [H.fuelllicht((s_ * 8.4, 17, Z + 2.6), 45, (1., .86, .66)) for s_ in (-1, 1)]; H.fuelllicht((0, 10.9, Z + 2.6), 40, (1., .86, .66))

# ---------- Bühne
H.gruppe('buehne', [(-9.8, 25.4, Z - 1, 9, 39, 12)], ['saal', 'foyer'], px=2048, tag=1.7); B = (-8.8, 25.9, 7.9, 38.4); waende(B, ZS, Z2, (.42, .36, .32), [('v', 0, dict(z=ZS, b=PB, h=PH, tuer=True, tiefe=.01, rahmen=False))], 'kalk'); H.boden(ring4(B), ZS, 'dielen', (.70, .50, .34)); H.decke(ring4(B), Z2, 'holz', (.26, .19, .15))
KW, KH = 13.6, 6.72; platte('s_kulisse', [(-KW / 2 - .3, 35.2, ZS), (KW / 2 - .3, 35.2, ZS), (KW / 2 - .3, 35.2, ZS + KH), (-KW / 2 - .3, 35.2, ZS + KH)], (0, -1, 0), (1, 1, 1), [(0, 0), (1, 0), (1, 1), (0, 1)], 1); H.kasten_kol((-7.1, 35.2), (6.5, 35.2), ZS, ZS + 3)
def stoffbahn(a0, a1, b, z0, z1, u0, u1, v0=0., v1=1., n=10, tief=.10, farbe=(1, 1, 1)):
    """Vorhang mit echten Falten, das Bild läuft mit"""
    X = np.linspace(a0, a1, n * 2 + 1)
    for i in range(n * 2): y0, y1 = (b + tief * (i % 2), b + tief * ((i + 1) % 2)); w0, w1 = u0 + (u1 - u0) * i / n / 2, u0 + (u1 - u0) * (i + 1) / n / 2; [platte('s_vorhang', [(X[i], y0 + .012 * r, z0), (X[i + 1], y1 + .012 * r, z0), (X[i + 1], y1 + .012 * r, z1), (X[i], y0 + .012 * r, z1)], (0, r, 0), farbe, [(w0, v0), (w1, v0), (w1, v1), (w0, v1)], 1) for r in (-1, 1)]
stoffbahn(-5.6, -3.5, 26.1, ZS + .02, ZS + PH + .4, 0, .42, .0, .82); stoffbahn(3.5, 5.6, 26.1, ZS + .02, ZS + PH + .4, .58, 1, .0, .82); [stoffbahn(-5.6 + i * 3.7333, -5.6 + (i + 1) * 3.7333, 26.0, ZS + PH - 1.05, ZS + PH + .4, .04 + .0, .965, .79, 1., 6, .05) for i in range(3)]; H.kasten_kol((-5.6, 26.15), (-3.6, 26.15), ZS, ZS + 3); H.kasten_kol((3.6, 26.15), (5.6, 26.15), ZS, ZS + 3)
for y in (29.0, 32.0):   # dunkle Seitenschals und Sofitten
    for s_ in (-1, 1): x = -.3 + s_ * 6.4; [H.dreh(x + (i - 3) * .24, y, ZS, [(.14, 0), (.10, 2.5), (.13, 7.6)], 'stoff', (.24, .09, .09) if i % 2 else (.30, .11, .11), 7, dichte=.3) for i in range(7)]; H.klotz(x - .85, y - .15, x + .85, y + .15, ZS, ZS + 3)
    H.quader(-7.8, y - .04, ZS + 5.9, 7.2, y + .04, Z2 - .3, 'stoff', (.27, .10, .10), unten=True)
def baum(a, b, z, h=2.9, f=(.42, .47, .24)):
    """Kulissenbaum aus Pappe"""
    platte('holz', [(a - .16, b, z), (a + .16, b, z), (a + .10, b, z + h * .55), (a - .10, b, z + h * .55)], (0, -1, 0), (.46, .32, .22))
    for i, (x, y, r) in enumerate(((0, .72, .85), (-.5, .58, .55), (.52, .62, .55))): platte('kalk', [(a + x + r * math.cos(w) * (1 + .1 * math.sin(w * 6)), b - .02 * i - .02, z + h * y + r * math.sin(w) * (1 + .1 * math.sin(w * 6))) for w in np.linspace(0, 2 * math.pi, 25)[:-1]], (0, -1, 0), tuple(c * (1 - .12 * i) for c in f))
    H.quader(a - .5, b + .02, z, a + .5, b + .3, z + .05, 'holz', HO)
baum(-4.4, 33.3, ZS, 3.6); baum(4.1, 33.6, ZS, 3.9, (.50, .42, .20)); baum(-3.3, 34.3, ZS, 2.8, (.52, .46, .22)); tisch(-.9, 31.0, .3, 31.8, ZS, .76, EICHE); stuhl.z = ZS; stuhl(-1.3, 31.4, -math.pi / 2, EICHE); stuhl(.75, 31.4, math.pi / 2, EICHE)
[H.dreh(a, 28.0, Z2 - 2.2, [(.10, 0), (.14, .2), (.06, .3), (.01, .32), (.01, 2.2)], 'metall', EISEN, 8) for a in np.linspace(-4.4, 3.8, 5)]; [H.lampe((a, 28.2, Z2 - 2.4), 130) for a in (-3.5, -.3, 2.9)]; [H.lampe((a, 33.0, ZS + 5.6), 110) for a in (-3.2, 2.6)]; [H.fuelllicht((a, 30.4, ZS + 5.0), 200, (1., .9, .74), 1.) for a in (-2.6, 2.)]; H.fuelllicht((-.3, 33.4, ZS + 5.2), 150, (1., .9, .74), 1.); H.fuelllicht((0, 27, ZS + 4), 60, (1., .9, .74))
W1 = [(0, -6.2, 0), (0, 1.0, Z), (0, 5.4, Z), (0, 9.0, Z), (0, 11.6, Z), (0, 22.8, Z), (4.45, 22.8, Z), (4.45, 25.2, ZS), (2.9, 25.6, ZS), (2.6, 28.0, ZS), (-3.0, 30.0, ZS)]
W2 = [(0, 6.6, Z), (2.0, 6.9, Z), (2.05, 8.5, Z), (9.1, 8.5, Z1), (9.4, 8.7, Z1), (9.4, 10.6, Z1), (8.7, 16.5, Z1), (8.7, 23.6, Z1), (8.7, 16.5, Z1), (9.0, 11.0, Z1), (-9.0, 11.0, Z1), (-9.4, 9.4, Z1), (-9.4, 7.0, Z1), (0, 4.0, Z1), (0, 1.2, Z1), (0, 4.0, Z1), (9.5, 6.9, Z1), (9.6, 8.5, Z1), (9.0, 8.5, Z1), (2.05, 8.5, Z), (2.0, 6.9, Z), (0, 5.4, Z), (0, .9, Z)]
H.weg(*(W1 + W1[2:-1][::-1] + W2))
H.kamera('foyer', (-7.6, 2.5, Z + 1.65), (4, 8.6, Z + 2.2), 86); H.kamera('foyeroben', (-9.4, 6.4, Z1 + 1.65), (5, 3.2, Z1 + 2.3), 86); H.kamera('saal', (0, 11.6, Z + 1.65), (0, 25, Z + 4.4), 86); H.kamera('rang', (8.0, 13.6, Z1 + 1.65), (-2.4, 25, Z1 + .6), 86); H.kamera('buehne', (-1.0, 32.2, ZS + 1.65), (.6, 14, ZS + 3.6), 84)
