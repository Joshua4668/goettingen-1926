# Altes Rathaus: große Rathaushalle mit Balkendecke, gemalten Wänden und Wappen, breite Treppe hinauf, oben Vorraum und Ratssaal.
# Die historisierende Ausmalung um 1880 gab es wirklich (Hermann Schaper); Bilder, Raumteilung und Möbel hier sind frei erfunden.
exec(open(HIER + '/hilfen.py', encoding='utf8').read())
T = H.ort['tueren'][0]; Z = T['z']; ZH, Z1, Z2 = 7.35, 7.75, 12.6; BR, HE = (.50, .33, .21), (.66, .46, .29); GRUENH = (.36, .44, .34)
RH = (-14.1, .45, 7.4, 15.2); LOCH = [(-.8, 13.4), (4.8, 13.4), (4.8, 15.2), (-.8, 15.2)]
H.umriss([(-14.25, .3), (7.55, .3), (7.55, 15.35), (-14.25, 15.35)], Z - .3, 12.8)
fr = lambda z, h, b=2.1: dict(z=z, b=b, h=h, glas='scheibe', tiefe=.42, laibstoff='kalk', laib=(.90, .84, .70))
def scheiben(ring, L):
    """Steinkreuz in den Fenstern"""
    a0, b0, a1, b1 = ring
    for w, x, o in L:
        if 'glas' not in o: continue
        z0, z1, b = o['z'], o['z'] + o['h'], o['b']
        for d in (-b / 6, b / 6):
            if w == 'v': H.quader(x + d - .07, b0 - .34, z0, x + d + .07, b0 - .16, z1, 'stein', STEIN)
            if w == 'r': H.quader(a1 + .16, x + d - .07, z0, a1 + .34, x + d + .07, z1, 'stein', STEIN)
        zq = z0 + o['h'] * .62
        if w == 'v': H.quader(x - b / 2, b0 - .34, zq, x + b / 2, b0 - .16, zq + .14, 'stein', STEIN, unten=True)
        if w == 'r': H.quader(a1 + .16, x - b / 2, zq, a1 + .34, x + b / 2, zq + .14, 'stein', STEIN, unten=True)
def wappen(p, n, i, g=.62):
    """Wappenschild an der Wand oder am Balken"""
    n = np.array([*n, 0.]); s = np.array([-n[1], n[0], 0]); p = np.array(p, float) + n * .03; u, v = (i % 4) / 4, 1 - (i // 4 % 4) / 4; c = [(.21, .16), (.93, .16), (.93, .60), (.86, .78), (.74, .92), (.57, 1.03), (.40, .92), (.28, .78), (.21, .60)]
    P = [p + s * (x - .57) * g + np.array([0, 0, -(y - .6) * g]) for x, y in c]; platte('s_wappen', P, n, (1, 1, 1), [(u + (x) * .25 if x < 1 else u + .25, v - min(y, 1.02) * .25) for x, y in c], 1); [platte('holz', [P[j], P[j - 1], P[j - 1] - n * .03, P[j] - n * .03], P[j] - p, DUNKEL, None, .2) for j in range(len(P))]

# ---------- Rathaushalle
H.gruppe('halle', [(-14.6, -1, Z - 1, 7.9, 15.7, 7.55)], ['vorraum', 'ratssaal'], px=4096, tag=2.3); k0 = len(H.g.teile)
OE = [('v', 0, dict(tuer(Z, T['breite'], T['hoehe'], .35), laibstoff='kalk', laib=(.90, .84, .70)))] + [('v', a, fr(4.05, 2.7)) for a in (-11.1, -5.6, 4.6)] + [('r', b, fr(4.05, 2.7, 1.9)) for b in (3.4, 7.8)]
waende(RH, Z, ZH, (1, 1, 1), OE, 's_wand'); scheiben(RH, OE); H.g.teile[k0:] = [(s, P, F, fa, [[(u, v - Z - 3.6) for u, v in q] for q in uv] if s == 's_wand' else uv, w, d) for s, P, F, fa, uv, w, d in H.g.teile[k0:]]
H.boden(ring4(RH), Z, 'kirchenboden', (.98, .90, .80)); H.decke(ring4(RH), ZH, 'holz', HE, [LOCH])
for a in np.arange(-13.3, 7.3, 1.35): H.quader(a - .12, RH[1], ZH - .28, a + .12, 13.4 if -1. < a < 5. else RH[3], ZH - .002, 'holz', BR, unten=True)
PF = (-10.9, -6.6, -2.2, 2.2); PB = (5.3, 10.2)
for b in PB:
    H.quader(RH[0], b - .2, ZH - .66, RH[2], b + .2, ZH - .27, 'holz', BR, unten=True)
    for a in PF:
        k = dict(bogen=(math.pi / 8, math.pi / 8 + 2 * math.pi), weich=False); H.quader(a - .34, b - .34, Z, a + .34, b + .34, Z + .3, 'stein', STEIN); H.dreh(a, b, Z + .3, [(.30, 0), (.30, .5), (.25, .62), (.23, 2.7), (.30, 2.85), (.30, ZH - .66 - Z - .3)], 'holz', BR, 8, 0, **k); H.klotz(a - .34, b - .34, a + .34, b + .34, Z, ZH - .6)
        for s_ in (-1, 1): H.leiste([(a + s_ * .24, b, ZH - 1.75), (a + s_ * .55, b, ZH - 1.15), (a + s_ * 1.15, b, ZH - .68)][::s_], [(.09, -.09), (.09, .09), (-.09, .09), (-.09, -.09)], 'holz', BR)
i = 0
for b in PB:   # Wappen an den Unterzügen
    for a in np.arange(-13.0, 7.0, 2.16): wappen((a, b - .2, ZH - .47), (0, -1), i, .50); wappen((a, b + .2, ZH - .47), (0, 1), i + 5, .50); i += 1
H.treppe((-4.5, 14.33), (1, 0), 1.7, Z, Z1, .3, 31, 'holz', HE, tuple(c * .85 for c in HE), laeufer=(.48, .12, .12)); H.gelaender([(-4.45, 13.47, Z + .1), (4.8, 13.47, Z1)], .95, 'holz', BR, HE, .2)
for x0, x1, y0, y1 in ((-.8, 4.8, 13.3, 13.42), (-.9, -.8, 13.4, 15.2)): H.quader(x0, y0, ZH, x1, y1, Z1 - .003, 'holz', BR, unten=True)
platte('holz', [(-.8, 15.2, ZH - .01), (4.8, 15.2, ZH - .01), (4.8, 15.2, Z1), (-.8, 15.2, Z1)], (0, -1, 0), BR)
# Kamin an der linken Wand, langer Tisch, Truhen
H.quader(-14.1, 6.4, Z, -13.2, 6.75, Z + 1.9, 'sandstein', STEIN, kol=True); H.quader(-14.1, 8.85, Z, -13.2, 9.2, Z + 1.9, 'sandstein', STEIN, kol=True); H.quader(-14.1, 6.2, Z + 1.9, -13.0, 9.4, Z + 2.3, 'sandstein', STEIN, unten=True); H.quader(-14.1, 6.75, Z, -14.02, 8.85, Z + 1.9, 'stuck', (.16, .12, .10)); H.klotz(-14.1, 6.75, -13.4, 8.85, Z, Z + 1.9)
P = [(-13.05, 6.3, Z + 2.3), (-13.05, 9.3, Z + 2.3), (-13.75, 8.8, ZH - .3), (-13.75, 6.8, ZH - .3), (-14.1, 9.3, Z + 2.3), (-14.1, 8.8, ZH - .3), (-14.1, 6.3, Z + 2.3), (-14.1, 6.8, ZH - .3)]; platte('kalk', [P[0], P[1], P[2], P[3]], (1, 0, 0), (.95, .90, .80)); platte('kalk', [P[1], P[4], P[5], P[2]], (0, 1, 0), (.95, .90, .80)); platte('kalk', [P[6], P[0], P[3], P[7]], (0, -1, 0), (.95, .90, .80)); wappen((-13.42, 7.8, Z + 3.35), (1, 0), 0, 1.35); [H.dreh(-13.8, y, Z, [(.09, 0), (.09, .9)], 'holz', DUNKEL, 8) for y in ()]; [H.quader(-13.9, 7.2 + j * .33, Z + .06, -13.4, 7.4 + j * .33, Z + .24, 'holz', DUNKEL, unten=True) for j in range(4)]
stuhl.z = Z; tisch(-9.6, 7.15, -4.0, 8.35, Z, .78, HE); [stuhl(a, 6.85, 0, BR) or stuhl(a, 8.65, math.pi, BR) for a in np.linspace(-9.0, -4.6, 6)]; H.klotz(-9.4, 6.6, -4.2, 8.9, Z, Z + .9)
def truhe(a0, b0, a1, b1, z): H.quader(a0, b0, z + .06, a1, b1, z + .62, 'holz', BR, kol=True); H.quader(a0 - .04, b0 - .04, z + .62, a1 + .04, b1 + .04, z + .72, 'holz', HE, unten=True); [H.quader(a - .03, b0 - .012, z + .06, a + .03, b0, z + .7, 'metall', (.25, .24, .24)) for a in (a0 + .25, a1 - .25)]
truhe(-9.2, 14.55, -7.6, 15.15, Z); truhe(5.6, 12.0, 7.3, 12.6, Z); H.quader(-13.9, 14.7, Z + .42, -10.4, 15.15, Z + .48, 'holz', HE, unten=True); [H.quader(a, 14.75, Z, a + .06, 15.1, Z + .42, 'holz', BR) for a in (-13.6, -12.2, -10.8)]; H.klotz(-13.9, 14.7, -10.4, 15.15, Z, Z + .5)
[H.leuchter(a, b, ZH - .28, Z + 2.95, .8, 8, 230, (.32, .30, .28)) for a in (-8.7, 0) for b in (2.9, 7.75)]; [H.wandleuchte((a, 15.2, Z + 2.5), (0, -1), 45) for a in (-12, -6.5)]; H.wandleuchte((7.4, 5.6, Z + 2.4), (-1, 0), 35); H.lampe((-13.6, 7.8, Z + .6), 25, (1., .45, .16)); H.leuchter(-8.7, 12.5, ZH - .28, Z + 2.95, .7, 6, 150, (.32, .30, .28))
[H.fuelllicht((a, 9.5, Z + 2.9), 70, r=1.) for a in (-10, -4.4, 3.5)]; [H.fuelllicht((a, 13.2, Z + 2.7), 40) for a in (-11, 6.)]; H.haustuer(0, 2, 'tuerholz', (.44, .31, .20), 4)

# ---------- Vorraum oben
H.gruppe('vorraum', [(-1.35, -1, 7.55, 7.9, 15.7, 13)], ['halle', 'ratssaal'], px=2048, tag=1.5); R = (-1.1, .45, 7.4, 15.2)
OE = [('v', -.1, fr(8.55, 2.7, 1.9)), ('v', 4.6, fr(8.55, 2.7)), ('r', 3.4, fr(8.55, 2.7, 1.9)), ('r', 7.8, fr(8.55, 2.7, 1.9)), ('r', 12.3, fr(8.55, 2.7, 1.9)), ('l', 8.2, tuer(Z1, 1.7, 2.7, .5))]; waende(R, Z1, Z2, (.95, .88, .70), OE, 'kalk', (1.25, GRUENH, 'holz')); scheiben(R, OE)
H.boden(ring4(R), Z1, 'dielen', (.92, .72, .50), [LOCH]); H.decke(ring4(R), Z2, 'holz', HE); [H.quader(R[0], b - .12, Z2 - .28, R[2], b + .12, Z2 - .002, 'holz', BR, unten=True) for b in np.arange(1.3, 15, 1.5)]
H.gelaender([(-.86, 13.34, Z1), (4.8, 13.34, Z1)], .95, 'holz', BR, HE, .2); H.gelaender([(-.86, 13.34, Z1), (-.86, 15.15, Z1)], .95, 'holz', BR, HE, .2)
gemaelde('gasse', (-1.1, 4.4, Z1 + 2.7), (1, 0), 1.7); [wappen((-1.1, b, Z1 + 3.6), (1, 0), j, .7) for j, b in enumerate((1.6, 3.0, 5.6, 10.6, 12.0))]; truhe(-.95, 3.7, -.35, 5.1, Z1); [H.leuchter(3.2, b, Z2 - .1, Z1 + 2.8, .7, 6, 150, (.32, .30, .28)) for b in (4.0, 10.0)]; H.fuelllicht((2, 10.5, Z1 + 2.8), 45)

# ---------- Ratssaal
H.gruppe('ratssaal', [(-14.6, -1, 7.55, -1.35, 15.7, 13)], ['vorraum', 'halle'], px=2048, tag=1.7); R = (-14.1, .45, -1.6, 15.2)
OE = [('v', -11.1, fr(8.55, 2.7)), ('v', -5.6, fr(8.55, 2.7)), ('r', 8.2, tuer(Z1, 1.7, 2.7))]; waende(R, Z1, Z2, (.60, .25, .20), OE, 'tapete', (1.7, BR, 'holz')); scheiben(R, OE); H.boden([(-1.6, 7.35), (-1.1, 7.35), (-1.1, 9.05), (-1.6, 9.05)], Z1 + .002, 'holz', HE)
H.boden(ring4(R), Z1, 'parkett', (1., .86, .68)); kassetten(R, Z2, 5, 6, HE, BR, .3, .14, 'holz'); i = 0
for a in np.arange(-12.9, -2.2, 1.78): wappen((a, 15.2, Z1 + 4.1), (0, -1), i, .8); i += 1
for b in np.arange(1.6, 14.8, 1.85): wappen((-14.1, b, Z1 + 4.1), (1, 0), i, .8); wappen((-1.6, b, Z1 + 4.1), (-1, 0), i + 3, .8); i += 1
gemaelde('rektor', (-7.85, 15.2, Z1 + 2.85), (0, -1), 1.8, .14); [gemaelde(f, (-14.1, b, Z1 + 2.8), (1, 0), 1.5) for b, f in ((4.4, 'dorf'), (8.0, 'gasse'), (11.6, 'wald'))]
def hochstuhl(a, b, w): stuhl.z = Z1; stuhl(a, b, w, BR); H.quader(a - .2, b - .215, Z1 + .95, a + .2, b - .18, Z1 + 1.35, 'holz', BR, um=(a, b), dreh=w); H.quader(a - .19, b - .17, Z1 + .47, a + .19, b + .2, Z1 + .51, 'stoff', (.24, .38, .26), um=(a, b), dreh=w)
tisch(-10.6, 10.6, -5.1, 11.5, Z1, .78, HE, GRUENH); tisch(-11.5, 5.0, -10.6, 11.5, Z1, .78, HE, GRUENH); tisch(-5.1, 5.0, -4.2, 11.5, Z1, .78, HE, GRUENH)
[hochstuhl(a, 12.0, math.pi) for a in np.linspace(-10, -5.7, 5)]; [hochstuhl(-11.95, b, -math.pi / 2) or hochstuhl(-3.75, b, math.pi / 2) for b in np.linspace(5.6, 10.6, 6)]; H.klotz(-12.2, 5.2, -11.5, 10.9, Z1, Z1 + 1.2); H.klotz(-4.2, 5.2, -3.5, 10.9, Z1, Z1 + 1.2); H.klotz(-10.3, 11.5, -5.4, 12.3, Z1, Z1 + 1.2)
[lampenschirm(a, 11.05, Z1 + .78) for a in (-9.2, -6.5)]; [lampenschirm(a, 7.6, Z1 + .78) for a in (-11.05, -4.65)]
H.quader(-13.95, 13.6, Z1, -12.75, 15.0, Z1 + .3, 'stein', STEIN, kol=True); H.quader(-13.85, 13.7, Z1 + .3, -12.85, 14.9, Z1 + 2.1, 'marmor', (.34, .52, .40)); H.quader(-13.95, 13.6, Z1 + 2.1, -12.75, 15.0, Z1 + 2.25, 'marmor', (.42, .60, .46), unten=True); H.quader(-13.75, 13.8, Z1 + 2.25, -12.95, 14.8, Z1 + 3.2, 'marmor', (.34, .52, .40)); H.quader(-13.85, 13.7, Z1 + 3.2, -12.85, 14.9, Z1 + 3.34, 'marmor', (.42, .60, .46), unten=True); H.klotz(-13.95, 13.6, -12.75, 15.0, Z1, Z1 + 3)
[H.leuchter(-7.85, b, Z2 - .1, Z1 + 2.75, 1.0, 10, 260) for b in (5.2, 10.4)]; [H.fuelllicht((-7.85, b, Z1 + 3.), 75, r=1.) for b in (7.5, 12.8)]
H.weg((0, -1.4, Z), (0, 2, Z), (0, 7.75, Z), (0, 12.4, Z), (-5.4, 12.4, Z), (-5.4, 14.33, Z), (-4.4, 14.33, Z), (4.9, 14.33, Z1), (6.0, 14.2, Z1), (6.0, 11.5, Z1), (2.5, 8.2, Z1), (0, 8.2, Z1), (-2.6, 8.2, Z1), (-2.6, 3.4, Z1), (-7.85, 3.3, Z1), (-7.85, 8.8, Z1), (-7.85, 3.3, Z1), (-13.0, 3.3, Z1), (-13.0, 12.6, Z1), (-13.0, 3.3, Z1), (-2.6, 3.3, Z1), (-2.6, 8.2, Z1), (0, 8.2, Z1), (2.5, 8.2, Z1), (6.0, 11.5, Z1), (6.0, 14.2, Z1), (4.9, 14.33, Z1), (-4.4, 14.33, Z), (-5.4, 14.33, Z), (-5.4, 12.4, Z), (-11.6, 12.3, Z), (-11.6, 3.0, Z), (0, 3.0, Z), (0, 1.7, Z))
H.kamera('halle', (6.2, 1.6, Z + 1.65), (-8, 9.5, Z + 2.2), 84); H.kamera('kamin', (-1.0, 11.6, Z + 1.65), (-14, 6.6, Z + 2.2), 80); H.kamera('treppe', (-8.6, 11.6, Z + 1.65), (3, 14, Z + 2.8), 84); H.kamera('vorraum', (.2, 1.4, Z1 + 1.65), (4.4, 14, Z1 + 1.7), 86); H.kamera('ratssaal', (-2.4, 1.3, Z1 + 1.65), (-10, 12, Z1 + 1.9), 84)
