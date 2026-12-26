"""Bauteile für begehbare Häuser: Fensterrahmen und Scheiben, Haustür mit Flügel, Treppenteile, wenige Möbel um 1926.
Die Möbelauswahl ist mit Absicht klein (Joshua: weniger ist mehr). Zwei Betten nebeneinander ergeben ein Doppelbett.
Ergebnis: innen_module.glb, im Spiel karte/innen/module.glb.

Wie bei den Fassaden schaut jedes Teil nach -Y: Rückseite an der Wand bei y=0, der Raum liegt bei negativem y, z zeigt nach oben.
MASS nennt Breite, Tiefe und Höhe der Möbel, damit geo_in/innen.py sie aufstellen kann (landet in innen_mass.json).
"""
import bpy, os, json, math, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import geo
from geo import Geo, T, build
geo.STEIN = [1, 1, 1]
G = Geo(); R = np.random.default_rng(1926); MASS = {}
EICHE, NUSS, KIEFER, WEISS = (.62, .42, .25), (.44, .27, .17), (.82, .62, .40), (.95, .92, .84)
GRUEN, SCHWARZ, MESSING, LEINEN = (.30, .42, .33), (.13, .13, .14), (.88, .68, .30), (.94, .90, .82)


def teil(name, b=0, t=0, h=0):
    G.g = name
    if b: MASS[name] = [b, t, h]


def k(mat, x0, x1, t0, t1, z0, z1, c=(1, 1, 1), f=.012, along=None):
    """Kasten: x von links nach rechts, t Tiefe in den Raum hinein, z Höhe"""
    G.box(mat, ((x0 + x1) / 2, -(t0 + t1) / 2, (z0 + z1) / 2), (x1 - x0, t1 - t0, z1 - z0), f, c, along=along)


def dreh(mat, prof, x, t, z, n=10, c=(1, 1, 1)): G.lathe(mat, prof, (x, -t, z), n, c)


def bein(x, t, h, c, r=.028): dreh('holz', [(r * .55, 0), (r * .8, h * .12), (r * .6, h * .2), (r * 1.15, h * .55), (r * .7, h * .72), (r * 1.2, h * .78), (r * 1.2, h)], x, t, 0, 8, c)


def dunkler(c, q=.8): return tuple(v * q for v in c)


# ---------- Fenster und Haustür, wie in module.py, aber Scheibe und Flügel getrennt
def einheit(b, h): G.push(np.diag([1 / b, 1, 1 / h, 1.]))


EN = (.93, .90, .82)


def rahmen(b, h, t, d):
    for s in (-1, 1): G.box('holz', (s * (b / 2 - t / 2), -d / 2, h / 2), (t, d, h), .012, EN)
    for z in (t / 2, h - t / 2): G.box('holz', (0, -d / 2, z), (b, d, t), .012, EN)


GLAS = [(.07, .12, .16)] * 2 + [(.34, .46, .54)] * 2
teil('fensterrahmen'); einheit(.84, 1.36); rahmen(.84, 1.36, .075, .075); G.box('holz', (0, -.03, .68), (.055, .05, 1.3), .01, EN)
[G.box('holz', (0, -.025, z), (.76, .035, .035), .006, EN) for z in (.47, .90)]; G.box('holz', (0, -.07, -.0), (.94, .15, .06), .012, EN); G.pop()
teil('kreuzrahmen'); einheit(.84, 1.36); rahmen(.84, 1.36, .075, .075); G.pop()   # ohne Sprossen, sitzt hinter den Steinkreuzen des Alten Rathauses
teil('scheibe'); einheit(.84, 1.36); G.quad('glas', [(-.40, -.012, .04), (.40, -.012, .04), (.40, -.012, 1.32), (-.40, -.012, 1.32)], None, GLAS); G.pop()
teil('fensterrahmen_fern')
for mat, x0, x1, z0, z1, y, c in [('holz', s * .455 - .045, s * .455 + .045, 0, 1, .07, EN) for s in (-1, 1)] + [('holz', -.5, .5, z, z + .055, .07, EN) for z in (0, .945)] + [('holz', -.035, .035, .05, .95, .05, EN)]:
    G.quad(mat, [(x0, -y, z0), (x1, -y, z0), (x1, -y, z1), (x0, -y, z1)], None, c)
teil('steinrahmen'); einheit(1.0, 1.65); rahmen(1.0, 1.65, .07, .06); G.box('holz', (0, -.025, .82), (.055, .045, 1.6), .01, EN); G.box('holz', (0, -.03, 1.12), (.9, .045, .05), .008, EN); G.box('holz', (0, -.02, .58), (.9, .03, .03), .005, EN)
for s in (-1, 1): G.box('stein', (s * .58, -.05, .82), (.17, .10, 1.82), .02, (.98, .95, .90))
G.box('stein', (0, -.09, 1.80), (1.42, .18, .16), .03, (1, .98, .94)); G.box('stein', (0, -.08, -.07), (1.42, .17, .13), .03, (1, .98, .94)); G.pop()
# Rundbogenfenster wie in grossmod.py, für die großen Gebäude: Rahmen und Scheibe getrennt
BR = .65; BK = 2.9 - BR; BOGEN = [(-BR * math.cos(a), BK + BR * math.sin(a)) for a in np.linspace(0, np.pi, 11)]
def bogenpunkt(p, s): return p[0] * s, BK + (p[1] - BK) * (s if p[1] > BK else 1)


teil('rundrahmen'); einheit(1.3, 2.9)
for a, b in zip([(-BR, 0)] + BOGEN, BOGEN + [(BR, 0)]):
    for s, y, t_, d, mat, c, f in ((1.12, -.07, .17, .16, 'stein', (1, 1, 1), .02), (.955, -.04, .06, .06, 'holz', EN, .008)):
        (x0, z0), (x1, z1) = bogenpunkt(a, s), bogenpunkt(b, s); G.beam((x0, y, z0), (x1, y, z1), t_, d, mat, c, f)
G.box('holz', (0, -.04, BK * .5), (.07, .06, BK), .01, EN); G.box('holz', (0, -.04, BK), (1.24, .06, .07), .01, EN)
[G.box('holz', (0, -.035, z), (1.24, .045, .04), .006, EN) for z in (.75, 1.5)]; G.box('stein', (0, -.11, -.07), (1.66, .24, .14), .03, (1, 1, 1)); G.pop()
teil('rundscheibe'); einheit(1.3, 2.9)
for a, b in zip(BOGEN, BOGEN[1:]): G.add('glas', np.array([[(0, -.014, BK), (b[0], -.014, b[1]), (a[0], -.014, a[1])][::-1]]), np.array([[(.5, BK / 2.9), (a[0] / 1.3 + .5, a[1] / 2.9), (b[0] / 1.3 + .5, b[1] / 2.9)]]))
G.quad('glas', [(-BR, -.014, 0), (BR, -.014, 0), (BR, -.014, BK), (-BR, -.014, BK)], [(0, 0), (1, 0), (1, BK / 2.9), (0, BK / 2.9)]); G.pop()
teil('auslagerahmen')
for s in (-1, 1): G.box('holz', (s * .48, -.05, .5), (.045, .1, 1), .008)
for z in (.02, .98): G.box('holz', (0, -.05, z), (1, .1, .045), .008)
for x in (-.16, .16): G.box('holz', (x, -.035, .5), (.022, .06, .96), .005)
G.box('holz', (0, -.035, .76), (.96, .06, .026), .005)
teil('schauscheibe'); G.quad('schauglas', [(-.48, -.012, .02), (.48, -.012, .02), (.48, -.012, .98), (-.48, -.012, .98)], None, [(.10, .13, .14)] * 2 + [(.42, .50, .52)] * 2)
def fern(name, flaechen):
    teil(name + '_fern')
    for mat, x0, x1, z0, z1, y, c in flaechen: G.quad(mat, [(x0, -y, z0), (x1, -y, z0), (x1, -y, z1), (x0, -y, z1)], None, c)
fern('steinrahmen', [('holz', -.03, .03, .03, .97, .05, EN), ('holz', -.45, .45, .66, .70, .05, EN)] + [('stein', s * .58 - .09, s * .58 + .09, -.05, 1.05, .09, (.98, .95, .90)) for s in (-1, 1)] + [('stein', -.7, .7, z, z + .09, .15, (1, .98, .94)) for z in (-.09, 1.04)])
fern('auslagerahmen', [('holz', x - .02, x + .02, 0, 1, .06, (1, 1, 1)) for x in (-.48, -.16, .16, .48)] + [('holz', -.5, .5, z, z + .04, .07, (1, 1, 1)) for z in (0, .96)])
teil('tuerrahmen')
for s in (-1, 1): G.box('stein', (s * .63, -.05, 1.3), (.18, .12, 2.6), .02, (.98, .95, .90))
G.box('stein', (0, -.07, 2.56), (1.5, .17, .2), .03, (1, .98, .94)); G.box('holz', (0, -.03, 2.1), (1.1, .07, .07), .01)
G.quad('glasklar', [(-.5, -.02, 2.12), (.5, -.02, 2.12), (.5, -.02, 2.44), (-.5, -.02, 2.44)], None, (.25, .33, .36)); G.box('stein', (0, -.2, .05), (1.5, .42, .15), .03, (.9, .84, .76))
# Flügel: Angel bei x=0, damit er sich drehen kann. Unten 12 cm kürzer, dort ist die Stufe
teil('tuerblatt'); k('holz', 0, 1.08, 0, .05, .13, 2.08, f=.01, along=2)
for x in (.27, .81):
    for z, h in ((.58, .66), (1.45, .85)):
        for t in (.06, -.012): k('holz', x - .21, x + .21, t - .012, t + .018, z - h / 2, z + h / 2, (1.2, 1.2, 1.2), .012, along=2)
for t in (.095, -.05): G.ball('metall', (.98, -t, 1.05), .035, 8, MESSING)
k('metall', .945, 1.015, -.012, .062, .93, 1.12, MESSING, .006)

# ---------- Ausbau
teil('brett'); G.box('holz', (0, 0, 0), (1, 1, 1), .03, along=0)
teil('fensterbrett')      # Bekleidung innen, Einheit ist die Fensteröffnung
for s in (-1, 1): k('holz', s * .56 - .06, s * .56 + .06, 0, .03, -.03, 1.0, f=.008, along=2)
k('holz', -.66, .66, 0, .04, 1.0, 1.085, f=.01); k('holz', -.68, .68, -.02, .17, -.05, 0, f=.012)
teil('zarge')             # Türrahmen im Haus, lichte Weite .86, Höhe 2.0
for s in (-1, 1):
    k('holz', s * .455 - .025, s * .455 + .025, -.085, .085, 0, 2.03, f=.006, along=2)
    for t in (-.095, .075): k('holz', s * .49 - .06, s * .49 + .06, t, t + .02, 0, 2.05, f=.006, along=2)
k('holz', -.48, .48, -.085, .085, 2.0, 2.05, f=.006)
for t in (-.095, .075): k('holz', -.57, .57, t, t + .025, 2.02, 2.15, f=.008)
teil('innentuer'); k('holz', 0, .84, 0, .04, .015, 1.99, f=.008, along=2)
for t in (.045, -.005):
    for x in (.23, .61):
        for z, h in ((.50, .72), (1.42, .92)): k('holz', x - .14, x + .14, t - .008, t + .008, z - h / 2, z + h / 2, (1.12, 1.12, 1.12), .008, along=2)
for t in (.09, -.05): G.tube('metall', [(.78, -t * .5, 1.02), (.78, -t, 1.02), (.67, -t, 1.02)], .010, 6, MESSING)
teil('baluster'); dreh('holz', [(.020, 0), (.024, .10), (.012, .16), (.026, .38), (.012, .62), (.024, .72), (.018, 1)], 0, 0, 0, 7)
teil('pfosten'); k('holz', -.05, .05, -.05, .05, 0, 1.02, f=.01, along=2); G.ball('holz', (0, 0, 1.08), .062, 8)

# ---------- Schlafen
def bettzeug(x0, x1, c):
    k('stoff', x0 + .05, x1 - .05, .10, .58, .52, .76, LEINEN, .10); k('stoff', x0, x1, .52, 1.96, .50, .80, c, .13)


teil('bett', 1.0, 2.06, 1.15)
k('holz', -.5, .5, 0, .06, 0, 1.0, EICHE, .02); G.box('holz', (0, -.03, 1.02), (.7, .055, .22), .03, EICHE); k('holz', -.5, .5, 1.99, 2.06, 0, .72, EICHE, .02)
for s in (-1, 1): k('holz', s * .47 - .025, s * .47 + .025, .05, 2.0, .22, .44, dunkler(EICHE, .9)); k('holz', s * .46 - .05, s * .46 + .05, -.0, .075, 0, 1.12, dunkler(EICHE), .015, 2)
k('stoff', -.45, .45, .06, 1.98, .34, .56, LEINEN, .05); bettzeug(-.46, .46, (.86, .80, .72))

# ---------- Schränke
teil('schrank', 1.25, .60, 2.05); k('holz', -.60, .60, .02, .57, .10, 1.92, EICHE); k('holz', -.64, .64, 0, .61, 1.92, 2.02, dunkler(EICHE), .025); k('holz', -.62, .62, .0, .59, 0, .12, dunkler(EICHE), .015)
for s in (-1, 1):
    k('holz', s * .295 - .27, s * .295 + .27, .565, .59, .16, 1.88, (.66, .46, .28), .01, 2)
    for z, h in ((.52, .56), (1.36, .92)): k('holz', s * .295 - .19, s * .295 + .19, .58, .605, z - h / 2, z + h / 2, (.74, .53, .33), .018, 2)
    G.ball('metall', (s * .05, -.605, 1.0), .018, 6, MESSING)
    for a, b, z, h in ((.03, .12, 1.0, 1.76), (.47, .56, 1.0, 1.76), (.12, .47, .20, .14), (.12, .47, 1.02, .12), (.12, .47, 1.81, .14)): k('holz', s * .607 - .014, s * .607 + .014, a, b, z - h / 2, z + h / 2, (.66, .46, .28), .008, 2 if h > 1 else 1)   # Rahmen, sonst sieht die Seite wie ein lehnendes Brett aus
teil('kommode', .98, .50, .84); k('holz', -.46, .46, .02, .47, .08, .80, NUSS); k('holz', -.49, .49, 0, .50, .80, .84, dunkler(NUSS), .012)
for z in (.22, .45, .68):
    k('holz', -.42, .42, .46, .49, z - .10, z + .10, (.55, .35, .22), .012, 0); [G.ball('metall', (x, -.50, z), .02, 6, MESSING) for x in (-.24, .24)]
for x in (-.42, .42):
    for t in (.06, .43): bein(x, t, .09, dunkler(NUSS), .03)

# ---------- Sitzen und Tische
teil('zimmerstuhl', .46, .48, .94)
for x in (-.19, .19): k('holz', x - .02, x + .02, .02, .06, 0, .94, EICHE, .008, 2); k('holz', x - .02, x + .02, .42, .46, 0, .44, EICHE, .008, 2)
k('holz', -.22, .22, .02, .48, .43, .47, (.70, .50, .31), .012); [k('holz', -.18, .18, .025, .05, z, z + .07, EICHE, .008) for z in (.60, .74, .87)]; k('holz', -.18, .18, .43, .45, .20, .23, EICHE, .005)
teil('sofa', 1.80, .84, 1.0); SO = (.28, .38, .33); k('stoff', -.76, .76, .18, .80, .22, .46, SO, .05); k('stoff', -.78, .78, .04, .22, .30, .94, SO, .08); G.box('holz', (0, -.10, .97), (1.3, .08, .10), .03, NUSS); [k('stoff', s * .82 - .08, s * .82 + .08, .06, .80, .20, .64, dunkler(SO, .9), .07) for s in (-1, 1)]; [bein(x, t, .22, NUSS, .03) for x in (-.80, 0, .80) for t in (.12, .74)]
G.push(T(-.5, -.34, .60, rx=-18, rz=12)); G.box('stoff', (0, 0, 0), (.38, .12, .34), .055, (.80, .62, .34)); G.pop()
teil('zimmertisch', 1.25, .80, .76); k('holz', -.62, .62, 0, .80, .72, .76, (.70, .50, .31), .012); k('holz', -.54, .54, .06, .74, .62, .72, EICHE, .008); [bein(x, t, .64, EICHE, .042) for x in (-.52, .52) for t in (.09, .71)]

# ---------- Küche
teil('herd', 1.0, .68, 2.05); k('metall', -.48, .48, .02, .64, .14, .78, SCHWARZ, .012); k('metall', -.50, .50, 0, .68, .78, .82, (.30, .30, .31), .008); [bein(x, t, .15, SCHWARZ, .03) for x in (-.42, .42) for t in (.08, .58)]; k('neutral', -.44, -.02, .64, .665, .24, .66, (.90, .88, .82), .01); k('neutral', .04, .44, .64, .665, .46, .66, (.90, .88, .82), .01); k('metall', .04, .44, .64, .66, .22, .40, (.22, .22, .23), .01)
G.tube('metall', [(-.46, -.72, .74), (.46, -.72, .74)], .014, 6, MESSING); [G.tube('metall', [(x, -.66, .74), (x, -.72, .74)], .010, 5, MESSING) for x in (-.42, .42)]; [dreh('metall', [(.13, .822), (.12, .828), (.001, .828)], x, .34, 0, 14, (.20, .20, .21)) for x in (-.22, .22)]
G.tube('metall', [(.34, -.14, .82), (.34, -.14, 1.86), (.34, -.10, 1.94), (.34, .04, 1.96)], .065, 10, (.24, .24, .25)); dreh('metall', [(.11, 0), (.125, .02), (.125, .15), (.13, .16), (.10, .165), (.02, .18), (.02, .20), (.001, .20)], -.22, .34, .83, 12, (.62, .33, .22)); dreh('neutral', [(.08, 0), (.10, .05), (.09, .13), (.05, .16), (.001, .165)], .22, .42, .83, 11, (.34, .44, .58)); G.tube('neutral', [(.30, -.42, .90), (.36, -.42, .98)], .014, 6, (.34, .44, .58))



def gemaelde(name, b, h, rahm, flaechen):
    teil(name); k('holz', -b / 2 - .05, b / 2 + .05, 0, .025, -h / 2 - .05, h / 2 + .05, rahm, .012)
    for i, (z0, z1, w0, w1, c) in enumerate(flaechen):   # unten links bis oben rechts, Anteile der Bildhöhe
        G.quad('neutral', [(-b / 2, -.03 - i * .001, (z0 - .5) * h), (b / 2, -.03 - i * .001, (w0 - .5) * h), (b / 2, -.03 - i * .001, (w1 - .5) * h), (-b / 2, -.03 - i * .001, (z1 - .5) * h)], None, c)


gemaelde('bild1', .62, .42, (.72, .54, .28), [(0, 1, 0, 1, (.74, .80, .80)), (.0, .62, 0, .48, (.48, .56, .58)), (0, .38, 0, .46, (.40, .48, .28)), (0, .16, 0, .26, (.62, .56, .32))])
gemaelde('bild2', .36, .48, NUSS, [(0, 1, 0, 1, (.32, .26, .22)), (0, .36, 0, .36, (.16, .15, .18))]); G.ball('neutral', (0, -.02, .06), .075, 9, (.86, .68, .54), (1, .25, 1.2)); G.ball('neutral', (0, -.018, .12), .08, 9, (.26, .18, .12), (1, .22, .7))
gemaelde('bild3', .52, .36, (.30, .24, .20), [(0, 1, 0, 1, (.88, .72, .50)), (0, .44, 0, .40, (.34, .40, .50)), (0, .20, 0, .30, (.24, .28, .30))])
teil('wanduhr')           # hängt, z=0 ist die Mitte: Gehäuse mit Zifferblatt und Pendel
k('holz', -.16, .16, 0, .11, -.36, .30, NUSS, .012, 2); k('holz', -.19, .19, 0, .13, .28, .33, dunkler(NUSS), .012); k('holz', -.18, .18, 0, .12, -.39, -.35, dunkler(NUSS), .012); G.box('holz', (0, -.06, .35), (.22, .10, .08), .03, NUSS)
G.push(T(0, -.112, .13, rx=90)); G.lathe('neutral', [(.001, .008), (.115, .008), (.115, 0)][::-1], (0, 0, 0), 18, (.95, .92, .82)); G.lathe('metall', [(.115, 0), (.13, 0), (.13, .014), (.112, .014)][::-1], (0, 0, 0), 18, MESSING); G.pop()
G.beam((0, -.124, .13), (0, -.124, .215), .012, .004, 'neutral', SCHWARZ, .001); G.beam((0, -.124, .13), (.055, -.124, .10), .014, .004, 'neutral', SCHWARZ, .001); [G.box('neutral', (.097 * math.sin(a), -.122, .13 + .097 * math.cos(a)), (.009, .003, .009), .001, SCHWARZ) for a in np.arange(12) * math.pi / 6]
k('holz', -.10, .10, .108, .114, -.32, -.03, (.20, .13, .09), .003); G.beam((0, -.118, -.03), (0, -.118, -.24), .007, .004, 'metall', MESSING, .001); G.push(T(0, -.116, -.25, rx=90)); G.lathe('metall', [(.001, .008), (.038, .006), (.038, 0)][::-1], (0, 0, 0), 12, MESSING); G.pop()
teil('gardine')           # Einheit ist die Fensteröffnung, hängt vor der Bekleidung
G.tube('metall', [(-.74, -.10, 1.13), (.74, -.10, 1.13)], .014, 6, MESSING)
for s in (-1, 1):
    x = np.linspace(.72, .36, 13); xm = np.linspace(.72, .50, 13); y = -.10 + .028 * np.sin(np.arange(13) * 1.9)
    for i in range(12):
        p = [(s * x[i], y[i], 1.13), (s * x[i + 1], y[i + 1], 1.13), (s * xm[i + 1], y[i + 1], .42), (s * xm[i], y[i], .42), (s * (xm[i] + .02), y[i], -.10), (s * (xm[i + 1] - .02 * (i < 11)), y[i + 1], -.10)]; c = (1, 1, 1) if i % 2 else (.84, .84, .84)
        G.quad('stoff', [p[3], p[2], p[1], p[0]] if s < 0 else p[:4], None, c); G.quad('stoff', [p[4], p[5], p[2], p[3]] if s < 0 else [p[3], p[2], p[5], p[4]], None, c)
    k('stoff', min(s * .48, s * .74), max(s * .48, s * .74), .062, .138, .408, .432, (.62, .48, .28), .008)
teil('pendel')            # Deckenlampe, z=0 ist die Decke
dreh('metall', [(.05, 0), (.045, -.03), (.008, -.04), (.008, -.52), (.03, -.54), (.03, -.58)][::-1], 0, 0, 0, 8, MESSING); dreh('stoffhell', [(.21, -.74), (.10, -.60), (.03, -.57)], 0, 0, 0, 14); dreh('stoffhell', [(.03, -.575), (.097, -.605), (.205, -.74)], 0, 0, 0, 14); G.ball('licht', (0, 0, -.67), .05, 8, (1, .86, .60))

objekte = build(G); print(len(objekte), 'Netze,', sum(len(o.data.polygons) for o in objekte), 'Flächen')
for m in bpy.data.materials:
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]: nt.nodes.remove(n)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.color_attributes: o.data.color_attributes.active_color = o.data.color_attributes['Col']
bpy.ops.export_scene.gltf(filepath=os.path.abspath('innen_module.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True)
json.dump(MASS, open('innen_mass.json', 'w'))
