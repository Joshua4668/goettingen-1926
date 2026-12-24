# Baut die Bausteine der Ranken (Blender 5.3) in einer eigenen Szene "Ranken" und schreibt ranken.glb.
# In Blender: T = r"...\texturen_neu"; exec(compile(open(T+r"\werkzeug\ranken_formen.py", encoding="utf8").read(), "ranken", "exec"))
# Maße: Breite x, Höhe z, von der Wand weg -y. Ballen haben Durchmesser 1 und die Mitte bei 0, Triebe stehen auf 0, Fransen hängen von 0 nach unten.
# UV gilt innerhalb eines Bildfelds; welches Feld, sagt die Instanz (ranken.gdshader). Eckenfarbe: a = 1 erstes Feld, a = 0.5 zweites Feld.
import bpy, math, os
import numpy as np
from mathutils import Vector as V3
rng = np.random.default_rng(26); vorher = bpy.context.window.scene
sz = bpy.data.scenes.get('Ranken') or bpy.data.scenes.new('Ranken')
for o in list(sz.collection.objects):
    me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me.users == 0: bpy.data.meshes.remove(me)
stoffe = {n: bpy.data.materials.get('ranke_'+n) or bpy.data.materials.new('ranke_'+n) for n in ('blatt', 'holz', 'metall')}
class Netz:
    def __init__(s): s.v = []; s.f = []; s.u = []; s.c = []; s.n = []
    def p(s, v, u, c, n): s.v.append(tuple(v)); s.u.append(u); s.c.append(c); s.n.append(tuple(V3(n).normalized())); return len(s.v)-1
    def gitter(s, P, nx, ny, ton, a, nor, spiegel=False, uv=(0., 0., 1., 1.)):   # P(k, l) mit k, l von 0 bis 1, l nach oben
        i = []
        for l in range(ny+1):
            for k in range(nx+1):
                q = P(k/nx, l/ny); u = 1-k/nx if spiegel else k/nx; h = ton(q) if callable(ton) else ton; i.append(s.p(q, (uv[0]+(uv[2]-uv[0])*u, uv[1]+(uv[3]-uv[1])*l/ny), (h, h, h, a), nor(q)))
        for l in range(ny):
            for k in range(nx): b = i[l*(nx+1)+k]; s.f += [(b, b+1, b+nx+2), (b, b+nx+2, b+nx+1)]
    def karte(s, x, z, y, g, roll, kipp, dreh, ton, a, spiegel=False, woelb=.10, nx=2, ny=2, h=None):   # Blattkarte vor der Wand, oben angelehnt, unten abstehend
        h = h or g; cr, sr = math.cos(roll), math.sin(roll)
        def P(k, l):
            u, v = (k-.5)*g, (l-.5)*h; w = woelb*g*(1-(2*k-1)**2)*(1-(2*l-1)**2)-woelb*g*.5; X = u*cr-v*sr; Z = u*sr+v*cr; return V3((x+X, -max(.012, y+w-Z*kipp+X*dreh), z+Z))
        s.gitter(P, nx, ny, ton, a, lambda q: V3((q.x*.55+dreh*-.4, -1, .30+q.z*.45)), spiegel)
    def rohr(s, pts, rad, n, um=1., ton=1., lang=1.):
        a0 = len(s.v); pts = [V3(p) for p in pts]
        for i, p in enumerate(pts):
            d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); x = d.cross(V3((0, 1, .01))).normalized(); y = d.cross(x)
            for k in range(n+1): w = 2*math.pi*k/n; q = x*math.cos(w)+y*math.sin(w); s.p(p+q*rad[i], (um*k/n, lang*i/(len(pts)-1)), (ton, ton*.95, ton*.88, 1), q)
        for i in range(len(pts)-1):
            for k in range(n): b = a0+i*(n+1)+k; s.f += [(b, b+1, b+n+2), (b, b+n+2, b+n+1)]
    def fertig(s, name, stoff):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(s.u)[li].ravel()); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array(s.c, float).ravel()); me.color_attributes.active_color = ca
        me.materials.append(stoffe[stoff]); me.shade_smooth(); me.normals_split_custom_set_from_vertices(s.n); o = bpy.data.objects.new(name, me); sz.collection.objects.link(o); return o
# ---- Blattballen: innen dunkle flache Karte, darüber versetzte Karten wie Dachziegel, unten weiter ab
for b, (n, st) in enumerate((('a', 0.), ('b', 2.1), ('c', 4.0))):
    s = Netz(); s.karte(0, 0, .035, .98, st*.3-.4, .02, 0, .50, 1., b == 1, .03, 1, 1)
    for i in range(4):
        w = st+i*2*math.pi/4+rng.uniform(-.3, .3); r = rng.uniform(.09, .15); x, z = r*math.cos(w), r*math.sin(w); g = rng.uniform(.74, .92)
        s.karte(x, z, .07+.055*i-.03*z, g, rng.uniform(-.35, .35), rng.uniform(.08, .22), x*.6+rng.uniform(-.10, .10), (.80, .88, .95, 1.)[i]+.16*z+rng.uniform(-.04, .04), .5 if i in (1, 3) else 1., i % 2 == 0, .10, 2, 1)
    s.fertig(f'ballen_{n}_blatt', 'blatt')
s = Netz(); s.karte(0, 0, .06, 1.02, .1, .08, 0, .80, 1., False, .05, 1, 1); s.karte(.02, .02, .14, .74, -.2, .2, 0, 1., .5, True, .05, 1, 1); s.fertig('ballen_fern_blatt', 'blatt')
# ---- Triebe: gebogene Karte, Spitze löst sich etwas von der Wand; dazu eine quer stehende Karte
for n, r in (('a', 1), ('b', -1)):
    s = Netz(); bieg = lambda l: .05*r*math.sin(l*4.2); ab = lambda l: .05+.10*l*l
    s.gitter(lambda k, l: V3((((k-.5)*.98+bieg(l)), -(ab(l)+.05*(1-abs(2*k-1))), l)), 2, 3, lambda q: .86+.2*q.z, 1., lambda q: V3((q.x*.8, -1, .35)), r < 0)
    s.gitter(lambda k, l: V3((((k-.5)*.62+bieg(l)), -(ab(l)+.04+(k-.5)*.42*r), l*.97)), 2, 3, lambda q: .80+.2*q.z, 1., lambda q: V3((q.x*.8, -1, .35)), r > 0)
    s.fertig(f'trieb_{n}_blatt', 'blatt')
s = Netz(); s.gitter(lambda k, l: V3((k-.5, -.07, l)), 1, 1, .95, 1., lambda q: V3((q.x*.5, -1, .3))); s.fertig('trieb_fern_blatt', 'blatt')
# ---- Franse: hängt frei vor der Wand
s = Netz()
for x, g, y, t, m in ((0, 1., .05, .78, False), (.10, .84, .12, 1., True), (-.14, .72, .16, 1.06, False)): s.gitter(lambda k, l, x=x, g=g, y=y: V3((x+(k-.5)*g, -(y+.06*math.sin(l*2.4)+.05*(1-(2*k-1)**2)), (l-1)*g)), 2, 2, lambda q, t=t: t*(1+.12*q.z), 1., lambda q: V3((q.x*.6, -1, .4)), m)
s.fertig('franse_blatt', 'blatt')
# ---- Stämme: zwei Stränge umeinander, Einheitslänge 1, Dicke 1, werden als Stücke aneinandergesetzt
for n, ph in (('a', 0.), ('b', 1.7)):
    s = Netz()
    for k, (r, d) in enumerate(((.42, .16), (.28, .40))): s.rohr([(d*math.cos(ph+k*math.pi+l*math.pi*2), -d*.6*math.sin(ph+k*math.pi+l*math.pi*2), l) for l in np.linspace(0, 1, 5)], [r]*5, 5, 1, .9-.12*k)
    s.fertig(f'stamm_{n}_holz', 'holz')
# ---- Wurzelstock: gemaltes Astwerk, gewölbt, davor ein zweites kleineres
s = Netz()
for x, g, y, t, m in ((0, 1., .03, .75, False), (.06, .8, .09, 1., True)): s.gitter(lambda k, l, x=x, g=g, y=y: V3((x+(k-.5)*g, -(y+.10*(1-(2*k-1)**2)*(1-.6*l)), l*g)), 4, 2, t, 1., lambda q: V3((q.x*1.6, -1, .2)), m)
s.fertig('wurzel_blatt', 'blatt')
# ---- Mauerfuß: drei gestaffelte Karten, die vordere niedriger und schräg
s = Netz()
for x, g, h, y, k_, t, m in ((0, 1., 1., .04, .02, .78, False), (.08, .92, .84, .14, .16, .95, True), (-.10, .80, .62, .25, .34, 1.08, False)): s.gitter(lambda k, l, x=x, g=g, y=y, h=h, k_=k_: V3((x+(k-.5)*g, -(y+k_*l*.5-.10*(2*k-1)**2*y*2), l*h*.5)), 2, 1, lambda q, t=t: t*(.80+.5*q.z), 1., lambda q: V3((q.x*.5, -.6, .8)), m, (0., 0., 1., .5))
s.fertig('fuss_blatt', 'blatt')
# ---- Hänger am Blumenkasten (Breite 1, hängt von 1 bis 0, unten schmaler, zur Wand hin)
s = Netz()
for x, g, y, t, m in ((-.24, .54, .0, .95, False), (.24, .56, .02, 1., True), (.0, .60, .07, 1.06, False)): s.gitter(lambda k, l, x=x, g=g, y=y: V3((x+(k-.5)*g, -(y+.05*math.sin(l*2.6)+.05*(1-(2*k-1)**2)), 1-(1-l)*1.)), 2, 2, t, 1., lambda q: V3((q.x*.4, -1, .5)), m)
s.fertig('kasten_blatt', 'blatt')
# ---- Blumenampel an einem geschmiedeten Arm
s = Netz()
for w in (0, 60, 120):
    c, d = math.cos(math.radians(w)), math.sin(math.radians(w))
    for r in (1, -1): s.gitter(lambda k, l, c=c, d=d, r=r: V3(((k-.5)*.62*c*r, -.46-(k-.5)*.62*d*r, -.92+.62*l)), 1, 1, lambda q: 1.08+.35*(q.z+.6), 1., lambda q: V3((q.x, q.y+.46, .25)), False)
s.fertig('ampel_blatt', 'blatt'); s = Netz(); t = .35
s.rohr([(0, 0, 0), (0, -.25, .02), (0, -.46, 0)], [.011]*3, 5, 1, t); s.rohr([(0, 0, -.26), (0, -.12, -.20), (0, -.30, -.01)], [.009]*3, 5, 1, t)
for w in (0, 2.1, 4.2): s.rohr([(0, -.46, 0), (.13*math.cos(w), -.46+.13*math.sin(w), -.42)], [.004]*2, 3, 1, t)
s.fertig('ampel_metall', 'metall')
# ---- Ausgabe nur aus dieser Szene, danach wieder die vorige Szene zeigen
bpy.context.window.scene = sz
for o in sz.objects: o.select_set(True)
bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=os.path.join(T, 'ranken.glb'), use_selection=True, use_active_scene=True, export_format='GLB', export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_yup=True)
bpy.context.window.scene = vorher
result = {o.name: len(o.data.polygons) for o in sz.objects}
