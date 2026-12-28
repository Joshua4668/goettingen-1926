# Baut alle gemalten Passanten: python3 figuren/werkstatt/gemalt/bauen.py [mann alter frau kind]
# Einmalig: pip install bpy numpy scipy pillow. Ergebnis: figuren/leute_<grund>.glb, .jpg (Farbe) und _maske.png
import os,sys,subprocess; HIER=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HIER); os.chdir(HIER)
import numpy as np
GRUND=['mann','alter','frau','kind']
def hautmaske(k):
    """Welche Bildpunkte der Grundfigur gefärbt werden: Rot Stoff, Grün Haar, Blau mittlere Helligkeit"""
    from PIL import Image,ImageDraw
    from scipy import ndimage as ND
    V,F,uv,kopf,arm=k['roh']; n=1024; T=np.asarray(Image.fromarray(k['T']).resize((n,n),3)).astype('f4'); M=np.zeros((n,n,3),'f4'); f_kopf=kopf[F].mean(1)>.5; z=V[F][...,2].mean(1); y=V[F][...,1].mean(1); x=np.abs(V[F][...,0].mean(1)); hand=arm[F].mean(1)>.5
    def flaechen(w):
        b=Image.new('L',(n,n)); d=ImageDraw.Draw(b)
        for t in uv[w]: d.polygon([(p[0]*n,(1-p[1])*n) for p in t],fill=255,outline=255)
        return np.asarray(b)>0
    r,g,b=T[...,0],T[...,1],T[...,2]; hell=T@np.array([.3,.59,.11]); name=k['name']
    hose={'mann':(z>.125)&(z<.968)&~hand,'alter':(z>.10)&(z<.83)&~hand,'frau':(z>.296)&(z<.966)&~hand,'kind':(z>.31)&(z<.622)&~hand}[name]&~f_kopf
    st=flaechen(hose)&{'mann':(hell<170)&(r-b>8),'alter':(hell<62)&(r>=b),'frau':b>r,'kind':(b/r<.62)&(hell<150)}[name]
    auge={'mann':1.595,'alter':1.51,'frau':1.485,'kind':1.06}[name]; gesicht=(z<auge+{'mann':.045,'alter':.03,'frau':.045,'kind':.035}[name])&(x<{'mann':.112,'alter':.12,'frau':.10,'kind':.112}[name])&(y<{'mann':-.02,'alter':0,'frau':-.05,'kind':-.03}[name])
    ha=flaechen(f_kopf&~gesicht)&{'mann':(b/r<.56)&(g/r<.88)&(r>90)&(g/r>.62),'alter':(np.abs(r-b)<26)&(hell>90),'frau':(hell<112),'kind':(b/r<.46)&(g/r<.66)}[name]
    st=ND.binary_dilation(ND.binary_opening(st,iterations=1),iterations=4)&ND.binary_dilation(flaechen(hose),iterations=3)&{'mann':(hell<175)&(r-b>4),'alter':(hell<66),'frau':b>r-6,'kind':(b<r*.68)&(hell<155)}[name]; ha=ND.binary_dilation(ND.binary_opening(ha,iterations=1),iterations=1)
    st|=ND.binary_closing(st,iterations=9)&flaechen(hose)&(hell<{'mann':175,'alter':85,'frau':150,'kind':155}[name])
    M[...,0]=ND.gaussian_filter(ND.binary_dilation(st,iterations=1)*1.,.6)*.85; M[...,1]=ND.gaussian_filter(ha*1.,.7); 
    # Helligkeit bis zum nächsten gefärbten Punkt fortsetzen, sonst leuchten die Ränder
    B=np.where(st,hell[st].mean() if st.any() else 128,hell[ha].mean() if ha.any() else 128)/255; i=ND.distance_transform_edt(~(st|ha),return_distances=False,return_indices=True); M[...,2]=B[tuple(i)]
    return M
def fern(o,ziel):
    import bpy
    q=o.copy(); q.data=o.data.copy(); q.name=o.name.replace('_nah','_fern'); bpy.context.scene.collection.objects.link(q); md=q.modifiers.new('d','DECIMATE'); md.ratio=ziel/len(q.data.polygons); md.use_collapse_triangulate=True; bpy.context.view_layer.objects.active=q
    while q.modifiers[0].name!='d': bpy.ops.object.modifier_move_up(modifier='d')
    bpy.ops.object.modifier_apply(modifier='d'); return q
def eins(g):
    from leute import LEUTE,person,Blatt,proben; from koerper import koerper,folge,spielerbewegung,skelett,netz_blender,animieren,FIG; from PIL import Image; import bpy
    bew=spielerbewegung(); k=koerper(g); B=Blatt(); proben(B,g); arten=['','korb','schulter']; hal={a:folge(k,bew,'Stehen',a)[0][0] for a in arten}
    P={n:person(k,B,n,hal) for n in LEUTE if LEUTE[n]['grund']==g}; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=24; a=skelett(k['J'])
    Image.fromarray(np.clip(np.concatenate([k['T'].astype('f4'),B.f],1),0,255).astype('u1')).save(os.path.join(FIG,f'leute_{g}.jpg'),quality=90,subsampling=0)
    R=B.m[::2,::2].copy(); R[...,2]=np.where(R[...,2]>.02,R[...,2],.5); M=np.concatenate([hautmaske(k),R],1); Image.fromarray(np.clip(M*255,0,255).astype('u1')).save(os.path.join(FIG,f'leute_{g}_maske.png'),optimize=True)
    for n,p in P.items():
        o=netz_blender(n+'_nah',p['V'],p['F'],p['uv'],p['W']); o.parent=a; m=o.modifiers.new('Skelett','ARMATURE'); m.object=a; f=fern(o,2600); print(n,len(o.data.polygons),len(f.data.polygons),flush=True)
    for c in('Gehen','Stehen'):
        for t in arten:
            D,l=folge(k,bew,c,t); animieren(a,D,c.lower()+('_'+t if t else ''))
            if c=='Gehen' and not t: print(g,'Schrittlänge',round(l,3),flush=True)
    a.animation_data.action=bpy.data.actions['stehen']
    bpy.ops.export_scene.gltf(filepath=os.path.join(FIG,f'leute_{g}.glb'),export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_materials='NONE',export_yup=True,export_apply=False,export_optimize_animation_size=True,export_influence_nb=4,export_tangents=False)
if __name__=='__main__':
    w=[x for x in sys.argv[1:] if x in GRUND]
    if len(w)==1: eins(w[0])
    else:
        L=[subprocess.Popen([sys.executable,os.path.abspath(__file__),g]) for g in(w or GRUND)]; sys.exit(max(p.wait() for p in L))
