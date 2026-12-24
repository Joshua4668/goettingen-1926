# Paulinerkirche als Universitätsbibliothek: seit 1812 trennt eine Zwischendecke die gotische Kirche. Unten Ausleihe und Kataloge, oben der Historische Saal.
# Belegt: Zwischendecke, Saal im Obergeschoss, Büsten Göttinger Gelehrter und Gipsabgüsse. Anordnung der Regale, Treppe und Möbel geschätzt.
for f_ in ('hilfen', 'kirche'): exec(open(HIER + f'/{f_}.py', encoding='utf8').read())
MARMOR = (.86, .80, .72)
def bueste(a, b, z, h=1.15, farbe=(.95, .92, .86), sockel=MARMOR, g=1., klotz=True, blick=0):
    """Marmorbüste auf Stele"""
    if h: H.quader(a - .24, b - .24, z, a + .24, b + .24, z + .1, 'marmor', sockel); H.quader(a - .18, b - .18, z + .1, a + .18, b + .18, z + h - .06, 'marmor', sockel); H.quader(a - .22, b - .22, z + h - .06, a + .22, b + .22, z + h, 'marmor', sockel, unten=True)
    c, s = math.cos(blick), math.sin(blick); o = lambda x, y, u: (a + (x * c - y * s) * g, b + (x * s + y * c) * g, z + h + u * g)
    H.dreh(a, b, z + h, [(.10 * g, 0), (.10 * g, .03 * g), (.05 * g, .07 * g), (.05 * g, .10 * g)], 'stuck', farbe, 14); m = 16; P = []
    lagen = [(.10, .07, .09, 0), (.20, .115, .16, 0), (.245, .13, .26, -.005), (.21, .12, .34, -.005), (.085, .08, .385, .0), (.062, .068, .43, .008), (.066, .078, .47, .02), (.082, .098, .53, .022), (.090, .108, .60, .012), (.080, .098, .67, .002), (.045, .055, .72, -.005), (.004, .004, .735, -.005)]   # (halbe Breite, halbe Tiefe, Höhe, vor)
    for x, y, u, v in lagen: P += [o(x * math.cos(w), v + y * math.sin(w), u) for w in np.arange(m) / m * 2 * math.pi]
    H.netz('stuck', P, [[k * m + i, k * m + (i + 1) % m, k * m + m + (i + 1) % m, k * m + m + i] for k in range(len(lagen) - 1) for i in range(m)], farbe, weich=True, dichte=.9)
    H.netz('stuck', [o(-.014, .112, .60), o(.014, .112, .60), o(.02, .125, .535), o(-.02, .125, .535), o(0, .152, .548), o(0, .122, .605)], [[1, 0, 5], [0, 3, 4, 5], [2, 1, 5, 4], [3, 2, 4]], farbe, dichte=.9)   # Nase
    if klotz: H.klotz(a - .24, b - .24, a + .24, b + .24, z, z + h + .6)
T = H.ort['tueren'][0]; Z = T['z']; ZN = .46; ZH, Z1 = 5.2, 5.7; WE, BR = (.97, .96, .91), (.50, .33, .21); A0, A1, B0, B1 = -21.9, 9.4, .45, 19.2; N0, N1 = 4.0, 15.6; XS = [A0, -14.85, -8.75, -2.9, 3.1, A1]; XM = [(p + q) / 2 for p, q in zip(XS, XS[1:])]
H.umriss([(A0 - .15, B0 - .15), (A1 + .15, B0 - .15), (A1 + .15, B1 + .15), (A0 - .15, B1 + .15)], Z - .3, 14.6); H.umriss([(A0, N0), (A1, N0), (A1, N1), (A0, N1)], 14.5, 18.2)
gd = ('glas_d', 'glas_d')

# ---------- unten: Ausleihe
H.gruppe('ausleihe', [(-12.4, -1, Z - 1, 9.7, 19.6, 5.45)], ['saal'], px=4096, tag=2.5); U0 = -11.8; UN = lambda a: (a, 0, 0)
unten = lambda a, b: (a, b, 2.75, 1.7, 2.1, 'glas_d'); mauer((U0, B0), (A1, B0), Z, ZH, [unten(a, B0) for a in (-5.8, 6.2)], [(0, B0, dict(z=Z, b=T['breite'], h=T['hoehe'], art='eckig', tiefe=.35))], WE); mauer((A1, B0), (A1, B1), ZN, ZH, farbe=WE, sockel=.6); mauer((A1, B1), (U0, B1), ZN, ZH, [unten(a, B1) for a in (.5, -5.2)], farbe=WE); mauer((U0, B1), (U0, B0), ZN, ZH, farbe=WE, sockel=.6)
S0, S1, SY = -1.7, 1.7, 1.5; H.boden([(U0, B0), (S0, B0), (S0, SY + .6), (S1, SY + .6), (S1, B0), (A1, B0), (A1, B1), (U0, B1)], ZN, 'kirchenboden', (.95, .90, .82)); H.boden([(S0, B0), (S1, B0), (S1, SY), (S0, SY)], Z, 'platten', (.95, .92, .86)); H.treppe((0, SY), (0, 1), 3.4, Z, ZN, .3, 2, STEINART, SAND, wangen=False)
for s_ in (-1, 1): platte(STEINART, [(s_ * 1.7, B0, Z), (s_ * 1.7, SY + .6, Z), (s_ * 1.7, SY + .6, ZN), (s_ * 1.7, B0, ZN)], (-s_, 0, 0), SAND)
LO = [(7.5, 5.6), (A1, 5.6), (A1, 13.3), (7.5, 13.3)]; H.decke(ring4((U0, B0, A1, B1)), ZH, 'holz', (.70, .50, .33), [LO])
for b in (N0, 9.8, N1): H.quader(U0, b - .17, ZH - .42, 7.4 if b == 9.8 else A1, b + .17, ZH - .002, 'holz', BR, unten=True)
for a in np.arange(U0 + .9, A1, 1.5): H.quader(a - .1, B0, ZH - .2, a + .1, B1 if a < 7.3 else 5.5, ZH - .003, 'holz', BR, unten=True)
for a in XS[2:5]: [pfeiler(a, b, ZN, ZH - .42, .42, 'acht') for b in (N0, N1)] ; H.dreh(a, 9.8, ZN, [(.30, 0), (.30, .1), (.18, .2), (.16, 3.7), (.30, 4.3), (.30, ZH - .42 - ZN)], 'holz', BR, 8, .22, weich=False)
ZA = 8.45; n = 31; F0 = 13.3 - n * .3; H.treppe((ZA, F0), (0, 1), 1.75, ZN, Z1, .3, n, 'holz', (.62, .43, .28), (.50, .34, .22)); H.gelaender([(7.55, F0, ZN + .1), (7.55, 13.3, Z1)], .95, 'holz', BR, (.66, .46, .30), .19); H.quader(7.4, 5.5, ZH, 7.5, 13.35, Z1 - .003, 'holz', BR); H.quader(7.4, 5.5, ZH, A1, 5.6, Z1 - .003, 'holz', BR); H.quader(7.4, 13.3, ZH, A1, 13.35, Z1 - .003, 'holz', BR)
platte('kalk', [(A1, 5.6, ZH - .01), (A1, 13.3, ZH - .01), (A1, 13.3, Z1), (A1, 5.6, Z1)], (-1, 0, 0), WE)
# Theke, Katalog, Regale
H.quader(-7.8, 7.2, ZN, -3.6, 7.9, ZN + 1.02, 'holz', BR, kol=True); H.quader(-7.9, 7.1, ZN + 1.02, -3.5, 8.0, ZN + 1.08, 'holz', EICHE, unten=True); lampenschirm(-7.2, 7.55, ZN + 1.08); lampenschirm(-4.2, 7.55, ZN + 1.08); [H.quader(-6.2 + i * .05, 7.4, ZN + 1.08 + i * .06, -5.8 + i * .05, 7.7, ZN + 1.14 + i * .06, 'holz', f) for i, f in enumerate(((.55, .20, .16), (.25, .36, .30), (.62, .48, .26)))]
def katalog(a0, b0, a1, b1, z, n):
    """Zettelkasten: Schubladen zur Seite n"""
    H.quader(a0, b0, z, a1, b1, z + 1.35, 'holz', EICHE, kol=True); H.quader(a0 - .04, b0 - .04, z + 1.35, a1 + .04, b1 + .04, z + 1.41, 'holz', BR, unten=True); m = round((a1 - a0) / .30); y = b0 if n < 0 else b1
    for i in range(m):
        for j in range(5): x = a0 + (i + .5) * (a1 - a0) / m; zz = z + .28 + j * .2; H.quader(x - .125, min(y, y + n * .02), zz, x + .125, max(y, y + n * .02), zz + .165, 'holz', (.70, .50, .32), dichte=.3); H.quader(x - .03, min(y + n * .02, y + n * .04), zz + .06, x + .03, max(y + n * .02, y + n * .04), zz + .10, 'gold', GOLD, dichte=.2)
katalog(-1.6, 11.2, 1.4, 11.7, ZN, -1); katalog(-1.6, 11.7, 1.4, 12.2, ZN, 1); katalog(3.4, 11.2, 5.8, 11.7, ZN, -1); katalog(3.4, 11.7, 5.8, 12.2, ZN, 1)
[regal(U0, b, (1, 0), 2.7, ZN, 3.1) for b in (2.4, 5.6, 8.8, 12.0, 15.2, 18.0)]; [regal(a, B1, (0, -1), 2.6, ZN, 3.1) for a in (-9.2, -2.3, 3.6)]; regal(-9.6, B0, (0, 1), 2.6, ZN, 3.1)
stuhl.z = ZN; [tisch(a - 1.1, 15.9 + .2, a + 1.1, 17.1, ZN) or lampenschirm(a, 16.6, ZN + .78) or [stuhl(a + d, 15.7, 0) or stuhl(a + d, 17.5, math.pi) for d in (-.6, .6)] for a in (-5.6, .1)]
[ampel(a, b, ZH, ZN + 3.0, 70, .18) for a in (-5.8, .1, 5.0) for b in (6.9, 13.0)]; [ampel(a, 2.4, ZH, ZN + 3.0, 45, .16) for a in (-5.8, .1, 6.)]; [H.fuelllicht((a, b, ZN + 3.2), 75, r=1.) for a in (-6, .1, 5.5) for b in (7, 13)]; H.haustuer(0, 2, 'tuerholz', (.38, .27, .18), 3); gemaelde('rektor', (A1, 3.0, ZN + 2.4), (-1, 0), 1.3)

# ---------- oben: Historischer Saal
H.gruppe('saal', [(-22.4, -1, 5.45, 9.7, 19.6, 19)], ['ausleihe'], px=4096, tag=1.35); GO = (.86, .72, .40); oben = lambda x, y: (x, y, Z1 + 1.15, 1.75, 4.7, gd); ZS_, SS = Z1 + 4.9, 3.75; ZM, SM = Z1 + 5.6, 6.2; AR = lambda a: dict(z=Z1, b=4.55, h=6.9, tiefe=.62)
mauer((A0, B0), (A1, B0), Z1, 14.6, [oben(a, B0) for a in (-18.0, -11.7, -5.8, 0.1, 6.2)], farbe=WE); mauer((A1, B1), (A0, B1), Z1, 14.6, [oben(a, B1) for a in (6.2, .5, -5.2, -11.7, -18.0)], farbe=WE); mauer((A1, B0), (A1, N0), Z1, 14.6, farbe=WE); mauer((A1, N0), (A1, N1), Z1, 18.2, farbe=WE); mauer((A1, N1), (A1, B1), Z1, 14.6, farbe=WE); mauer((A0, B1), (A0, N1), Z1, 14.6, farbe=WE); mauer((A0, N1), (A0, N0), Z1, 18.2, [(A0, 12.9, Z1 + 1.6, 1.75, 6.4, gd), (A0, 6.9, Z1 + 1.6, 1.75, 6.4, gd)], farbe=WE); mauer((A0, N0), (A0, B0), Z1, 14.6, farbe=WE)
mauer((A1, N1), (A0, N1), Z1, 18.2, tueren=[(a, N1, AR(a)) for a in XM[::-1]], farbe=WE); mauer((A0, N0), (A1, N0), Z1, 18.2, tueren=[(a, N0, AR(a)) for a in XM], farbe=WE); I0, I1 = N0 - .62, N1 + .62; mauer((A1, I0), (A0, I0), Z1, 14.6, tueren=[(a, I0, dict(AR(a), tiefe=.01)) for a in XM[::-1]], farbe=WE); mauer((A0, I1), (A1, I1), Z1, 14.6, tueren=[(a, I1, dict(AR(a), tiefe=.01)) for a in XM], farbe=WE)
joche(XS, [N0, N1], ZM, SM, WE); joche(XS, [B0, I0], ZS_, SS, WE); joche(XS, [I1, B1], ZS_, SS, WE); [gurt((a, y0), (a, y1), z, s_) for a in XS[1:-1] for y0, y1, z, s_ in ((N0, N1, ZM, SM), (B0, I0, ZS_, SS), (I1, B1, ZS_, SS))]; [dienst(a, b, Z1, ZM, .13) for a in XS[1:-1] for b in (N0 + .08, N1 - .08)]
H.boden(ring4((A0, B0, A1, B1)), Z1, 'dielen', (.88, .68, .47), [LO]); H.gelaender([(7.44, 13.3, Z1), (7.44, 5.52, Z1)], .95, 'holz', BR, (.66, .46, .30), .19); H.gelaender([(7.44, 5.52, Z1), (A1 - .02, 5.52, Z1)], .95, 'holz', BR, (.66, .46, .30), .19)
# Büchernischen in den Seitenschiffen: Regale Rücken an Rücken zwischen den Fenstern
for a in XS[1:-1]:
    for y in (B0 + 1.12, B1 - 1.12): regal(a - .02, y, (-1, 0), 2.1, Z1, 3.2); regal(a + .02, y, (1, 0), 2.1, Z1, 3.2)
for y in (B0 + 1.12, B1 - 1.12): regal(A0, y, (1, 0), 2.1, Z1, 3.2); regal(A1, y, (-1, 0), 2.1, Z1, 3.2)
[regal(A0, y, (1, 0), 2.6, Z1, 3.2) for y in (4.0 + .3 + 5.6 - .1,)]; [bueste(a, b + s_ * .55, Z1, 1.15) for a in XS[1:-1] for b, s_ in ((N0, 1), (N1, -1))]
stuhl.z = Z1
for a0, a1 in ((-19.4, -15.4), (-13.8, -9.8), (-7.8, -3.8), (-1.8, 2.2)):
    tisch(a0, 9.1, a1, 10.5, Z1, .78, EICHE); [lampenschirm(a, 9.8, Z1 + .78) for a in (a0 + .9, a1 - .9)]; [stuhl(a, 8.8, 0) or stuhl(a, 10.8, math.pi) for a in np.linspace(a0 + .5, a1 - .5, 4)]; H.klotz(a0, 8.6, a1, 11.0, Z1, Z1 + .9); k = H.r.uniform(.4, .6); a = a0 + (a1 - a0) * k; H.quader(a - .2, 9.4, Z1 + .78, a + .2, 9.95, Z1 + .83, 'holz', (.55, .20, .16)); platte('stuck', [(a - .19, 9.42, Z1 + .835), (a + .19, 9.42, Z1 + .835), (a + .19, 9.93, Z1 + .835), (a - .19, 9.93, Z1 + .835)], (0, 0, 1), (.96, .92, .82))
def globus(a, b, z, f): H.dreh(a, b, z, [(.34, 0), (.34, .06), (.07, .16), (.05, .55), (.0, .56)], 'holz', BR, 12, .3); H.dreh(a, b, z + 1.0, [(0, -.42), (.21, -.364), (.364, -.21), (.42, 0), (.364, .21), (.21, .364), (0, .42)], 'stuck', f, 20); H.dreh(a, b, z + .96, [(.44, 0), (.50, 0), (.50, .05), (.44, .05)], 'holz', EICHE, 24)
globus(4.4, 7.4, Z1, (.62, .74, .74)); globus(4.4, 12.0, Z1, (.86, .74, .50)); [H.leuchter(a, 9.8, ZM + SM - .15, Z1 + 3.9, 1.1, 12, 420) for a in (XM[0], XM[1], XM[2], XM[3])]; [ampel(a, b, ZS_ + SS - .2, Z1 + 3.5, 70, .16) for a in XM for b in (2.0, 17.6)]; [H.fuelllicht((a, 9.8, Z1 + 6), 190, r=1.4) for a in (-17, -9, -1, 6)]
H.weg((0, -2.2, 0), (0, 1.0, Z), (0, 3.2, ZN), (0, 6.0, ZN), (-2.4, 9.0, ZN), (-9.6, 9.0, ZN), (-2.4, 9.0, ZN), (3.0, 8.6, ZN), (5.0, 3.0, ZN), (ZA, 3.0, ZN), (ZA, F0 - .2, ZN), (ZA, 13.4, Z1), (8.2, 14.3, Z1), (3.4, 13.4, Z1), (-20.4, 13.0, Z1), (-20.6, 7.4, Z1), (-18.4, 7.0, Z1), (-18.4, 2.2, Z1), (-18.4, 6.6, Z1), (.1, 6.8, Z1), (.1, 2.2, Z1), (.1, 6.8, Z1), (5.8, 9.8, Z1), (5.8, 14.2, Z1), (8.2, 14.3, Z1), (ZA, 13.4, Z1), (ZA, F0 - .2, ZN), (ZA, 3.0, ZN), (4.0, 3.0, ZN), (0, 3.2, ZN), (0, 1.0, Z))
H.kamera('ausleihe', (5.0, 5.4, ZN + 1.65), (-9, 10.2, ZN + 1.5), 86); H.kamera('katalog', (-9.6, 14.2, ZN + 1.65), (6, 8.6, ZN + 1.9), 84); H.kamera('saal', (5.4, 10.0, Z1 + 1.65), (-22, 9.7, Z1 + 3.8), 84); H.kamera('rueckblick', (-20.6, 7.2, Z1 + 1.65), (8, 11.5, Z1 + 3.6), 84); H.kamera('nische', (-5.6, 7.4, Z1 + 1.65), (-7.6, .4, Z1 + 1.9), 82)
