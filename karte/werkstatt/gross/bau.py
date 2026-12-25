# Baut ein Gebäude in Blender (ohne Fenster): Netze, Lichtbilder, .glb und .json.  blender -b --factory-startup -P bau.py -- <name> [bild|schnell|fertig] [filter]
#   bild: nur Vorschaubilder der Kameras (Tag, mit "nacht" als Filter auch Lampen)   schnell: ins Spiel mit grobem Licht   fertig: volles Licht
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halle import *; from halle import _lin
name, art, *rest = sys.argv[sys.argv.index('--') + 1:] + ([] if len(sys.argv) - sys.argv.index('--') > 2 else ['bild'])
t0 = time.time(); TMP = os.environ.get('GROSS_TMP', os.path.join(HIER, 'tmp')); os.makedirs(TMP, exist_ok=True)
ort = json.load(open(os.path.join(ZIEL, 'orte.json'), encoding='utf8'))[name]
H = Halle(name, ort); exec(compile(open(os.path.join(HIER, f'bau_{name}.py'), encoding='utf8').read(), f'bau_{name}.py', 'exec'))
from entflackern import entflackern; entflackern(H)   # Flächen in derselben Ebene trennen, sonst blinken sie
bpy.ops.wm.read_factory_settings(use_empty=True); sz = bpy.context.scene; sz.render.engine = 'CYCLES'; cy = sz.cycles
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; cy.device = 'GPU'
except Exception as e: print('ohne Grafikkarte', e)

# ---------- Stoffe
def stoff(n):
    d = H.stoffe[n]; m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); aus = N.new('ShaderNodeOutputMaterial'); f = N.new('ShaderNodeVertexColor'); f.layer_name = 'Farbe'; farbe = f.outputs[0]
    if d.get('bild'):
        b = N.new('ShaderNodeTexImage'); p = os.path.normpath(os.path.join(ZIEL, '../../..', d['bild'])); b.image = bpy.data.images.load(p, check_existing=True); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; g = d.get('meter', 1); k = 1 / g if g else 1; v.inputs[1].default_value = (k, k, 1)
        L.new(uv.outputs[0], v.inputs[0]); L.new(v.outputs[0], b.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.clamp_result = False; L.new(b.outputs[0], x.inputs[6]); L.new(farbe, x.inputs[7]); farbe = x.outputs[2]
        if d.get('kraft', 1) != 1: y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.blend_type = 'MULTIPLY'; y.inputs[0].default_value = 1; y.clamp_result = False; y.inputs[7].default_value = (*[d['kraft']] * 3, 1); L.new(farbe, y.inputs[6]); farbe = y.outputs[2]
    if d.get('art') in ('fenster', 'lampe', 'strahl'): e = N.new('ShaderNodeEmission'); L.new(farbe, e.inputs[0]); e.name = 'Leucht'; L.new(e.outputs[0], aus.inputs[0])
    else: e = N.new('ShaderNodeBsdfPrincipled'); L.new(farbe, e.inputs['Base Color']); e.inputs['Roughness'].default_value = 1 - .75 * d.get('glanz', .1); e.inputs['Specular IOR Level'].default_value = .3; L.new(e.outputs[0], aus.inputs[0])
    if art == 'bild' and d.get('art') is None:   # Rückseiten knallrosa: im Spiel wären sie unsichtbar
        g = N.new('ShaderNodeNewGeometry'); r = N.new('ShaderNodeEmission'); r.inputs[0].default_value = (1, 0, .6, 1); r.inputs[1].default_value = 1; x = N.new('ShaderNodeMixShader'); L.new(g.outputs['Backfacing'], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(r.outputs[0], x.inputs[2]); L.new(x.outputs[0], aus.inputs[0])
    return m
MAT = {}
def netz(gname, teile):
    P, F, FM, UV, FA, W, D, ms = [], [], [], [], [], [], [], []; n = 0
    for st, p, f, fa, uv, weich, dichte in teile:
        if st not in ms: ms.append(st)
        P.append(p); F += [[i + n for i in q] for q in f]; n += len(p); FM += [ms.index(st)] * len(f); FA += fa; UV += uv; W += [weich] * len(f); D += [dichte if H.stoffe[st].get('art') is None else .05] * len(f)
    me = bpy.data.meshes.new(gname); me.from_pydata(np.concatenate(P).tolist(), [], F); me.validate(clean_customdata=False) and print('Netz bereinigt', gname)
    if len(me.polygons) != len(F): raise SystemExit(f'{gname}: {len(F) - len(me.polygons)} doppelte oder entartete Flächen')
    for st in ms: MAT[st] = MAT.get(st) or stoff(st); me.materials.append(MAT[st])
    me.polygons.foreach_set('material_index', FM); me.polygons.foreach_set('use_smooth', W); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array([x for q in UV for e in q for x in e], np.float32)); me.uv_layers.new(name='Licht')
    c = me.color_attributes.new('Farbe', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.array([x for q, a in zip(F, FA) for _ in q for x in (*_lin(a), 1.)], np.float32)); me.color_attributes.active_color = c
    o = bpy.data.objects.new(gname, me); sz.collection.objects.link(o); o['dichte'] = 1; return o, D
OBJ = {g.name: netz(g.name, g.teile) for g in H.gruppen if g.teile}
print(f'{name}: {sum(len(o.data.polygons) for o, _ in OBJ.values())} Flächen, {len(H.kol)} Kollision, {len(H.lampen)} Lampen, {time.time() - t0:.1f} s')

# ---------- Licht: Tag kommt durch die Fenster, abends die Lampen
w_ = bpy.data.worlds.new('w'); sz.world = w_; w_.use_nodes = True; bg = w_.node_tree.nodes['Background']
def sonne_an(an):
    for o in [o for o in sz.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    for m in MAT.values():
        e = m.node_tree.nodes.get('Leucht'); a = H.stoffe[m.name].get('art')
        if e: e.inputs[1].default_value = (H.stoffe[m.name].get('tag', 5.) if an else .03) if a == 'fenster' else (.0 if an else 8.) if a == 'lampe' else 0
    bg.inputs[1].default_value = 0.
    if an:
        if H.sonne if hasattr(H, 'sonne') else True:
            l = bpy.data.lights.new('sonne', 'SUN'); l.energy = getattr(H, 'sonnenkraft', 9.); l.angle = .03; l.color = (1., .86, .62); o = bpy.data.objects.new('sonne', l); sz.collection.objects.link(o); r = getattr(H, 'sonnenrichtung', None) or ort['sonne']; o.rotation_euler = Vector(r).to_track_quat('-Z', 'Y').to_euler()
    for p, k, f, r, _ in H.fuell if an else H.lampen: l = bpy.data.lights.new('l', 'POINT'); l.energy = k; l.color = f; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = p; sz.collection.objects.link(o)
# Scheiben und Lichtstrahlen halten die Sonne nicht auf: eigenes Objekt ohne Schatten
for gn, (o, D) in list(OBJ.items()):
    ix = [i for i, m in enumerate(o.data.materials) if H.stoffe[m.name].get('art')]
    if not ix: continue
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sel = np.isin([p.material_index for p in o.data.polygons], ix); o.data.polygons.foreach_set('select', sel); o.data.edges.foreach_set('select', np.zeros(len(o.data.edges), bool)); o.data.vertices.foreach_set('select', np.zeros(len(o.data.vertices), bool))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split(bm, geom=[f for f in bm.faces if f.material_index in ix]); q = bm.copy(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ix], context='FACES'); bmesh.ops.delete(q, geom=[f for f in q.faces if f.material_index not in ix], context='FACES'); bm.to_mesh(o.data); me = o.data.copy(); q.to_mesh(me); l = bpy.data.objects.new(gn + '__leucht', me); sz.collection.objects.link(l); l.visible_shadow = False
    if any(H.stoffe[o.data.materials[i].name]['art'] == 'strahl' for i in ix) : l['strahl'] = 1
    OBJ[gn] = (o, [d for d, s_ in zip(D, sel) if not s_]); bm.free(); q.free()

# ---------- Vorschau
if art == 'bild':
    cy.samples = 48; cy.use_denoising = True; cy.max_bounces = 6; sz.render.resolution_x, sz.render.resolution_y = 960, 540; sz.view_settings.view_transform = 'Standard'; sz.render.image_settings.file_format = 'JPEG'
    for o in sz.objects: o.hide_render = bool(o.get('strahl'))
    zeiten = ['nacht'] if 'nacht' in rest else ['tag', 'nacht'] if 'beide' in rest else ['tag']; wahl = [r for r in rest if r not in ('nacht', 'beide')]
    for zt in zeiten:
        sonne_an(zt == 'tag')
        for n, von, nach, wi in H.kameras:
            if wahl and n not in wahl: continue
            c = bpy.data.cameras.new(n); c.angle = math.radians(wi); c.clip_start = .05; o = bpy.data.objects.new(n, c); sz.collection.objects.link(o); o.location = von; o.rotation_euler = (Vector(nach) - Vector(von)).to_track_quat('-Z', 'Y').to_euler(); sz.camera = o; sz.render.filepath = os.path.join(TMP, f'{name}_{n}_{zt}.jpg'); bpy.ops.render.render(write_still=True)
    print(f'Bilder in {TMP}, {time.time() - t0:.1f} s'); sys.exit()

# ---------- Lichtbilder
fein = art == 'fertig'; cy.samples = int(os.environ.get('PROBEN', 192 if fein else 96)); cy.max_bounces = 8; cy.diffuse_bounces = 6; cy.use_denoising = False; cy.sample_clamp_indirect = 6; sz.render.bake.margin = 6; sz.render.bake.use_pass_color = False
for g in H.gruppen:
    if g.name not in OBJ: continue
    o, D = OBJ[g.name]; px = g.px if fein else g.px // 2; me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; me.uv_layers.active = me.uv_layers['Licht']; t1 = time.time()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    # Möbel und Kleinteile gröber: jede Fläche um den Faktor dichte schrumpfen, Inseln bestehen aus Flächen gleicher Dichte
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['Licht'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * np.repeat(np.sqrt(np.array(D)), [p.loop_total for p in me.polygons])[:, None]; me.uv_layers['Licht'].data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=1.6 / px, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print(f'  {g.name}: Aufteilung {time.time() - t1:.1f} s')
    for zt in ('tag', 'nacht'):
        t1 = time.time(); im = bpy.data.images.new(f'{g.name}_{zt}', px, px, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
        for m in me.materials: n = m.node_tree.nodes.get('Backen') or m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'Backen'; n.image = im; m.node_tree.nodes.active = n
        sonne_an(zt == 'tag'); [setattr(x, 'hide_render', bool(x.get('strahl'))) for x in sz.objects]; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6, use_clear=True)
        a = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(a); np.save(os.path.join(TMP, f'{name}_{g.name}_{zt}.npy'), (a.reshape(px, px, 4)[::-1] * (g.tag if zt == 'tag' else g.lampe, ) * 1).astype(np.float16)); bpy.data.images.remove(im); print(f'  {g.name} {zt}: {px} px, {time.time() - t1:.1f} s')

# ---------- Türflügel: bewegliche Teile, Nullpunkt an der Angel
tueren = []
def tuerteile(t, k):
    """Ein Flügel: Brett mit Kassetten, x von der Angel weg, y nach innen"""
    alt = H.g; H.g = Gruppe('t', [], [], 0, 1, 1); b = t['w'] / t['n'] - .01; h = t['h'] - .02; d = .035; c = tuple(x * 1.0 for x in t['farbe'])
    H.quader(0, -d, 0.01, b, d, h, t['stoff'], c, unten=True)
    if t['n'] == 2 and k == 0: H.quader(b - .03, d, .01, b + .04, d + .02, h, t['stoff'], tuple(x * .85 for x in c), unten=True)   # Schlagleiste über dem Spalt zwischen den Flügeln
    n = t['kassetten']; hh = (h - .16) / n
    for y in (-1, 1):
        for i in range(n):
            z0, z1 = .12 + i * hh, .06 + (i + 1) * hh; ya, yb = sorted((y * d, y * (d + .022))); H.quader(.10, ya, z0, b - .10, yb, z1, t['stoff'], tuple(x * .82 for x in c), unten=True); ya, yb = sorted((y * d, y * (d + .04))); H.quader(.17, ya, z0 + .07, b - .17, yb, z1 - .07, t['stoff'], tuple(min(1, x * 1.12) for x in c), unten=True)
        H.dreh(b - .07, y * (d + .05), 1.02, [(0, -.03), (.03, -.02), (.03, .02), (0, .03)], 'gold', GOLD, 8)
    r = H.g.teile; H.g = alt; return r
for i, t in enumerate(H.tueren):
    for k in range(t['n']):
        r = tuerteile(t, k); sp = -1 if k else 1   # zweiter Flügel gespiegelt, Angel rechts
        if k: r = [(s_, p * (-1, 1, 1), [f[::-1] for f in F], fa, [u[::-1] for u in uv], w, d) for s_, p, F, fa, uv, w, d in r]
        o, _ = netz(f'tuer_{i}_{k}', r); o.data.uv_layers.remove(o.data.uv_layers['Licht']); o.location = (t['a'] - sp * t['w'] / 2, t['b'], t['z'])
    tueren.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in t.items() if k in ('nr', 'a', 'b', 'z', 'w', 'h', 'n')})

# ---------- Kollision: Splitterdreiecke raus, an ihnen schleudert die Physik den Spieler durch die Wand
K = np.round(np.array(H.kol, float), 3); e = [np.linalg.norm(K[:, j] - K[:, j - 1], axis=1) for j in range(3)]; K = K[np.linalg.norm(np.cross(K[:, 1] - K[:, 0], K[:, 2] - K[:, 0]), axis=1) > .006 * np.max(e, 0)]
me = bpy.data.meshes.new('kollision'); me.from_pydata(K.reshape(-1, 3).tolist(), [], np.arange(len(K) * 3).reshape(-1, 3).tolist()); o = bpy.data.objects.new('kollision-colonly', me); sz.collection.objects.link(o)
for x in list(sz.objects):
    if x.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(x)
    else:
        for m in x.data.materials: (n := m.node_tree.nodes.get('Backen')) and m.node_tree.nodes.remove(n)
for m in list(MAT.values()):   # nur die Namen zählen, Bilder lädt das Spiel selbst
    m.node_tree.nodes.clear()
bpy.ops.export_scene.gltf(filepath=os.path.join(ZIEL, name + '.glb'), export_format='GLB', export_yup=True, export_apply=False, export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_animations=False, export_cameras=False, export_lights=False, export_normals=True, export_tangents=False, export_texcoords=True, export_extras=False, export_skins=False, export_morph=False)
R = lambda p: [round(float(x), 3) for x in p]
json.dump(dict(gruppen=[dict(name=g.name, zonen=[R(z) for z in g.zonen], sieht=g.sieht, tag=g.tag, lampe=g.lampe) for g in H.gruppen if g.name in OBJ], tueren=tueren, umrisse=H.umrisse, weg=[R(p) for p in H.wege], kameras=[[n, R(v), R(z), w] for n, v, z, w in H.kameras]), open(os.path.join(ZIEL, name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(f'fertig {name} {time.time() - t0:.1f} s')
