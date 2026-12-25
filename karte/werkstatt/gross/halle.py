# ================= Große Innenräume: gemeinsame Bauteile, läuft in Blender ohne Fenster =================
# Aufruf über bauen.sh. Ein Gebäude steht in bau_<name>.py und bekommt ein Objekt H (Klasse Halle).
# Koordinaten in Metern: a nach rechts, b ins Haus hinein, z nach oben. Nullpunkt: Mitte der Haupttür an der Außenwand, Höhe des Bodens davor.
# Alles wird fest ausgeleuchtet (Lichtbild je Raumgruppe, einmal Tag, einmal Lampen). Im Spiel kostet das Licht deshalb nichts.
import bpy, bmesh, json, math, os, sys, time
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HIER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.normpath(os.path.join(HIER, '../../innen/gross'))
BILDER = os.path.join(ZIEL, 'bilder')
HOLZ, KALK, STEIN, GOLD = (.62, .42, .27), (.93, .90, .82), (.82, .78, .70), (1., .78, .36)
_lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


class Gruppe:
    """Räume, die zusammen gezeichnet werden und sich ein Lichtbild teilen"""
    def __init__(s, name, zonen, sieht, px, tag, lampe):
        s.name, s.zonen, s.sieht, s.px, s.tag, s.lampe = name, zonen, sieht, px, tag, lampe
        s.teile = []


class Halle:
    def __init__(s, name, ort):
        s.name, s.ort = name, ort                       # ort: Eintrag aus orte.json (Drehung, Türen, Umriss)
        s.gruppen, s.g = [], None
        s.kol, s.lampen, s.tueren, s.wege, s.kameras, s.umrisse, s.fuell = [], [], [], [], [], [], []
        s.r = np.random.default_rng(sum(map(ord, name)))
        s.stoffe = json.load(open(os.path.join(ZIEL, 'stoffe.json'), encoding='utf8'))
        eigen = os.path.join(ZIEL, f'stoffe_{s.name}.json')
        if os.path.exists(eigen): s.stoffe.update(json.load(open(eigen, encoding='utf8')))

    # ---------- Aufbau
    def gruppe(s, name, zonen, sieht=(), px=2048, tag=1., lampe=1.):
        """Neue Raumgruppe, alles Folgende gehört dazu. zonen: Kästen (a0,b0,z0,a1,b1,z1), in denen die Kamera steht, wenn sie gezeichnet wird.
        sieht: Namen anderer Gruppen, die man von hier aus sehen kann. px: Kante des Lichtbilds. tag/lampe: Helligkeit"""
        s.g = Gruppe(name, [list(map(float, z)) for z in zonen], list(sieht), px, tag, lampe); s.gruppen.append(s.g); return s.g

    def weiter(s, name): s.g = next(g for g in s.gruppen if g.name == name)

    def netz(s, stoff, P, F, farbe=(1, 1, 1), uv=None, weich=False, dichte=1., kol=False):
        """Roh: P Punkte (n,3), F Flächen (Listen von Nummern), uv je Flächenecke in Metern (Liste je Fläche) oder None = von der Flächenrichtung abgeleitet.
        dichte: Auflösung im Lichtbild (Möbel .4). farbe: eine Farbe oder eine je Fläche"""
        P = np.asarray(P, float).reshape(-1, 3); F = [list(map(int, f)) for f in F]
        if stoff not in s.stoffe: raise KeyError(f'Stoff "{stoff}" fehlt in stoffe.json')
        if uv is None: uv = [s._uv(P[f]) for f in F]
        fa = [farbe] * len(F) if np.ndim(farbe[0]) == 0 else list(farbe)
        s.g.teile.append((stoff, P, F, fa, uv, weich, dichte))
        if kol: s.kol += [P[[f[0], f[i], f[i + 1]]] for f in F for i in range(1, len(f) - 1)]

    @staticmethod
    def _uv(q):
        n = np.zeros(3)
        for i in range(len(q)): n += np.cross(q[i], q[(i + 1) % len(q)])
        n /= max(np.linalg.norm(n), 1e-9)
        if abs(n[2]) > .7: return [(p[0], p[1]) for p in q]
        t = np.array([-n[1], n[0], 0]); t /= np.linalg.norm(t); w = np.cross(n, t)
        return [(p @ t, p @ w) for p in q]

    def vieleck(s, stoff, ringe, punkt, farbe=(1, 1, 1), uv=None, kol=False, dichte=1., wenden=False):
        """Ebene Fläche mit Löchern. ringe: [Umriss, Loch, ...] in 2D, punkt(u,v) -> (a,b,z). uv(u,v) in Metern, sonst u,v selbst"""
        ringe = [[tuple(map(float, p)) for p in r] for r in ringe]; Q = [p for r in ringe for p in r]
        T = tessellate_polygon([[Vector((x, y, 0)) for x, y in r] for r in ringe]); F = []
        for t in T:
            a, b, c = (np.array(Q[i]) for i in t); k = np.cross(b - a, c - a)
            if abs(k) < 1e-9: continue
            F.append(list(t) if (k > 0) != wenden else list(t)[::-1])
        s.netz(stoff, [punkt(*p) for p in Q], F, farbe, [[(uv or (lambda u, v: (u, v)))(*Q[i]) for i in f] for f in F], dichte=dichte, kol=kol)

    # ---------- Flächen
    @staticmethod
    def umriss_oeffnung(o):
        """2D-Umriss einer Öffnung dict(u Mitte, z unten, b Breite, h Höhe, art eckig|rund|spitz|kreis)"""
        u, z, b, h, art = o['u'], o['z'], o['b'], o['h'], o.get('art', 'eckig'); r = b / 2
        if art == 'eckig': return [(u - r, z), (u + r, z), (u + r, z + h), (u - r, z + h)]
        if art == 'kreis': return [(u + math.cos(q) * r, z + h / 2 + math.sin(q) * r) for q in np.linspace(0, 2 * math.pi, 25)[:-1]]
        if art == 'rund': k = [(u + math.cos(q) * r, z + h - r + math.sin(q) * r) for q in np.linspace(0, math.pi, 15)]
        else:   # Spitzbogen aus zwei Kreisen mit Halbmesser b
            hb = b * math.sqrt(3) / 2; q = np.linspace(0, math.pi / 3, 8); k = [(u - r + math.cos(x) * b, z + h - hb + math.sin(x) * b) for x in q]; k += [(2 * u - x, y) for x, y in k[::-1][1:]]
        return [(u - r, z), (u + r, z)] + k

    def wand(s, p, q, z0, z1, stoff='putz', farbe=KALK, oeff=(), tiefe=.35, laibung=None, kol=True, oben=None, sockel=0):
        """Wand von p nach q (a,b), sichtbar von LINKS der Laufrichtung (Raum gegen den Uhrzeigersinn umlaufen). oeff: Öffnungen, u ab p gemessen, zusätzlich:
        glas=Stoff der Scheibe (sonst offen), tuer=True (begehbar), laib=Farbe der Laibung. tiefe: Laibungstiefe nach hinten. oben: Liste (u,z) statt gerader Oberkante"""
        p, q = np.array(p[:2], float), np.array(q[:2], float); L = np.hypot(*(q - p)); t = (q - p) / L; m = np.array([-t[1], t[0]])   # m zeigt in den Raum
        ort = lambda u, z, y=0: (*(p + t * u - m * y), z)
        aus = [(0, z0), (L, z0)] + (list(oben)[::-1] if oben else [(L, z1), (0, z1)]); lo = [s.umriss_oeffnung(o) for o in oeff]
        # Öffnungen bis auf den Boden werden aus dem Umriss ausgespart, sonst liegen Kanten aufeinander
        s._mit_tueren(stoff, aus, lo, z0, ort, farbe)
        for o, r in zip(oeff, lo):
            ti = o.get('tiefe', tiefe); fa = o.get('laib', laibung or farbe); offen = o.get('tuer') or 'glas' not in o; n = len(r); w = []
            for i in range(n):
                (u, z), (u2, zz) = r[i], r[(i + 1) % n]
                if abs(z - zz) < 1e-6 and z <= z0 + .02 and offen: continue
                w.append([ort(u, z), ort(u2, zz), ort(u2, zz, ti), ort(u, z, ti)])
            P = np.array(w).reshape(-1, 3); s.netz(o.get('laibstoff', stoff), P, [[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3][::-1] for i in range(len(w))], fa)
            if 'glas' in o:
                b, h = o['b'], o['h']; s.vieleck(o['glas'], [r], lambda u, z: ort(u, z, ti - .02), o.get('glasfarbe', (1, 1, 1)), lambda u, z: ((u - o['u']) / b + .5, (z - o['z']) / h) if s.stoffe[o['glas']].get('meter', 1) == 0 else (u, z), dichte=.2, wenden=True)
        if kol:
            tu = sorted((o['u'] - o['b'] / 2, o['u'] + o['b'] / 2, min(z1, o['z'] + o['h'] * (1 if o.get('art', 'eckig') == 'eckig' else .92))) for o in oeff if o.get('tuer')); x = 0
            for a, e, zo in tu + [(L, L, z0)]:
                if a - x > .01: s.kasten_kol(ort(x, z0), ort(a, z0), z0, z1)
                if e - a > .01 and z1 - zo > .05: s.kasten_kol(ort(a, zo), ort(e, zo), zo, z1)
                x = e

    def _mit_tueren(s, stoff, aus, lo, z0, ort, farbe):
        """Umriss unten an bodentiefen Öffnungen einschneiden, der Rest sind Löcher"""
        tief = sorted((r for r in lo if min(z for _, z in r) <= z0 + .02), key=lambda r: min(u for u, _ in r)); rest = [r[::-1] for r in lo if r not in tief]; unten = [aus[0]]
        for r in tief:
            r = [(u, max(z, z0)) for u, z in r]; unten += [r[0]] + r[:1:-1] + [r[1]]   # links hoch, über den Bogen, rechts hinunter
        s.vieleck(stoff, [unten + aus[1:]] + rest, ort, farbe, wenden=True)

    def kasten_kol(s, p, q, z0, z1):
        """Kollision: senkrechte Fläche"""
        a, b, c, d = (p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1); s.kol += [np.array([a, b, c]), np.array([a, c, d])]

    def boden(s, ring, z, stoff='dielen', farbe=(1, 1, 1), loecher=(), kol=True, uv=None):
        s.vieleck(stoff, [ring] + list(loecher), lambda a, b: (a, b, z), farbe, uv, kol)

    def decke(s, ring, z, stoff='putz', farbe=KALK, loecher=(), uv=None):
        s.vieleck(stoff, [ring] + list(loecher), lambda a, b: (a, b, z), farbe, uv, False, wenden=True)

    def raum(s, a0, b0, a1, b1, z0, z1, stoff='putz', farbe=KALK, oeff=None, boden='dielen', bodenfarbe=(1, 1, 1), decke='putz', deckenfarbe=KALK, **k):
        """Rechteckiger Raum. oeff: dict v (vorn), r (rechts), h (hinten), l (links) -> Öffnungen, u läuft gegen den Uhrzeigersinn"""
        oeff = oeff or {}; e = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
        for i, w in enumerate('vrhl'): s.wand(e[i], e[(i + 1) % 4], z0, z1, stoff, farbe, oeff.get(w, ()), **k)
        if boden: s.boden(e, z0, boden, bodenfarbe)
        if decke: s.decke(e, z1, decke, deckenfarbe)

    # ---------- Körper
    def quader(s, a0, b0, z0, a1, b1, z1, stoff='holz', farbe=HOLZ, kol=False, fase=0, dichte=.5, dreh=0, um=None, unten=False):
        """Kasten, wahlweise gefast und um seine Mitte (oder um) gedreht (Bogenmaß). unten=True: auch die Unterseite"""
        a0, a1 = sorted((a0, a1)); b0, b1 = sorted((b0, b1)); z0, z1 = sorted((z0, z1)); f = min(fase, (a1 - a0) / 2.1, (b1 - b0) / 2.1, (z1 - z0) / 1.1)
        r = lambda x, z: [(a0 + x, b0 + x, z), (a1 - x, b0 + x, z), (a1 - x, b1 - x, z), (a0 + x, b1 - x, z)]
        lagen = [r(0, z0), r(0, z1)] if f <= 0 else [r(0, z0), r(0, z1 - f), r(f, z1)]; P = np.array(lagen).reshape(-1, 3); n = len(lagen)
        F = [[4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i] for k in range(n - 1) for i in range(4)] + [[4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]] + ([[3, 2, 1, 0]] if unten else [])
        s.netz(stoff, s._dreh(P, dreh, um or ((a0 + a1) / 2, (b0 + b1) / 2)), F, farbe, [s._uv(P[f_]) for f_ in F], dichte=dichte)
        if kol: s.klotz(a0, b0, a1, b1, z0, z1, dreh, um)

    @staticmethod
    def _dreh(P, w, um):
        if not w: return P
        c, q = math.cos(w), math.sin(w); P = np.array(P, float); d = P[:, :2] - um; P[:, 0] = um[0] + d[:, 0] * c - d[:, 1] * q; P[:, 1] = um[1] + d[:, 0] * q + d[:, 1] * c; return P

    def klotz(s, a0, b0, a1, b1, z0, z1, dreh=0, um=None):
        """Nur Kollision: Kasten"""
        P = s._dreh(np.array([(a, b, z) for z in (z0, z1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]), dreh, um or ((a0 + a1) / 2, (b0 + b1) / 2))
        for f in [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]]: s.kol += [P[[f[0], f[1], f[2]]], P[[f[0], f[2], f[3]]]]

    def dreh(s, a, b, z, profil, stoff='stein', farbe=STEIN, n=20, kol=0, dichte=.5, weich=True, bogen=(0, 2 * math.pi)):
        """Drehkörper: profil = [(Halbmesser, Höhe über z)] von unten nach oben. kol: Halbmesser der Kollision"""
        voll = bogen[1] - bogen[0] > 6.28; w = np.linspace(*bogen, n + 1)[:n if voll else n + 1]; m = len(w); P = [(a + r * math.cos(q), b + r * math.sin(q), z + h) for r, h in profil for q in w]; F, U = [], []
        for k in range(len(profil) - 1):
            r = max(profil[k][0], profil[k + 1][0]); le = math.hypot(profil[k + 1][0] - profil[k][0], profil[k + 1][1] - profil[k][1]); h0 = sum(math.hypot(profil[j + 1][0] - profil[j][0], profil[j + 1][1] - profil[j][1]) for j in range(k))
            for i in range(m if voll else m - 1):
                j = (i + 1) % m; f = [k * m + i, k * m + j, k * m + m + j, k * m + m + i]; u0, u1 = i / n * 6.283 * r, (i + 1) / n * 6.283 * r; u = [(u0, h0), (u1, h0), (u1, h0 + le), (u0, h0 + le)]
                if profil[k][0] < 1e-6: f, u = f[1:], u[1:]
                elif profil[k + 1][0] < 1e-6: f, u = f[:3], u[:3]
                F.append(f); U.append(u)
        s.netz(stoff, P, F, farbe, U, weich, dichte)
        if kol: h0, h1 = min(h for _, h in profil), max(h for _, h in profil); s.klotz(a - kol, b - kol, a + kol, b + kol, z + h0, z + h1, .785 if n > 8 else 0)

    def leiste(s, pfad, schnitt, stoff='stuck', farbe=KALK, zu=False, dichte=.6):
        """Gesims, Rahmen oder Handlauf: Querschnitt [(nach links, nach oben)] entlang eines Wegs [(a,b,z)], an den Ecken auf Gehrung.
        Links = links der Laufrichtung. Querschnitt gegen den Uhrzeigersinn in Laufrichtung gesehen ergibt Vorderseiten nach außen"""
        W = np.array(pfad, float); n = len(W); S = np.array(schnitt, float); R = []
        for i in range(n):
            v, h = W[i] - W[i - 1], W[(i + 1) % n] - W[i]
            if not zu and i == 0: v = h
            if not zu and i == n - 1: h = v
            v, h = v / np.linalg.norm(v), h / np.linalg.norm(h); t = v + h; t = t / max(np.linalg.norm(t), 1e-9)
            l = np.array([-t[1], t[0], 0]); l /= max(np.linalg.norm(l), 1e-9); ob = np.cross(t, l); hv, hh = v[:2] / max(np.linalg.norm(v[:2]), 1e-9), t[:2] / max(np.linalg.norm(t[:2]), 1e-9); k = 1 / max(.35, abs(hv @ hh)) if np.linalg.norm(v[:2]) > 1e-6 else 1
            R.append(W[i] + S[:, :1] * l * k + S[:, 1:] * ob)
        P = np.concatenate(R); m = len(S); F, U = [], []; x = 0; ab = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[S, S[:1]], axis=0), axis=1))]
        for i in range(n if zu else n - 1):
            L = np.linalg.norm(W[(i + 1) % n] - W[i]); j = (i + 1) % n
            for k in range(m): q = (k + 1) % m; F.append([i * m + k, j * m + k, j * m + q, i * m + q][::-1]); U.append([(x, ab[k]), (x + L, ab[k]), (x + L, ab[k + 1]), (x, ab[k + 1])][::-1])
            x += L
        if not zu: F += [list(range(m))[::-1], [(n - 1) * m + k for k in range(m)]]; U += [[(0, 0)] * m] * 2
        s.netz(stoff, P, F, farbe, U, dichte=dichte)

    def gewoelbe(s, a0, b0, a1, b1, z0, stich, art='kreuz', stoff='putz', farbe=KALK, n=14, rippe=None):
        """Gewölbe über einem Rechteck, Kämpfer auf z0, Scheitel stich darüber. art: kreuz, tonne_b (Achse läuft in b), tonne_a. rippe: Farbe der Rippen (nur kreuz, spitz)"""
        x = y = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n + 1)); hoch = lambda u: math.sqrt(max(0, 1 - u * u)) if rippe is None else math.sqrt(max(0, 4 - (abs(u) + 1) ** 2)) / math.sqrt(3); pos = lambda u, v: (a0 + (a1 - a0) * (u + 1) / 2, b0 + (b1 - b0) * (v + 1) / 2)
        if art == 'kreuz':   # vier Kappen, jede von der Mitte zum Rand, damit die Grate genau auf den Diagonalen liegen
            P, F, q = [], [], [math.sin(k / 9 * math.pi / 2) for k in range(1, 10)]
            for sx, sy, t in ((1, 1, 0), (1, 1, 1), (-1, -1, 0), (-1, -1, 1)):
                k0 = len(P); P.append((*pos(0, 0), z0 + stich)); L = [[(w * r, r * sy) if t == 0 else (r * sx, w * r) for w in x] for r in q]; P += [(*pos(u, v), z0 + stich * hoch(u if t == 0 else v)) for z in L for u, v in z]; m = n + 1
                f = [[k0, k0 + 1 + i, k0 + 2 + i] for i in range(n)] + [[k0 + 1 + j * m + i, k0 + 1 + (j + 1) * m + i, k0 + 2 + (j + 1) * m + i, k0 + 2 + j * m + i] for j in range(len(q) - 1) for i in range(n)]; A = np.array([P[i][:2] for i in f[n // 2]]); d = np.cross(np.append(A[1] - A[0], 0), np.append(A[2] - A[0], 0))[2]; F += f if d < 0 else [z[::-1] for z in f]
            s.netz(stoff, P, F, farbe, [[(P[i][0], P[i][1]) for i in z] for z in F], True)
        else:
            f = {'tonne_b': lambda u, v: hoch(u), 'tonne_a': lambda u, v: hoch(v)}[art]; P = [(*pos(u, v), z0 + stich * f(u, v)) for u in x for v in y]; F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(n) for j in range(n)]
            s.netz(stoff, P, F, farbe, [[(P[i][0], P[i][1]) for i in q] for q in F], True)
        if rippe is not None and art == 'kreuz':
            for v0 in (-1, 1): s.leiste([(*pos(u, v0 * u), z0 + stich * hoch(u) - .02) for u in np.linspace(-1, 1, 21)], [(.09, .05), (-.09, .05), (-.05, -.13), (.05, -.13)], 'stein', rippe)

    # ---------- Bauteile
    def saeule(s, a, b, z0, z1, r, art='ionisch', stoff='stein', farbe=STEIN, gold=None, kol=True, n=24):
        """Säule von z0 bis z1. art: dorisch, ionisch, korinthisch, rund (gotischer Rundpfeiler)"""
        h = z1 - z0; k = gold or farbe; q = lambda e, u, o, f=farbe: s.quader(a - e, b - e, z0 + u, a + e, b + e, z0 + o, stoff, f, unten=True)
        if art == 'rund': s.dreh(a, b, z0, [(r * 1.5, 0), (r * 1.5, .25), (r * 1.2, .42), (r, .5), (r, h - .55), (r * 1.12, h - .5), (r * 1.08, h - .42), (r * 1.45, h - .1), (r * 1.45, h)], stoff, farbe, n, r * 1.05 if kol else 0); return
        ka = {'dorisch': .55, 'ionisch': .75, 'korinthisch': 2.1}[art] * r; q(r * 1.38, 0, .28 * r)
        s.dreh(a, b, z0, [(r * 1.34, .28 * r), (r * 1.36, .42 * r), (r * 1.16, .56 * r), (r * 1.24, .74 * r), (r * 1.02, .86 * r), (r, h * .35), (r * .86, h - ka - .12 * r), (r * .96, h - ka - .08 * r), (r * .86, h - ka)], stoff, farbe, n, r * 1.1 if kol else 0)
        if art == 'dorisch': s.dreh(a, b, z1 - ka, [(r * .86, 0), (r * 1.2, .28 * r)], stoff, k, n); q(r * 1.28, h - .28 * r, h, k)
        elif art == 'ionisch':
            s.dreh(a, b, z1 - ka, [(r * .86, 0), (r * 1.1, .3 * r)], stoff, k, n); q(r * 1.12, h - .16 * r, h, k)
            for x in (-1, 1):   # Schnecken als liegende Walzen
                m = 14; w = np.linspace(0, 2 * math.pi, m + 1)[:-1]; P = [(a + x * r * .98 + math.cos(v) * r * .36, b + y * r * 1.02, z1 - r * .45 + math.sin(v) * r * .36) for y in (-1, 1) for v in w] + [(a + x * r * .98, b + y * r * 1.10, z1 - r * .45) for y in (-1, 1)]
                s.netz(stoff, P, [[i, (i + 1) % m, m + (i + 1) % m, m + i][::-1] for i in range(m)] + [[i, (i + 1) % m, 2 * m] for i in range(m)] + [[m + (i + 1) % m, m + i, 2 * m + 1] for i in range(m)], k, weich=False, dichte=.4)
        else:
            s.dreh(a, b, z1 - ka, [(r * .86, 0), (r * .90, ka * .5), (r * 1.25, ka * .88)], stoff, farbe, n); q(r * 1.3, h - .24 * r, h, k)
            for lage, (nb, z, hb, aus) in enumerate(((8, 0, .52, .34), (8, .30, .58, .46))):   # zwei Kränze gebogener Blätter
                for i in range(nb):
                    w = (i + .5 * lage) / nb * 2 * math.pi; c, d = math.cos(w), math.sin(w); br = r * .30; L = [(0, 0, 1), (.10, .45, 1), (.22, .8, .85), (aus, 1., .55), (aus + .12, .9, .1)]; P = [(a + c * r * (.88 + x) - d * y * br * f, b + d * r * (.88 + x) + c * y * br * f, z1 - ka + ka * (z + hb * v)) for x, v, f in L for y in (-1, 1)]
                    s.netz(stoff, P + P, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(4)] + [[2 * j + 12, 2 * j + 13, 2 * j + 11, 2 * j + 10] for j in range(4)], k, weich=True, dichte=.3)

    def treppe(s, p, richtung, breite, z0, z1, auftritt=.30, stufen=None, stoff='stein', farbe=STEIN, setz=None, wangen=True, unterseite=True, laeufer=None):
        """Gerader Lauf: p = Mitte der untersten Stufenkante (a,b), richtung = (1,0),(0,1),... Gibt den Punkt oben zurück. laeufer: Farbe eines Teppichs"""
        t = np.array(richtung, float); t /= np.hypot(*t); m = np.array([-t[1], t[0]]); p = np.array(p, float); n = stufen or max(1, round((z1 - z0) / .165)); h = (z1 - z0) / n; w = breite / 2; o = lambda x, y, z: (*(p + t * x + m * y), z)
        for br, st, fa, d in ((w, stoff, farbe, 0), (w * .62, 'stoff', laeufer, .012)):
            if fa is None: continue
            P, F = [], []
            for i in range(n):
                x0, x1, u, v = i * auftritt, (i + 1) * auftritt, z0 + i * h, z0 + (i + 1) * h; k = len(P); P += [o(x0 - .03 - d, br, u), o(x0 - .03 - d, -br, u), o(x0 - .03 - d, -br, v + d), o(x0 - .03 - d, br, v + d), o(x0 - .03 - d, br, v + d), o(x0 - .03 - d, -br, v + d), o(x1 + .001, -br, v + d), o(x1 + .001, br, v + d)]; F += [[k, k + 1, k + 2, k + 3], [k + 4, k + 5, k + 6, k + 7]]
            s.netz(st, P, F, [setz or fa, fa] * n)
        L = n * auftritt
        if wangen:
            for y, q in ((w, 1), (-w, -1)):
                r = [(0, z0)] + [x for i in range(n) for x in ((i * auftritt, z0 + (i + 1) * h), ((i + 1) * auftritt, z0 + (i + 1) * h))] + ([(L, z1 - .35), (.5, z0)] if unterseite and z1 - z0 > .8 else [(L, z0)]); s.vieleck(stoff, [r], lambda x, z, y=y: o(x, y, z), farbe, wenden=q > 0)
        if unterseite and z1 - z0 > .8: s.netz(stoff, [o(.5, w, z0), o(.5, -w, z0), o(L, -w, z1 - .35), o(L, w, z1 - .35)], [[0, 3, 2, 1]], farbe)
        a, b, c, d = (np.array(o(*q)) for q in ((-auftritt, -w, z0), (-auftritt, w, z0), (L - auftritt * .0, w, z1), (L - auftritt * .0, -w, z1))); a, b = a, b; s.kol += [np.array([a, d, c]), np.array([a, c, b])]   # schräge Lauffläche
        return tuple(p + t * L)

    def gelaender(s, pfad, hoehe=.95, art='holz', farbe=HOLZ, stab=(.92, .90, .84), abstand=.17, kol=True, pfosten=True):
        """Geländer über einem Weg [(a,b,z Fußpunkt)]. art: holz (gedrehte Stäbe), eisen (dünn), stein (Balustrade), bruestung (geschlossen)"""
        W = np.array(pfad, float); st = {'holz': 'holz', 'eisen': 'metall', 'stein': 'stein', 'bruestung': 'holz'}[art]; b = {'holz': .045, 'eisen': .03, 'stein': .13, 'bruestung': .07}[art]; ob = W + (0, 0, hoehe)
        s.leiste(ob, [(-b, 0), (b, 0), (b * .8, .06), (0, .08), (-b * .8, .06)][::1], st, farbe)
        for p, q in zip(W, W[1:]):
            L = np.linalg.norm(q - p)
            if art == 'bruestung': n_ = np.array([-(q - p)[1], (q - p)[0], 0]) / max(np.hypot(*(q - p)[:2]), 1e-6) * .04; s.netz('holz', [p + n_, q + n_, q + n_ + (0, 0, hoehe), p + n_ + (0, 0, hoehe), p - n_, q - n_, q - n_ + (0, 0, hoehe), p - n_ + (0, 0, hoehe)], [[1, 0, 3, 2], [4, 5, 6, 7]], stab)
            else:
                n = max(1, int(L / (abstand if art != 'stein' else .28)))
                for i in range(n):
                    x = p + (q - p) * (i + .5) / n; r = {'holz': .022, 'eisen': .011, 'stein': .07}[art]; H = hoehe
                    pr = [(r, 0), (r, H)] if art == 'eisen' else [(r * 1.2, 0), (r * 1.2, H * .1), (r * .6, H * .16), (r * 1.35, H * .38), (r * .6, H * .72), (r * 1.1, H * .86), (r * 1.1, H)]; k = abs(q[2] - p[2]) / L * r * 1.4; pr = [(pr[0][0], -k)] + pr[1:-1] + [(pr[-1][0], H + k)]; s.dreh(x[0], x[1], x[2], pr, st, stab if art != 'eisen' else (.16, .15, .15), 6 if art != 'stein' else 10, dichte=.2)
            if kol: s.kol += [np.array([p, q, q + (0, 0, 1.15)]), np.array([p, q + (0, 0, 1.15), p + (0, 0, 1.15)])]
        if pfosten and art != 'eisen':
            for x in (W[0], W[-1]): e = b * 1.5; s.quader(x[0] - e, x[1] - e, x[2], x[0] + e, x[1] + e, x[2] + hoehe + .16, st, farbe, fase=.02)

    def bild(s, stoff, p, richtung, b, h, feld=(0, 0, 1, 1), rahmen=GOLD, breite=.09):
        """Gemälde oder gemaltes Feld: Mitte p (a,b,z), richtung = Blick aus der Wand heraus (a,b). feld: Ausschnitt des Bilds (u0,v0,u1,v1), v von unten"""
        n = np.array([*richtung, 0.]); n /= np.linalg.norm(n); t = np.array([-n[1], n[0], 0]); u = np.array([0, 0, 1.]); p = np.array(p, float); e = [p + t * x * b / 2 + u * z * h / 2 + n * .03 for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; u0, v0, u1, v1 = feld
        s.netz(stoff, e, [[0, 1, 2, 3]], (1, 1, 1), [[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], dichte=.6)
        if rahmen:
            for i in range(4):
                q0, q1 = e[i], e[(i + 1) % 4]; d = (q1 - q0) / np.linalg.norm(q1 - q0); aus = np.cross(d, n); w = breite; P = [q0 - n * .03 - d * w + aus * w, q1 - n * .03 + d * w + aus * w, q1 + n * .05 + d * w * .5 + aus * w * .5, q0 + n * .05 - d * w * .5 + aus * w * .5, q1, q0]; s.netz('gold', P, [[0, 1, 2, 3], [3, 2, 4, 5]], rahmen, dichte=.4)

    # ---------- Licht
    def lampe(s, p, kraft=60, farbe=(1., .74, .45), r=.12): s.lampen.append((tuple(map(float, p)), float(kraft), farbe, r, s.g.name))
    def fuelllicht(s, p, kraft=100, farbe=(1., .92, .78), r=.6):
        """Weiches Zusatzlicht nur am Tag, für Ecken, in die durch die Fenster zu wenig kommt. Sparsam, man sieht keine Quelle"""
        s.fuell.append((tuple(map(float, p)), float(kraft), farbe, r, s.g.name))
    def kugel(s, a, b, z, r=.12, stoff='lampe'): s.dreh(a, b, z, [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], stoff, (1, 1, 1), 10, dichte=.1)

    def leuchter(s, a, b, zd, z, r=.9, arme=8, kraft=160, farbe=GOLD):
        """Kronleuchter an der Decke zd, Arme auf Höhe z"""
        s.dreh(a, b, z, [(.018, .5), (.018, zd - z)], 'metall', farbe, 6, dichte=.1); s.dreh(a, b, z, [(0, -.34), (.05, -.3), (.03, -.2), (.13, -.05), (.06, .12), (.10, .3), (.02, .5)], 'gold', farbe, 12, dichte=.2)
        for i in range(arme):
            w = i / arme * 2 * math.pi; c, d = math.cos(w), math.sin(w); s.leiste([(a + c * r * x, b + d * r * x, z + y) for x, y in ((.08, 0), (.35, -.12), (.7, -.13), (.95, .0), (1., .12))], [(-.013, -.013), (.013, -.013), (.013, .013), (-.013, .013)], 'gold', farbe, dichte=.15)
            s.dreh(a + c * r, b + d * r, z + .12, [(0, -.01), (.05, 0), (.055, .03), (.018, .04), (.018, .14)], 'gold', farbe, 6, dichte=.1); s.kugel(a + c * r, b + d * r, z + .32, .06)
        s.lampe((a, b, z + .45), kraft, r=r * .7)

    def wandleuchte(s, p, richtung, kraft=25):
        n = np.array(richtung, float); n /= np.hypot(*n); q = np.array(p[:2]) + n * .22; s.leiste([(*(np.array(p[:2])), p[2]), (*(np.array(p[:2]) + n * .16), p[2] - .06), (*q, p[2] + .05)], [(-.014, -.014), (.014, -.014), (.014, .014), (-.014, .014)], 'gold', GOLD, dichte=.2); s.kugel(*q, p[2] + .16, .09); s.lampe((*(q + n * .1), p[2] + .2), kraft, r=.1)

    def strahl(s, ecken, richtung, laenge, stoff='strahl', farbe=(1., .90, .70)):
        """Sichtbarer Sonnenstrahl hinter einem Fenster: ecken = 4 Punkte der Öffnung (a,b,z) reihum, richtung = H.ort['sonne'] oder eigene. Sparsam einsetzen"""
        r = np.array(richtung, float); r = r / np.linalg.norm(r) * laenge; E = np.array(ecken, float)
        for i in range(4): p, q = E[i], E[(i + 1) % 4]; s.netz(stoff, [p, q, q + r, p + r], [[0, 1, 2, 3]], farbe, [[(0, 1), (1, 1), (1, 0), (0, 0)]], dichte=.05)

    # ---------- Türen, Wege, Bilder
    def haustuer(s, nr=0, fluegel=2, stoff='tuerholz', farbe=(.42, .30, .22), kassetten=3, a=None, b=.12, bis=.75, schwelle='stein', schwellfarbe=STEIN):
        """Bewegliche Eingangstür in der Öffnung nr aus orte.json. Schwelle von der Außenwand bis zur Innenwand (b = bis, dort 4 cm über den Raumboden, sonst klafft eine Fuge) und Flügel. Die Öffnung in der Fassade macht der Kartenbau"""
        t = s.ort['tueren'][nr]; w, h, z = t['breite'], t['hoehe'], t['z']; a = t['a'] if a is None else a; s.tueren.append(dict(nr=nr, a=a, b=t.get('b', 0) + b, z=z, w=w, h=h, n=fluegel, stoff=stoff, farbe=farbe, kassetten=kassetten))
        if z < .45 and nr == 0:   # niedrige Schwelle: unsichtbare Rampe davor, die Figur kann keine Stufen steigen
            b0 = t.get('b', 0) - .02; zu = min(-.03, z - .32); l = (z - zu) * 1.7; P = [np.array(p, float) for p in ((a - w / 2 - .1, b0 - l, zu), (a + w / 2 + .1, b0 - l, zu), (a + w / 2 + .1, b0, z), (a - w / 2 - .1, b0, z))]; s.kol += [np.array([P[0], P[1], P[2]]), np.array([P[0], P[2], P[3]])]
        if schwelle: b0 = t.get('b', 0); s.boden([(a - w / 2, b0 - .02), (a + w / 2, b0 - .02), (a + w / 2, b0 + bis + .04), (a - w / 2, b0 + bis + .04)], z + .004, schwelle, schwellfarbe)

    def weg(s, *punkte): s.wege += [list(map(float, p)) for p in punkte]
    def kamera(s, name, von, nach, winkel=75): s.kameras.append((name, von, nach, winkel))
    def umriss(s, ring, z0, z1): s.umrisse.append(dict(ring=[[round(float(x), 2) for x in p] for p in ring], z0=float(z0), z1=float(z1)))
