# Schreibt fertige Figuren als GLB, benutzt von passanten.py
import bpy
def exportmat():
    for m in bpy.data.materials:
        if not m.node_tree: continue
        nt=m.node_tree; b=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b is None: continue
        t=next((n for n in nt.nodes if n.type=='TEX_IMAGE' and not n.image.name.split('.')[0].endswith('_n')),None)
        for l in list(b.inputs['Base Color'].links): nt.links.remove(l)
        if t: nt.links.new(t.outputs[0],b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value=(1,1,1,1)
        for n in [n for n in nt.nodes if n.type in('MIX','VERTEX_COLOR')]: nt.nodes.remove(n)
def export(path,q=88):
    exportmat()
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.color_attributes: o.data.color_attributes.active_color=o.data.color_attributes['Col']; o.data.color_attributes.render_color_index=0
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_image_format='JPEG',export_jpeg_quality=q,export_yup=True,export_apply=False)
