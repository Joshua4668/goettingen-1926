# Universitäts-Reitstall: eine große Reithalle mit offenem Dachstuhl, Sandboden, Bande und Zuschauerempore. Frei erfunden, Fenster wie außen.
t = H.ort['tueren'][0]; Z = t['z']; A0, A1, B0, B1 = -22.6, 22.8, .7, 17.3; HO = Z + 6.6; W, HB = (.90, .84, .72), (.55, .36, .23)
H.umriss([(A0 - .2, .25), (A1 + .2, .25), (A1 + .2, B1 + .2), (A0 - .2, B1 + .2)], Z - .3, HO + 5)
H.gruppe('halle', [(A0 - 1, -1, Z - 1, A1 + 1, B1 + 1, HO + 6)], px=4096, tag=1.6, lampe=1.8)
fe = lambda u: dict(u=u, z=Z + 3.0, b=1.55, h=2.9, art='rund', glas='scheibe', tiefe=.3)
ring = [(A0, B0), (A1, B0), (A1, B1), (A0, B1)]
H.wand(ring[0], ring[1], Z, HO, 'kalk', W, [dict(u=t['a'] - A0, z=Z, b=t['breite'], h=t['hoehe'], tuer=True, tiefe=.6)] + [fe(a - A0) for a in (-18.7, -14.5, -10.3, -6.4, 6.4, 10.2, 14.4, 18.5)])
H.wand(ring[1], ring[2], Z, HO, 'kalk', W, [fe(b - B0) for b in (4.3, 9, 13.7)]); H.wand(ring[2], ring[3], Z, HO, 'kalk', W, [fe(A1 - a) for a in (-18.3, -12.2, -6, .1, 6.2, 12.4, 18.5)]); H.wand(ring[3], ring[0], Z, HO, 'kalk', W, [fe(B1 - b) for b in (4.3, 9, 13.7)])
H.boden(ring, Z, 'kalk', (.62, .47, .32))   # Reitsand
# offener Dachstuhl: Schalung, Binder alle 4,5 m
F = Z + 11.2; m = (B0 + B1) / 2
H.netz('brett', [(A0, B0, HO), (A1, B0, HO), (A1, m, F), (A0, m, F), (A0, B1, HO), (A1, B1, HO)], [[0, 3, 2, 1], [3, 4, 5, 2]], (.50, .36, .25)); [H.netz('kalk', [(a, B0, HO), (a, B1, HO), (a, m, F)], [[0, 2, 1] if a == A1 else [0, 1, 2]], W) for a in (A0, A1)]
for a in np.arange(A0 + 2.5, A1, 5.05):
    e = .13; H.quader(a - e, B0, HO - .3, a + e, B1, HO, 'holz', HB, unten=True); H.quader(a - e, m - e, HO, a + e, m + e, F, 'holz', HB)
    for s_ in (-1, 1): y = m + s_ * (B1 - m); q = [(.13, -.14), (.13, .14), (-.13, .14), (-.13, -.14)]; H.leiste([(a, y, HO - .05), (a, m, F - .15)], q, 'holz', HB); H.leiste([(a, m, HO + 1.0), (a, m + s_ * 4.2, HO + 2.2)], q, 'holz', HB)
# Bande um die Bahn, vorn in der Mitte offen
b0, b1, a0, a1 = 3.2, B1 - .6, A0 + 5.2, A1 - .6
for p, q in (((a0, b0), (-1.8, b0)), ((1.8, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0))): H.gelaender([(*p, Z), (*q, Z)], 1.25, 'bruestung', HB, (.48, .33, .22))
# Empore links mit Treppe
E_, G0 = Z + 3.2, B0 + 6.3; H.boden([(A0, G0), (A0 + 4.6, G0), (A0 + 4.6, B1), (A0, B1)], E_, 'dielen', (.8, .7, .6)); H.decke([(A0, G0), (A0 + 4.6, G0), (A0 + 4.6, B1), (A0, B1)], E_ - .3, 'brett', (.6, .45, .33)); H.quader(A0 + 4.45, G0, E_ - .3, A0 + 4.6, B1, E_ + .02, 'holz', HB, unten=True); H.quader(A0, G0 - .1, E_ - .3, A0 + 4.6, G0 + .05, E_ - .001, 'holz', HB, unten=True)
for b in (G0 + .2, 10.2, 13.3, B1 - .2): H.quader(A0 + 4.2, b - .11, Z, A0 + 4.42, b + .11, E_ - .3, 'holz', HB, kol=True)
H.gelaender([(A0 + 4.5, B1, E_), (A0 + 4.5, G0 + .05, E_), (A0 + 1.95, G0 + .05, E_)], 1.0, 'holz', stab=(.55, .38, .26))
top = H.treppe((A0 + .95, B0 + 1.5), (0, 1), 1.8, Z, E_, .25, 19, 'holz', (.62, .44, .30)); H.gelaender([(A0 + 1.85, B0 + 1.6, Z + .1), (A0 + 1.85, G0 - .1, E_)], .95, 'holz', stab=(.55, .38, .26))
for b in (9.6, 12.0, 14.4): H.quader(A0 + 1.4, b - .9, E_ + .42, A0 + 1.8, b + .9, E_ + .48, 'holz', HB, kol=True, unten=True); [H.quader(A0 + 1.45, b + s_ * .7 - .04, E_, A0 + 1.75, b + s_ * .7 + .04, E_ + .42, 'holz', HB) for s_ in (-1, 1)]
for a in (-12, 0, 12): H.leuchter(a, m, HO, Z + 4.6, 1.1, 8, 420, (.35, .33, .32))
H.haustuer(0, 2, 'tuerholz', (.40, .28, .20), 4)
H.weg((0, -2, 0), (0, 2, Z), (-10, 1.9, Z), (A0 + 3.4, 1.4, Z), (A0 + .95, B0 + .7, Z), (A0 + .95, G0 + .8, E_), (A0 + 3, G0 + .8, E_), (A0 + 3, 13, E_), (A0 + 3, G0 + .8, E_), (A0 + .95, G0 + .8, E_), (A0 + .95, B0 + .7, Z), (A0 + 3.4, 1.4, Z), (0, 2, Z), (0, 6, Z), (12, 9, Z), (0, 6, Z), (0, 2, Z))
H.kamera('halle', (-15, 4.2, Z + 1.65), (14, 11, Z + 2.6), 80); H.kamera('empore', (A0 + 2.5, 15, E_ + 1.65), (10, 6, Z + 1), 80); H.kamera('eingang', (12, 14, Z + 1.65), (-14, 3, Z + 2.5), 80)
