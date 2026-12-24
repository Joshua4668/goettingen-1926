# Baut alle Bäume, Sträucher, Beete, Kübel und Blumen neu (für Blender 5.3). Namen und Maße wie in karte/stadt/module.glb, damit sie sich dort einsetzen lassen.
# In Blender: T = r"...\texturen_neu"; exec(compile(open(T+r"\werkzeug\pflanzen.py", encoding="utf8").read(), "pflanzen", "exec"))
# Ergebnis: Sammlung "Pflanzen_neu" und texturen_neu/pflanzen.glb. Alle Blätter nutzen ein Bild (pflanzen.png), die Stämme rinde.png.
import bpy, math, os
import numpy as np
from mathutils import Vector as V3
rng = np.random.default_rng(1926); Z = V3((0, 0, 1)); PI2 = 2*math.pi
FELD = {'linde': (0, 1, 1, 0, 0), 'oval': (1, 1, 1, 0, 0), 'strauch': (2, 1, 1, 0, 0), 'efeu': (0, 0, 1, 0, 0), 'rot': (1, 0, .5, 0, 1), 'flieder': (1, 0, .5, 1, 1), 'apfel': (1, 0, .5, 0, 0), 'kern': (2, 0, 1, 0, 0)}
# Felder in blumen.png: Spalte, Reihe von oben, Breite, Höhe (4 x 4)
BLUM = {'geranie': (0, 0, 1, 1), 'geranie2': (1, 0, 1, 1), 'geranie3': (2, 0, 1, 1), 'wild': (3, 0, 1, 1), 'busch': (0, 1, 1, 1), 'zwiebel': (1, 1, 1, 1), 'kohl': (2, 1, 1, 1), 'salat': (3, 1, 1, 1), 'dahlie': (0, 2, 1, 1), 'aster': (1, 2, 1, 1), 'sonne': (2, 2, 1, 1), 'bohne': (3, 2, 1, 2), 'bkern': (0, 3, 1, 1), 'erde': (1, 3, 1, 1), 'tagetes': (2, 3, 1, 1)}
FEST, SORTE = .6, .3   # Deckkraft der Eckenfarbe als Kennzeichen: feste Fläche (nie wegblenden) / Farbe wechselt je Standort
def uv(feld, u, v):   # u, v von 0 bis 1 im Feld, v nach oben
    if feld in BLUM: c, r, b, h = BLUM[feld]; return ((c+u*b)/4, 1-(r+h-v*h)/4)
    c, r, s, x, y = FELD[feld]; return ((c+(x+u)*s)/3, (r+(y+v)*s)/2)
class Netz:
    def __init__(s): s.v = []; s.f = []; s.u = []; s.c = []; s.n = []; s.a = []; s.art = 1.
    def p(s, v, u, c, n): s.v.append(tuple(v)); s.u.append(u); s.c.append(tuple(min(1, max(0, x)) for x in c)); s.n.append(tuple(V3(n).normalized())); s.a.append(s.art); return len(s.v)-1
    def karte(s, p, n, gx, gy, feld, c, roll=0., nm=None, faecher=True, woelb=.2, beid=False):
        n = n.normalized(); x = Z.cross(n); x = x.normalized() if x.length > .05 else V3((1, 0, 0)); y = n.cross(x); a, b = math.cos(roll), math.sin(roll); X = x*a+y*b; Y = y*a-x*b; nm = nm or (lambda q: n); g = (gx+gy)/2; i = []
        for (k, l) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = p+X*k*gx+Y*l*gy-n*g*(woelb if faecher else 0); i.append(s.p(q, uv(feld, .5+k*.48, .5+l*.48), c, nm(q)))
        if faecher: q = p+n*g*woelb*.5; m = s.p(q, uv(feld, .5, .5), c, nm(q)); s.f += [(i[k], i[(k+1) % 4], m) for k in range(4)]
        else: s.f += [(i[0], i[1], i[2]), (i[0], i[2], i[3])]
        if beid:   # Rückseite mit eigenen Ecken (Blender löscht doppelte Flächen), weil der Shader Rückseiten weglässt
            m = 4 if faecher else 2; k0 = i[0]; d = len(s.v)-k0
            for l in (s.v, s.u, s.c, s.n, s.a): l.extend(l[k0:k0+d])
            s.f += [tuple(q+d for q in f[::-1]) for f in s.f[-m:]]
    def ball(s, p, r, n, m, feld, c, nm=None, quet=(1, 1, 1), ub=(.08, .92), hell=None):
        a0 = len(s.v); du = rng.uniform(0, .3); art, s.art = s.art, FEST
        for j in range(m+1):
            t = math.pi*j/m; 
            for k in range(n+1):
                a = PI2*k/n; d = V3((math.sin(t)*math.cos(a)*quet[0], math.sin(t)*math.sin(a)*quet[1], -math.cos(t)*quet[2])); q = p+d*r; h = hell(d) if hell else 1
                s.p(q, uv(feld, ub[0]+(ub[1]-ub[0])*k/n, ub[0]+(ub[1]-ub[0])*j/m), [x*h for x in c], nm(q) if nm else d)
        for j in range(m):
            for k in range(n):
                a = a0+j*(n+1)+k
                if j: s.f.append((a, a+1, a+n+2))
                if j < m-1: s.f.append((a, a+n+2, a+n+1))
        s.art = art
    def kuppel(s, p, r, h, n, feld, c, dreh=0., ringe=((.55, .82), (1., .22))):   # flache Haube, Bild von oben aufgelegt
        art, s.art = s.art, FEST; m = s.p(p+Z*h, uv(feld, .5, .5), c, Z); vor = None
        for q, z in ringe:
            ring = []
            for k in range(n): a = PI2*k/n; d = V3((math.cos(a), math.sin(a), 0)); ring.append(s.p(p+d*r*q+Z*h*z, uv(feld, .5+.49*q*math.cos(a+dreh), .5+.49*q*math.sin(a+dreh)), [x*(1.05-.35*q) for x in c], d*q+Z*.8))
            for k in range(n):
                l = (k+1) % n
                if vor: s.f += [(vor[k], ring[k], ring[l]), (vor[k], ring[l], vor[l])]
                else: s.f.append((m, ring[k], ring[l]))
            vor = ring
        s.art = art
    def flaeche(s, ecken, uvs, c, n, feld='kern'):
        art, s.art = s.art, FEST; i = [s.p(e, uv(feld, *w), c, n) for e, w in zip(ecken, uvs)]; s.art = art; s.f += [(i[0], i[1], i[2]), (i[0], i[2], i[3])]
    def rohr(s, pts, rad, n, um, wulst=0., col=(1, .95, .88)):
        pts = [V3(p) for p in pts]; a0 = len(s.v); lang = 0
        for i, p in enumerate(pts):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); x = d.cross(V3((0, 1, .01))).normalized(); y = d.cross(x); lang += (p-pts[i-1]).length if i else 0
            for k in range(n+1):
                a = PI2*k/n; r = rad[i]*(1+(wulst*(.5+.5*math.cos(5*a+.6))*(1.6 if i == 0 else .6) if i < 2 else 0)); q = x*math.cos(a)+y*math.sin(a); h = 1-.18*min(1, max(0, p.z/7)); s.p(p+q*r, (um*k/n, lang/1.5), [w*h for w in col], q)
        for i in range(len(pts)-1):
            for k in range(n): a = a0+i*(n+1)+k; s.f += [(a, a+1, a+n+2), (a, a+n+2, a+n+1)]
    def fertig(s, name, stoff, ziel):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(s.u)[li].ravel()); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[np.array(s.c), np.array(s.a)].ravel()); me.color_attributes.active_color = ca
        me.materials.append(stoff); me.shade_smooth(); me.normals_split_custom_set_from_vertices(s.n); o = bpy.data.objects.new(name, me); ziel.objects.link(o); return o
def mischen(a, b, t): return [x+(y-x)*t for x, y in zip(a, b)]
# ---- Krone aus Ballen: dunkler Kern mit gemaltem Laub, darauf gewölbte Blattkarten. Jeder Ballen ist oben heller als unten.
def krone(N, ballen, feld, anzahl, gr, unten, oben, kern=.70, kn=(8, 5), faecher=True, rand=.80, mitte=None, quer=.45):
    lo = min(c[2]-r for c, r in ballen); hi = max(c[2]+r for c, r in ballen); M = V3(mitte or (0, 0, lo+(hi-lo)*.42)); w = max(abs(c[0])+r for c, r in ballen)
    for (c, r) in ballen:
        c = V3(c); nm = lambda q, c=c: (V3(((q.x-M.x)/w, (q.y-M.y)/w, (q.z-M.z)/(hi-lo)*1.6))).normalized()*.55+(q-c).normalized()*.65
        ton = lambda q, d: mischen(unten, oben, min(1, max(0, .60*(q.z-lo)/(hi-lo)+.34*d.z+.10)))
        N.ball(c, r*kern, kn[0], kn[1], 'kern', [x*.80 for x in mischen(unten, oben, .35)], nm, (1, 1, .9), hell=lambda d: 1.02+.22*d.z)
        ph = rng.uniform(0, 6.28); k = max(3, int(round(anzahl*(r/ballen[0][1])**1.4)))
        for i in range(k):
            z = 1-2*(i+.5)/k; z = max(z, -.93); a = i*2.39996+ph; q = math.sqrt(1-z*z); d = V3((q*math.cos(a), q*math.sin(a), z)); p = c+V3((d.x, d.y, d.z*.9))*r*rng.uniform(rand-.12, rand+.08)
            innen = min((p-V3(b)).length/s for b, s in ballen if b is not None and (V3(b)-c).length > 1e-6) if len(ballen) > 1 else 9
            if innen < .52: continue   # steckt im Nachbarballen, sieht niemand
            g = rng.uniform(*gr); N.karte(p, d+V3(rng.normal(0, .26, 3)), g, g, feld, [x*rng.uniform(.93, 1.07) for x in ton(p, d)], rng.uniform(0, 6.28), nm, faecher)
        for i in range(int(round(k*quer))):   # quer stehende Karten, damit der Umriss von jeder Seite belaubt ist
            z = rng.uniform(-.55, .95); a = i*2.39996+ph+1; q = math.sqrt(1-z*z); d = V3((q*math.cos(a), q*math.sin(a), z)); p = c+V3((d.x, d.y, d.z*.9))*r*(rand-.06)
            if len(ballen) > 1 and min((p-V3(b)).length/s for b, s in ballen if (V3(b)-c).length > 1e-6) < .62: continue
            n = d.cross(V3(rng.normal(size=3))).normalized(); g = rng.uniform(*gr)*.95; N.karte(p, n, g, g, feld, ton(p, d), rng.uniform(0, 6.28), nm, False, beid=True)
def aeste(N, liste, n=6):
    for pts, rad in liste: N.rohr(pts, rad, n, 1)
alt = bpy.data.collections.get('Pflanzen_neu') or bpy.data.collections.new('Pflanzen_neu')
if alt.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(alt)
for o in list(alt.objects): me = o.data; bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me)
# ---- Werkstoffe für die Vorschau in Blender
def bild(n, farbe=True):
    i = bpy.data.images.load(os.path.join(T, n), check_existing=True); i.reload(); i.colorspace_settings.name = 'sRGB' if farbe else 'Non-Color'; return i
def stoff(name, tex, norm=None, blatt=False, kraft=1.):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; k = m.node_tree.nodes; L = m.node_tree.links; k.clear(); aus = k.new('ShaderNodeOutputMaterial'); b = k.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2
    ti = k.new('ShaderNodeTexImage'); ti.image = bild(tex); vc = k.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; x = k.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; y = k.new('ShaderNodeVectorMath'); y.operation = 'SCALE'; y.inputs['Scale'].default_value = kraft
    L.new(ti.outputs['Color'], x.inputs[0]); L.new(vc.outputs['Color'], x.inputs[1]); L.new(x.outputs[0], y.inputs[0]); L.new(y.outputs[0], b.inputs['Base Color']); out = b.outputs[0]
    if norm: tn = k.new('ShaderNodeTexImage'); tn.image = bild(norm, False); nm = k.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = .8; L.new(tn.outputs[0], nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal'])
    if blatt:
        t = k.new('ShaderNodeBsdfTranslucent'); L.new(y.outputs[0], t.inputs['Color']); mx = k.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .3; L.new(out, mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2])
        ge = k.new('ShaderNodeNewGeometry'); dt = k.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(ge.outputs['True Normal'], dt.inputs[0]); L.new(ge.outputs['Incoming'], dt.inputs[1]); ab = k.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(dt.outputs['Value'], ab.inputs[0]); mr = k.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .08; mr.inputs['From Max'].default_value = .30; L.new(ab.outputs[0], mr.inputs['Value'])
        m3 = k.new('ShaderNodeMath'); m3.operation = 'COMPARE'; m3.inputs[1].default_value = FEST; m3.inputs[2].default_value = .1; L.new(vc.outputs['Alpha'], m3.inputs[0]); m5 = k.new('ShaderNodeMath'); m5.operation = 'ADD'; L.new(m3.outputs[0], m5.inputs[0]); L.new(mr.outputs[0], m5.inputs[1])
        mu = k.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(ti.outputs['Alpha'], mu.inputs[0]); L.new(m5.outputs[0], mu.inputs[1]); gt = k.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .42; L.new(mu.outputs[0], gt.inputs[0]); tr = k.new('ShaderNodeBsdfTransparent'); m2 = k.new('ShaderNodeMixShader'); L.new(gt.outputs[0], m2.inputs[0]); L.new(tr.outputs[0], m2.inputs[1]); L.new(mx.outputs[0], m2.inputs[2]); out = m2.outputs[0]
    L.new(out, aus.inputs['Surface']); return m
LAUB = stoff('laub_neu', 'pflanzen.png', None, True, 2.7); BLUME = stoff('blumen_neu', 'blumen.png', None, True, 2.2); HOLZ = stoff('holz_neu', 'holz.png', None, False, 1.); RINDE = stoff('rinde_neu', 'rinde.png', 'rinde_n.png', False, 1.25)
# ---- Laubbaum: breite Krone, ovales Laub, kühleres Grün
B = [((0, 0, 8.0), 1.75), ((1.6, .5, 6.6), 1.55), ((-1.5, .9, 6.8), 1.5), ((.2, -1.7, 6.3), 1.5), ((-.9, -.9, 5.25), 1.2), ((1.2, 1.4, 5.4), 1.15), ((-.2, 1.8, 7.2), 1.25)]
BU, BO = (.42, .56, .46), (1., .95, .58); STAMM_B = [(0, 0, -.2), (.02, 0, .25), (.06, 0, 1.7), (-.06, .05, 3.6), (0, 0, 5.4), (.04, 0, 7.2)]
s = Netz(); s.rohr(STAMM_B, [.40, .33, .27, .22, .13, .05], 11, 2, .4); aeste(s, [([(0, 0, 2.7+.35*i), (math.cos(a)*.9, math.sin(a)*.9, 4.1+.3*i), (math.cos(a)*1.7, math.sin(a)*1.7, 5.2+.35*i)], [.14, .09, .03]) for i, a in enumerate(1.3*j for j in range(5))]); s.fertig('baum_rinde', RINDE, alt)
s = Netz(); krone(s, B, 'oval', 21, (.62, .84), BU, BO); s.fertig('baum_laub', LAUB, alt)
s = Netz(); s.rohr([(0, 0, -.1), (.05, 0, 1.7), (0, 0, 5.3)], [.32, .26, .12], 5, 2); s.fertig('baum_fern_rinde', RINDE, alt)
s = Netz(); krone(s, B, 'oval', 8, (.95, 1.15), BU, BO, .72, (6, 4), False, .72, quer=.7); s.fertig('baum_fern_laub', LAUB, alt)
# ---- Linde: hoher Stamm, eiförmige Krone, herzförmiges Laub, wärmeres Grün
L_ = [((0, 0, 8.55), 1.45), ((1.1, .4, 7.5), 1.5), ((-1.1, .6, 7.65), 1.45), ((.15, -1.2, 7.4), 1.45), ((-.1, 1.25, 6.9), 1.45), ((1.25, -.65, 6.2), 1.45), ((-1.3, -.55, 6.2), 1.45), ((.6, 1.2, 5.8), 1.3), ((-.85, .95, 5.45), 1.2), ((.35, -1.1, 5.4), 1.25)]
LU, LO = (.46, .57, .42), (1., .95, .58)
s = Netz(); s.rohr([(0, 0, -.3), (.01, 0, .15), (.02, 0, .8), (-.03, .02, 2.4), (.04, -.02, 4.2), (0, .03, 5.8), (.05, 0, 7.4)], [.36, .30, .245, .215, .17, .12, .05], 11, 2, .45); aeste(s, [([(0, 0, 3.1+.42*i), (math.cos(a)*.6, math.sin(a)*.6, 3.95+.42*i), (math.cos(a)*1.15, math.sin(a)*1.15, 4.9+.42*i)], [.10, .07, .03]) for i, a in enumerate(2.4*j+.3 for j in range(6))]); s.fertig('linde_rinde', RINDE, alt)
s = Netz(); krone(s, L_, 'linde', 15, (.60, .82), LU, LO); s.fertig('linde_laub', LAUB, alt)
s = Netz(); s.rohr([(0, 0, -.3), (-.02, 0, 2.4), (0, 0, 5.4)], [.30, .21, .12], 5, 2); s.fertig('linde_fern_rinde', RINDE, alt)
s = Netz(); krone(s, L_, 'linde', 5, (.90, 1.08), LU, LO, .72, (6, 4), False, .70, quer=.7); s.fertig('linde_fern_laub', LAUB, alt)
# ---- Baum für die weite Umgebung
s = Netz(); s.rohr([(0, 0, -.6), (0, 0, 4.6)], [.30, .16], 4, 2); s.fertig('baum_weit_rinde', RINDE, alt)
s = Netz(); krone(s, [((0, 0, 7.2), 1.8), ((1.2, .4, 5.7), 1.55), ((-1.15, .2, 5.9), 1.6), ((0, -.9, 5.1), 1.45)], 'oval', 6, (1.05, 1.25), BU, BO, .80, (5, 4), False, .66); s.fertig('baum_weit_laub', LAUB, alt)
# ---- Obstbaum: niedrig, runde Krone, Äpfel
O = [((0, 0, 3.6), 1.0), ((.72, .2, 3.0), .82), ((-.68, .38, 3.05), .82), ((.05, -.72, 2.9), .78)]; OU, OO = (.48, .56, .44), (1., 1., .74)
s = Netz(); s.rohr([(0, 0, -.2), (.03, 0, .5), (-.06, .02, 1.5), (.02, 0, 2.5), (0, 0, 3.3)], [.20, .13, .10, .07, .03], 8, 1, .3); aeste(s, [([(-.05, 0, 1.35+.12*i), (math.cos(a)*.35, math.sin(a)*.35, 1.9+.1*i), (math.cos(a)*.7, math.sin(a)*.7, 2.6+.1*i)], [.06, .045, .015]) for i, a in enumerate((.3, 2.2, 4.2, 5.5))], 5); s.fertig('obstbaum_rinde', RINDE, alt)
s = Netz(); krone(s, O, 'oval', 15, (.36, .50), OU, OO, .74, (7, 5))
for i in range(22): c, r = O[i % 4]; u = V3(rng.normal(size=3)); u.normalize(); u.z = -abs(u.z)*.5+.1; s.ball(V3(c)+u.normalized()*r*.97, .058, 5, 3, 'apfel', (.62, .56, .5), None, ub=(.12, .88))
s.fertig('obstbaum_blatt', LAUB, alt)
s = Netz(); s.rohr([(0, 0, -.2), (0, 0, 2.6)], [.15, .08], 5, 1); s.fertig('obstbaum_fern_rinde', RINDE, alt)
s = Netz(); krone(s, O, 'oval', 5, (.56, .68), OU, OO, .70, (6, 4), False, .70, quer=.7); s.fertig('obstbaum_fern_blatt', LAUB, alt)
# ---- Sträucher
S = [((0, 0, .60), .56), ((.46, .12, .46), .43), ((-.44, -.06, .48), .45), ((.05, -.38, .40), .40)]
for n, un, ob, bl in (('strauch', (.52, .60, .46), (1., 1., .78), None), ('strauch2', (.52, .54, .40), (1., .96, .74), ('rot', 19, .11, (.62, .50, .50))), ('flieder', (.46, .56, .46), (.92, .96, .74), ('flieder', 17, .17, (.62, .56, .62)))):
    s = Netz(); krone(s, S, 'strauch' if n != 'flieder' else 'linde', 9 if n != 'flieder' else 12, (.27, .36), un, ob, .82, (7, 4), True, .78, (0, 0, .2), .4)
    if bl:
        for i in range(bl[1]):
            c, r = S[i % 4]; a = i*2.39996; z = rng.uniform(.15, .95); q = math.sqrt(1-z*z); d = V3((q*math.cos(a), q*math.sin(a), z)); p = V3(c)+d*r*(.98 if n == 'flieder' else 1.06); g = bl[2]*rng.uniform(.8, 1.15); d2 = V3((d.x, d.y, d.z*.35)) if n == 'flieder' else d
            s.karte(p, d2, g, g, bl[0], bl[3], rng.uniform(-.35, .35), lambda q, d=d: d+Z*.4, True, .12)
    s.fertig(n+'_blatt', LAUB, alt)
# ---- Hecke: 2 m Stück, geschnitten, oben eben
HU, HO = (.46, .55, .42), (1., .97, .68)
def quader(s, b, t, h, c):
    for y, n in ((-t, (0, -1, .35)), (t, (0, 1, .35))):
        for x0 in (-b, 0): e = [(x0, y, 0), (x0+b, y, 0), (x0+b, y, h), (x0, y, h)]; w = [(.06, .06), (.64, .06), (.64, .92), (.06, .92)]; s.flaeche(e if y < 0 else [e[i] for i in (1, 0, 3, 2)], w, c, n)
    s.flaeche([(-b, -t, h), (b, -t, h), (b, t, h), (-b, t, h)], [(.06, .5), (.94, .5), (.94, .92), (.06, .92)], [x*1.35 for x in c], (0, 0, 1))
    for x, n in ((-b, (-1, 0, .3)), (b, (1, 0, .3))): e = [(x, t, 0), (x, -t, 0), (x, -t, h), (x, t, h)]; s.flaeche(e if x < 0 else [e[i] for i in (1, 0, 3, 2)], [(.06, .06), (.5, .06), (.5, .92), (.06, .92)], c, n)
def hecke(s, reihen, spalten, g, f):
    for y in (-1, 1):
        for j in range(reihen):
            for i in range(spalten):
                z = min(1.22, max(.26, .26+(1.20-.26)*j/(reihen-1)+rng.uniform(-.13, .13))); x = -1+(i+.5+(.25 if j % 2 else -.25)+rng.uniform(-.28, .28))*2/spalten; t = z/1.4; d = V3((0, y, .10+.12*t)); h = g*rng.uniform(.82, 1.22)
                s.karte(V3((x, y*rng.uniform(.27, .33), z)), d+V3((rng.uniform(-.3, .3), 0, rng.uniform(-.2, .2))), h*1.1, h, 'strauch' if (i+j) % 2 else 'oval', mischen(HU, HO, .15+.75*t+rng.uniform(-.12, .12)), rng.uniform(-1.2, 1.2), lambda q, d=d: d+Z*.35, f, .16)
    for i in range(spalten+2): h = g*rng.uniform(.8, 1.1); s.karte(V3((-.92+1.84*i/(spalten+1), rng.uniform(-.12, .12), 1.36+rng.uniform(-.03, .03))), Z+V3((rng.uniform(-.25, .25), rng.uniform(-.25, .25), 0)), h, h, 'strauch', mischen(HU, HO, rng.uniform(.85, 1.)), rng.uniform(0, 6.28), lambda q: V3((0, q.y*.8, 1)), f, .12)
s = Netz(); quader(s, 1., .29, 1.30, (.46, .53, .40)); hecke(s, 3, 4, .36, True); s.fertig('hecke_blatt', LAUB, alt)
s = Netz(); quader(s, 1., .33, 1.38, (.62, .70, .50)); hecke(s, 2, 2, .40, False); s.fertig('hecke_fern_blatt', LAUB, alt)
# ---- Efeu: Einheit 1 x 1, wird im Spiel etwa 3 m breit und 5 m hoch gezogen. Karten so vorgedrückt, dass die Blätter danach stimmen.
s = Netz(); FX, FZ = 3., 5.; m = 30
for i in range(m):
    z = ((i+.5)/m)**1.15*.93+.05; b = .30*(1.1-.62*z); x = max(-.36, min(.36, .06*math.sin(z*7)+b*(1 if i % 2 else -1)*rng.uniform(.1, 1.))); g = rng.uniform(.50, .66)*(1.1-.35*z); a = math.atan2(z*FZ-1.2, x*FX*1.3); roll = a+math.pi/2+rng.uniform(-.35, .35)
    c = mischen((.62, .68, .58), (1., 1., .78), min(1, z*.8+rng.uniform(0, .3))); y = -.05-.012*(i % 7); vorher = len(s.v); s.karte(V3((0, 0, 0)), V3((rng.uniform(-.12, .12), -1, .1)), g, g, 'efeu', c, roll, lambda q: V3((q.x*.25, -1, .35)), True, .10)
    zz = min(max(z, g/FZ*.9), 1-g/FZ*.55)
    for k in range(vorher, len(s.v)): q = s.v[k]; s.v[k] = (x+q[0]/FX, y+q[1], max(-.02, zz+q[2]/FZ))
s.fertig('efeu_blatt', LAUB, alt)
# ---- Blumen: Holzkasten, Steinkübel, Tontöpfe und Zinkeimer bleiben die alten Teile, hier entsteht nur, was darin wächst
W3 = lambda h=1.: (.80*h, .80*h, .80*h)
def steh(s, x, y, boden, g, feld, linie, winkel, gy=None, h=1., neig=0., beid=False, faecher=False):   # aufrechte Karte, linie = Bodenlinie im Bild
    gy = gy or g; w = math.radians(winkel); n = V3((math.sin(w), -math.cos(w), neig)); s.karte(V3((x, y, boden+(.5-linie)*2*gy)), n, g, gy, feld, W3(h), 0., lambda q: n*.6+Z*.8, faecher, .12, beid)
s = Netz(); s.art = SORTE
for x, y, w, h, z in ((-.17, -.135, -14, .78, .05), (.17, -.135, 14, .78, .05), (-.31, -.21, -27, 1., .03), (.0, -.225, 6, 1.05, .025), (.31, -.21, 27, 1., .03)): steh(s, x, y, z, .235, ('geranie', 'geranie2', 'geranie3')[(int(x*10)+3) % 3], .268, w, h=h)
s.fertig('blumen_blume', BLUME, alt)
s = Netz(); s.ball(V3((0, 0, .66)), .23, 7, 5, 'bkern', W3(.75), None, (1, 1, .95)); s.art = SORTE
for i in range(6): a = 60*i+20; w = math.radians(a); steh(s, math.sin(w)*.19, -math.cos(w)*.19, .50, .29, 'geranie' if i % 2 else 'geranie3', .268, a, h=1., neig=.22, faecher=True)
for a in (0, 90): steh(s, 0, 0, .70, .26, 'geranie', .268, a+35, beid=True)
s.fertig('kuebel_blume', BLUME, alt)
s = Netz()
for x, y, q, h, fe, li, k in ((-.14, .08, .14, .24, 'geranie', .268, 1.75), (.16, .05, .11, .19, 'geranie3', .268, 1.75), (.02, -.16, .085, .14, 'tagetes', .14, 1.7)):
    s.art = SORTE if fe != 'tagetes' else 1.
    for a in (10, 70, 130): steh(s, x, y, h*.94, q*k, fe, li, a, beid=True)
s.fertig('blumentoepfe_blume', BLUME, alt)
for n, anz, g in (('dahlie', 14, .068), ('aster', 15, .062), ('sonne', 9, .088)):
    s = Netz()
    for a in (0, 60, 120): steh(s, 0, 0, .27, .20, 'busch', .16, a+15, h=.9, beid=True)
    for i in range(anz): a = i*2.39996; q = .050*math.sqrt(i+.3)*(1.15 if n == 'sonne' else 1); d = V3((math.cos(a), math.sin(a), 0)); s.karte(d*q+Z*(.64-1.6*q*q-.25*q+rng.uniform(-.015, .02)), d*min(1.3, q*8)+Z*.75, g*rng.uniform(.88, 1.1), g, n, W3(rng.uniform(.85, 1.1)), rng.uniform(0, 6.28), None, True, .28)
    s.fertig('blumen_'+n+'_blume', BLUME, alt)
# ---- Wiesenstrauß in der Vase auf dem Cafétisch (unten zusammengezogen), Bepflanzung der Grabplatte
s = Netz()
for a in (10, 70, 130): steh(s, .12, .05, .80, .095, 'wild', .14, a, h=1.05, beid=True, faecher=True)
for i, (x, y, z) in enumerate(s.v):
    if z < .84: s.v[i] = (.12+(x-.12)*.32, .05+(y-.05)*.32, z)
s.fertig('tisch_blume', BLUME, alt)
s = Netz()
for x, y, w in ((-.2, .72, 0), (0, .68, 25), (.2, .72, -20), (0, .76, 80)): steh(s, x, y, .31, .15, 'geranie3', .268, w, h=.95, beid=True)
s.fertig('grab_platte_blume', BLUME, alt)
# ---- Beet: Erde mit Furchen, vorn Zwiebeln, in der Mitte Kohl und Salat, hinten Bohnen an Stangen
def erde(s):
    for i in range(3):
        x0, x1 = -1.5+i, -.5+i; o = [(x0, -.5, .15), (x1, -.5, .15), (x1, .5, .15), (x0, .5, .15)]; s.flaeche(o, [(.03, .03), (.97, .03), (.97, .97), (.03, .97)], (.50, .47, .46), Z, 'erde')
        for y, k in ((-1, 0), (1, 2)): b = [(x0-(.1 if i == 0 else 0), y*.6, -.05), (x1+(.1 if i == 2 else 0), y*.6, -.05), (x1, y*.5, .15), (x0, y*.5, .15)]; s.flaeche(b if y < 0 else [b[j] for j in (1, 0, 3, 2)], [(.03, .05), (.97, .05), (.97, .25), (.03, .25)], (.40, .37, .36), (0, y, .8), 'erde')
    for x in (-1, 1): b = [(x*1.6, .6, -.05), (x*1.6, -.6, -.05), (x*1.5, -.5, .15), (x*1.5, .5, .15)]; s.flaeche(b if x < 0 else [b[j] for j in (1, 0, 3, 2)], [(.03, .05), (.97, .05), (.97, .25), (.03, .25)], (.40, .37, .36), (x, 0, .8), 'erde')
s = Netz(); erde(s); st = Netz()
for i in range(8): steh(s, -1.33+.38*i, -.40+rng.uniform(-.02, .02), .13, .22, 'zwiebel', .05, (12 if i % 2 else -12)+rng.uniform(-12, 12), gy=.20*rng.uniform(.88, 1.1), h=rng.uniform(.62, .76), beid=True)
for i in range(9): q = rng.uniform(.165, .195); s.kuppel(V3((-1.42+.355*i, rng.uniform(-.03, .03), .13)), q, q*.95, 7, 'kohl' if i < 5 else 'salat', W3(rng.uniform(.78, .92)), rng.uniform(0, 6.28))
for i in range(5):
    x = -1.42+.71*i; st.rohr([(x, .40, .1), (x+rng.uniform(-.03, .03), .40, 1.58)], [.014, .011], 5, 1, col=(.50, .38, .26)); g = rng.uniform(.52, .70); a0 = rng.uniform(0, 60); br = rng.uniform(.23, .29)
    for a in range(0, 360, 60): w = math.radians(a+a0); steh(s, x+math.sin(w)*.035, .40-math.cos(w)*.035, .12, br, 'bohne', .02, a+a0, gy=g*rng.uniform(.94, 1.04), h=rng.uniform(.80, .96))
s.fertig('beet_blume', BLUME, alt); st.fertig('beet_holz', HOLZ, alt)
s = Netz(); erde(s)
for i in range(3): steh(s, -1+i, -.40, .13, .5, 'zwiebel', .05, 0, gy=.20, h=.69, beid=True)
for i in range(9): s.kuppel(V3((-1.42+.355*i, 0, .13)), .185, .18, 5, 'kohl' if i < 5 else 'salat', W3(.85), i*1.3, ((1., .3),))
for i in range(5):
    for a in (20, 110): steh(s, -1.42+.71*i, .40, .12, .27, 'bohne', .02, a, gy=(.60, .68, .55, .66, .58)[i], h=.88, beid=True)
s.fertig('beet_fern_blume', BLUME, alt)
# ---- Ausgabe
for o in bpy.context.scene.objects: o.select_set(o.name in alt.objects)
bpy.ops.export_scene.gltf(filepath=os.path.join(T, 'pflanzen.glb'), use_selection=True, use_active_scene=True, export_format='GLB', export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_animations=False, export_yup=True)
masse = {o.name: dict(dreiecke=len(o.data.polygons), von=[round(min(v.co[i] for v in o.data.vertices), 2) for i in range(3)], bis=[round(max(v.co[i] for v in o.data.vertices), 2) for i in range(3)]) for o in alt.objects}
