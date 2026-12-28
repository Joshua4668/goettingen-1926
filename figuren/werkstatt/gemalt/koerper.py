# Grundfiguren von Wavespeed laden, Skelett hineinlegen, Arme senken, Bewegungen der Spielfigur übertragen
import bpy,os,numpy as np
from mathutils import Matrix
HIER=os.path.dirname(os.path.abspath(__file__)); FIG=os.path.join(HIER,'..','..')
GROSS={'mann':1.80,'alter':1.70,'frau':1.67,'kind':1.27}
KN=['Hips','Spine','Chest','Neck','Head']+[s+b for s in('Left','Right') for b in('UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot')]
ELTER={'Hips':None,'Spine':'Hips','Chest':'Spine','Neck':'Chest','Head':'Neck'}
for s in('Left','Right'): ELTER.update({s+'UpperArm':'Chest',s+'LowerArm':s+'UpperArm',s+'Hand':s+'LowerArm',s+'UpperLeg':'Hips',s+'LowerLeg':s+'UpperLeg',s+'Foot':s+'LowerLeg'})
NR={k:i for i,k in enumerate(KN)}
# Gelenke der linken Seite (x nach links der Figur, -y vorn, z hoch), an den Umrissen abgelesen
GEL={
 'mann':dict(Hips=(0,.03,.92),Spine=(0,.03,1.0),Chest=(0,.04,1.16),Neck=(0,.05,1.41),Head=(0,.03,1.50),kopf=1.8,UpperArm=(.20,.05,1.32),LowerArm=(.285,.055,1.05),Hand=(.335,0,.81),hand=(.335,-.03,.64),UpperLeg=(.10,.02,.88),LowerLeg=(.125,.0,.48),Foot=(.145,.05,.11),fuss=(.19,-.12,.03)),
 'alter':dict(Hips=(0,.05,.74),Spine=(0,.05,.84),Chest=(0,.07,1.02),Neck=(0,.10,1.28),Head=(0,.05,1.37),kopf=1.7,UpperArm=(.265,.11,1.21),LowerArm=(.41,.08,.98),Hand=(.505,0,.80),hand=(.55,-.03,.62),UpperLeg=(.12,.05,.70),LowerLeg=(.14,.05,.39),Foot=(.16,.08,.10),fuss=(.22,-.11,.03)),
 'frau':dict(Hips=(0,.03,.88),Spine=(0,.03,.97),Chest=(0,.03,1.10),Neck=(0,.05,1.29),Head=(0,.02,1.37),kopf=1.67,UpperArm=(.195,.06,1.21),LowerArm=(.335,.03,1.0),Hand=(.42,-.04,.83),hand=(.47,-.07,.69),UpperLeg=(.10,.03,.84),LowerLeg=(.12,.02,.46),Foot=(.125,.05,.11),fuss=(.16,-.12,.03)),
 'kind':dict(Hips=(0,.03,.57),Spine=(0,.03,.62),Chest=(0,.03,.72),Neck=(0,.045,.89),Head=(0,.02,.95),kopf=1.27,UpperArm=(.14,.045,.83),LowerArm=(.23,.03,.68),Hand=(.295,-.02,.55),hand=(.33,-.05,.45),UpperLeg=(.075,.03,.54),LowerLeg=(.085,.02,.31),Foot=(.095,.04,.09),fuss=(.13,-.09,.02))}
SENK={'mann':(13,7),'alter':(23,11),'frau':(22,13),'kind':(17,10)}
ZIEL={'mann':10000,'alter':10000,'frau':10000,'kind':8000}

def gelenke(n):
    J={}
    for k,v in GEL[n].items():
        v=np.array((0,0,v) if k=='kopf' else v,float)
        if k in('kopf','Hips','Spine','Chest','Neck','Head'): J[k]=v
        else: J['Left'+k]=v; J['Right'+k]=v*[-1,1,1]
    return J
def ende(J,b):
    if b=='Head': return J['kopf']
    for s in('Left','Right'):
        if b.startswith(s):
            r=b[len(s):]; return J[s+{'UpperArm':'LowerArm','LowerArm':'Hand','Hand':'hand','UpperLeg':'LowerLeg','LowerLeg':'Foot','Foot':'fuss'}[r]]
    return J[{'Hips':'Spine','Spine':'Chest','Chest':'Neck','Neck':'Head'}[b]]
def ausricht(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def aff(R,von,nach):
    M=np.eye(4); M[:3,:3]=R; M[:3,3]=np.asarray(nach)-R@np.asarray(von); return M
def haut(V,W,D):
    H=np.c_[V,np.ones(len(V))]; return np.einsum('vb,bij,vj->vi',W,D,H)[:,:3]
def laden(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HIER,f'grund_{n}.glb'))
    o=[o for o in bpy.data.objects if o.type=='MESH'][0]; w=np.array(o.matrix_world); m=o.data
    V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); V=V.reshape(-1,3)@w[:3,:3].T+w[:3,3]
    V=np.stack([V[:,1],-V[:,0],V[:,2]],1); V[:,2]-=V[:,2].min(); V*=GROSS[n]/V[:,2].max(); V[:,0]-=(V[:,0].max()+V[:,0].min())/2
    F=np.array([list(p.vertices) for p in m.polygons]); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',uv)
    im=[i for i in bpy.data.images if i.size[0]][0]; px=np.empty(im.size[0]*im.size[1]*4,'f4'); im.pixels.foreach_get(px)
    T=(px.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255+.5).astype('u1')
    _,erst,um=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True); F=um.reshape(-1)[F]; V=V[erst]; uv=uv.reshape(-1,3,2)
    ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); return V,F[ok],uv[ok],T
def netz_blender(name,V,F,uv,W=None):
    m=bpy.data.meshes.new(name); m.from_pydata(V.tolist(),[],F.tolist()); m.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.reshape(-1).astype('f4'))
    m.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if W is not None:
        for i,k in enumerate(KN):
            g=o.vertex_groups.new(name=k); ii=np.nonzero(W[:,i]>.004)[0]
            for j in ii: g.add([int(j)],float(W[j,i]),'REPLACE')
    return o
def netz_numpy(o):
    m=o.data; V=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',V); F=np.array([list(p.vertices) for p in m.polygons]); uv=np.empty(len(m.loops)*2); m.uv_layers[0].data.foreach_get('uv',uv)
    W=np.zeros((len(m.vertices),len(KN))); idx={g.index:NR[g.name] for g in o.vertex_groups if g.name in NR}
    for v in m.vertices:
        for g in v.groups:
            if g.group in idx: W[v.index,idx[g.group]]=g.weight
    return V.reshape(-1,3),F,uv.reshape(-1,3,2),W
def vier(W):
    W=W.copy(); s=np.sort(W,1)[:,-4][:,None]; W[W<s]=0; return W/np.maximum(W.sum(1,keepdims=True),1e-9)
def skelett(J):
    a=bpy.data.armatures.new('Skelett'); o=bpy.data.objects.new('Skelett',a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    for k in KN:
        b=a.edit_bones.new(k); b.head=J[k]; b.tail=ende(J,k); b.use_deform=True
        if ELTER[k]: b.parent=a.edit_bones[ELTER[k]]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def weich(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rockgewicht(n,V,J,breit=None):
    """Alles unterhalb der Hüfte, das um beide Beine zugleich hängt"""
    h=J['LeftUpperLeg'][2]; k=J['LeftLowerLeg'][2]; g=weich(h+.06*GROSS[n],k,V[:,2])*.0+.82*weich(-(h+.03),-k,-V[:,2])
    b=np.maximum(.16*GROSS[n]/1.7*np.ones(len(V)),1e-3); l=weich(-1,1,V[:,0]/b/1.3); W=np.zeros((len(V),len(KN)))
    W[:,0]=1-g; W[:,NR['LeftUpperLeg']]=g*l; W[:,NR['RightUpperLeg']]=g*(1-l); return W

def koerper(n):
    V,F,uv,T=laden(n); J=gelenke(n); bpy.ops.wm.read_factory_settings(use_empty=True)
    o=netz_blender('k',V,F,uv); a=skelett(J); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); a.select_set(True); bpy.context.view_layer.objects.active=a
    bpy.ops.object.parent_set(type='ARMATURE_AUTO'); V,F,uv,W=netz_numpy(o); leer=W.sum(1)<.01
    print(n,'Punkte',len(V),'ohne Gewicht',leer.sum())
    if leer.any():
        from scipy.spatial import cKDTree
        W[leer]=W[~leer][cKDTree(V[~leer]).query(V[leer])[1]]
    W/=W.sum(1,keepdims=True)
    if n=='frau':
        arm=W[:,[NR[s+b] for s in('Left','Right') for b in('UpperArm','LowerArm','Hand')]].sum(1); hand=np.abs(V[:,0])>.345
        r=(V[:,2]>.297)&(V[:,2]<.965)&~hand&~((arm>.5)&(np.abs(V[:,0])>.2)&(V[:,2]>.8)); bein=(V[:,2]<.36)&(((np.abs(V[:,0])-.13)**2/.075**2+(V[:,1]-.02)**2/.08**2)<1)
        W[r&~bein]=rockgewicht(n,V[r&~bein],J)
    roh=(V.copy(),F.copy(),uv.copy(),W[:,NR['Head']].copy(),W[:,[NR[a_+b_] for a_ in('Left','Right') for b_ in('LowerArm','Hand')]].sum(1))
    # Arme senken
    D=np.tile(np.eye(4),(len(KN),1,1)); J2=dict(J)
    for s,vz in(('Left',1),('Right',-1)):
        a1,a2=np.radians(SENK[n]); sh,el,wr=J[s+'UpperArm'],J[s+'LowerArm'],J[s+'Hand']
        R1=ausricht(el-sh,np.array([vz*np.sin(a1),.03,-np.cos(a1)])); M1=aff(R1,sh,sh); el2=(M1@np.r_[el,1])[:3]
        R2=ausricht(wr-el,np.array([vz*np.sin(a2),-.20,-np.cos(a2)])); M2=aff(R2,el,el2)
        D[NR[s+'UpperArm']]=M1; D[NR[s+'LowerArm']]=D[NR[s+'Hand']]=M2
        J2[s+'LowerArm']=el2; J2[s+'Hand']=(M2@np.r_[wr,1])[:3]; J2[s+'hand']=(M2@np.r_[J[s+'hand'],1])[:3]
    V=haut(V,W,D)
    # Flächen sparen, Gesicht bleibt fein
    bpy.data.objects.remove(a); bpy.data.objects.remove(o); o=netz_blender('k',V,F,uv,W)
    g=o.vertex_groups.new(name='grob'); kz=J['Head'][2]-.02
    for i,z in enumerate(V[:,2]): g.add([i],.25 if z>kz else 1.,'REPLACE')
    md=o.modifiers.new('d','DECIMATE'); md.ratio=ZIEL[n]/len(F); md.vertex_group='grob'; md.vertex_group_factor=1.; md.use_collapse_triangulate=True
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d'); V,F,uv,W=netz_numpy(o)
    return dict(name=n,V=V,F=F,uv=uv,W=vier(W),T=T,J=J2,roh=roh)

# ---------- Bewegungen ----------
QUELLE={'Chest':'UpperChest'}
def drehvektor(R):
    from scipy.spatial.transform import Rotation as Q; return Q.from_matrix(R).as_rotvec()
def ausvektor(v):
    from scipy.spatial.transform import Rotation as Q; return Q.from_rotvec(v).as_matrix()
def spielerbewegung():
    """Drehungen der Spielfigur beim Gehen und Stehen, je Knochen gegen die Ruhehaltung"""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(FIG,'spieler','spieler.glb'))
    a=bpy.data.objects['Skelett']; sc=bpy.context.scene; aus={}
    for t in list(a.animation_data.nla_tracks): a.animation_data.nla_tracks.remove(t)
    for name,zeiten in(('Gehen',np.arange(24)),('Stehen',np.arange(0,96,4))):
        act=bpy.data.actions[name]; a.animation_data.action=act
        if act.slots: a.animation_data.action_slot=act.slots[0]
        R=np.zeros((len(zeiten),len(KN),3,3)); H=np.zeros((len(zeiten),3))
        for i,t in enumerate(zeiten):
            sc.frame_set(int(t))
            for j,k in enumerate(KN):
                q=QUELLE.get(k,k); R[i,j]=np.array(a.pose.bones[q].matrix)[:3,:3]@np.array(a.data.bones[q].matrix_local)[:3,:3].T
            H[i]=np.array(a.pose.bones['Hips'].head)-np.array(a.data.bones['Hips'].head_local)
        aus[name]=(R,H)
    return aus
ARM=[NR[s+b] for s in('Left','Right') for b in('UpperArm','LowerArm','Hand')]
MASS={'mann':(.95,1.),'alter':(.72,.8),'frau':(.72,.85),'kind':(1.,1.15)}   # Beine, Arme
def folge(k,bew,clip,art):
    """Weltmatrizen (Zeit, Knochen, 4x4) gegen die Ruhehaltung, dazu die Schrittlänge in Metern"""
    J=k['J']; R,H=bew[clip]; Rs=bew['Stehen'][0]; mit=ausvektor(drehvektor(Rs.reshape(-1,3,3)).reshape(Rs.shape[0],-1,3).mean(0)); bm,am=MASS[k['name']]; n=len(R); D=np.tile(np.eye(4),(n,len(KN),1,1)); v=J['LeftUpperLeg'][2]/.855
    boden=[(b,p) for s in('Left','Right') for b,p in((s+'Foot',J[s+'fuss']*[1,1,0]),(s+'Foot',J[s+'Foot']*[1,1,0]+[0,.05,0]))]
    fuss=np.zeros((n,2)); 
    for t in range(n):
        for j,b in enumerate(KN):
            r=R[t,j]@mit[j].T if j in ARM else R[t,j]
            f=am if j in ARM else bm if 'Leg' in b or 'Foot' in b else .8
            r=ausvektor(drehvektor(r)*f)
            if art!='' and b.startswith('Right') and j in ARM:
                ziel={'korb':{'UpperArm':(-.16,-.10,-.98),'LowerArm':(.12,-.97,-.12),'Hand':(.25,-.95,-.10)},'schulter':{'UpperArm':(-.14,.02,-.99),'LowerArm':(.08,-.80,.60),'Hand':(.1,-.75,.65)}}[art][b[5:]]
                brust=ausvektor(drehvektor(R[t,NR['Chest']])*.5); wipp=ausvektor(np.array([.05*np.sin(4*np.pi*t/n),0,0])) if clip=='Gehen' else np.eye(3)
                r=brust@wipp@ausricht(ende(J,b)-J[b],np.array(ziel))
            e=ELTER[b]; nach=J[b]+H[t]*v*bm if e is None else (D[t,NR[e]]@np.r_[J[b],1])[:3]
            D[t,j]=aff(r,J[b],nach)
        tief=min((D[t,NR[b]]@np.r_[p,1])[2] for b,p in boden); D[t,:,2,3]-=tief
        for i,s in enumerate(('Left','Right')): fuss[t,i]=(D[t,NR[s+'Foot']]@np.r_[J[s+'Foot']*[1,1,0],1])[1]
    return D,2*np.mean(fuss.max(0)-fuss.min(0))
def animieren(a,D,name):
    """Weltmatrizen als Aktion ins Skelett schreiben"""
    act=bpy.data.actions.new(name); a.animation_data_create(); a.animation_data.action=act; Ru={k:np.array(a.data.bones[k].matrix_local) for k in KN}
    for t in range(len(D)+1):
        P={k:D[t%len(D),NR[k]]@Ru[k] for k in KN}
        for k in KN:
            e=ELTER[k]; B=np.linalg.inv(Ru[k])@P[k] if e is None else np.linalg.inv(Ru[k])@Ru[e]@np.linalg.inv(P[e])@P[k]
            p=a.pose.bones[k]; p.rotation_mode='QUATERNION'; l,q,_=Matrix(B).decompose()
            if t and p.rotation_quaternion.dot(q)<0: q.negate()
            p.rotation_quaternion=q; p.keyframe_insert('rotation_quaternion',frame=t)
            if e is None: p.location=l; p.keyframe_insert('location',frame=t)
    act.use_fake_user=True; return act
