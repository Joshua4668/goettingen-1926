# Auditorium: Treppenhalle, Wandelhalle, großer Hörsaal, Sammlung, Lesesaal mit Galerie, Fakultätszimmer, heller Hörsaal.
# Frei erfunden im Rundbogenstil des Hauses. Fenster stehen, wo außen welche sind, die Brüstungen innen etwas höher.
T = H.ort['tueren']; Z = T[0]['z']; Z1, ZP, ZG = 5.9, Z + 17 * (5.9 - Z) / 27, 10.9   # Erdgeschoss, Podest, Obergeschoss, Galerie


exec(open(HIER + '/hilfen.py', encoding='utf8').read())
KARTE = [(.045, .515, .47, .965), (.53, .515, .955, .965), (.045, .035, .47, .485), (.53, .035, .955, .485)]   # Mohn, Europa, Ammoniten, Planeten
def lehrtafel(i, a, b, n, z, g=1.5): H.bild('lehrtafel', (a, b, z), n, g, g * 1.05, KARTE[i], None)


# ---------- Umriss und Durchgänge
H.umriss([(-28.4, -6.6), (-16.5, -6.6), (-16.5, 3.65), (-5.2, 3.65), (-5.2, .25), (5.2, .25), (5.2, 3.65), (16.5, 3.65), (16.5, -6.6), (28.4, -6.6), (28.4, 16.2), (16.5, 16.2), (16.5, 15.75), (4.95, 15.75), (4.95, 18), (-4.95, 18), (-4.95, 15.75), (-16.4, 15.75), (-16.4, 16.05), (-28.4, 16.05)], Z - .3, 15.6)
H.umriss([(-4.35, 15.7), (4.95, 15.7), (4.95, 26.6), (7.35, 26.6), (7.35, 45), (-7.35, 45), (-7.35, 26.6), (-4.35, 26.6)], Z - .3, 11.9)

# ================= 1. Treppenhalle
A, B0, B1, HO = 5.05, .75, 15.4, 11.9; R = (-A, B0, A, B1)
H.gruppe('halle', [(-5.4, -1, Z - 1, 5.4, 15.65, 13)], ['wandel', 'sammlung', 'lesesaal', 'fakultaet', 'hoersaal', 'saal'], px=4096, tag=1.15)
waende(R, Z, Z1 - .001, OCKER, [('v', t['a'], tuer(Z, t['breite'], t['hoehe'], .6)) for t in T] + [('v', t['a'], fe(Z + t['hoehe'] + .34, 1.0, 1.6)) for t in T] + [('l', 1.8, fe(Z + .95, 2.1, 1.1)), ('r', 1.8, fe(Z + .95, 2.1, 1.1)), ('r', 5.0, bogen(Z, 1.9, 3.1, .72)), ('l', 5.0, bogen(Z, 1.9, 3.1, .25)), ('h', 0, tuer(Z, 2.4, 2.25, .52))], sockel=(1.25, TON, 'kalk'))
waende(R, Z1, HO, OCKER, [('v', a, fe(Z1 + 1.1, 3.2, 1.4)) for a in (-2.95, 0, 2.95)] + [('l', 1.8, fe(Z1 + .95, 2.7)), ('r', 1.8, fe(Z1 + .95, 2.7)), ('r', 5.0, bogen(Z1, 1.9, 3.3, .72)), ('l', 5.0, bogen(Z1, 1.9, 3.3, .72))], sockel=None, gesims=.42)
H.boden(ring4(R), Z, 'fliesen'); kassetten(R, HO, 3, 5, (.84, .72, .50))
# blinde Tür links unten: geschlossene Flügel, davor die Schwelle
H.boden([(-A - .24, 4.05), (-A + .04, 4.05), (-A + .04, 5.95), (-A - .24, 5.95)], Z + .004, 'stein', STEIN)
for s_ in (-1, 1): H.quader(-A - .22, 5 + min(0, s_ * .94), Z, -A - .16, 5 + max(0, s_ * .94), Z + 2.2, 'tuerholz', (.42, .30, .22)); H.quader(-A - .17, 5 + s_ * .47 - .3, Z + .25, -A - .14, 5 + s_ * .47 + .3, Z + 1.0, 'tuerholz', (.34, .24, .17)); H.quader(-A - .17, 5 + s_ * .47 - .3, Z + 1.15, -A - .14, 5 + s_ * .47 + .3, Z + 2.0, 'tuerholz', (.34, .24, .17))
H.quader(-A - .23, 4.0, Z + 2.2, -A - .12, 6.0, Z + 2.32, 'tuerholz', (.34, .24, .17), unten=True); platte('tuerholz', [(-A - .2, 4, Z + 2.3), (-A - .2, 6, Z + 2.3), (-A - .2, 6, Z + 3.2), (-A - .2, 4, Z + 3.2)], (1, 0, 0), (.42, .30, .22)); H.kasten_kol((-A - .1, 4), (-A - .1, 6), Z, Z + 3.2)
# Galerie im Obergeschoss auf Säulen
G1 = 8.7; H.boden([(-A, B0), (A, B0), (A, G1), (-A, G1)], Z1, 'fliesen'); H.decke([(-A, B0), (A, B0), (A, G1), (-A, G1)], Z1 - .3, 'putz', CREME); H.quader(-A, G1 - .3, Z1 - .62, A, G1, Z1 - .003, 'stein', STEIN, unten=True); H.quader(-A, 3.45, Z1 - .62, A, 3.8, Z1 - .3, 'stein', STEIN, unten=True)
for x in (-1, 1): H.saeule(x * 1.5, 3.62, Z, Z1 - .62, .24, 'ionisch', 'marmor', (.90, .74, .60)); H.saeule(x * 1.8, G1 - .15, Z, Z1 - .62, .13, 'dorisch', 'metall', EISEN, n=14); H.saeule(x * 4.7, G1 - .15, Z, Z1 - .62, .13, 'dorisch', 'metall', EISEN, n=14)
# Treppe: ein breiter Lauf, vom Podest zwei zurück
TB = 6.6; TE = TB + 17 * .3; H.treppe((0, TB), (0, 1), 3.2, Z, ZP, .3, 17, 'stein', STEIN, unterseite=False, laeufer=(.52, .16, .14))
for s_ in (-1, 1): H.kol += [np.array([(s_ * 1.6, TB, Z), (s_ * 1.6, TE, Z), (s_ * 1.6, TE, ZP)])]
platte('stein', [(-1.6, TE, Z), (1.6, TE, Z), (1.6, TE, ZP), (-1.6, TE, ZP)], (0, 1, 0), STEIN); H.kasten_kol((-1.6, TE), (1.6, TE), Z, ZP)
H.boden([(-A, TE), (A, TE), (A, B1), (-A, B1)], ZP, 'fliesen'); H.decke([(-A, TE - .5), (A, TE - .5), (A, B1), (-A, B1)], ZP - .3, 'putz', CREME); [H.quader(min(x0, x1), TE - .5, ZP - .3, max(x0, x1), TE, ZP - .002, 'stein', STEIN, unten=False) for x0, x1 in ((-A, -1.6), (1.6, A))]
for s_ in (-1, 1):
    H.treppe((s_ * 3.2, TE), (0, -1), 2.4, ZP, Z1, .3, 10, 'stein', STEIN, laeufer=(.52, .16, .14))
    H.gelaender([(s_ * 1.5, TB + .15, Z + .05), (s_ * 1.5, TE - .1, ZP)], .95, 'stein', STEIN, STEIN); [H.gelaender([(s_ * x, TE - .1, ZP), (s_ * x, G1 + .15, Z1 - .05)], .95, 'stein', STEIN, STEIN) for x in (2.08, 4.32)]
    H.gelaender([(s_ * 4.45, TE + .02, ZP), (s_ * (A - .05), TE + .02, ZP)], .95, 'stein', STEIN, STEIN, pfosten=False); H.gelaender([(s_ * 4.45, G1 - .1, Z1), (s_ * (A - .05), G1 - .1, Z1)], .95, 'stein', STEIN, STEIN, pfosten=False)
H.gelaender([(-1.9, G1 - .1, Z1), (1.9, G1 - .1, Z1)], .95, 'stein', STEIN, STEIN)
H.bild('gemaelde', (0, B1, ZP + 3.4), (0, -1), 3.4, 3.4, (.0, .5, .25, 1), breite=.16); [H.wandleuchte((x, B1, ZP + 2.6), (0, -1), 60) for x in (-3.4, 3.4)]; H.bild('gemaelde', (0, B0, Z1 + 5.05), (0, 1), .9, .9, (.255, .01, .495, .49), None)
for x in (-1, 1): H.dreh(x * 3.9, B1 - .55, ZP, [(.26, 0), (.26, .1), (.2, .16), (.2, .95), (.26, 1.02), (.26, 1.1), (0, 1.1)], 'marmor', (.8, .74, .66), 16, .28); H.dreh(x * 3.9, B1 - .55, ZP + 1.1, [(.12, 0), (.07, .08), (.2, .3), (.25, .5), (.13, .72), (.17, .8)], 'stein', (.62, .36, .25), 16)
[H.fuelllicht((x, y, z), k) for x, y, z, k in ((-3.2, 5.6, 4.9, 110), (3.2, 5.6, 4.9, 110), (0, 2.2, 4.9, 90), (-3.2, 13, 3.5, 60), (3.2, 13, 3.5, 60), (0, 11, 9.5, 200))]; H.leuchter(0, 11.2, HO, 8.6, 1.25, 12, 650); ampel(0, 6.2, HO, Z1 + 3.3, 160, .24); [ampel(x, 6.4, Z1 - .3, Z + 3.1, 70) for x in (-3.3, 3.3)]; ampel(0, 2.1, Z1 - .3, Z + 3.3, 70); [H.wandleuchte((x, 13.6, Z + 1.8), (-np.sign(x), 0), 40) for x in (-A, A)]
for x in (-1, 1): H.quader(x * (A - .5), 6.9, Z + .44, x * (A - .06), 8.3, Z + .5, 'holz', EICHE, unten=True, kol=False); [H.quader(x * (A - .46), y - .04, Z, x * (A - .1), y + .04, Z + .44, 'holz', DUNKEL) for y in (7.1, 8.1)]; H.klotz(min(x * A, x * (A - .5)), 6.9, max(x * A, x * (A - .5)), 8.3, Z, Z + .5)
for i in range(3): H.haustuer(i, 2, 'tuerholz', (.38, .25, .17), 3)

# ================= 2. Wandelhalle
WA, WE, WB, WH = -4.2, 4.8, 15.92, 26.1; R = (WA, WB, WE, WH); K0 = Z + 2.65
H.gruppe('wandel', [(-4.6, 15.65, Z - 1, 5.2, 26.45, 6.5)], ['halle', 'hoersaal', 'sammlung'], px=2048, tag=1.25)
waende(R, Z, 5.7, OCKER, [('v', 0, tuer(Z, 2.4, 2.25)), ('l', 20.6, fe(Z + .95, 2.5, 1.2)), ('r', 20.6, fe(Z + .95, 2.5, 1.2)), ('h', -2.7, tuer(Z, 1.5, 2.4, .72)), ('h', 3.3, tuer(Z, 1.5, 2.4, .72))], sockel=(1.25, TON, 'kalk')); H.boden(ring4(R), Z, 'fliesen')
for r in ((-1.2, B1, 1.2, WB), (-3.45, WH, -1.95, 26.82), (2.55, WH, 4.05, 26.82)): H.boden(ring4(r), Z + .002, 'stein', STEIN)
xs, ys = np.linspace(WA, WE, 4), np.linspace(WB, WH, 4)
for i in range(3):
    for j in range(3): H.gewoelbe(xs[i], ys[j], xs[i + 1], ys[j + 1], K0, 1.5, 'kreuz', 'putz', (.95, .88, .72), 14)
for x in xs[1:3]:
    for y in ys[1:3]: H.saeule(x, y, Z, K0, .23, 'dorisch', 'marmor', (.90, .74, .60))
for x in xs[1:3]: [H.quader(x - .16, y - .16, K0 - .3, x + .16, y + .16, K0 - .02, 'marmor', (.90, .74, .60), unten=True) for y in (WB + .12, WH - .12)]
for x, y in ((.3, 17.6), (.3, 24.4), (-2.7, 21), (3.3, 21)): ampel(x, y, K0 + 1.45, Z + 2.9, 75)
H.quader(-.7, WH - .5, Z + .44, 1.3, WH - .08, Z + .5, 'holz', EICHE, unten=True); [H.quader(x - .04, WH - .46, Z, x + .04, WH - .1, Z + .44, 'holz', DUNKEL) for x in (-.5, 1.1)]; H.klotz(-.7, WH - .5, 1.3, WH, Z, Z + .5); lehrtafel(3, .3, WH, (0, -1), Z + 1.95, 1.35)

# ================= 3. Großer Hörsaal: zwölf ansteigende Reihen
SA, SB, SE, SH = 7.1, 26.82, 44.9, 11.4; R = (-SA, SB, SA, SE); r0, rt, rh, N = 32., .95, .30, 12
H.gruppe('hoersaal', [(-7.6, 26.45, Z - 1, 7.6, 46, 12.5)], ['wandel', 'halle'], px=4096)
of = [('l', b, fe(6.3, 3.3, 1.5)) for b in (33.8, 36.8, 39.8, 42.8)] + [('r', b, fe(6.3, 3.3, 1.5)) for b in (30.3, 34.6, 37.4, 40.2, 42.9)] + [('h', a, fe(6.3, 3.3, 1.5)) for a in (-5.1, -2.3, 2.4, 5.3)]
waende(R, Z, 5.8, GRUEN, [('v', -2.7, tuer(Z, 1.5, 2.4)), ('v', 3.3, tuer(Z, 1.5, 2.4))], sockel=(1.3, EICHE, 'holz')); waende(R, 5.8, SH, CREME, of, gesims=.45)
H.leiste([(-SA, SB, 5.8), (SA, SB, 5.8), (SA, SE, 5.8), (-SA, SE, 5.8)], [(0, -.08), (.05, -.08), (.05, .06), (0, .08)], 'stuck', STEIN, zu=True)
H.boden([(-SA, SB), (SA, SB), (SA, r0 + rt), (-SA, r0 + rt)], Z, 'dielen', (.85, .72, .58)); kassetten(R, SH, 4, 5, (.90, .84, .70), (.55, .38, .25), .3, .15, 'holz')
for i in range(1, N + 1):
    b, z = r0 + rt * i, Z + rh * i; e = b + rt if i < N else SE
    for x0, x1 in ((-SA, -.85), (.85, SA)):
        H.netz('dielen', [(x0, b, z - rh), (x1, b, z - rh), (x1, b, z), (x0, b, z), (x1, e, z), (x0, e, z)], [[0, 1, 2, 3], [3, 2, 4, 5]], (.80, .66, .52)); H.klotz(x0, b, x1, e, Z, z)
        s_ = 1 if x0 < 0 else -1; xw = -.85 * s_; platte('dielen', [(xw, b, Z), (xw, e, Z), (xw, e, z), (xw, b, z)], (s_, 0, 0), (.6, .46, .34))
ez = Z + rh * N; H.treppe((0, r0 + rt / 2), (0, 1), 1.7, Z, ez, rt / 2, 2 * N, 'dielen', (.70, .55, .42), wangen=False, unterseite=False); H.boden([(-.85, r0 + rt * N + rt / 2), (.85, r0 + rt * N + rt / 2), (.85, SE), (-.85, SE)], ez, 'dielen', (.80, .66, .52))
for i in range(N):
    b, z = r0 + rt * i, Z + rh * i
    for a0, a1 in ((-6.6, -1.0), (1.0, 6.6)): bankreihe(a0, a1, b + .06, z, EICHE, rt - .06); H.klotz(a0, b + .06, a1, b + .95, z, z + .79)
for a0, a1 in ((-6.6, -1.0), (1.0, 6.6)): H.quader(a0, r0 + rt * N - .02, ez, a1, r0 + rt * N + .04, ez + .85, 'holz', DUNKEL); H.klotz(a0, r0 + rt * N - .02, a1, r0 + rt * N + .04, ez, ez + .85)
# Tafel, Versuchstisch, Lehrtafeln
H.quader(-1.75, SB, Z + 1.0, 2.35, SB + .08, Z + 4.35, 'holz', DUNKEL, unten=True); platte('tafel', [(-1.6, SB + .09, Z + 1.12), (2.2, SB + .09, Z + 1.12), (2.2, SB + .09, Z + 4.23), (-1.6, SB + .09, Z + 4.23)], (0, 1, 0), (1, 1, 1), [(1, 0), (0, 0), (0, 1), (1, 1)], 1); H.quader(-1.6, SB + .08, Z + 1.04, 2.2, SB + .22, Z + 1.1, 'holz', EICHE, unten=True)
H.quader(-1.4, 29.2, Z, 2.0, 30.1, Z + .9, 'holz', DUNKEL, kol=True); H.quader(-1.5, 29.1, Z + .9, 2.1, 30.2, Z + .97, 'holz', EICHE, unten=True); [H.quader(x, 30.1, Z + .15, x + .95, 30.13, Z + .8, 'holz', EICHE) for x in (-1.3, -.15, 1.0)]
H.dreh(1.5, 29.6, Z + .97, [(.13, 0), (.13, .03), (.025, .05), (.02, .5)], 'gold', GOLD, 12); H.dreh(1.5, 29.6, Z + 1.55, [(0, -.17), (.12, -.12), (.17, 0), (.12, .12), (0, .17)], 'stuck', (.35, .55, .62), 14); H.dreh(-.9, 29.7, Z + .97, [(.07, 0), (.08, .02), (.08, .2), (.03, .28), (.03, .36)], 'stuck', (.72, .82, .74), 12); H.dreh(-.6, 29.55, Z + .97, [(.05, 0), (.05, .16), (.02, .2), (.02, .24)], 'stuck', (.82, .62, .34), 12)
for i, x in ((0, -5.4), (2, 5.7)): lehrtafel(i, x, SB, (0, 1), Z + 2.9, 2.0)
for x in (-3.4, 3.4):
    for y in (30.6, 36.6, 42.2): ampel(x, y, SH, 8.6, 260, .26)

# ================= 4. Sammlung: Abgüsse, Gefäße, Versteinerungen
FA, FE, FV, FH = 5.77, 16.0, 3.8, 15.6; GA, GE, GV, GH = 16.6, 28.3, -6.5, 16.1; HS = 5.6; BO = (5.7, 9.7, 13.7)
H.gruppe('sammlung', [(5.4, 3, Z - 1, 29, 16.6, 5.75), (16.3, -7.5, Z - 1, 29, 3, 5.75)], ['halle', 'wandel', 'fakultaet'], px=4096)
u = lambda b: fe(Z + .95, 2.3, b); WAND = (.60, .66, .64)
waende((FA, FV, FE, FH), Z, HS, WAND, [('v', a, u(1.2)) for a in (7.9, 10.9, 13.9)] + [('h', a, u(1.2)) for a in (8, 11, 14)] + [('l', 5.0, bogen(Z, 1.9, 3.1))] + [('r', b, bogen(Z, 3.0, 3.5, .6)) for b in BO], gesims=.3)
waende((GA, GV, GE, GH), Z, HS, WAND, [('v', a, u(1.2)) for a in (18.9, 22.5, 26.1)] + [('h', a, u(1.2)) for a in (19.1, 22.6, 26.1)] + [('r', b, u(1.2)) for b in (-4.2, -.6, 3, 6.6, 10.2, 13.8)] + [('l', b, u(1.2)) for b in (-4.5, -1.7, 1.1)] + [('l', b, bogen(Z, 3.0, 3.5)) for b in BO], gesims=.3)
for r in ((FA, FV, FE, FH), (GA, GV, GE, GH)): H.boden(ring4(r), Z, 'parkett', (.95, .85, .75))
kassetten((FA, FV, FE, FH), HS, 3, 3, CREME, CREME, .2); kassetten((GA, GV, GE, GH), HS, 3, 6, CREME, CREME, .2)
H.boden([(A, 4.05), (FA, 4.05), (FA, 5.95), (A, 5.95)], Z + .002, 'stein', STEIN); [H.boden([(FE, b - 1.5), (GA, b - 1.5), (GA, b + 1.5), (FE, b + 1.5)], Z + .002, 'stein', STEIN) for b in BO]
def sockelstein(a, b, h=1.0, r=.3): H.quader(a - r - .05, b - r - .05, Z, a + r + .05, b + r + .05, Z + .12, 'marmor', (.80, .75, .68)); H.quader(a - r, b - r, Z + .12, a + r, b + r, Z + h - .08, 'marmor', (.88, .84, .77)); H.quader(a - r - .04, b - r - .04, Z + h - .08, a + r + .04, b + r + .04, Z + h, 'marmor', (.80, .75, .68), unten=True); H.klotz(a - r - .05, b - r - .05, a + r + .05, b + r + .05, Z, Z + h + .6)
def gefaess(a, b, art, farbe, g=1.):
    sockelstein(a, b); P = {'amphore': [(.10, 0), (.12, .03), (.05, .09), (.20, .34), (.25, .56), (.20, .72), (.09, .82), (.08, .96), (.13, 1.0), (.12, 1.02)], 'krater': [(.14, 0), (.14, .05), (.06, .12), (.17, .26), (.21, .46), (.22, .66), (.31, .76), (.31, .79)], 'schale': [(.12, 0), (.12, .03), (.04, .08), (.04, .2), (.18, .28), (.36, .42), (.37, .44)]}[art]
    H.dreh(a, b, Z + 1, [(r * g, h * g) for r, h in P], 'stuck', farbe, 22, dichte=.8)
    if art != 'schale': k = .58 if art == 'amphore' else .50; o = .92 if art == 'amphore' else .74; [H.leiste([(a + s_ * x * g, b, Z + 1 + z * g) for x, z in ((.21, k), (.33, k + .10), (.30, o - .05), (.10 if art == 'amphore' else .24, o))], [(.016, -.016), (.016, .016), (-.016, .016), (-.016, -.016)], 'stuck', farbe) for s_ in (-1, 1)]
TER, SCH = (.72, .36, .20), (.16, .13, .12)
for a, b, k, f, g in ((22.5, -3.6, 'krater', TER, 1.25), (19.6, .6, 'amphore', SCH, 1.), (25.4, .6, 'amphore', TER, 1.), (19.6, 11.9, 'schale', SCH, 1.), (25.4, 11.9, 'krater', TER, 1.), (7.2, 14.3, 'amphore', TER, .9), (14.8, 11.7, 'amphore', SCH, .9)): gefaess(a, b, k, f, g)
# Säulenordnungen und Obelisk
for a, k in ((20.3, 'dorisch'), (22.5, 'ionisch'), (24.7, 'korinthisch')): H.saeule(a, 14.6, Z, Z + 2.7, .24, k, 'marmor', (.93, .90, .84), n=22)
H.netz('stein', [(22.5 + x * r, 6.2 + y * r, Z + z) for r, z in ((.55, 0), (.55, .5), (.36, .5), (.24, 2.9), (0, 3.2)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i] for k in (0, 1, 2) for i in range(4)] + [[12 + i, 12 + (i + 1) % 4, 16] for i in range(4)], (.66, .58, .52)); H.klotz(21.95, 5.65, 23.05, 6.75, Z, Z + 3)
def vitrine(a, b, w, t, feld):
    """Schautisch, die Stücke liegen auf hellem Papier"""
    tisch(a - w / 2, b - t / 2, a + w / 2, b + t / 2, Z, .86, DUNKEL); x0, y0, x1, y1, z = a - w / 2 + .07, b - t / 2 + .07, a + w / 2 - .07, b + t / 2 - .07, Z + .88; f = feld
    platte('lehrtafel', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), (1, 1, 1), [(f[0], f[1]), (f[2], f[1]), (f[2], f[3]), (f[0], f[3])]); [H.quader(*q, Z + .86, *p, Z + .96, 'holz', EICHE) for q, p in (((x0 - .07, y0 - .07), (x1 + .07, y0)), ((x0 - .07, y1), (x1 + .07, y1 + .07)), ((x0 - .07, y0), (x0, y1)), ((x1, y0), (x1 + .07, y1)))]
AM = (.075, .06, .44, .46); [vitrine(a, b, 1.7, 1.7, AM) for a, b in ((8.8, 9.7), (12.6, 9.7), (22.5, 1.6))]
for i, a in ((0, 9.45), (1, 12.4)): lehrtafel(i, a, FV, (0, 1), Z + 2.3, 1.25)
lehrtafel(2, 9.5, FH, (0, -1), Z + 2.3, 1.2); lehrtafel(3, 12.5, FH, (0, -1), Z + 2.3, 1.2)
for a, b in ((8.8, 9.7), (12.6, 9.7), (22.5, -3.2), (22.5, 2.4), (22.5, 9.5), (22.5, 13.2)): ampel(a, b, HS, Z + 3.05, 130, .2)

# ================= 5. Lesesaal, zwei Geschosse hoch, Galerie
LA, LE, LV, LH = -16.0, -5.77, 3.8, 15.6; MA, ME, MV, MH = -28.3, -16.6, -6.5, 15.95; HL = 15.2
H.gruppe('lesesaal', [(-16.3, 3, 5.75, -5.4, 16.6, 16.2), (-29, -7.5, 5.75, -16.3, 16.6, 16.2)], ['halle', 'fakultaet'], px=4096)
lu, lo = lambda b=1.25: fe(Z1 + .95, 2.6, b), lambda b=1.25: fe(ZG + 1.2, 2.4, b); LW = (.90, .82, .64)
flv, flh, fw, fl, fi = (-13.8, -10.8, -7.8), (-13.7, -10.8, -7.9), (-26, -22.45, -18.85), (-4.2, -.6, 3, 6.5, 10.1, 13.6), (-4.5, -1.7, 1.1)
# Raum am Treppenhaus, dann der Saal im Flügel, dazwischen drei hohe Bögen
def dreiwaende(ring, ohne, unten, oben):
    a0, b0, a1, b1 = ring; e = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for z0, z1, oe in ((Z1, ZG - .3, unten), (ZG - .3, HL, oben)):
        for i, w in enumerate('vrhl'):
            if w == ohne: continue
            p, q = np.array(e[i], float), np.array(e[(i + 1) % 4], float); L = np.hypot(*(q - p)); t = (q - p) / L; m = np.array([-t[1], t[0]]); O = [dict(o, u=float(((x, p[1]) if w in 'vh' else (p[0], x)) @ t - p @ t)) for wo, x, o in oe if wo == w]
            H.wand(p, q, z0, z1, 'kalk', LW, O); [gewaende(lambda u, z, y=0: (*(p + t * u - m * y), z), m, o, .14 if 'glas' in o else .2, .06, STEIN, 'glas' in o) for o in O]
dreiwaende((LA, LV, LE, LH), 'l', [('v', a, lu()) for a in flv] + [('h', a, lu()) for a in flh] + [('r', 5.0, bogen(Z1, 1.9, 3.3))], [('v', a, lo()) for a in flv] + [('h', a, lo()) for a in flh])
H.wand((LA, LH), (LA, LV), Z1, HL, 'kalk', LW, [dict(u=LH - b, z=Z1, b=3.0, h=7.2, art='rund', tuer=True, tiefe=.6) for b in BO]); [gewaende(lambda u, z, y=0: (LA - y, LH - u, z), np.array([1., 0]), dict(u=LH - b, z=Z1, b=3.0, h=7.2, art='rund'), .26, .06, STEIN, False) for b in BO]
dreiwaende((MA, MV, ME, MH), 'r', [('v', a, lu()) for a in fw] + [('h', a, lu()) for a in fw] + [('l', b, lu()) for b in fl], [('v', a, lo()) for a in fw] + [('h', a, lo()) for a in fw] + [('l', b, lo()) for b in fl])
H.wand((ME, MV), (ME, MH), Z1, HL, 'kalk', LW, [dict(u=b - MV, z=Z1, b=3.0, h=7.2, art='rund', tuer=True, tiefe=.02) for b in BO] + [dict(lo(), u=b - MV) for b in fi]); [gewaende(lambda u, z, y=0: (ME + y, MV + u, z), np.array([-1., 0]), dict(u=b - MV, z=Z1, b=3.0, h=7.2, art='rund'), .26, .06, STEIN, False) for b in BO]; [gewaende(lambda u, z, y=0: (ME + y, MV + u, z), np.array([-1., 0]), dict(lo(), u=b - MV), .14, .05) for b in fi]
for r in ((LA, LV, LE, LH), (MA, MV, ME, MH)): H.boden(ring4(r), Z1, 'parkett'); H.leiste([(*x, HL) for x in ring4(r)], [(0, -.45), (.09, -.43), (.13, -.27), (.31, -.13), (.38, -.02), (.38, 0), (0, 0)], 'stuck', CREME, zu=True)
kassetten((LA, LV, LE, LH), HL, 3, 3, (.80, .66, .46), EICHE, .3, .15, 'holz'); kassetten((MA, MV, ME, MH), HL, 3, 6, (.80, .66, .46), EICHE, .3, .15, 'holz')
H.boden([(LE, 4.05), (-A, 4.05), (-A, 5.95), (LE, 5.95)], Z1 + .002, 'stein', STEIN); [H.boden([(ME, b - 1.5), (LA, b - 1.5), (LA, b + 1.5), (ME, b + 1.5)], Z1 + .002, 'parkett') for b in BO]
# Galerie: vorn, links, hinten
GL, GF, GB = -26.4, -4.8, 14.1; gal = [(MA, MV), (ME, MV), (ME, GF), (GL, GF), (GL, GB), (ME, GB), (ME, MH), (MA, MH)]
H.boden(gal, ZG, 'dielen', (.85, .70, .55)); H.decke(gal, ZG - .28, 'brett', (.72, .55, .40))
kante = [(ME, GF), (GL, GF), (GL, GB), (ME - .07, GB), (ME - .07, MH)]
for p, q in zip(kante, kante[1:]): x0, x1 = sorted((p[0], q[0])); y0, y1 = sorted((p[1], q[1])); H.quader(x0 - .06, y0 - .06, ZG - .42, x1 + .06, y1 + .06, ZG + .02, 'holz', DUNKEL, unten=True)
H.gelaender([(-18.45, GF, ZG), (GL, GF, ZG), (GL, GB, ZG), (ME - .08, GB, ZG), (ME - .08, MH, ZG)], 1.0, 'eisen', EISEN)
for a, b in ((GL, GF), (GL, .3), (GL, 4.75), (GL, 9.2), (GL, GB), (-22, GF), (-22, GB), (-18.6, GF), (-18.0, GB)): H.saeule(a, b, Z1, ZG - .42, .11, 'dorisch', 'metall', EISEN, n=14)
H.treppe((-17.5, 3.3), (0, -1), 1.6, Z1, ZG, .27, 30, 'holz', EICHE); H.gelaender([(-18.25, 3.2, Z1 + .05), (-18.25, GF - .02, ZG)], .95, 'eisen', EISEN)
for z in (Z1, ZG): [regal(MA + .02, b, (1, 0), 1.9, z) for b in (-2.4, 1.2, 4.75, 8.3, 11.85)]; [regal(a, MV + .02, (0, 1), 1.8, z) for a in (-24.2, -20.65)]; [regal(a, MH - .02, (0, -1), 1.8, z) for a in (-24.2, -20.65)]
[regal(a, LV + .02, (0, 1), 1.35, Z1) for a in (-12.3, -9.3)]; [regal(a, LH - .02, (0, -1), 1.35, Z1) for a in (-12.25, -9.35)]; regal(LE - .02, 10.2, (-1, 0), 4.4, Z1); stuhl.z = Z1
for b in (-1.6, 1.8, 5.2, 8.6, 11.6):
    tisch(-24.4, b - .6, -20.0, b + .6, Z1, .78, EICHE, (.36, .42, .30)); [lampenschirm(a, b, Z1 + .78, 16) for a in (-23.4, -21.0)]
    for k, a in enumerate((-23.7, -22.75, -21.7, -20.7)): stuhl(a, b - .72, 0); stuhl(a, b + .72 + (.12 if (k + int(b)) % 3 == 0 else 0), math.pi)
H.quader(-22.6, 5.0, Z1 + .78, -22.2, 5.3, Z1 + .83, 'stuck', (.48, .16, .13), dreh=.3); H.quader(-23.0, 1.5, Z1 + .78, -22.6, 1.8, Z1 + .82, 'stuck', (.20, .27, .36), dreh=-.2); platte('stuck', [(-21.9, 8.2, Z1 + .785), (-21.6, 8.15, Z1 + .785), (-21.55, 8.45, Z1 + .785), (-21.85, 8.5, Z1 + .785)], (0, 0, 1), CREME)
# Ausgabe und Globus im vorderen Raum
H.quader(-12.6, 9.4, Z1, -9.2, 10.2, Z1 + 1.05, 'holz', EICHE, kol=True); H.quader(-12.7, 9.3, Z1 + 1.05, -9.1, 10.3, Z1 + 1.12, 'holz', DUNKEL, unten=True); lampenschirm(-10.0, 9.8, Z1 + 1.12); [H.quader(x, 9.37, Z1 + .15, x + .95, 9.4, Z1 + .92, 'holz', DUNKEL) for x in (-12.45, -11.35, -10.25)]
H.dreh(-14.0, 6.0, Z1, [(.34, 0), (.34, .06), (.06, .16), (.05, .55)], 'holz', DUNKEL, 14, .5); H.dreh(-14.0, 6.0, Z1 + 1.02, [(.5 * math.cos(x), .5 * math.sin(x)) for x in np.linspace(-1.55, 1.55, 11)], 'stuck', (.55, .66, .62), 24); H.dreh(-14.0, 6.0, Z1 + 1.0, [(.53, 0), (.60, 0), (.60, .05), (.53, .05)], 'gold', GOLD, 24)
H.leuchter(-10.9, 9.7, HL, 10.6, 1.1, 10, 600); [H.leuchter(-22.2, b, HL, 10.9, 1.1, 10, 600) for b in (0, 9.4)]

# ================= 6. Fakultätszimmer
HF = 10.6; R = (FA, FV, FE, FH); H.gruppe('fakultaet', [(5.4, 3, 5.75, 16.3, 16.6, 12)], ['halle', 'saal', 'lesesaal', 'sammlung'], px=2048)
waende(R, Z1, HF, (.42, .58, .44), [('v', a, lu()) for a in (7.9, 10.9, 13.9)] + [('h', a, lu()) for a in (8, 11, 14)] + [('l', 5.0, bogen(Z1, 1.9, 3.3)), ('r', 13.4, tuer(Z1, 1.6, 2.5, .6))], 'tapete', (1.15, EICHE, 'holz'), .4)
H.boden(ring4(R), Z1, 'parkett'); kassetten(R, HF, 3, 3, CREME, CREME, .2); H.boden([(A, 4.05), (FA, 4.05), (FA, 5.95), (A, 5.95)], Z1 + .002, 'stein', STEIN); H.boden([(FE, 12.6), (GA, 12.6), (GA, 14.2), (FE, 14.2)], Z1 + .002, 'holz', EICHE)
H.quader(8.1, 7.4, Z1 + .001, 13.9, 12.0, Z1 + .014, 'stoff', (.52, .17, .14)); H.quader(8.35, 7.65, Z1 + .01, 13.65, 11.75, Z1 + .018, 'stoff', (.74, .56, .34)); H.quader(8.5, 7.8, Z1 + .01, 13.5, 11.6, Z1 + .022, 'stoff', (.52, .17, .14))
tisch(8.8, 9.0, 13.2, 10.4, Z1 + .02, .78, DUNKEL, (.22, .36, .26)); [lampenschirm(a, 9.7, Z1 + .80) for a in (9.9, 12.1)]
for a in (9.4, 10.5, 11.6, 12.7): stuhl(a, 8.8, 0, DUNKEL); stuhl(a, 10.6, math.pi, DUNKEL)
stuhl(13.55, 9.7, math.pi / 2, DUNKEL); H.bild('gemaelde', (FE, 6.4, Z1 + 2.75), (-1, 0), 1.5, 1.5, (.251, .502, .499, .998)); H.bild('gemaelde', (FE, 9.6, Z1 + 2.9), (-1, 0), 2.1, 2.1, (.751, .002, .999, .498), breite=.12); H.bild('gemaelde', (FA, 9.7, Z1 + 2.75), (1, 0), 1.5, 1.5, (.751, .502, .999, .998)); H.bild('gemaelde', (FA, 13.0, Z1 + 2.75), (1, 0), 1.5, 1.5, (.501, .002, .749, .498))
H.leuchter(11, 9.7, HF, Z1 + 2.7, .95, 10, 420)

# ================= 7. Heller Hörsaal
R = (GA, GV, GE, GH); H.gruppe('saal', [(16.3, -7.5, 5.75, 29, 16.6, 12)], ['fakultaet', 'halle'], px=4096)
waende(R, Z1, HF, (.93, .86, .68), [('v', a, lu()) for a in (18.9, 26.1)] + [('h', a, lu()) for a in (19.1, 22.6, 26.1)] + [('r', b, lu()) for b in (-4.2, -.6, 3, 6.6, 10.2, 13.8)] + [('l', b, lu()) for b in (-4.5, -1.7, 1.1)] + [('l', 13.4, tuer(Z1, 1.6, 2.5))], sockel=(.9, (.42, .50, .46), 'kalk'), gesims=.4)
H.boden(ring4(R), Z1, 'dielen', (.88, .74, .58)); kassetten(R, HF, 3, 6, CREME, CREME, .2)
for b in np.arange(-1.2, 11.3, 1.0):
    for a0, a1 in ((18.0, 21.7), (23.2, 26.9)): bankreihe(a0, a1, b, Z1, EICHE, 1.0, b > 10.7); H.klotz(a0, b, a1, b + (1.0 if b < 10.7 else 1.07), Z1, Z1 + .79)
H.quader(20.35, GV, Z1 + .85, 24.65, GV + .07, Z1 + 3.05, 'holz', DUNKEL, unten=True); platte('tafel', [(20.5, GV + .08, Z1 + .97), (24.5, GV + .08, Z1 + .97), (24.5, GV + .08, Z1 + 2.93), (20.5, GV + .08, Z1 + 2.93)], (0, 1, 0), (1, 1, 1), [(1, .53), (0, .53), (0, 1), (1, 1)], 1); H.quader(20.5, GV + .07, Z1 + .89, 24.5, GV + .2, Z1 + .95, 'holz', EICHE, unten=True)
H.quader(21.7, -4.3, Z1, 23.3, -3.7, Z1 + 1.05, 'holz', DUNKEL, kol=True); H.quader(21.6, -4.4, Z1 + 1.05, 23.4, -3.6, Z1 + 1.12, 'holz', EICHE, unten=True); platte('stuck', [(22.2, -4.2, Z1 + 1.13), (22.8, -4.2, Z1 + 1.13), (22.8, -3.85, Z1 + 1.13), (22.2, -3.85, Z1 + 1.13)], (0, 0, 1), CREME)
lehrtafel(1, GA, 6.3, (1, 0), Z1 + 2.5, 2.1); lehrtafel(0, GA, 9.4, (1, 0), Z1 + 2.5, 1.7)
for a in (19.8, 25.1):
    for b in (-2.5, 2.5, 7.5, 12.5): ampel(a, b, HF, Z1 + 3.0, 130, .21)

# ================= Rundgang und Bilder
H.weg((0, -2, 0), (0, 2, Z), (3.2, 2.1, Z), (3.3, 5.0, Z), (6.6, 5, Z), (10.7, 7.6, Z), (14.6, 9.6, Z), (17.6, 9.7, Z), (24.4, 9.3, Z), (24.4, 3.4, Z), (21, 3.4, Z), (18, 5.7, Z), (14.3, 5.8, Z), (6.6, 5, Z), (3.3, 5.2, Z),   # Sammlung
      (3.3, 13, Z), (0, 14, Z), (0, 17.2, Z), (3.3, 17.4, Z), (3.3, 27.6, Z), (4.2, 30.9, Z), (0, 31.4, Z), (0, 44.3, ez), (0, 31.4, Z), (-3.5, 30.5, Z), (-2.7, 27.6, Z), (-2.7, 17.4, Z), (0, 17.2, Z), (0, 14, Z), (3.3, 13, Z), (3.3, 5.8, Z), (0, 5.6, Z),   # großer Hörsaal
      (0, 12.8, ZP), (3.2, 12.8, ZP), (3.2, 7.4, Z1), (3.2, 5, Z1), (6.8, 5, Z1), (6.9, 12.9, Z1), (12, 13.4, Z1), (17.2, 13.4, Z1), (22.4, 13.3, Z1), (22.45, -2.6, Z1), (22.4, 13.3, Z1), (15.2, 13.4, Z1), (6.9, 12.9, Z1), (6.8, 5, Z1),   # Fakultät, heller Hörsaal
      (0, 5, Z1), (-6.8, 5, Z1), (-12.5, 7.6, Z1), (-15, 9.7, Z1), (-18.9, 9.7, Z1), (-19.0, 4.2, Z1), (-17.5, 4.1, Z1), (-17.5, -5.5, ZG), (-27, -5.4, ZG), (-27.1, 14.9, ZG), (-18, 15, ZG), (-27.1, 14.9, ZG), (-27, -5.4, ZG), (-17.5, -5.5, ZG), (-17.5, 4.1, Z1), (-19.0, 4.2, Z1), (-18.9, 9.7, Z1), (-15, 9.7, Z1), (-12.5, 7.6, Z1), (-6.8, 5, Z1),   # Lesesaal
      (-3.2, 5.5, Z1), (-3.2, 12.8, ZP), (0, 12.8, ZP), (0, 5.6, Z), (0, 2, Z))
H.kamera('halle', (-3.6, 1.5, Z + 1.65), (1.5, 11, Z + 2.6), 85); H.kamera('podest', (-3.8, 13.6, ZP + 1.65), (2, 2, Z1 + 2.2), 85); H.kamera('wandel', (-3.4, 16.6, Z + 1.65), (3, 25, Z + 1.7), 85)
H.kamera('hoersaal', (5.2, 43.9, ez + 1.65), (-1.5, 27, Z + 2.2), 85); H.kamera('katheder', (-4.6, 28.2, Z + 1.65), (3, 40, Z + 3.4), 85); H.kamera('sammlung', (6.6, 4.6, Z + 1.65), (20, 11, Z + 1.5), 80); H.kamera('sammlung2', (17.6, -5.4, Z + 1.65), (24.5, 9, Z + 1.4), 82)
H.kamera('lesesaal', (-17.6, 13.2, Z1 + 1.65), (-25, 0, Z1 + 3.2), 88); H.kamera('galerie', (-27, -5.6, ZG + 1.65), (-19, 10, Z1 + 2), 88); H.kamera('ausgabe', (-6.6, 4.6, Z1 + 1.65), (-18, 11, Z1 + 3), 85); H.kamera('fakultaet', (6.5, 14.7, Z1 + 1.65), (14, 6, Z1 + 1.7), 85); H.kamera('saal', (17.4, 14.9, Z1 + 1.65), (25, -4, Z1 + 1.6), 85)
