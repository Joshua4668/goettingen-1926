# St. Johannis: große gotische Halle, frei erfunden. Turmvorhalle, drei Schiffe, Westempore mit Orgel, hoher Chor mit bunten Fenstern und Flügelaltar.
for f_ in ('hilfen', 'kirche'): exec(open(HIER + f'/{f_}.py', encoding='utf8').read())
T = H.ort['tueren'][0]; Z = T['z']; ZC = Z + .48; X = .05
x0, x1, y0, y1 = -9.1, 9.2, 9.4, 38.3; ys = [y0, 15.05, 22.8, 30.5, y1]; p0, p1 = X - 4.2, X + 4.2; ZK, ST = Z + 7.9, 5.8
H.umriss([(-3.0, .3), (2.3, .3), (2.3, 9.1), (-3.0, 9.1)], Z - .3, 8); H.umriss([(-9.3, 9.2), (9.4, 9.2), (9.4, 38.6), (6.4, 38.7), (6.4, 53.5), (2.8, 57.2), (-2.3, 57.3), (-6.1, 53.6), (-6.2, 38.7), (-9.3, 38.6)], Z - .3, 15)

# ---------- Vorhalle im Turm
H.gruppe('turm', [(-3.2, -1, Z - 1, 2.5, 9.15, 8)], ['schiff', 'chor'], px=1024, tag=1.3)
R = (-2.7, .5, 2.0, 8.9); mauer((R[0], R[1]), (R[2], R[1]), Z, 6.6, tueren=[(0, R[1], dict(z=Z, b=T['breite'], h=T['hoehe'], art='eckig', tiefe=.35))], sockel=.5); mauer((R[2], R[1]), (R[2], R[3]), Z, 6.6, sockel=.5); mauer((R[2], R[3]), (R[0], R[3]), Z, 6.6, tueren=[(-.35, R[3], dict(z=Z, b=2.6, h=3.7))], sockel=.5); mauer((R[0], R[3]), (R[0], R[1]), Z, 6.6, sockel=.5)
H.boden(ring4(R), Z, 'platten', (.95, .90, .82)); H.boden([(-1.65, 8.9), (.95, 8.9), (.95, 9.4), (-1.65, 9.4)], Z + .001, STEINART, SAND); joche([R[0], R[2]], [R[1], 4.7, R[3]], Z + 3.4, 2.4); [dienst(x, y, Z, Z + 3.4, .12) for x in (R[0] + .1, R[2] - .1) for y in (R[1] + .1, 4.7, R[3] - .1)]
ampel(-.35, 4.7, Z + 5.5, Z + 3.3, 70, .16); opferstock(1.6, 7.9, Z); H.fuelllicht((-.35, 5, Z + 3), 45)

# ---------- Schiff
H.gruppe('schiff', [(-9.4, 9.15, Z - 1, 9.5, 38.45, 15.5)], ['turm', 'chor'], px=4096, tag=1.45)
G = [Z, 14.6]; fd = lambda x, y, z: (x, y, z, 1.75, 8.7, ('glas_d', 'glas_d')); fc = lambda x, y, z: (x, y, z, 1.75, 8.7, ('glas_c', 'glas_c'))
mauer((x0, y0), (x1, y0), *G, tueren=[(-.35, y0, dict(z=Z, b=2.6, h=3.7, tiefe=.02))], sockel=.7)
mauer((x1, y0), (x1, y1), *G, [fd(x1, 18.9, 3.4), fc(x1, 26.6, 3.4), fd(x1, 34.5, 3.4)], sockel=.7); mauer((x0, y1), (x0, y0), *G, [fd(x0, 34.2, 3.4), fc(x0, 26.65, 3.4), fd(x0, 18.9, 3.4)], sockel=.7)
mauer((x1, y1), (x0, y1), *G, tueren=[(.15, y1, dict(z=Z, b=8.2, h=12.6, tiefe=.6))], sockel=.7)
H.boden(ring4((x0, y0, x1, y1)), Z, 'kirchenboden', (.98, .93, .86)); joche([x0, p0, p1, x1], ys, ZK, [ST, ST + .55, ST])
for y in ys[1:-1]: [pfeiler(p, y, Z, ZK, .56, 'acht') for p in (p0, p1)]; [dienst(x, y, Z, ZK) for x in (x0 + .12, x1 - .12)]
for y in (y0 + .1, y1 - .1): [dienst(x, y, Z, ZK, .2) for x in (p0, p1)]
ZE, YE = Z + 4.5, 14.3; xs = 8.05; empore(x0, x1, y0, YE, Z, ZE, [(X + v, YE - .35) for v in (-6.6, -2.2, 2.2)], stoff='k_apostel', brfarbe=(.44, .31, .20), luecke=(xs - .8, xs + .8)); yf = emporentreppe(xs, YE, Z, ZE, 1.6, seiten=(-1, 1)); orgel(X, y0 + .05, ZE, 7.0, 8.2, 1.4)
bankblock(X + 1.05, X + 3.35, 17.0, 36.0, Z); bankblock(X - 3.35, X - 1.05, 17.0, 36.0, Z); bankblock(-8.2, X - 5.7, 17.0, 36.0, Z); bankblock(X + 5.7, 8.2, 25.6, 36.0, Z)
kanzel(X - 3.35, 30.5, Z); [H.leuchter(X, y, ZK + ST + .3, Z + 4.6, 1.15, 12, 520) for y in (19, 26.6, 34.2)]; [ampel(x, y, ZK + ST - .1, Z + 4.4, 120, .2) for x in (-6.7, 6.8) for y in (19, 26.6, 34.2)]; [ampel(x, 12.0, ZE - .5, Z + 3.0, 40, .14) for x in (-5, 5)]; [ampel(x, 12.4, ZK + ST - .4, ZE + 3.2, 90, .18) for x in (-6, 6)]
[H.fuelllicht((X, y, Z + 6.5), 420, r=1.5) for y in (17, 25, 33)]; H.fuelllicht((X, 14.9, ZE + 4), 160, r=1.5); H.fuelllicht((-3, 12, Z + 3), 45)

# ---------- Chor
H.gruppe('chor', [(-6.6, 38.45, Z - 1, 6.8, 58, 15.5)], ['schiff', 'turm'], px=2048, tag=1.05)
cx0, cx1, c0, c1 = -5.95, 6.25, 38.9, 53.6; E = [(cx1, c1), (2.75, 57.1), (-2.25, 57.15), (cx0, c1)]; ss = lambda x, y, z=3.6: (x, y, z, 1.75, 8.6, ('glas_a', 'glas_b')); so = lambda x, y, z=3.6: (x, y, z, 1.75, 8.6, ('glas_c', 'glas_c')); G = [Z, 14.4]
mauer((cx0, c0), (cx1, c0), *G, tueren=[(.15, c0, dict(z=Z, b=8.2, h=12.6, tiefe=.02))]); mauer((cx1, c0), E[0], *G, [so(cx1, 41.1), ss(cx1, 46.2), so(cx1, 51.2)]); mauer(E[3], (cx0, c0), *G, [so(cx0, 51.2), ss(cx0, 46.2), so(cx0, 41.1)])
for a_, b_ in zip(E, E[1:]): m_ = (np.array(a_) + b_) / 2; mauer(a_, b_, *G, [ss(*m_)])
cb = [c0, 43.7, 48.7, c1]; joche([cx0, cx1], cb, ZK, ST); chorschluss(E, ZK, ST); [dienst(x, y, Z, ZK, .13) for y in cb[1:-1] for x in (cx0 + .1, cx1 - .1)]; [dienst(x * .985 + .15 * .015, y - .1, Z, ZK, .13) for x, y in E]
H.boden([(cx0, 40.1), (cx1, 40.1)] + E, ZC, 'kirchenboden', (.98, .93, .86)); H.boden([(cx0, 38.3), (cx1, 38.3), (cx1, 39.2), (cx0, 39.2)], Z, STEINART, SAND); H.treppe((.15, 39.2), (0, 1), cx1 - cx0, Z, ZC, .3, 3, STEINART, SAND)
zp = ZC + .32; H.quader(-2.6, 51.6, ZC, 2.9, 56.2, zp, STEINART, SAND); H.klotz(-2.6, 51.6, 2.9, 56.2, ZC, zp); H.quader(-2.9, 51.25, ZC, 3.2, 56.2, ZC + .16, STEINART, SAND); mensa(.15, 53.4, zp, 2.8); fluegelaltar(.15, 54.2, zp + .95, 3.3); H.quader(-1.2, 54.1, zp, 1.5, 54.6, zp + .96, STEINART, SAND)
taufstein(-3.4, 42.2, ZC); H.quader(4.2, 41.6, ZC, 4.7, 42.1, ZC + 1.2, 'holz', DUNKEL, kol=True); H.quader(4.1, 41.45, ZC + 1.2, 4.8, 42.15, ZC + 1.26, 'holz', EICHE)
def gestuehl(x, s_, a, b, z, n):   # Chorgestühl an der Wand, Blick zur Mitte
    d = (b - a) / n; H.quader(x, a, z, x + s_ * .06, b, z + 2.5, 'holz', EICHE); H.quader(x, a - .05, z + 2.5, x + s_ * .75, b + .05, z + 2.6, 'holz', DUNKEL, unten=True); H.quader(x, a, z + .43, x + s_ * .5, b, z + .48, 'holz', EICHE, unten=True); [H.quader(x, a + i * d - .03, z, x + s_ * .6, a + i * d + .03, z + 1.1, 'holz', DUNKEL) for i in range(n + 1)]; [H.quader(x + s_ * .06, a + (i + .14) * d, z + 1.2, x + s_ * .09, a + (i + .86) * d, z + 2.3, 'holz', (.52, .35, .22)) for i in range(n)]; H.klotz(min(x, x + s_ * .62), a, max(x, x + s_ * .62), b, z, z + 2.5)
gestuehl(cx0 + .02, 1, 44.3, 48.1, ZC, 6); gestuehl(cx1 - .02, -1, 44.3, 48.1, ZC, 6); H.leuchter(.15, 46.2, ZK + ST - .1, ZC + 4.4, 1.0, 10, 420); [ampel(x, 51.4, ZK + ST * .7, ZC + 4.2, 110, .17) for x in (-4.3, 4.6)]; H.fuelllicht((.15, 47, ZC + 6), 230, r=1.5); H.fuelllicht((.15, 51.2, ZC + 3.4), 70, r=1.)
H.haustuer(0, 2, 'tuerholz', (.40, .28, .18), 3)
H.weg((-.3, -2, 0), (-.3, 2, Z), (-.35, 7, Z), (-.35, 11, Z), (0, 16, Z), (0, 37.3, Z), (0, 38.9, Z), (0, 40.6, ZC), (-1, 47, ZC), (-1, 50.4, ZC), (3.6, 49.6, ZC), (1.5, 41, ZC), (1.5, 38.6, Z), (1.0, 37.2, Z), (X + 5.25, 37.2, Z), (X + 5.25, 33, Z), (X + 5.25, 24.7, Z), (xs, 24.3, Z), (xs, yf + .5, Z), (xs, YE + .1, ZE), (xs, YE - .8, ZE), (4.6, YE - .8, ZE), (1.8, YE - .7, ZE), (-6.5, YE - .8, ZE), (4.6, YE - .8, ZE), (xs, YE - .8, ZE), (xs, YE + .1, ZE), (xs, yf + .5, Z), (xs, 24.3, Z), (6.0, 24.5, Z), (5.9, 16.2, Z), (0, 16.0, Z), (-.35, 11, Z), (-.35, 7, Z), (-.3, 1.9, Z))
H.kamera('turm', (1.3, 1.2, Z + 1.65), (-.8, 9, Z + 2.2), 82); H.kamera('schiff', (X, 15.6, Z + 1.65), (X, 50, Z + 4.6), 80); H.kamera('orgel', (X, 31, Z + 1.65), (X, 10, Z + 6.4), 72); H.kamera('chor', (-1.8, 41.0, ZC + 1.65), (.9, 55, ZC + 3.6), 82); H.kamera('empore', (-7.6, 13.4, ZE + 1.65), (2, 38, ZE + .8), 80); H.kamera('seite', (7.0, 36.8, Z + 1.65), (-4, 18, Z + 4.4), 82)
