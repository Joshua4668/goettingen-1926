# Das Göttinger Gänseliesel (Paul Nisse, 1901) als weiche Volumenform. Genutzt von brunnen.py, läuft in Blenders Python (openvdb).
# Maße: Figur = 1 hoch, z oben, Blick nach -y, ihre rechte Hand bei -x. Vorbild: Fotos des Originals im Städtischen Museum und der Kopie am Markt.
import numpy as np, math, openvdb
from concurrent.futures import ThreadPoolExecutor
HAUT, KLEID, HAAR, GANS, KORB, SCHNABEL, SOCKEL, AUGE = range(1, 9)
v = lambda *a: np.array(a, np.float32)
def weich(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def rampe(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def dreh(rx=0, ry=0, rz=0):
    r = np.radians([rx, ry, rz]); c, s = np.cos(r), np.sin(r)
    return (np.array([[c[2], -s[2], 0], [s[2], c[2], 0], [0, 0, 1]])@np.array([[c[1], 0, s[1]], [0, 1, 0], [-s[1], 0, c[1]]])@np.array([[1, 0, 0], [0, c[0], -s[0]], [0, s[0], c[0]]])).astype(np.float32)
def achsen(u, n):   # Drehung: x entlang u, z entlang n
    u = v(*u); u /= np.linalg.norm(u); n = v(*n); n = n-u*(n@u); n /= np.linalg.norm(n); return np.stack([u, np.cross(n, u), n], 1)
class Feld:
    """Abstandsfeld auf einem Raster; R, t, s = Lage eines eigenen Koordinatensystems (Kopf)"""
    def __init__(s, lo, hi, h, R=None, t=(0, 0, 0), m=1.):
        s.lo, s.h = v(*lo), h; s.n = np.ceil((v(*hi)-s.lo)/h).astype(int)+1; s.d = np.full(s.n, .05/m, np.float32); s.m = np.zeros(s.n, np.uint8); s.R = R if R is not None else np.eye(3, dtype=np.float32); s.t = v(*t); s.mass = m
        s.a = [s.lo[i]+np.arange(s.n[i], dtype=np.float32)*h for i in range(3)]
    def _teil(s, lo, hi, rand):
        i = np.clip(np.floor((v(*lo)-rand-s.lo)/s.h).astype(int), 0, s.n); j = np.clip(np.ceil((v(*hi)+rand-s.lo)/s.h).astype(int)+1, 0, s.n)
        if (j <= i).any(): return None, None
        return tuple(slice(a, b) for a, b in zip(i, j)), (s.a[0][i[0]:j[0], None, None], s.a[1][None, i[1]:j[1], None], s.a[2][None, None, i[2]:j[2]])
    def plus(s, form, m, k=.01, form2=None):
        f, lo, hi = form; q, P = s._teil(lo, hi, k+3*s.h)
        if q is None: return
        d = np.broadcast_to(f(*P), s.d[q].shape); s.m[q] = np.where(d < s.d[q], m, s.m[q]); s.d[q] = weich(s.d[q], d, k)
    def minus(s, form, k=.005, m=None):
        f, lo, hi = form; q, P = s._teil(lo, hi, k+3*s.h)
        if q is None: return
        d = np.broadcast_to(-f(*P), s.d[q].shape)
        if m: s.m[q] = np.where(d > s.d[q], m, s.m[q])
        s.d[q] = -weich(-s.d[q], -d, k)
    def beule(s, f, lo, hi):   # f(x,y,z) > 0 trägt auf
        q, P = s._teil(lo, hi, 0); s.d[q] -= f(*P)
    def wert(s, P):   # linear im Raster ablesen
        g = np.clip((P-s.lo)/s.h, 0, s.n-1.001); i = g.astype(int); f = g-i; r = 0
        for c in np.ndindex(2, 2, 2): r = r+s.d[i[:, 0]+c[0], i[:, 1]+c[1], i[:, 2]+c[2]]*np.prod(np.where(c, f, 1-f), 1)
        return r
    def netz(s):
        g = openvdb.FloatGrid(1.); g.copyFromArray(s.d/s.h); P, T, Q = g.convertToPolygons(0., 0.); P = P*s.h+s.lo
        n = np.stack([s.wert(P+e*s.h)-s.wert(P-e*s.h) for e in np.eye(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9
        hohl = np.clip(s.wert(P+n*7*s.h)/(7*s.h), 0, 1)*.5+np.clip(s.wert(P+n*2.5*s.h)/(2.5*s.h), 0, 1)*.5
        i = np.clip(np.round((P-n*s.h-s.lo)/s.h).astype(int), 0, s.n-1); m = s.m[i[:, 0], i[:, 1], i[:, 2]]
        return (P@s.R.T)*s.mass+s.t, Q, T, n@s.R.T, m, hohl
# ---- Formen: (Funktion, Ecke unten, Ecke oben)
def ei(c, r, R=None):
    c, r = v(*c), v(*r); g = r.max() if R is not None else r
    def f(x, y, z):
        p = [x-c[0], y-c[1], z-c[2]]
        if R is not None: p = [p[0]*R[0, i]+p[1]*R[1, i]+p[2]*R[2, i] for i in range(3)]
        a = np.sqrt(sum((q/w)**2 for q, w in zip(p, r))); b = np.sqrt(sum((q/w**2)**2 for q, w in zip(p, r)))+1e-6; return a*(a-1)/b
    return f, c-g, c+g
def kegel(a, b, ra, rb, flach=None):
    a, b = v(*a), v(*b); e = b-a; l = max(float(e@e), 1e-9); r = max(ra, rb)
    def f(x, y, z):
        p = [x-a[0], y-a[1], z-a[2]]; t = np.clip((p[0]*e[0]+p[1]*e[1]+p[2]*e[2])/l, 0, 1); return np.sqrt((p[0]-t*e[0])**2+(p[1]-t*e[1])**2+(p[2]-t*e[2])**2)-(ra+(rb-ra)*t)
    return f, np.minimum(a, b)-r, np.maximum(a, b)+r
def kette(F, P, r, m, k=.01):
    for i in range(len(P)-1): F.plus(kegel(P[i], P[i+1], r[i], r[i+1]), m, k)
def bahn(P, n):   # glatte Kurve durch die Punkte
    P = np.array(P, float); q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, n, endpoint=False): a.append(.5*(2*q[i]+(q[i+1]-q[i-1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(3*q[i]-q[i-1]-3*q[i+1]+q[i+2])*t**3))
    return np.array(a+[P[-1]])
def feder(F, a, b, breit, n, m=GANS, dick=.0042, k=.003):
    a, b = v(*a), v(*b); F.plus(ei((a+b)/2, (np.linalg.norm(b-a)/2, breit, dick), achsen(b-a, n)), m, k)
def fluegel(F, knochen, spitzen, n, breit=.024, m=GANS):
    """Knochenlinie und Spitzenlinie; dazwischen Schwungfedern, darüber zwei Lagen Deckfedern"""
    K = bahn(knochen, 12); S = bahn(spitzen, 12); N = 13; n = v(*n)
    for lage, (l, w, h) in enumerate(((1., 1., 0), (.62, 1.05, .0045), (.36, 1.1, .008))):
        for i in range(N):
            t = (i+.5*(lage % 2))/(N-1); t = min(t, 1); a, b = K[int(t*(len(K)-1))], S[int(t*(len(S)-1))]; b = a+(b-a)*l; q = n*h; feder(F, a+q, b+q+n*(.0025*(i % 2)), breit*w, n, m)
    kette(F, K[::3], np.linspace(.019, .009, len(K[::3])), m, .014)
def schwimmfuss(F, a, spitze, quer, m, g=1.):
    a, s, q = v(*a), v(*spitze), v(*quer); e = [s-q*.85, s, s+q*.85]
    e[0] = a+(e[0]-a)*.93; e[2] = a+(e[2]-a)*.93
    for x in e: F.plus(kegel(a, x, .0055*g, .0032*g), m, .004)
    n = np.cross(s-a, q); n /= np.linalg.norm(n); u = (s-a)/np.linalg.norm(s-a)
    for x, y in ((e[0], e[1]), (e[1], e[2])):
        for t in (.3, .5, .7): p = x*(1-t)+y*t; F.plus(kegel(a, a+(p-a)*.88, .003*g, .003*g), m, .009*g)
def kopf():
    R = dreh(rx=0, ry=0, rz=17)@dreh(ry=9)@dreh(rx=25); m = .181; F = Feld((-.5, -.62, -.72), (.5, .72, .56), .0058, R, (.008, -.016, .903), m)
    H = lambda c, r, k=.05, R=None: F.plus(ei(c, r, R), HAUT, k)
    F.plus(kegel((0, -.12, -.52), (0, .04, -.24), .140, .165), HAUT, .05)                       # Hals
    H((0, .06, .10), (.345, .415, .375)); H((0, -.10, -.10), (.272, .285, .30), .10); F.plus(kegel((0, -.17, -.24), (0, -.265, -.405), .15, .070), HAUT, .10)
    for s in (-1, 1):
        H((s*.145, -.245, -.185), (.115, .105, .115), .10); F.plus(kegel((s*.20, .0, -.20), (s*.05, -.22, -.38), .085, .06), HAUT, .09)
        F.minus(ei((s*.135, -.415, -.03), (.088, .075, .050)), .075)
        F.plus(kegel((s*.05, -.352, .040), (s*.20, -.292, .045), .022, .016), HAUT, .055)      # Brauenbogen
        F.plus(ei((s*.132, -.268, -.035), (.068, .0700, .060)), AUGE, .006)
        F.plus(ei((s*.132, -.272, -.031), (.082, .087, .071)), HAUT, .012)         # Lid, gleich unten aufgeschnitten
        F.minus(ei((s*.132, -.372, -.079), (.066, .060, .0190), dreh(ry=s*4)), .006)
        F.plus(kegel((s*.075, -.338, -.079), (s*.190, -.302, -.072), .0065, .005), HAUT, .010)  # Unterlid
        F.plus(kegel((s*.068, -.345, -.052), (s*.203, -.296, -.050), .0075, .005), HAUT, .008)  # Lidkante
        H((s*.338, .055, -.075), (.030, .058, .092), .02, dreh(rx=-12)); F.minus(ei((s*.376, .045, -.065), (.020, .030, .050)), .012); H((s*.326, .025, -.155), (.026, .028, .030), .02)
        H((s*.032, -.396, -.176), (.021, .028, .018), .022); F.minus(ei((s*.024, -.412, -.200), (.012, .016, .009)), .008)
    F.plus(kegel((0, -.345, -.01), (0, -.410, -.125), .019, .023), HAUT, .045); H((0, -.430, -.156), (.027, .029, .026), .03)
    X = np.linspace(-1, 1, 9)
    o = [(x*.074, -.392+.050*x*x, -.262+.010*np.exp(-(abs(x)-.28)**2/.03)-.004*x*x) for x in X]; u = [(x*.064, -.388+.042*x*x, -.293+.008*x*x) for x in X]
    H((0, -.335, -.275), (.10, .052, .062), .06)
    kette(F, o, .0195-.013*X**2, HAUT, .012); kette(F, u, .0225-.015*X**2, HAUT, .012)
    F.minus((lambda x, y, z: np.sqrt((z+.277-.004*np.cos(x*40)-.3*x*x)**2+((y+.415-6*x*x))**2*.25)-.0065+np.maximum(np.abs(x)-.074, 0), v(-.1, -.46, -.31), v(.1, -.32, -.25)), .008)
    F.minus(ei((0, -.425, -.222), (.010, .020, .024)), .02)                                     # Rinne unter der Nase
    for s in (-1, 1): F.minus(ei((s*.083, -.365, -.270), (.012, .016, .010)), .02)
    # Haar: Mittelscheitel, in Strähnen nach hinten zum geflochtenen Knoten
    def haar(x, y, z):
        d = ei((0, .065, .105), (.385, .452, .405))[0](x, y, z); phi = np.arctan2(x, z+.12); a = np.abs(phi)
        s1 = np.sin(a*13+2.4*np.sin(y*4+a*2)+x*2)*.6+np.sin(a*29+2*np.sin(y*3+1)+5*y)*.4; d = d-(.0065*s1+.0025*np.sin(a*67+6*y))*rampe(.02, .20, np.abs(x))+.030*np.exp(-(x/.022)**2)*rampe(.30, .16, y)-.012*np.exp(-((np.abs(x)-.075)/.05)**2)*rampe(.3, .1, y)
        rand = .262-.50*np.abs(x)-1.5*np.maximum(np.abs(x)-.20, 0); hinten = rampe(-.16, .13, y); g = rand*(1-hinten)+(-.05-.30*rampe(.10, .30, y))*hinten; g = g+.006*np.sin(a*13)
        return -weich(-d, -(g-z)*.75, .035)
    F.plus((haar, v(-.42, -.42, -.42), v(.42, .56, .54)), HAAR, .012)
    for s in (-1, 1):   # Strähne, die über das Ohr nach hinten läuft
        kette(F, bahn([(s*.292, -.165, .05), (s*.350, -.02, -.012), (s*.350, .13, -.01), (s*.27, .30, -.03), (s*.13, .42, -.05)], 5), np.full(21, .046), HAAR, .05)
    for q in range(2):
        for i in range(34):
            t = i/33; a = q*np.pi+t*2.3*np.pi; r = .150*(1-.80*t); e = .030*(-1)**i; z = .0
            F.plus(ei((np.cos(a)*(r+e), .455+.085*t+z, -.045+np.sin(a)*(r+e)), (.046, .050, .046), dreh(ry=-np.degrees(a)+45*(-1)**i)@np.diag([1, 1, 1]).astype(np.float32)), HAAR, .006)
    F.plus(ei((0, .43, -.045), (.17, .08, .17)), HAAR, .03)
    return F.netz()
def faltig(th, z):
    a = rampe(.645, .20, z); w = np.cos(13*th+1.3*np.sin(2*th+1)+2.2*(z-.4))*.55+np.cos(21*th+2.*np.sin(3*th)+.8)*.25+np.cos(7*th+.6+1.5*z)*.45; return (.0022+.0105*a)*(np.sqrt((w+.25)**2+.03)*1.5-.80)
def koerper():
    F = Feld((-.20, -.20, -.012), (.205, .16, .87), .0021)
    torso = Feld((-.20, -.20, .56), (.205, .16, .87), .0021); T = torso
    T.plus(ei((0, .004, .722), (.080, .058, .098)), 1, .02); T.plus(ei((0, .002, .645), (.080, .060, .085)), 1, .04); T.plus(kegel((-.072, .010, .750), (.075, .010, .755), .031, .031), 1, .035); T.plus(kegel((-.05, .018, .768), (.05, .018, .770), .020, .020), 1, .03)
    for s in (-1, 1): T.plus(kegel((s*.012, .014, .806), (s*.068, .013, .764), .020, .016), 1, .03); T.plus(ei((s*.045, .040, .725), (.036, .022, .048)), 1, .02)
    q = tuple(slice(int(round((T.lo[i]-F.lo[i])/F.h)), int(round((T.lo[i]-F.lo[i])/F.h))+T.n[i]) for i in range(3)); q = tuple(slice(a.start, min(a.stop, F.n[i])) for i, a in enumerate(q)); dt = T.d[tuple(slice(0, a.stop-a.start) for a in q)]
    x, y, z = F.a[0][q[0], None, None], F.a[1][None, q[1], None], F.a[2][None, None, q[2]]
    nackt = np.maximum(dt, .70-z); F.m[q] = np.where(nackt < F.d[q], HAUT, F.m[q]); F.d[q] = np.minimum(F.d[q], nackt)
    F.plus(kegel((0, .014, .775), (.002, .000, .872), .0315, .0275), HAUT, .035)
    for s in (-1, 1): F.plus(kegel((s*.012, -.044, .776), (s*.062, -.024, .780), .0035, .004), HAUT, .022)      # Schlüsselbeine
    # Arme. Rechts hängt herab und greift die Flügel, links trägt Gänschen und Korb
    kette(F, [(-.096, .010, .750), (-.121, .024, .608)], [.0275, .0225], HAUT, .015); kette(F, [(-.121, .024, .608), (-.136, .010, .565), (-.147, -.002, .482)], [.0225, .0225, .0145], HAUT, .012)
    kette(F, [(.098, .010, .755), (.142, .036, .650)], [.0275, .0225], HAUT, .015); kette(F, [(.142, .036, .650), (.132, -.008, .688), (.106, -.066, .727)], [.0225, .0215, .0145], HAUT, .012)
    F.plus(ei((-.150, -.004, .456), (.0135, .021, .024)), HAUT, .012)
    for i in range(4): yy = -.022+.0125*i; kette(F, [(-.158, yy, .462), (-.170, yy-.002, .444), (-.163, yy-.002, .426), (-.150, yy, .423)], [.0072, .0070, .0062, .0052], HAUT, .003)
    kette(F, [(-.140, -.016, .466), (-.136, -.030, .446), (-.146, -.034, .430)], [.0078, .0068, .0056], HAUT, .005)
    F.plus(ei((.088, -.092, .738), (.017, .026, .014), dreh(rx=-25, rz=25)), HAUT, .014)
    for i in range(4): zz = .731+.0125*i; kette(F, [(.078, -.112, zz-.004), (.080, -.136, zz), (.096, -.1495, zz+.003), (.113-.002*abs(i-1.5), -.150, zz+.005)], [.0078, .0074, .0068, .0056], HAUT, .003)
    kette(F, [(.092, -.092, .750), (.104, -.104, .775), (.117, -.118, .789)], [.0080, .0070, .0056], HAUT, .006)
    # Beine, barfuß
    for s, fx, fy, w in ((-1, -.041, -.012, -5), (1, .046, .006, 20)):
        kette(F, [(fx*.95, .012, .27), (fx, fy+.030, .175), (fx, fy+.024, .045)], [.034, .0325, .0195], HAUT, .012); R = dreh(rz=w); p = lambda a, b, c: (v(a*s, b, 0)@R.T+v(fx, fy+.02, c))
        F.plus(ei(p(0, .014, .020), (.0185, .022, .021)), HAUT, .014); F.plus(kegel(p(0, .004, .030), p(-.001, -.060, .013), .0195, .0115), HAUT, .014); F.plus(kegel(p(.007, -.01, .014), p(.011, -.062, .010), .013, .010), HAUT, .012); F.plus(kegel(p(-.005, -.03, .014), p(-.011, -.066, .010), .012, .010), HAUT, .012)
        for i in range(5): xx = -.0165+.0088*i; ll = (-.101, -.103, -.099, -.092, -.083)[i]; r = (.0082, .0062, .0058, .0055, .0050)[i]; F.plus(kegel(p(xx, -.066, .012), p(xx*1.08, ll+.006, r), r, r), HAUT, .003); F.plus(ei(p(xx*1.08, ll+.004, r+.001), (r*1.12, r*1.2, r*1.0)), HAUT, .002)
        for a in (-1, 1): F.plus(ei((fx+a*.0165, fy+.024, .050), (.007, .009, .009)), HAUT, .010)
    F.minus((lambda x, y, z: z*1., v(-.2, -.2, -.02), v(.2, .2, .0)), .0)
    # Rock: in Falten, Saum knapp über den Knöcheln, unten hohl
    def rock(x, y, z, innen=0.):
        t = np.clip((.66-z)/.53, 0, 1); bx = .083+.036*t**.75-.003*t**6; by = .062+.040*t**.7; yy = y-.004*t; th = np.arctan2(yy/by, x/bx); r = np.sqrt((x/bx)**2+(yy/by)**2); f = faltig(th, z); d = (r-1)*np.minimum(bx, by)*1.03-f*np.minimum(r, 1.2)+innen
        saum = .126+.005*np.sin(3*th+.7)+.004*np.sin(8*th); return np.maximum(d*.82, np.maximum(saum-z, z-.66))
    F.plus((rock, v(-.135, -.125, .11), v(.135, .125, .665)), KLEID, .002)
    F.minus((lambda x, y, z: np.maximum(rock(x, y, z, .0075), z-.21), v(-.13, -.12, .10), v(.13, .12, .21)), .004)
    for s in (-1, 1): kette(F, [(s*.041, .015, .24), (s*.043, .018, .175), (s*.044, .02, .12)], [.0335, .0325, .027], HAUT, .003)
    # Mieder: glatt, vorn geschlossen, unten eine abstehende Kante; Ausschnitt fällt von der linken Schulter zum rechten Arm
    aus = lambda x, y: .745+.20*np.maximum(x-.01, 0)-.05*np.maximum(-x-.04, 0)+.022*rampe(-.02, .04, y)-.10*np.maximum(x-.085, 0)
    kn = .0016*np.sin(z*150+x*14+1.5*np.sin(x*45))*np.exp(-(x/.055)**2)*(y < 0)+.0012*np.sin(z*95+x*70)
    unten = .636+.004*np.exp(-(x/.010)**2)*(y < 0); m1 = np.maximum(dt-.0062-kn-.0035*rampe(.675, .640, z)+.0042*np.exp(-(x/.0022)**2)*(y < 0), np.maximum(z-aus(x, y), unten-z))
    F.m[q] = np.where(m1 < F.d[q], KLEID, F.m[q]); F.d[q] = weich(F.d[q], m1, .002)
    for h, dick, hoch, nei in ((-.004, .0125, .0095, 0.), (-.022, .0112, .0085, .16)):
        zz = aus(x, y)+h-nei*np.maximum(-x+.03, 0)*(y < .01); b = np.sqrt((np.maximum(dt-dick*.45, -.01)/(dick*.55))**2+((z-zz)/hoch)**2)-1+.16*np.sin((z-zz)*520+x*30); b = b*.006; b = np.maximum(b, np.abs(x)-.110); F.m[q] = np.where(b < F.d[q], KLEID, F.m[q]); F.d[q] = weich(F.d[q], b, .006)
    for s, a, b in ((-1, v(-.096, .010, .750), v(-.121, .024, .608)), (1, v(.098, .010, .755), v(.142, .036, .650))):
        e = (b-a)/np.linalg.norm(b-a); L = np.linalg.norm(b-a); o = (.0, .072) if s < 0 else (-.010, .062); r0 = .0345
        def aermel(x, y, z, a=a, e=e, o=o):
            p = [x-a[0], y-a[1], z-a[2]]; t = p[0]*e[0]+p[1]*e[1]+p[2]*e[2]; u = [p[i]-t*e[i] for i in range(3)]; r = np.sqrt(u[0]**2+u[1]**2+u[2]**2); w = np.arctan2(u[1], u[0]); r1 = .0335+.0055*np.sin(np.clip((t-o[0])/(o[1]-o[0]), 0, 1)*np.pi)+.0020*np.sin(w*9+t*60)
            return np.maximum((r-r1)*.85, np.maximum(o[0]-t, t-o[1]))
        F.plus((aermel, np.minimum(a, b)-.04, np.maximum(a, b)+.04), KLEID, .012)
        c = a+e*o[1]
        F.plus((lambda x, y, z, c=c, e=e: np.maximum(np.abs(np.sqrt(np.maximum((x-c[0])**2+(y-c[1])**2+(z-c[2])**2-((x-c[0])*e[0]+(y-c[1])*e[1]+(z-c[2])*e[2])**2, 0))-.0290)-.0045, np.abs((x-c[0])*e[0]+(y-c[1])*e[1]+(z-c[2])*e[2])-.0085), c-.04, c+.04), KLEID, .003)
    return F.netz()
def gans():
    F = Feld((-.37, -.24, .03), (.07, .33, .575), .0021); G = lambda c, r, k=.05, R=None: F.plus(ei(c, r, R), GANS, k)
    A = achsen((.05, .62, -.60), (0, .7, .7))
    G((-.190, .012, .292), (.142, .067, .075), .03, A); G((-.196, -.040, .362), (.068, .061, .070), .05); G((-.184, .035, .236), (.062, .060, .064), .06); G((-.188, -.004, .232), (.060, .056, .064), .06); kette(F, [(-.180, .070, .225), (-.172, .125, .182), (-.168, .150, .170)], [.040, .020, .008], GANS, .03)
    for i in range(5): feder(F, (-.175, .095, .205), (-.172+(i-2)*.016, .172-.004*abs(i-2), .158), .011, (0, .6, .8))
    H = bahn([(-.198, -.066, .390), (-.203, -.098, .430), (-.205, -.095, .470), (-.206, -.092, .500), (-.212, -.106, .522)], 6); kette(F, H, np.interp(np.linspace(0, 1, len(H)), [0, .3, .6, 1], [.043, .030, .0215, .0215]), GANS, .014)
    n = v(-.50, -.86, -.10); n /= np.linalg.norm(n); k = v(-.218, -.122, .524); R = achsen(n, (0, 0, 1)); q = np.cross(v(0, 0, 1), n)
    G(k, (.0365, .0225, .0245), .012, R); G(k+n*.018-v(0, 0, .004), (.030, .0185, .0175), .012, R)
    s0, s1 = k+n*.032, k+n*.092
    for w in (-1, 0, 1): F.plus(kegel(s0+q*w*.0070+v(0, 0, .0045*(w == 0)), s1+q*w*.0045+v(0, 0, -.004), .0092, .0048), SCHNABEL, .006)
    for w in (-1, 1): F.plus(kegel(s0+q*w*.0048+v(0, 0, -.012), k+n*.080+q*w*.0028+v(0, 0, -.0235), .0070, .0034), SCHNABEL, .006)
    for w in (-1, 1): e = k+n*.012+q*w*.0205+v(0, 0, .0065); F.plus(ei(e, (.0062, .0062, .0062)), AUGE, .002); F.plus(kegel(e+n*.007+v(0, 0, .004), e-n*.006+v(0, 0, .006), .0032, .003), GANS, .004); F.minus(ei(s0+n*.020+q*w*.0085+v(0, 0, .004), (.005, .002, .002), R), .002)
    # Gefieder: feine Schuppung, am Hals Riefen
    F.beule(lambda x, y, z: .0017*np.sin(230*(z*.72-y*.70)+2.2*np.sin(x*95+z*40))*np.sin(190*x+110*(z*.7+y*.7))+.0010*np.sin(x*260+z*90)*np.sin(z*210+y*60), (-.30, -.13, .12), (-.10, .18, .47))
    # Flügel: der äußere hebt sich nach hinten weg, der innere legt sich hinter den Rock
    kette(F, [(-.188, .0, .375), (-.166, .002, .418), (-.155, .004, .438)], [.030, .018, .013], GANS, .02)
    fluegel(F, [(-.158, .006, .432), (-.192, .060, .452), (-.232, .130, .420), (-.262, .190, .345)], [(-.196, .060, .300), (-.226, .130, .268), (-.262, .200, .222), (-.292, .262, .190)], (-.80, .45, .35), .0235)
    fluegel(F, [(-.150, .010, .434), (-.122, .080, .440), (-.075, .125, .412), (-.020, .142, .372)], [(-.128, .095, .285), (-.085, .132, .262), (-.030, .150, .262), (.028, .150, .300)], (-.25, .95, .15), .0235)
    for a, b, c, d, e, w in (((-.205, -.020, .205), (-.216, -.032, .166), (-.222, -.046, .120), (-.232, -.074, .062), (.024, -.004, -.004), 1), ((-.158, -.036, .208), (-.142, -.084, .180), (-.134, -.122, .146), (-.130, -.146, .092), (.021, .007, .002), 1)):
        kette(F, [a, b], [.026, .010], GANS, .02); kette(F, [b, c], [.0070, .0058], SCHNABEL, .008); schwimmfuss(F, c, d, e, SCHNABEL); 
    return F.netz()
def kueken(F, brust, leib, heck, hals, kopf, schau, g, wingR=None, wingL=None):
    for a, r, k in ((brust, .036, .02), (leib, .040, .03), (heck, .026, .03)): F.plus(ei(a, (r*g, r*g, r*g*1.05)), GANS, k*g)
    e = v(*heck)+(v(*heck)-v(*leib))*.75; F.plus(kegel(heck, e, .021*g, .007*g), GANS, .02*g); kette(F, bahn([brust, hals, kopf], 5), np.linspace(.024, .0150, 11)*g, GANS, .012*g)
    n = v(*schau); n /= np.linalg.norm(n); R = achsen(n, (0, .3, 1)); q = R[:, 1]; k = v(*kopf); F.plus(ei(k+n*.006*g, (.0265*g, .0185*g, .0195*g), R), GANS, .008*g)
    for w in (-1, 0, 1): F.plus(kegel(k+n*.024*g+q*w*.0045*g, k+n*.054*g+q*w*.0040*g, .0068*g, .0040*g), SCHNABEL, .005*g)
    F.plus(kegel(k+n*.022*g-R[:, 2]*.008*g, k+n*.046*g-R[:, 2]*.011*g, .0048*g, .003*g), SCHNABEL, .002)
    for w in (-1, 1): F.plus(ei(k+n*.010*g+q*w*.0165*g+R[:, 2]*.004*g, (.0046*g,)*3), AUGE, .0015)
def korb():
    F = Feld((.08, -.25, .37), (.34, .13, .73), .0018); C = v(.206, -.040, .545); r = v(.086, .120, .112)
    def schale(x, y, z, i=0.):
        d = ei(C, r-i)[0](x, y, z); th = np.arctan2((y-C[1])/r[1], (x-C[0])/r[0]); zz = z+.004*np.sin(th*2); b = np.floor((zz-.40)/.030); u = (zz-.40)/.030-b; g = np.cos(th*7+b*np.pi)
        w = .0040*np.tanh(3.*g)*(1-(2*u-1)**6)-.0022*rampe(.80, .95, np.abs(2*u-1))-.0016*np.exp(-(g/.12)**2)+.0008*np.sin(z*900+th*3)*(g > 0); return np.maximum(d-(w if i == 0 else 0), z-.548-.004*np.sin(th*3))
    F.plus((schale, C-r-.006, C+r+.006), KORB, .001); F.minus((lambda x, y, z: np.maximum(ei(C, r-.009)[0](x, y, z), z-.7), C-r, C+r), .002)
    t = np.linspace(0, 2*np.pi, 49); kette(F, np.c_[C[0]+np.cos(t)*.081, C[1]+np.sin(t)*.116, .548+.004*np.sin(t*3)+.0022*np.sin(t*20)], np.full(49, .0068), KORB, .004)
    for w in (-.0085, 0, .0085): B = bahn([(C[0]-.082, C[1]+.012+w, .515), (C[0]-.083, C[1]+.014+w, .575), (C[0]-.070, C[1]+.022+w, .650), (C[0]-.040, C[1]+.030+w, .700), (C[0]+.010, C[1]+.028+w, .705), (C[0]+.060, C[1]+.020+w, .655), (C[0]+.083, C[1]+.014+w, .585), (C[0]+.083, C[1]+.012+w, .515)], 5); kette(F, B, np.full(len(B), .0058), KORB, .005)
    # halb offener Deckel hinter dem Gänschen
    D = achsen((1, 0, 0), (0, -.86, .50)); F.plus(ei((C[0]+.004, C[1]+.004, .592), (.072, .062, .0052), D), KORB, .003); F.beule(lambda x, y, z: .0012*np.sin(x*330)*np.sin(z*300), (.12, -.10, .555), (.29, .05, .66))
    p = v(.204, -.122, .570); kueken(F, p+v(0, -.018, .010), p+v(0, .008, .0), p+v(0, .042, -.006), p+v(-.002, -.030, .048), p+v(-.002, -.026, .078), (-.02, -.80, -.58), 1.0)
    for i in range(5): feder(F, p+v(.030, .006, .010), p+v(.090+.004*i, .010+.006*i, .056-.018*i), .0120, (.2, -.9, .3), k=.004); feder(F, p+v(-.028, .004, .008), p+v(-.076-.001*i, .002+.006*i, .046-.016*i), .0110, (-.2, -.9, .3), k=.004)
    return F.netz()
def arm_gans():
    F = Feld((.02, -.21, .64), (.215, -.02, .90), .0015); kueken(F, (.155, -.100, .765), (.124, -.104, .752), (.088, -.112, .737), (.166, -.104, .812), (.156, -.110, .846), (-.12, -.86, -.45), 1.0)
    for i in range(5): feder(F, (.146, -.138, .768), (.060+.004*i, -.142+.002*i, .712+.013*i), .0115, (.15, -.95, .25), k=.004)
    for w, d in ((0, 0), (.022, .012)): kette(F, [(.112+w, -.125, .728), (.126+w, -.142, .712-d)], [.016, .0075], GANS, .012); kette(F, [(.126+w, -.142, .712-d), (.150+w, -.158, .704-d), (.170+w, -.164, .698-d)], [.0056, .0046, .0042], SCHNABEL, .004); schwimmfuss(F, (.170+w, -.164, .698-d), (.200+w*.8, -.172, .684-d), (.004, -.004, .012), SCHNABEL, .75)
    return F.netz()
def sockel():
    F = Feld((-.17, -.17, -.075), (.17, .17, .02), .0024); w = np.arange(8)*np.pi/4+np.pi/8
    def acht(x, y, z): return np.maximum(np.maximum.reduce([x*np.cos(a)+y*np.sin(a) for a in np.arange(8)*np.pi/4])-.140+.012*rampe(-.01, .0, z), np.maximum(z-.0015*np.sin(x*55+1)*np.sin(y*48), -.066-z))
    F.plus((acht, v(-.16, -.16, -.07), v(.16, .16, .01)), SOCKEL, .002); F.d[:] = F.d; return F.netz()
TEILE = dict(kopf=(kopf, 15000), koerper=(koerper, 24000), gans=(gans, 17000), korb=(korb, 13000), armgans=(arm_gans, 6000), sockel=(sockel, 700))
def alles(nur=None):
    namen = nur or list(TEILE)
    with ThreadPoolExecutor(6) as ex: return dict(zip(namen, ex.map(lambda n: TEILE[n][0](), namen)))
