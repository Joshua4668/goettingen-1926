# Baut texturen_neu/brunnen.glb und brunnen.json: Gänseliesel, eiserne Laube, Schale mit Drachenköpfen, Wasserstrahlen und Wasserspiegel.
# Aufruf: blender.exe --background --factory-startup --python brunnen.py   (rund 30 s, ohne Fenster)
# Meter, Ursprung = Brunnenmitte auf dem Pflaster, vorn = -y (im Spiel +z). Stufen, Becken und Mittelpfeiler bleiben wie in markt.glb.
import sys, os, math, json; sys.dont_write_bytecode = True
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, W)
import bpy, numpy as np, brunnen_figur as B
from brunnen_figur import v, bahn, Feld, ei, kegel, rampe, dreh
H = 1.40; SOHLE = 3.26+.066*H; UNTEN, OBEN = 1.61, 2.80      # Figurhöhe, Fußsohle, Wasserstand Becken und Schale
r_ = np.random.default_rng(1901); PI = np.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def objekt(n, P, F, C, mat, UV=None, UV2=None, glatt=True, ziel=None):
    me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(P).tolist(), [], [list(map(int, f)) for f in F]); C = np.asarray(C, float); C = np.c_[C, np.ones(len(C))] if C.shape[1] == 3 else C
    me.polygons.foreach_set('use_smooth', [glatt]*len(me.polygons)); m = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(m); L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L)
    for name, u in (('UVMap', UV), ('UV2', UV2)):
        if u is not None: me.uv_layers.new(name=name).data.foreach_set('uv', np.asarray(u, 'f')[L].ravel())
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.astype('f').ravel()); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; me.validate()
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    if ziel and ziel < 2*len(F):
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ziel/sum(len(f)-2 for f in F); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); o.data.validate()
    return o
def verbinden(L, n):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = n; L[0].data.name = n; return L[0]
# ---------- Figur. Farbe = Bronze, Alpha = Patina (0 blank .. 1 grün)
TON = {1: (.30, .185, .095), 2: (.245, .165, .085), 3: (.25, .15, .075), 4: (.225, .160, .080), 5: (.20, .135, .07), 6: (.29, .175, .085), 7: (.16, .125, .075), 8: (.16, .10, .055)}
PAT = {1: .10, 2: .42, 3: .16, 4: .34, 5: .40, 6: .15, 7: .60, 8: .1}
def rausch(P, f): return (np.sin(P[:, 0]*f+1.7*np.sin(P[:, 2]*f*.6))*np.sin(P[:, 1]*f*1.1+.7)+np.sin(P[:, 2]*f*.8+P[:, 0]*f*.9+2)*np.sin(P[:, 1]*f*.7+P[:, 2]*f*.3))*.25+.5
T_ = B.alles(); nah = []; fern = []
for n, (P, Q, T, N, m, h) in T_.items():
    ton = np.array([TON.get(i, (.2, .14, .08)) for i in range(9)])[m]; pat = np.array([PAT.get(i, .3) for i in range(9)])[m]; ab = np.clip((h-.50)/.44, 0, 1)**1.15; q = rausch(P, 38); streif = .5+.5*np.sin(P[:, 0]*150+3*np.sin(P[:, 1]*60))*np.sin(P[:, 1]*130+1)
    pat = np.clip(pat*(.45+1.1*q)+.22*(1-ab)*(pat > .12)+.18*np.clip(N[:, 2], 0, 1)*(pat > .2)+.16*streif*(m == 2)*q, 0, .85); C = ton*(.14+.86*ab[:, None])*(1+.12*(q[:, None]-.5)); C[m == 8] *= .8
    X = P*H+[0, 0, SOHLE]; F = Q.tolist()+T.tolist(); z = B.TEILE[n][1]; nah.append(objekt(n, X, F, np.c_[C, pat], 'bronze', ziel=z)); fern.append(objekt(n+'f', X, F, np.c_[C, pat], 'bronze', ziel=z//9))
verbinden(nah, 'figur'); verbinden(fern, 'figur_fern')
# ---------- Sammler für Eisen und Stein
class Netz:
    def __init__(s): s.P, s.F, s.C, s.n = [], [], [], 0
    def dazu(s, P, F, c): P = np.asarray(P, float).reshape(-1, 3); s.P.append(P); s.F += [tuple(int(i)+s.n for i in f) for f in F]; c = np.asarray(c, float); s.C.append(np.broadcast_to(c, (len(P), 3)) if c.ndim == 1 else c); s.n += len(P)
    def rohr(s, P, r, k, c, flach=1.):
        P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, n); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; a = np.cross(t[0], (0, 0, 1) if abs(t[0][2]) < .9 else (1, 0, 0)); R = []
        for i in range(n): a = a-t[i]*(a@t[i]); a /= np.linalg.norm(a)+1e-9; b = np.cross(t[i], a); w = np.arange(k)*2*PI/k; R.append(P[i]+r[i]*(np.cos(w)[:, None]*a+np.sin(w)[:, None]*b*flach))
        s.dazu(np.concatenate(R), [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1], tuple((n-1)*k+j for j in range(k))], c)
    def dreher(s, prof, k, c, o=(0, 0, 0), rot=0., form=None):
        w = np.arange(k)*2*PI/k+rot; R = [np.c_[r*np.cos(w)*(form(w, r, z) if form else 1), r*np.sin(w)*(form(w, r, z) if form else 1), np.full(k, z)]+o for r, z in prof]
        s.dazu(np.concatenate(R), [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(len(prof)-1) for j in range(k)], c)
    def kugel(s, p, r, c, k=6): s.dreher([(1e-3, -r), (r*.72, -r*.70), (r, 0), (r*.72, r*.70), (1e-3, r)], k, c, p)
    def blatt(s, p, u, n, l, b, c, roll=.5):   # geschwungenes Akanthusblatt, beidseitig
        u = v(*u); u /= np.linalg.norm(u); n = v(*n); n = n-u*(n@u); n /= np.linalg.norm(n)+1e-9; q = np.cross(n, u); t = np.linspace(0, 1, 6); w = roll*2.4*t**1.6; x = np.cumsum(np.r_[0, np.cos(w[1:])])*l/5; y = np.cumsum(np.r_[0, np.sin(w[1:])])*l/5; bb = b*np.array([.25, .85, 1., .80, .62, .06]); M = v(*p)+x[:, None]*u+y[:, None]*n
        R = np.concatenate([M-q*bb[:, None]+n*bb[:, None]*.35, M, M+q*bb[:, None]+n*bb[:, None]*.35]); e = np.concatenate([[(i, i+1, i+7, i+6), (i+6, i+7, i+13, i+12)] for i in range(5)]); s.dazu(np.r_[R, R-n*.004], [tuple(f) for f in e]+[tuple(f[::-1]+18) for f in e], c)
    def zu(s, n, mat, glatt=True): return objekt(n, np.concatenate(s.P), s.F, np.concatenate(s.C), mat, glatt=glatt)
E = Netz(); ei_ = (.050, .058, .054); eg = (.060, .078, .066); gold = (.78, .50, .15); R0 = .98; Z0 = 2.72; ZK = 4.62; ZR = 4.98; ZD = 6.02
def r_dome(z): t = np.clip((z-ZK)/(ZD-ZK), 0, 1); return R0*(1+.05*np.sin(np.clip(t/.35, 0, 1)*PI))*np.sqrt(np.clip(1-t**2.3, 0, 1))+.035*(t > .3)
def auf(th, z, aus=0.): th, z = np.asarray(th, float), np.asarray(z, float); r = r_dome(z)+aus; return np.stack(np.broadcast_arrays(r*np.cos(th), r*np.sin(th), z), -1)
def schnecke(th, z, r, dreh_, start, um=1.35, dick=.013, blume=True, knospe=False):   # Volute auf der Laubenfläche
    t = np.linspace(0, 1, 25); w = start+dreh_*t*um*2*PI; q = r*(1-.80*t); rr = max(float(r_dome(z)), .30); E.rohr(auf(th+q*np.cos(w)/rr, z+q*np.sin(w)), dick*(1-.45*t), 5, ei_); p = auf(th, z); n = v(math.cos(th), math.sin(th), .3)
    if blume:
        for i in range(5): a = i*2*PI/5; tg = v(-math.sin(th), math.cos(th), 0); E.blatt(p, tg*math.cos(a)+v(0, 0, math.sin(a))+n*.5, n, r*.42, r*.15, eg, .3)
        E.kugel(p+n*.018, .016, gold if knospe else ei_, 5)
    a = start+dreh_*.35*um*2*PI; q = r*(1-.8*.35); e = auf(th+q*math.cos(a)/rr, z+q*math.sin(a)); d = auf(th+1.4*q*math.cos(a)/rr, z+1.4*q*math.sin(a))-e; E.blatt(e, d, n, r*.62, r*.20, eg, .35)
SCH = Netz(); st = (.60, .53, .47); st2 = (.46, .42, .36)
for i in range(4):
    a = PI/4+i*PI/2; d = v(math.cos(a), math.sin(a), 0); tg = v(-d[1], d[0], 0); o = d*R0
    SCH.dreher([(.125, 1.30), (.125, 1.46), (.10, 1.50), (.078, 1.56), (.072, 2.0), (.078, 2.40), (.10, 2.46), (.075, 2.50), (.11, 2.58), (.135, 2.64), (.135, 2.71), (.001, 2.715)], 10, st, o)    # Säulchen unter der Stütze
    t = np.linspace(0, 1, 30); z = Z0+(ZK-Z0)*t; w = t*9*PI
    E.rohr(np.c_[o[0]+0*t, o[1]+0*t, z], .024-.004*t, 4, ei_); E.rohr(np.c_[o[0]+.031*np.cos(w), o[1]+.031*np.sin(w), z], .010, 5, ei_)
    for zz, rr in ((2.73, .062), (3.18, .040), (3.86, .040), (4.40, .044), (4.62, .070)): E.dreher([(.001, zz-.031), (.034, zz-.03), (rr, zz-.018), (rr*1.12, zz), (rr, zz+.018), (.034, zz+.03), (.001, zz+.031)], 8, ei_, o)
    for zz, k, l in ((2.80, 4, .20), (3.26, 4, .19), (3.92, 5, .21), (4.46, 5, .20)):
        for j in range(k): b = j*2*PI/k+zz*3; e = d*math.cos(b)+tg*math.sin(b); E.blatt(o+e*.02+v(0, 0, zz), e*.55+v(0, 0, 1), e, l*r_.uniform(.85, 1.15), .042, eg if j % 2 else ei_, .95)
    for s in (-1, 1):   # Ranken an der Stütze, außen mit Blüte
        for zz, g in ((3.02, .16), (3.58, .15), (4.16, .13)):
            w = np.linspace(0, 1, 26); q = g*(1-.75*w); b = -PI/2+s*w*2.7*PI; e = d*.45+tg*s; e /= np.linalg.norm(e); m = o+e*g*1.0+v(0, 0, zz+g); E.rohr(m+np.outer(q*np.cos(b)*s*-1*-1, e*s)+np.outer(q*np.sin(b), v(0, 0, 1)), .0115*(1-.4*w), 5, ei_)
    m = o+d*.16+v(0, 0, 3.56); E.rohr(bahn([o+v(0, 0, 3.30), o+d*.10+v(0, 0, 3.42), m], 5), .011, 5, ei_)
    for j in range(6): b = j*PI/3; e = tg*math.cos(b)+v(0, 0, math.sin(b)); E.blatt(m, e+d*.7, d, .115, .036, eg, .55)
    for j in range(3): E.kugel(m+d*(.05+.012*j)+tg*.018*(j-1), .013, gold, 5)
    # Fiale über der Stütze
    top = o*1.13+v(0, 0, 5.62); C = bahn([o+v(0, 0, ZK), o*1.04+v(0, 0, 4.95), o*1.09+v(0, 0, 5.3), top], 6); E.rohr(C, np.linspace(.024, .009, len(C)), 5, ei_)
    for zz, l in ((.25, .17), (.55, .15), (.8, .12)):
        p = C[int(zz*(len(C)-1))]
        for s in (-1, 1, 0): e = tg*s+d*(.6 if s == 0 else .1); E.blatt(p, e+v(0, 0, .8), e, l, .034, eg, .9); q = p+e*l*.75+v(0, 0, l*.8); E.rohr(bahn([p, p+e*l*.5+v(0, 0, l*.2), q], 4), .006, 4, ei_); E.kugel(q, .021, gold if s == 0 else ei_, 6)
    for j in range(5): b = j*2*PI/5; e = v(math.cos(b), math.sin(b), 0); E.blatt(top, e*.6+v(0, 0, 1), e, .095, .022, eg, .5)
    E.kugel(top+v(0, 0, .05), .02, gold, 6)
    # Feld zwischen zwei Stützen: Bogen aus zwei C-Schwüngen, Voluten darüber, Beeren in der Mitte
    mitte = a+PI/4; t = np.linspace(0, 1, 22)
    for s in (-1, 1):
        th = mitte+s*(PI/4)*(1-t); E.rohr(auf(th, ZK-.16+.44*np.sin(t*PI/2)**.8+.035*np.sin(t*3*PI)), .017, 5, ei_)
        w = np.linspace(0, 1, 16); q = .085*(1-.7*w); E.rohr(auf(mitte+s*(PI/4-.16)+q*np.cos(PI/2+s*w*2.4*PI)/R0, ZK-.12+q*np.sin(PI/2+s*w*2.4*PI)), .011, 5, ei_)
        schnecke(mitte+s*.53, ZK+.26, .155, s, PI/2, knospe=True); schnecke(mitte+s*.20, ZR+.10, .135, -s, -PI/2); schnecke(mitte+s*.58, ZR+.24, .135, -s, 0); schnecke(mitte+s*.22, ZR+.42, .125, s, PI, knospe=True); schnecke(mitte+s*.55, ZR+.60, .10, s, PI/2, blume=False); schnecke(mitte+s*.30, ZR+.76, .085, -s, 0, blume=False)
    p = auf(mitte, ZK+.28); E.rohr([p, p-v(0, 0, .06), p-v(0, 0, .11)], .009, 5, ei_)
    for j in range(8): b = j*2.4; E.kugel(p+v(.034*math.cos(b), .034*math.sin(b), -.12-.022*(j//3)), .021, gold, 5)
    for s in (-1, 1): E.blatt(p, v(-math.sin(mitte), math.cos(mitte), 0)*s+v(0, 0, -.2), v(math.cos(mitte), math.sin(mitte), 0), .15, .045, eg, .5)
    for th in (a, mitte): z = np.linspace(ZK if th == a else ZK+.28, ZD, 16); E.rohr(auf(th, z), .015 if th == a else .012, 5, ei_)
for z, k in ((ZK+.34, .014), (ZR+.30, .010)): w = np.linspace(0, 2*PI, 49); E.rohr(auf(w, z+.012*np.sin(w*8)), k, 5, ei_)
# Krone, Spitze und durchbrochene Wetterfahne
E.dreher([(.10, ZD-.05), (.13, ZD), (.10, ZD+.05), (.045, ZD+.10), (.035, ZD+.45), (.06, ZD+.50), (.035, ZD+.55), (.022, ZD+.9), (.04, ZD+.94), (.018, ZD+.98), (.012, 7.62), (.001, 7.64)], 8, ei_)
for zz, k, l in ((ZD+.02, 8, .30), (ZD+.14, 6, .22), (ZD+.50, 5, .17), (ZD+.92, 4, .11)):
    for j in range(k): b = j*2*PI/k+zz*5; e = v(math.cos(b), math.sin(b), 0); E.blatt(e*.03+v(0, 0, zz), e*.7+v(0, 0, 1), e, l, l*.17, eg, .9); E.kugel(e*(.03+l*.62)+v(0, 0, zz+l*.62), .017, gold if j % 2 else ei_, 5)
f = v(.80, -.60, 0); zf = 7.30
E.rohr([f*-.26+v(0, 0, zf), f*.26+v(0, 0, zf)], .008, 5, ei_)
for q in (.02, .24): E.rohr([f*q+v(0, 0, zf), f*q+v(0, 0, zf+.17)], .007, 4, gold)
E.rohr([f*.02+v(0, 0, zf+.17), f*.24+v(0, 0, zf+.17)], .007, 4, gold); t = np.linspace(0, 1, 16)
for s in (-1, 1): w = t*3*PI; q = .045*(1-.7*t); E.rohr(np.outer(.13+s*.045+s*q*np.cos(w), f)+np.outer(zf+.085+q*np.sin(w), v(0, 0, 1)), .005, 4, gold)
for p in (f*-.26, f*.26): 
    for j in range(3): e = (f*np.sign(p@f)*(j == 1)+v(0, 0, j-1)*.9); E.blatt(p+v(0, 0, zf), e+f*np.sign(p@f)*.4, np.cross(f, (0, 0, 1)), .055, .013, gold, .1)
for j in range(4): b = j*PI/2; e = v(math.cos(b), math.sin(b), 0); E.blatt(v(0, 0, 7.56), e+v(0, 0, 1.1), e, .07, .014, gold, .5)
E.zu('eisen', 'eisen'); objekt('eisen_fern', np.concatenate(E.P), E.F, np.concatenate(E.C), 'eisen', ziel=9000)
# ---------- Schale: Vierpass zwischen den Säulchen, unter jedem Lappen ein Ring mit Rohr und zwei Drachenköpfe
def vier(w, r, z): return 1-(.175*rampe(.5, .95, r))*(.5-.5*np.cos(4*w))
SCH.dreher([(.30, 1.84), (.46, 1.88), (.50, 1.94), (.44, 2.00), (.42, 2.10), (.50, 2.20), (.72, 2.30), (.93, 2.40), (1.03, 2.52), (1.06, 2.62), (1.12, 2.66), (1.16, 2.70), (1.17, 2.78), (1.13, 2.84), (1.06, 2.85), (1.03, 2.82), (1.00, 2.70), (.40, 2.66)], 48, st, form=vier)
SCH.dreher([(1.052, 2.560), (1.082, 2.575), (1.052, 2.595)], 48, st2, form=vier); SCH.zu('schale', 'schale')
def drache():
    F = Feld((-.17, -.24, -.14), (.17, .16, .15), .0045); p = lambda *a: F.plus(*a)
    p(ei((0, .06, .0), (.085, .11, .075)), 1, .02); p(kegel((0, -.02, .010), (0, -.165, -.005), .052, .040), 1, .03); p(kegel((0, .0, -.055), (0, -.130, -.070), .036, .024), 1, .02); p(ei((0, -.180, .010), (.044, .026, .026)), 1, .012)
    for s in (-1, 1): p(ei((s*.045, -.035, .042), (.022, .026, .022)), 1, .006); p(kegel((s*.030, -.070, .055), (s*.075, .020, .075), .013, .016), 1, .012); p(kegel((s*.060, .03, .05), (s*.105, .115, .085), .022, .006), 1, .015); p(ei((s*.022, -.190, .026), (.013, .013, .011)), 1, .008); p(kegel((s*.03, -.09, -.028), (s*.034, -.15, -.030), .012, .009), 1, .006); p(ei((s*.09, .07, -.03), (.020, .06, .045)), 1, .02)
    F.minus(kegel((0, -.05, -.040), (0, -.24, -.040), .012, .020), .008); F.beule(lambda x, y, z: .0035*np.sin(y*150)*np.sin(np.arctan2(x, z)*9)*(y > .0), (-.16, .0, -.13), (.16, .15, .14)); p(kegel((0, -.06, -.043), (0, -.215, -.050), .009, .009), 2, .001); return F.netz()
P, Q, T, N, m, h = drache(); K = []; D = []; DR = dreh(rz=0)
for i in range(4):
    a = -PI/2+i*PI/2
    for s in (-1, 1):
        w = a+s*.33; R = dreh(rz=math.degrees(w)+90); r = 1.06*float(vier(np.array(w), 1.06, 0)); o = v(math.cos(w), math.sin(w), 0)*(r-.05)+v(0, 0, 2.50); C = np.array(st)*(.42+.58*np.clip(h, 0, 1))[:, None]*(1+.25*(rausch(P, 60)-.5))[:, None]
        K.append(objekt('d', P@R.T+o, Q.tolist()+T.tolist(), C, 'schale', ziel=1100)); D.append((o+R@v(0, -.215, -.050), R@v(0, -1, 0), .46, .0070, 1))
    e = v(math.cos(a), math.sin(a), 0); tg = v(-e[1], e[0], 0); N_ = Netz(); w = np.linspace(0, 2*PI, 25); c = e*1.055+v(0, 0, 2.50)
    for rr, dd in ((.095, .020), (.062, .012)): N_.rohr(c+np.outer(np.cos(w)*rr, tg)+np.outer(np.sin(w)*rr, v(0, 0, 1)), dd, 6, st)
    N_.kugel(c, .055, st2, 8); N_.rohr([c, c+e*.085+v(0, 0, .02)], .014, 6, (.12, .10, .07)); K.append(N_.zu('n', 'schale')); D.append((c+e*.085+v(0, 0, .02), e+v(0, 0, .30), .92, .015, 1))
verbinden([bpy.data.objects['schale']]+K, 'schale')
# ---------- Strahlen: Schnabel der drei Gänse in die Schale, Schale ins Becken. Wurfbahn mit echter Schwerkraft
def spitze(p, n): n = v(*n); n /= np.linalg.norm(n); return v(*p)*H+v(0, 0, SOHLE), n
k = v(-.218, -.122, .524); n = v(-.50, -.86, -.10); n /= np.linalg.norm(n); p, d = spitze(k+n*.086-v(0, 0, .014), n+v(0, 0, .15)); G_ = [(p, d, .50, .0056, 0)]
for q, n in (((.156, -.110, .846), (-.12, -.86, -.45)), ((.202, -.148, .648), (-.02, -.80, -.58))): n = v(*n); n /= np.linalg.norm(n); p, d = spitze(v(*q)+n*.052, n); G_.append((p, d*(1, 1, .6), .60 if q[2] > .7 else .45, .0044, 0))
SP, SF, SC, SU, SU2, n0 = [], [], [], [], [], 0; info = []
for i, (p, d, tempo, dick, unten) in enumerate(G_+D):
    ziel = UNTEN if unten else OBEN; V = v(*d)*tempo*(1.45 if unten else 1.); T1 = (V[2]+math.sqrt(V[2]**2+2*9.81*(p[2]-ziel)))/9.81; t = np.linspace(0, T1, 27); X = v(*p)+np.outer(t, V)-np.outer(.5*9.81*t*t, v(0, 0, 1)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; tan = np.gradient(X, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    seite = np.cross(tan, (0, 0, 1)); seite /= np.linalg.norm(seite, axis=1)[:, None]+1e-6; hoch = np.cross(seite, tan); k_ = 6; w = np.arange(k_+1)*2*PI/k_
    for j in range(27):
        for a in w: SP.append(X[j]+dick*(math.cos(a)*seite[j]+math.sin(a)*hoch[j])); SC.append((j/26, i/16, dick*10, 1.)); SU.append((a/2/PI, 1-t[j])); SU2.append((s[j], 1-T1))
    SF += [(n0+(j+1)*(k_+1)+q, n0+(j+1)*(k_+1)+q+1, n0+j*(k_+1)+q+1, n0+j*(k_+1)+q) for j in range(26) for q in range(k_)]; n0 = len(SP)
    info.append(dict(x=round(float(X[-1][0]), 3), z=round(float(-X[-1][1]), 3), y=ziel, stark=round(max(dick/.015, .5), 2)))
    if np.hypot(*X[-1][:2]) > (2.35 if unten else .98): print('Strahl', i, 'trifft daneben', X[-1])
objekt('strahl', SP, SF, SC, 'strahl', SU, SU2)
def spiegel(n, ringe, k, z, form=None):
    N_ = Netz(); N_.dreher([(r, z) for r in ringe][::-1], k, (0, 0, 0), rot=PI/8, form=form); P = np.concatenate(N_.P); rand = np.repeat(np.linspace(1, 0, len(ringe)), k); return objekt(n, P, N_.F, np.c_[rand, rand, rand], 'spiegel', P[:, :2])
spiegel('spiegel_unten', [.60, 1.0, 1.4, 1.8, 2.15, 2.5*1/math.cos(PI/8)-.29], 8, UNTEN); spiegel('spiegel_oben', [.44, .60, .80, 1.035], 48, OBEN, vier)
json.dump(dict(strahlen=info, unten=UNTEN, oben=OBEN), open(W+'/../brunnen.json', 'w'))
for o in sc.objects:   # Rauminhalt muss positiv sein, sonst zeigen die Flächen nach innen und Godot blendet sie aus
    if o.name.startswith(('figur', 'eisen', 'schale', 'strahl')):
        o.data.calc_loop_triangles(); X = np.array([q.co for q in o.data.vertices]); I = np.array([q.vertices for q in o.data.loop_triangles]); V6 = np.einsum('ij,ij->', X[I[:, 0]], np.cross(X[I[:, 1]], X[I[:, 2]]))/6; print('Rauminhalt', o.name, round(float(V6), 4)); assert V6 > 0, o.name
for o in sc.objects: o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'Dreiecke')
bpy.ops.export_scene.gltf(filepath=W+'/../brunnen.glb', export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_animations=False)
if '--' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
