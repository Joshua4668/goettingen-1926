# Denkmäler, steinerne Figuren und das Königswappen aus den 3D-Modellen in zielbilder/rest (Herkunft und Kosten: AUSGABEN.md dort). Sockel, Säulen und Brunnenbecken aus wagner.py.
# stadt.gd ersetzt damit beim Start die einfachen Formen gleichen Namens aus module.glb. Maße und Ursprung sind dieselben. Oberflächen: hausrat.webp (hausrat_bilder.py).
# Bauen: blender -b --factory-startup -P karte/werkstatt/gen/standbilder.py -- <Ordner mit koenig.glb ...> -> karte/stadt/standbilder.glb
# Schicht + 100 heißt: das Bild wird im Shader von drei Seiten aufgelegt, so haben Figuren keine Nähte.
import math, os, sys
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER); sys.dont_write_bytecode = True
from hausrat_bilder import SCHICHT, KACHEL, REIHEN
import wagner; wagner.einrichten(SCHICHT, KACHEL, REIHEN)
from wagner import *
import bpy, bmesh
QUELLE = sys.argv[sys.argv.index('--') + 1]; fertige = []; cos, sin, pi, tau = math.cos, math.sin, math.pi, math.tau
def figur(name, hoch, dreiecke, stoff, ort=(0, 0, 0), breit=1., tief=1., hell=1.):   # hoch in Metern, blickt nach +z
    bpy.ops.object.select_all(action='DESELECT'); bpy.ops.import_scene.gltf(filepath=f'{QUELLE}/{name}.glb'); neu_ = list(bpy.context.selected_objects); o = next(q for q in neu_ if q.type == 'MESH'); m = o.data; m.transform(o.matrix_world); o.parent = None; o.matrix_world.identity(); [bpy.data.objects.remove(q) for q in neu_ if q != o]
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(m); b.free(); [m.attributes.remove(m.attributes['custom_normal']) for _ in range('custom_normal' in m.attributes)]
    u = min(v.co.z for v in m.vertices); h = max(v.co.z for v in m.vertices) - u; f = hoch / h; mx, my = ((min(v.co[i] for v in m.vertices) + max(v.co[i] for v in m.vertices)) / 2 for i in (0, 1))
    for v in m.vertices: x, y, z = v.co; v.co = V((y - my) * f * breit + ort[0], (z - u) * f + ort[1], (x - mx) * f * tief + ort[2])   # vorn war +x
    bpy.context.view_layer.objects.active = o; d = o.modifiers.new('w', 'DECIMATE'); d.ratio = dreiecke / sum(len(p.vertices) - 2 for p in m.polygons); bpy.ops.object.modifier_apply(modifier='w'); m = o.data; m.materials.clear()
    while m.uv_layers: m.uv_layers.remove(m.uv_layers[0])
    m.uv_layers.new(name='uv'); z = m.uv_layers.new(name='art'); c = m.color_attributes.new('Farbe', 'FLOAT_COLOR', 'CORNER'); nr = SCHICHT.index(stoff) + 100
    for i in range(len(m.loops)): z.data[i].uv = (nr, 0); c.data[i].color = (hell, hell, hell, 1)
    m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); return o
def fertigen(name, figuren=(), stark=.008, ph=0.):
    o = verbinden(name, stark, ph) if teile else None
    if figuren:
        bpy.ops.object.select_all(action='DESELECT'); a = o or figuren[0]; [q.select_set(True) for q in figuren]; a.select_set(True); bpy.context.view_layer.objects.active = a
        if len(figuren) + bool(o) > 1: bpy.ops.object.join()
        o = a; o.name = o.data.name = name
    fertige.append(o); zeigen(o)
R, B = (.90, .68, .57), (.84, .80, .73)
def stufe(b, y0, y1, c, fase=.035): farbe(kasten((-b / 2, b / 2), (y0, y1), (-b / 2, b / 2), 'sandstein', fase, .010), *c)
def sockel(b, y0, y1, c):   # Schaft mit vertieften Feldern auf vier Seiten
    stufe(b, y0, y1, c, .03); h = y1 - y0; l = .13 * b
    for k in range(4):
        vor = len(teile)
        for x0, x1, a0, a1 in ((-b / 2 + .04, -b / 2 + .04 + l, y0 + .10, y1 - .10), (b / 2 - .04 - l, b / 2 - .04, y0 + .10, y1 - .10), (-b / 2 + .04, b / 2 - .04, y0 + .10, y0 + .10 + l), (-b / 2 + .04, b / 2 - .04, y1 - .10 - l, y1 - .10)): farbe(kasten((x0, x1), (a0, a1), (b / 2 - .01, b / 2 + .035), 'sandstein', .014, .004), *c)
        a = k * pi / 2; um(teile[vor:], lambda x, y, z: (x * cos(a) + z * sin(a), y, -x * sin(a) + z * cos(a)))
def sims(b, y0, y1, c, weit=.12): h = y1 - y0; stufe(b + weit * .8, y0, y0 + h * .42, c, .02); stufe(b + weit * 2, y0 + h * .38, y1, c, .04)
def achteck(profil, stoff, c, ort=(0, 0, 0), n=8):   # wie dreh, aber mit flachen Seiten und Ecken wie beim alten Becken
    o = dreh(profil, (0, 0, 0), stoff, n, 'y', offen=True); a = pi / n; um(o, lambda x, y, z: (x * cos(a) - z * sin(a) + ort[0], y + ort[1], x * sin(a) + z * cos(a) + ort[2])); return farbe(o, *c)

neu('denkmal'); [stufe(3.2 - .6 * i, .22 * i, .24 + .22 * i, R) for i in range(3)]; stufe(1.62, .66, .98, R, .05); sockel(1.30, .95, 2.76, (.90, .66, .55)); sims(1.36, 2.72, 3.0, R)
flach([(-.42, 1.62, .705), (.42, 1.62, .705), (.42, 2.04, .705), (-.42, 2.04, .705)], 'tafel', [(.01, .51), (.99, .51), (.99, .99), (.01, .99)], (0, 0, 1)); [band([(-.45, y, .70), (.45, y, .70)], .05, .035, 'messing', quer=(0, 1, 0), fase=.008) for y in (1.60, 2.06)]; [band([(x, 1.58, .70), (x, 2.08, .70)], .05, .035, 'messing', fase=.008) for x in (-.44, .44)]; [niet((x, y, .72), .020, 'z') for x in (-.44, .44) for y in (1.60, 2.06)]
for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    achteck([(-.02, .17), (.10, .175), (.14, .135), (.62, .115), (.66, .15), (.72, .155), (.80, .11), (.87, .001)], 'sandstein', R, (sx * 2.1, 0, sz * 2.1), 10); reif_ = [Vector((sx * 2.1 + .150 * cos(t), .56, sz * 2.1 + .150 * sin(t))) for t in (tau * k / 10 for k in range(11))]; band(reif_, .05, .02, 'metall', quer=(0, 1, 0), zu=False)
for k in range(4):   # Kette aus Gliedern, hängt durch
    a = k * pi / 2; n = 23; p = [Vector((-1.95 + 3.9 * i / n, .56 - .22 * (1 - (2 * i / n - 1) ** 2), 2.1)) for i in range(n + 1)]
    for i in range(n):
        m, t = (p[i] + p[i + 1]) / 2, (p[i + 1] - p[i]).normalized(); q = Vector((0, 0, 1)) if i % 2 else Vector((0, 0, 1)).cross(t); g = [m + t * .105 * cos(s) + q * .045 * sin(s) for s in (tau * j / 8 for j in range(9))]; band([Vector((v.x * cos(a) + v.z * sin(a), v.y, -v.x * sin(a) + v.z * cos(a))) for v in g], .030, .030, 'metall', quer=(0, 1, 0), ecken=4, zu=False, krumm=.001)
fertigen('denkmal', [figur('koenig', 2.72, 14000, 'bronze', (0, 2.98, 0))])
neu('denkmal2'); D = (.86, .54, .44); [stufe(2.6 - .6 * i, .2 * i, .22 + .2 * i, D) for i in range(2)]; stufe(1.42, .40, .66, D, .05); sockel(1.06, .64, 2.42, (.80, .50, .41)); sims(1.12, 2.38, 2.65, D, .11); fertigen('denkmal2', [figur('professor', 2.45, 12000, 'bronze', (0, 2.63, 0), hell=1.05)], ph=3)
neu('hirte'); achteck([(-.02, 1.50), (.13, 1.50), (.17, 1.42), (.22, 1.27), (.30, 1.22), (.58, 1.27), (.66, 1.40), (.70, 1.47), (.80, 1.47), (.84, 1.42), (.84, 1.16), (.80, 1.12), (.60, 1.12), (.58, .01)], 'sandstein', B)
for k in range(8):   # Rahmen auf den Feldern des Beckens
    a = tau * (k + .0) / 8; r = 1.235 * cos(pi / 8); vor = len(teile); [farbe(kasten((x0, x1), (y0, y1), (r - .015, r + .032), 'sandstein', .012, .003), *B) for x0, x1, y0, y1 in ((-.36, .36, .29, .34), (-.36, .36, .53, .58), (-.36, -.30, .29, .58), (.30, .36, .29, .58))]; um(teile[vor:], lambda x, y, z: (x * cos(a) + z * sin(a), y, -x * sin(a) + z * cos(a)))
achteck([(.55, .48), (.76, .46), (.80, .40), (.90, .33), (1.58, .28), (1.64, .33), (1.70, .33), (1.76, .38), (1.84, .47), (1.96, .48), (1.98, .45), (1.98, .01)], 'sandstein', B); [dreh([(0, .012), (.10, .020), (.16, .032), (.17, .001)], (0, 0, 0), 'bronze', 7, 'y', offen=True) and um(teile[-1:], lambda x, y, z, a=k * pi / 2: ((.30 + y) * sin(a) + x * cos(a), 1.30 - y * .25 + z, (.30 + y) * cos(a) - x * sin(a))) for k in range(4)]
fertigen('hirte', [figur('hirte', 1.62, 13000, 'bronze', (0, 1.97, 0), hell=.96)], ph=6)
S = 'sandstein'; W = (1.12, 1.10, 1.06)   # die Farbe des Hauses kommt beim Aufstellen dazu
neu('figur_steht'); fertigen('figur_steht', [figur('frau', 1.80, 6000, S, hell=1.12)])
neu('figur_sitzt'); fertigen('figur_sitzt', [figur('sitzende', 1.36, 6500, S, hell=1.12)])
neu('figur_fluegel'); fertigen('figur_fluegel', [figur('engel', 2.0, 7500, S, hell=1.12)])
neu('statue_baldachin'); achteck([(-.01, .25), (.08, .25), (.12, .20), (.16, .16), (.22, .145), (1.02, .135), (1.08, .17), (1.12, .16), (1.22, .24), (1.27, .27), (1.36, .27), (1.36, .01)], S, W)
achteck([(3.40, .01), (3.40, .30), (3.34, .36), (3.44, .37), (3.52, .34), (3.58, .20), (3.66, .15), (3.95, .055), (3.98, .09), (4.03, .09), (4.10, .001)], S, W)
for k in range(8):   # kleine Giebel und Türmchen um den Baldachin
    a = tau * k / 8; vor = len(teile); platte([(-.135, 3.40), (.135, 3.40), (.02, 3.66), (0, 3.70), (-.02, 3.66)], .335, .035, S, .010); um(teile[vor:], lambda x, y, z: (x * cos(a) + z * sin(a), y, -x * sin(a) + z * cos(a))); b = a + pi / 8; farbe(dreh([(3.24, .012), (3.30, .032), (3.52, .030), (3.56, .040), (3.70, .001)], (.355 * sin(b), 0, .355 * cos(b)), S, 5, 'y', offen=True), *W); farbe(teile[vor], *W)
fertigen('statue_baldachin', [figur('frau', 1.80, 6000, S, (0, 1.35, 0), hell=1.10)], ph=2)
neu('koenigswappen'); fertigen('koenigswappen', [figur('wappen', 2.30, 13000, S, (0, -.18, .10), 1.32, 1.15, 1.10)])
neu('palmette'); farbe(kasten((-.46, .46), (-.08, .04), (-.09, .09), S, .025), *W)
for i in range(9):   # Fächer aus dicken Blättern, die sich an der Spitze nach vorn rollen
    a = pi * (i + .5) / 9; r = .34 + .27 * sin(a) ** 2; c, s = cos(a), sin(a); farbe(band([(c * r * t, .03 + s * r * t, .015 + .055 * t * t) for t in (.08, .3, .5, .7, .86, .96, 1.02)], lambda t: .03 + .105 * sin(pi * min(1, t) ** 1.7) ** .8, .06, S, quer=(-s, c, 0), ecken=8, krumm=.001), *W)
[farbe(dreh([(-.09, .10), (.09, .10), (.10, .05), (.12, .001)], (0, 0, 0), S, 10, 'y', offen=True), *W) and um(teile[-1:], lambda x, y, z: (x, .05 + z, y))]; beide(lambda s: (farbe(dreh([(-.09, .075), (.09, .075), (.10, .035), (.115, .001)], (0, 0, 0), S, 9, 'y', offen=True), *W), um(teile[-1:], lambda x, y, z: (s * .40 + x, .07 + z, y)))); fertigen('palmette')
neu('obelisk'); q = lambda b, y0, y1, f=.03: farbe(kasten((-b / 2, b / 2), (y0, y1), (-b / 2, b / 2), S, f), *W); q(.62, 0, .12); q(.54, .10, .40); q(.62, .38, .48, .025)
netz([(x * b, y, z * b) for y, b in ((.47, .205), (2.02, .125), (2.20, .001)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k) for j in range(2) for k in range(4)], S, .02, krumm=.004); farbe(teile[-1], *W); farbe(dreh([(2.14, .02), (2.18, .06), (2.26, .095), (2.34, .085), (2.40, .001)], (0, 0, 0), S, 10, 'y', offen=True), *W); fertigen('obelisk')
backen(fertige); farbe(fertige, .625); speichern(fertige, os.path.join(HIER, '..', '..', 'stadt', 'standbilder.glb'))
