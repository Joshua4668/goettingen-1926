# Spielfigur (Student). Bauen: python3 figur.py -> figuren/student.glb
import os; ZIEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
import bpy,math,numpy as np; from geo import *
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
def student():
    G=Geo(); haut=(.86,.63,.53); ho=(.42,.36,.30); we=(.36,.27,.20); he=(.94,.90,.82); mu=(.52,.44,.34); haar=(.36,.22,.13); sch=(.24,.16,.11); J={}
    def teil(n,p): G.g=n; J[n]=p
    teil('Rumpf',(0,0,.92)); G.lathe('stoff',[(.01,-.08),(.15,-.06),(.175,.02),(.165,.10)],n=14,col=ho,sq=(1,.74)); G.lathe('stoff',[(.165,.08),(.172,.12),(.165,.25),(.188,.42),(.182,.50),(.13,.57),(.075,.60)],n=14,col=we,sq=(1,.70))
    G.lathe('stoff',[(.086,.575),(.077,.628),(.072,.630),(.069,.59)],n=24,col=he); G.quad('stoff',[(-.055,-.139,.55),(0,-.147,.40),(.055,-.139,.55),(0,-.12,.60)],None,he); G.quad('stoff',[(-.02,-.150,.56),(-.028,-.156,.42),(0,-.158,.38),(.028,-.156,.42)],None,(.55,.14,.12))
    for i in range(4): G.ball('metall',(0,-.128-.013*(i/3),.14+.075*i),.011,6,(.85,.65,.3))
    G.tube('metall',[(.0,-.13,.27),(.05,-.142,.22),(.10,-.125,.26)],.005,5,(.95,.75,.3)); G.box('holz',(0,-.12,.095),(.05,.02,.04),.008,(.8,.65,.35))
    teil('Kopf',(0,0,1.56))   # nur das Gelenk, der Kopf selbst kommt aus figuren/kopf
    for S,s in(('L',1),('R',-1)):
        teil(f'Arm_{S}',(s*.198,0,1.42)); G.lathe('stoff',[(.060,-.07),(.066,-.02),(.064,.016),(.052,.042),(.030,.058),(.0012,.064)],n=16,col=he); G.tube('stoff',[(0,0,.02),(s*.02,0,-.14),(s*.025,0,-.27)],[.062,.056,.046],10,he)
        teil(f'Ellbogen_{S}',(s*.223,0,1.15)); G.tube('stoff',[(0,0,.03),(0,-.012,-.06),(0,-.02,-.09)],[.050,.052,.056],10,he); G.tube('stoff',[(0,-.02,-.08),(0,-.03,-.22)],[.038,.029],8,haut); G.ball('stoff',(0,-.035,-.27),.046,10,haut,(.65,.95,1.25)); G.ball('stoff',(0,-.075,-.245),.018,6,haut)
        teil(f'Bein_{S}',(s*.090,0,.88)); G.tube('stoff',[(0,0,.03),(s*.008,0,-.16),(0,0,-.36)],[.092,.090,.074],10,ho)
        teil(f'Knie_{S}',(s*.090,0,.47)); G.lathe('stoff',[(.01,.09),(.074,.06),(.086,.0),(.080,-.06),(.052,-.085)],n=10,col=ho); G.tube('stoff',[(0,0,-.07),(0,.008,-.20),(0,0,-.37)],[.046,.050,.036],10,(.70,.62,.48)); G.ball('stoff',(0,-.035,-.415),.062,10,sch,(.80,1.75,.78)); G.box('stoff',(0,-.035,-.452),(.098,.225,.024),.01,(.12,.09,.07))
    build(G); P={}
    for n,p in J.items(): e=bpy.data.objects.new(n,None); bpy.context.scene.collection.objects.link(e); P[n]=e; e['p']=p
    par={n:'Rumpf' for n in J if n!='Rumpf'}; par.update({'Ellbogen_L':'Arm_L','Ellbogen_R':'Arm_R','Knie_L':'Bein_L','Knie_R':'Bein_R'})
    for n,e in P.items():
        q=np.array(J[n]); 
        if n in par: e.parent=P[par[n]]; q=q-np.array(J[par[n]])
        e.location=q
    root=bpy.data.objects.new('Student',None); bpy.context.scene.collection.objects.link(root); P['Rumpf'].parent=root
    for o in bpy.data.objects:
        if o.type=='MESH': o.parent=P[o.name.rsplit('_',1)[0]]
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); student(); export(os.path.join(ZIEL,'student.glb'))
