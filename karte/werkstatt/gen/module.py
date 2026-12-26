import bpy,os,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True)
import geo; geo.STEIN=[1,1,1]
import stadt; from stadt import *; G=stadt.G; EN=(.93,.90,.82)
def export(path):
    for m in bpy.data.materials:
        nt=m.node_tree
        for n in [n for n in nt.nodes if n.type not in('BSDF_PRINCIPLED','OUTPUT_MATERIAL')]: nt.nodes.remove(n)
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.color_attributes: o.data.color_attributes.active_color=o.data.color_attributes['Col']
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_yup=True)
def einheit(b,h): G.push(np.diag([1/b,1,1/h,1.]))
def balken(n,mat):
    G.g=n; e=.10; r_=np.random.default_rng(4 if mat=='holz' else 8); X=[-.5,-.31,-.05,.22,.5] if mat=='holz' else [-.5,0,.5]; J=r_.uniform(-.035,.035,(len(X),2)); J[0]=J[-1]=0
    if mat=='holz': J[1,0]+=.10; J[3,1]-=.09
    vor=[-1+(0 if k in(0,len(X)-1) else r_.uniform(-.05,.10)) for k in range(len(X))]
    for k in range(len(X)-1):
        a,b=X[k],X[k+1]; ua,ub,oa,ob_=-.5+J[k,0],-.5+J[k+1,0],.5+J[k,1],.5+J[k+1,1]; ya,yb=vor[k],vor[k+1]
        G.add(mat,[[(a,ya,ua+e),(b,yb,ub+e),(b,yb,ob_-e),(a,ya,oa-e)],[(a,ya+.26,ua),(b,yb+.26,ub),(b,yb,ub+e),(a,ya,ua+e)],[(a,ya,oa-e),(b,yb,ob_-e),(b,yb+.26,ob_),(a,ya+.26,oa)]],None,(1,1,1)); G.add(mat,[[(a,0,ua),(b,0,ub),(b,yb+.26,ub),(a,ya+.26,ua)],[(a,ya+.26,oa),(b,yb+.26,ob_),(b,0,ob_),(a,0,oa)]],None,(.82,.80,.82))
    for s in(-1,1): x=s*.5; q=[(x,0,-.5),(x,-.74,-.5),(x,-1,-.4),(x,-1,.4),(x,-.74,.5),(x,0,.5)]; q=q if s<0 else q[::-1]; G.add(mat,[[q[0],q[1],q[4],q[5]],[q[1],q[2],q[3],q[4]]] if s<0 else [[q[0],q[1],q[4],q[5]],[q[1],q[2],q[3],q[4]]],None,(1.12,1.08,1.0))
balken('balken','holz'); balken('stein','stein')
G.g='balken_saum'; G.quad('saum',[(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)])
G.g='fenster'; einheit(.84,1.36); G.quad('glas',[(-.40,-.012,.04),(.40,-.012,.04),(.40,-.012,1.32),(-.40,-.012,1.32)],None,[(.07,.12,.16)]*2+[(.34,.46,.54)]*2)
IW=.10   # so tief reichen Fensterrahmen in die Wand hinein, damit an schiefen Wänden kein Spalt bleibt (geo_in/abstand.py)
def rahmen(b,h,t,d,m='holz',c=EN):
    for s in(-1,1): G.box(m,(s*(b/2-t/2),(IW-d)/2,h/2),(t,d+IW,h),.012,c)
    for z in(t/2,h-t/2): G.box(m,(0,(IW-d)/2,z),(b,d+IW,t),.012,c)
rahmen(.84,1.36,.075,.075); G.box('holz',(0,-.03,.68),(.055,.05,1.3),.01,EN); [G.box('holz',(0,-.025,z),(.76,.035,.035),.006,EN) for z in(.47,.90)]; G.box('holz',(0,(IW-.145)/2,-.0),(.94,.145+IW,.06),.012,EN); G.pop()
G.g='fensterstein'; einheit(1.0,1.65); G.quad('glas',[(-.45,-.012,.04),(.45,-.012,.04),(.45,-.012,1.6),(-.45,-.012,1.6)],None,[(.07,.12,.16)]*2+[(.34,.46,.54)]*2); rahmen(1.0,1.65,.07,.06); G.box('holz',(0,-.025,.82),(.055,.045,1.6),.01,EN); G.box('holz',(0,-.03,1.12),(.9,.045,.05),.008,EN); [G.box('holz',(0,-.02,z),(.9,.03,.03),.005,EN) for z in(.58,)]
for s in(-1,1): G.box('stein',(s*.58,(IW-.10)/2,.82),(.17,.10+IW,1.82),.02,(.98,.95,.90))
G.box('stein',(0,(IW-.18)/2,1.80),(1.42,.18+IW,.16),.03,(1,.98,.94)); G.box('stein',(0,(IW-.165)/2,-.07),(1.42,.165+IW,.13),.03,(1,.98,.94)); G.pop()
G.g='laden'; einheit(.84,1.36)
for s in(-1,1):
    G.push(T(s*.43,-.06,.68,rz=s*9)); G.box('holz',(s*.21,-.02,0),(.41,.035,1.36),.01,(1,1,1),along=2); [G.box('holz',(s*.21,-.045,q),(.37,.03,.06),.008,(.78,.78,.78)) for q in(-.46,.46)]; G.pop()
G.pop(); G.g='blumen'; G.push(np.diag([1/.84,1,1,1.])); G.box('holz',(0,-.20,-.06),(.80,.19,.17),.02,(.36,.25,.17)); G.leaves((0,-.2,.07),(.42,.14,.11),16,.10,[(.30,.44,.15),(.38,.54,.19)]); G.leaves((0,-.24,.11),(.42,.15,.12),20,.065,[(.88,.18,.15),(.96,.5,.42),(.96,.86,.76)]); G.pop()
G.g='tuer'; G.box('stein',(-.63,-.05,1.3),(.18,.12,2.6),.02,(.98,.95,.90)); G.box('stein',(.63,-.05,1.3),(.18,.12,2.6),.02,(.98,.95,.90)); G.box('stein',(0,-.07,2.56),(1.5,.17,.2),.03,(1,.98,.94)); G.box('holz',(0,-.02,1.05),(1.1,.05,2.1),.01,along=2); [G.box('holz',(sx,-.055,z),(.42,.035,h),.02,(1.2,1.2,1.2)) for sx in(-.27,.27) for z,h in((.55,.72),(1.45,.85))]; G.quad('glasklar',[(-.5,-.02,2.12),(.5,-.02,2.12),(.5,-.02,2.44),(-.5,-.02,2.44)],None,(.25,.33,.36)); G.box('holz',(0,-.03,2.1),(1.1,.07,.07),.01); G.ball('metall',(.07,-.09,1.05),.035,6,(.9,.7,.3)); G.box('stein',(0,-.2,.05),(1.5,.42,.15),.03,(.9,.84,.76))
G.g='auslage'; G.quad('schauglas',[(-.48,-.012,.02),(.48,-.012,.02),(.48,-.012,.98),(-.48,-.012,.98)],None,[(.10,.13,.14)]*2+[(.42,.50,.52)]*2)
for s in(-1,1): G.box('holz',(s*.48,(IW-.1)/2,.5),(.045,.1+IW,1),.008)
for z in(.02,.98): G.box('holz',(0,(IW-.1)/2,z),(1,.1+IW,.045),.008)
for x in(-.16,.16): G.box('holz',(x,-.035,.5),(.022,.06,.96),.005)
G.box('holz',(0,-.035,.76),(.96,.06,.026),.005)
G.g='markise'; n=10
for i in range(n):
    a,b=-.5+i/n,-.5+(i+1)/n; c=(1,1,1) if i%2 else (2.2,2.0,1.8); c=(1,1,1) if i%2 else (1,1,1); 
    if i%2: G.add('stoff',[[(a,-1.35,-.5),(b,-1.35,-.5),(b,-.02,.05),(a,-.02,.05)],[(a,-1.35,-.72),(b,-1.35,-.72),(b,-1.35,-.5),(a,-1.35,-.5)]],None,c)
    else: G.add('stoffhell',[[(a,-1.35,-.5),(b,-1.35,-.5),(b,-.02,.05),(a,-.02,.05)],[(a,-1.35,-.72),(b,-1.35,-.72),(b,-1.35,-.5),(a,-1.35,-.5)]],None,(.95,.91,.82))
G.g='gaube'; w=1.35; h=1.3; st=.75; dp=2.6; WE=(1,1,1); dk=(.50,.36,.26)
G.add('putz',[[(-w/2,0,-.6),(w/2,0,-.6),(w/2,0,h),(-w/2,0,h)]],None,WE); 
G.add('putz',[[(-w/2,dp,-.6),(-w/2,0,-.6),(-w/2,0,h),(-w/2,dp,h)],[(w/2,0,-.6),(w/2,dp,-.6),(w/2,dp,h),(w/2,0,h)]],None,(.86,.86,.86)); G.add('putz',np.array([[(-w/2,0,h),(w/2,0,h),(0,0,h+.62)]]),None,WE)
for x in(-w/2+.07,w/2-.07): G.box('holz',(x,-.02,.45),(.14,.1,1.75),.02,dk)
G.box('holz',(0,-.02,.12),(w,.1,.12),.02,dk); G.box('holz',(0,-.02,h-.05),(w,.1,.12),.02,dk); G.push(T(0,-.03,.2)); G.quad('glas',[(-.33,-.012,.04),(.33,-.012,.04),(.33,-.012,.92),(-.33,-.012,.92)],None,[(.07,.12,.16)]*2+[(.34,.46,.54)]*2); rahmen(.72,.96,.065,.06); G.box('holz',(0,-.03,.48),(.05,.05,.9),.01,EN); G.pop()
G.roof((-w/2-.22,-.25,h-.13),(-w/2-.22,dp,h-.13),(0,dp,h+.68),(0,-.25,h+.68),sag=0,row=.28); G.roof((w/2+.22,dp,h-.13),(w/2+.22,-.25,h-.13),(0,-.25,h+.68),(0,dp,h+.68),sag=0,row=.28)
for s in(-1,1): G.beam((s*(w/2+.22),-.24,h-.16),(0,-.24,h+.65),.13,.05,col=dk)
G.g='schornstein'; G.box('bruchstein',(0,0,.2),(.62,.62,2.6),.03,(.85,.60,.52)); G.box('stein',(0,0,1.52),(.78,.78,.13),.03,(.9,.8,.7)); [G.lathe('ziegel',[(.09,1.56),(.10,1.6),(.075,1.95),(.09,1.97)],(q,0,0),7) for q in(-.14,.14)]
G.g='gotik'      # Einheit 1 x 1, echt etwa 1.6 x 4.6: zwei Lanzetten und Kreis
def gotik_():
    b,h=1.6,4.6; einheit(b,h); R=b/2; hb=R*1.55; zk=h-hb; r=(R*R+hb*hb)/(2*R); a1=math.atan2(hb,r-R); t=np.linspace(0,a1,7); L=[(-R+r-r*math.cos(a),zk+r*math.sin(a)) for a in t]; L=L+[(-x,z) for x,z in L[::-1][1:]]; uv=lambda x,z:(x/b+.5,z/h)
    for a,c in zip(L,L[1:]): G.add('bleiglas',np.array([[(0,-.02,zk),(c[0],-.02,c[1]),(a[0],-.02,a[1])]]),np.array([[uv(0,zk),uv(*c),uv(*a)]]),(1,1,1))
    G.quad('bleiglas',[(-R,-.02,0),(R,-.02,0),(R,-.02,zk),(-R,-.02,zk)],[uv(-R,0),uv(R,0),uv(R,zk),uv(-R,zk)]); W2=(1,1,1); pg=[(-R,0)]+L+[(R,0)]; aus=lambda q,o:(q[0]*(1+o/R),-.08,zk+(q[1]-zk)*(1+o/hb) if q[1]>zk else q[1])
    for a,c in zip(pg,pg[1:]): G.beam(aus(a,.08),aus(c,.08),.20,.20,'stein',W2,.025); G.beam(aus(a,-.07),aus(c,-.07),.08,.10,'stein',(.92,.92,.92),.015)
    G.box('stein',(0,-.05,zk*.5),(.10,.10,zk),.015,W2)
    for s in(-1,1): G.beam((s*R*.95,-.05,zk),(s*R*.5,-.05,zk+hb*.36),.08,.09,'stein',W2,.012); G.beam((s*.02,-.05,zk),(s*R*.5,-.05,zk+hb*.36),.08,.09,'stein',W2,.012)
    q=np.linspace(0,2*np.pi,11); K=[(math.cos(a)*R*.30,zk+hb*.56+math.sin(a)*R*.30) for a in q]; [G.beam((a[0],-.05,a[1]),(c[0],-.05,c[1]),.07,.09,'stein',W2,.012) for a,c in zip(K,K[1:])]
    [G.box('metall',(0,-.03,z),(b*.96,.03,.03),.004,(.35,.34,.38)) for z in np.arange(.7,zk,.75)]; G.box('stein',(0,-.13,-.08),(b*1.3,.30,.18),.03,W2); G.pop()
gotik_()
G.g='laterne'; laterne(0,0)
k=(.60,.47,.37); GRU=[(.30,.46,.26),(.38,.54,.25),(.47,.61,.25),(.58,.69,.28),(.78,.82,.37)]
BAL=[((0,0,8.0),1.75),((1.7,.5,6.6),1.55),((-1.55,.9,6.8),1.5),((.2,-1.8,6.3),1.5),((-.9,-.9,5.1),1.25),((1.3,1.5,5.3),1.2),((-.2,1.9,7.3),1.25)]
def krone(nb,gr,kern):
    for (c,q_) in BAL:
        c=np.array(c,float); G.ball('laub',c-np.array([0,0,.06*q_]),q_*.78,kern,(.33,.50,.30),(1,1,.82)); G.ball('laub',c+np.array([0,0,.16*q_]),q_*.74,kern,(.43,.59,.28),(1,1,.80)); u=G.rng.normal(size=(nb,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u[:,2]=np.where(u[:,2]<-.45,-u[:,2],u[:,2]); p=c+u*q_*np.array([1,1,.84])*G.rng.uniform(.80,1.06,(nb,1)); nn=u+G.rng.normal(0,.38,(nb,3)); nn/=np.linalg.norm(nn,axis=1)[:,None]; a=np.cross(nn,G.rng.normal(size=(nb,3))); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(nn,a); s=gr*G.rng.uniform(.7,1.25,(nb,1))
        P=np.stack([p-a*s,p-b*s*.52+nn*s*.16,p+a*s,p+b*s*.52+nn*s*.16],1); h=np.clip((p[:,2]-4.2)/5.2,0,1)*.75+np.clip(u[:,2],0,1)*.30; i_=np.clip((h*4.4+G.rng.normal(0,.55,nb)).astype(int),0,4); C=np.array(GRU)[i_]*G.rng.uniform(.92,1.08,(nb,1)); G.add('laub',P,np.zeros((nb,4,2)),np.repeat(C[:,None],4,1))
G.g='baum'; G.tube('holz',[(0,0,-.2),(.02,0,.25),(.06,0,1.7),(-.06,.05,3.6),(0,0,5.4)],[.52,.34,.26,.22,.12],8,k)
for i in range(5): a=i*1.3; G.tube('holz',[(0,0,2.7+.35*i),(math.cos(a)*.9,math.sin(a)*.9,4.2+.3*i),(math.cos(a)*1.7,math.sin(a)*1.7,5.2+.35*i)],[.14,.09,.04],5,k)
krone(88,.44,10)

dk=(.56,.42,.31); W1=(1,1,1)
G.g='schnitz'; G.add('schnitz',[[(-.5,-1,-.5),(.5,-1,-.5),(.5,-1,.5),(-.5,-1,.5)]],[[(0,1),(1,1),(1,.5),(0,.5)]],W1); G.add('schnitz',[[(-.5,0,.5),(-.5,-1,.5),(.5,-1,.5),(.5,0,.5)],[(-.5,0,-.5),(.5,0,-.5),(.5,-1,-.5),(-.5,-1,-.5)]],None,(.8,.8,.8))
G.g='rosette'   # Fächerrosette, Einheit 1 breit x .5 hoch, unten Mitte im Ursprung
n=9
for i in range(n):
    a,b=math.pi*i/n,math.pi*(i+1)/n; mi=(a+b)/2; p=lambda q,r,y:(-math.cos(q)*r,y,math.sin(q)*r); c1=(1,.93,.80) if i%2 else (.62,.25,.18)
    G.add('stoff',np.array([[p(0,0,-.10),p(a,.46,-.045),p(mi,.48,-.085)],[p(0,0,-.10),p(mi,.48,-.085),p(b,.46,-.045)]])[:,[0,2,1]],None,c1)
G.lathe('stoff',[(.001,.12),(.07,.115),(.09,.06)],n=10,col=(.90,.70,.28)) if 0 else None
G.push(T(0,0,0,rx=90)); G.lathe('stoff',[(.09,.04),(.075,.12),(.001,.13)],n=10,col=(.90,.70,.30)); G.pop()
G.g='erker'     # ein Geschoss, 1 hoch skaliert auf 2.7; Breite 1 = 2.3 m; Tiefe .75 m
einheit(2.3,2.7); w,h,d=2.3,2.7,.75; sch=.35; Q=[(-w/2,0),(-w/2+sch,-d),(w/2-sch,-d),(w/2,0)]
for (ax,ay),(bx,by) in zip(Q,Q[1:]):
    G.add('putz',[[(ax,ay,0),(bx,by,0),(bx,by,h),(ax,ay,h)]],None,W1); L=math.hypot(bx-ax,by-ay); an=math.degrees(math.atan2(by-ay,bx-ax)); G.push(T(ax,ay,0,rz=an))
    for z in(.10,.86,2.36,2.6): G.box('holz',(L/2,-.03,z),(L+.04,.12,.16),.02,dk)
    m_=3 if L>1 else 1
    for i in range(m_+1): G.box('holz',(L*i/m_,-.03,h/2),(.13,.12,h),.02,dk)
    for i in range(m_):
        x=L*(i+.5)/m_; b=L/m_-.16; G.quad('glas',[(x-b/2,-.02,.95),(x+b/2,-.02,.95),(x+b/2,-.02,2.28),(x-b/2,-.02,2.28)],None,[(.07,.12,.16)]*2+[(.34,.46,.54)]*2); G.box('holz',(x,-.045,1.62),(.045,.05,1.33),.008,EN); G.box('holz',(x,-.045,1.85),(b,.05,.045),.008,EN)
        for s in(-1,1): G.box('holz',(x+s*(b/2-.025),-.045,1.62),(.055,.06,1.33),.008,EN)
    G.pop()
G.pop()
G.g='erkerfuss'; einheit(2.3,1)
for i in range(4):
    a=1-i*.24; b=a-.24; q=lambda f,z:[(-1.15*max(f,.3),0,z),((-1.15+.35)*f,-.75*f,z),((1.15-.35)*f,-.75*f,z),(1.15*max(f,.3),0,z)]; A,B=q(b,-.62+.155*(3-i)),q(a,-.62+.155*(4-i))
    G.add('stein',[[A[j],A[j+1],B[j+1],B[j]] for j in range(3)],None,(.98,.93,.86))
G.pop()
G.g='erkerdach'; einheit(2.3,1); e=.22; P=[(-1.15-e,.1,0),(-.80-e,-.75-e,0),(.80+e,-.75-e,0),(1.15+e,.1,0)]; S_=(0,.15,1.55)
G.add('schiefer',np.array([[P[i],P[i+1],S_] for i in range(3)]),None,(.85,.95,.92)); G.add('holz',[[P[3],P[2],P[1],P[0]]],None,(.4,.3,.22)); G.tube('metall',[(0,.15,1.5),(0,.15,2.1)],.03,5,(.8,.62,.25)); G.ball('metall',(0,.15,1.75),.08,8,(.9,.7,.3)); G.pop()
G.g='zwerch'    # großes Zwerchhaus 3.2 m breit
w,h,dp=3.2,2.3,4.2; to=h+1.95
G.add('putz',[[(-w/2,0,-.9),(w/2,0,-.9),(w/2,0,h),(-w/2,0,h)],[(-w/2,dp,-.9),(-w/2,0,-.9),(-w/2,0,h),(-w/2,dp,h)],[(w/2,0,-.9),(w/2,dp,-.9),(w/2,dp,h),(w/2,0,h)]],None,W1); G.add('putz',np.array([[(-w/2,0,h),(w/2,0,h),(0,0,to)]]),None,W1)
for z in(-.05,.62,h-.08): G.box('holz',(0,-.03,z),(w,.12,.17),.02,dk)
for x in(-1.5,-.95,0,.95,1.5): G.box('holz',(x,-.03,h/2),(.15,.12,h),.02,dk)
G.box('holz',(0,-.03,h+.9),(1.8,.12,.15),.02,dk); G.box('holz',(0,-.03,h+.95),(.15,.12,1.8),.02,dk)
for x in(-.475,.475): G.push(T(x,-.03,.72)); G.quad('glas',[(-.34,-.012,.03),(.34,-.012,.03),(.34,-.012,1.35),(-.34,-.012,1.35)],None,[(.07,.12,.16)]*2+[(.34,.46,.54)]*2); rahmen(.74,1.38,.065,.06); G.box('holz',(0,-.03,.69),(.05,.05,1.3),.01,EN); G.box('holz',(0,-.03,.9),(.66,.05,.045),.01,EN); G.pop()
for s in(-1,1): G.beam((s*1.42,-.03,.68),(s*1.0,-.03,h-.2),.13,.10,col=dk); G.beam((s*(w/2+.28),-.28,h-.2),(0,-.28,to+.06),.17,.06,col=dk)
G.roof((-w/2-.28,-.3,h-.17),(-w/2-.28,dp,h-.17),(0,dp,to+.1),(0,-.3,to+.1),sag=0,row=.3); G.roof((w/2+.28,dp,h-.17),(w/2+.28,-.3,h-.17),(0,-.3,to+.1),(0,dp,to+.1),sag=0,row=.3)
G.g='ausleger'; ei=(.24,.23,.27); G.tube('metall',[(0,0,.45),(0,-1.05,.45)],.018,5,ei); G.tube('metall',[(0,0,0),(0,-.25,.10),(0,-.55,.40)],.014,5,ei); w=np.linspace(0,1.6*np.pi,10); G.tube('metall',np.c_[0*w,-.30-.12*np.cos(w)*(1-w/8),.62+.12*np.sin(w)*(1-w/8)],.012,4,ei)
[G.tube('metall',[(0,-.62-q,.45),(0,-.62-q,.33)],.008,4,ei) for q in(0,.30)]; G.push(T(0,-.77,.02,rz=90)); G.box('stoff',(0,0,0),(.52,.045,.58),.03,W1); G.push(T(0,-.03,0,rx=90)); G.lathe('metall',[(.17,0),(.17,.015),(.001,.02)],n=12,col=(.92,.72,.30)); G.pop(); G.push(T(0,.03,0,rx=-90)); G.lathe('metall',[(.17,0),(.17,.015),(.001,.02)],n=12,col=(.92,.72,.30)); G.pop(); G.pop()
G.g='wandlampe'; la_=stadt.laterne; G.tube('metall',[(0,0,.2),(0,-.3,.42),(0,-.62,.40)],.022,6,ei); G.push(T(0,-.62,-.9,s=.8)); la_(0,0,0,True) if 0 else None; G.pop(); G.lathe('licht',[(.09,0),(.15,.30)],c=(0,-.62,-.02),n=4,rot=45,col=(1,.8,.48)); G.lathe('metall',[(.21,.28),(.17,.34),(.05,.46),(.01,.5)],c=(0,-.62,0),n=4,rot=45,col=ei)
G.g='efeu'      # Fläche 1x1, unten Mitte; Skalierung ca. 3 x 5 m
r2=np.random.default_rng(9)
for i in range(330):
    z=r2.beta(1.1,1.5); x=(r2.normal(0,.20)*(1.1-.35*z)+.10*math.sin(z*7)); 
    if abs(x)>.5: continue
    s=r2.uniform(.028,.05); c=np.array([(.24,.40,.14),(.32,.48,.18),(.42,.52,.20),(.52,.30,.16)][int(r2.choice(4,p=[.35,.35,.2,.1]))])*r2.uniform(.8,1.1); y=-r2.uniform(.04,.16); a=r2.uniform(0,3)
    G.add('blatt',[[(x-s*math.cos(a),y,z-s*.6*math.sin(a)),(x+s*.5*math.sin(a),y-.05,z-s*.6*math.cos(a)),(x+s*math.cos(a),y,z+s*.6*math.sin(a)),(x-s*.5*math.sin(a),y+.02,z+s*.6*math.cos(a))]],np.zeros((1,4,2)),c)
G.g='bank'; f_=G.kram('bank'); f_.__enter__(); [G.box('holz',(0,-.2+.14*i,.45),(1.8,.12,.05),.015,(.40,.52,.36)) for i in range(3)]; [G.box('holz',(0,.18+.04*i,.62+.15*i),(1.8,.045,.12),.015,(.40,.52,.36)) for i in range(2)]; f_.__exit__(); f_=G.kram('eisen'); f_.__enter__(); [G.tube('metall',[(s*.75,-.22,0),(s*.75,-.2,.44),(s*.75,.14,.44),(s*.75,.26,.86)],.028,5,(.13,.15,.14)) for s in(-1,1)]; f_.__exit__()
G.g='kuebel'; f_=G.kram('sandstein',mal=2); f_.__enter__(); G.lathe('stein',[(.20,0),(.27,.08),(.31,.42),(.35,.46),(.35,.52),(.28,.52),(.27,.46),(.01,.46)],n=10,col=(.95,.88,.80)); f_.__exit__(); G.ball('blatt',(0,0,.80),.30,8,(.26,.38,.13)); G.leaves((0,0,.82),.36,70,.09,[(.40,.55,.20),(.50,.62,.24)]); G.leaves((0,0,.86),.38,16,.06,[(.92,.45,.40),(.96,.86,.70)])
G.g='fass'; stadt.fass(0,0); G.g='kisten'; stadt.kiste(0,0,0,8,[(.80,.20,.14),(.72,.30,.14)]); stadt.kiste(.05,.02,.32,-6,[(.46,.60,.22)]); stadt.kiste(.72,.05,0,-12,[(.64,.50,.32)])
G.g='rad'; stadt.rad(0,0,0); G.g='karren'; stadt.karren(0,0,0); G.g='tisch'; stadt.tisch(0,0,0); G.g='saeule'; stadt.saeule(0,0); G.g='stand'; stadt.stand(0,0,0,(.76,.24,.18),[[(.80,.16,.12)],[(.90,.52,.14)],[(.44,.58,.20)],[(.62,.48,.30)]])
G.g='stand2'; stadt.stand(0,0,0,(.24,.42,.50),[[(.92,.80,.30)],[(.46,.16,.34)],[(.80,.16,.12)],[(.50,.62,.24)]])
G.g='portal'    # Sandsteinportal rundbogig, 2.2 x 3.6 m
t=np.linspace(0,math.pi,11); R_=.75; A=[(-R_*math.cos(a),2.05+R_*math.sin(a)) for a in t]; pg=[(-R_,0)]+A+[(R_,0)]
G.add('holz',[[(-R_,-.02,0),(R_,-.02,0),(R_,-.02,2.05),(-R_,-.02,2.05)]],None,W1); G.add('glasklar',np.array([[(0,-.02,2.05),(b[0],-.02,b[1]),(a[0],-.02,a[1])] for a,b in zip(A,A[1:])])[:,::-1],None,(.18,.24,.28))
for a,b in zip(pg,pg[1:]): G.beam((a[0]*1.16,-.10,a[1]+(.1 if a[1]>2 else 0)),(b[0]*1.16,-.10,b[1]+(.1 if b[1]>2 else 0)),.24,.22,'stein',(.98,.92,.85),.02)
for s in(-1,1): G.box('stein',(s*1.12,-.08,1.55),(.24,.20,3.1),.03,(1,.96,.9)); G.box('stein',(s*1.12,-.10,.2),(.34,.28,.4),.03,(1,.96,.9)); [G.box('holz',(s*.36,-.05,z),(.5,.05,h_),.03,(1.15,1.15,1.15)) for z,h_ in((.5,.7),(1.4,.95))]
G.box('stein',(0,-.13,3.2),(2.75,.34,.22),.04,(1,.97,.92)); G.box('stein',(0,-.10,3.45),(1.0,.22,.34),.04,(1,.94,.88)); G.box('holz',(0,-.05,2.05),(1.5,.08,.10),.01)
G.g='tafel'; G.box('stein',(0,-.03,0),(.62,.06,.42),.015,(1,.99,.96)); [G.box('metall',(0,-.062,q),(.44-.1*(i%2),.006,.028),.002,(.2,.2,.2)) for i,q in enumerate((.11,.03,-.05,-.13))]

# ---- Denkmäler
def figur(z,s,c,umhang=True,arm=1):
    G.push(T(0,0,z,s=s)); G.lathe('bronze',[(.30,0),(.27,.25),(.22,.7),(.21,1.0),(.27,1.25),(.25,1.42),(.10,1.52),(.07,1.58)],n=12,col=c); G.ball('bronze',(0,-.01,1.70),.135,9,c); G.ball('bronze',(0,.02,1.76),.135,8,tuple(q*.85 for q in c))
    if umhang: G.lathe('bronze',[(.40,.05),(.36,.5),(.31,1.0),(.29,1.4),(.12,1.5)],c=(0,.10,0),n=9,col=tuple(q*.9 for q in c))
    G.tube('bronze',[(-.26,0,1.38),(-.36,-.10,1.08),(-.22,-.30,.98)],[.075,.065,.05],7,c); G.tube('bronze',[(.26,0,1.38),(.40,-.12,1.12),(.36,-.42,1.16)] if arm else [(.26,0,1.38),(.34,-.05,1.05),(.30,-.12,.80)],[.075,.065,.05],7,c); G.box('bronze',(.36,-.46,1.17),(.07,.20,.07),.02,c) if arm else None; G.pop()
G.g='denkmal'; gs=(.80,.66,.58)   # Wilhelm IV.
[G.box('stein',(0,0,.12+.22*i),(3.2-.6*i,3.2-.6*i,.24),.03,gs) for i in range(3)]; G.box('stein',(0,0,1.75),(1.35,1.35,2.2),.04,(.72,.60,.54)); G.box('stein',(0,0,.85),(1.6,1.6,.3),.05,gs); G.box('stein',(0,0,2.9),(1.65,1.65,.22),.05,gs); G.box('metall',(0,-.69,1.85),(.9,.03,.75),.02,(.75,.6,.3)); figur(3.0,1.45,(.42,.52,.42))
for i in range(4):
    for s in(0,1): a=i*90; G.push(T(0,0,0,rz=a)); G.lathe('stein',[(.14,0),(.12,.7),(.16,.75),(.02,.9)],c=(2.1,2.1,0),n=8,col=gs) if s==0 else G.tube('metall',[(2.1,-2.1,.72),(2.1,-1,.5),(2.1,0,.44),(2.1,1,.5),(2.1,2.1,.72)],.03,5,(.13,.14,.14)); G.pop()
G.g='denkmal2'; [G.box('stein',(0,0,.12+.2*i),(2.6-.6*i,2.6-.6*i,.22),.03,(.70,.46,.40)) for i in range(2)]; G.box('stein',(0,0,1.45),(1.1,1.1,2.1),.04,(.66,.42,.37)); G.box('stein',(0,0,2.55),(1.35,1.35,.2),.04,(.70,.46,.40)); figur(2.65,1.3,(.40,.58,.48),False)
G.g='hirte'; G.lathe('stein',[(1.45,0),(1.45,.12),(1.2,.18),(1.25,.62),(1.38,.72),(1.38,.82),(1.12,.82),(1.12,.6),(.01,.6)],n=8,rot=22.5,col=(.88,.80,.70)); G.lathe('wasser',[(1.12,.70),(.01,.70)],n=8,rot=22.5,col=(.2,.36,.38)); G.lathe('stein',[(.42,.6),(.34,.8),(.30,1.7),(.44,1.85),(.44,1.98),(.01,1.98)],n=8,rot=22.5,col=(.88,.80,.70)); figur(1.98,.80,(.36,.42,.33),False,0)
G.push(T(.42,-.05,1.98,s=.5)); G.ball('bronze',(0,0,.45),.3,8,(.36,.42,.33)); G.ball('bronze',(0,-.34,.62),.16,7,(.36,.42,.33)); [G.tube('bronze',[(x,y,0),(x,y,.35)],.05,5,(.36,.42,.33)) for x in(-.13,.13) for y in(-.16,.18)]; G.pop()

def fern(n,quads):
    G.g=n+'_fern'
    for mat,x0,x1,z0,z1,y,c in quads: G.quad(mat,[(x0,-y,z0),(x1,-y,z0),(x1,-y,z1),(x0,-y,z1)],None,c)
gl=[(.07,.12,.16)]*2+[(.34,.46,.54)]*2
fern('fenster',[('glas',-.42,.42,.04,.96,.012,gl)]+[('holz',s*.455-.045,s*.455+.045,0,1,.07,EN) for s in(-1,1)]+[('holz',-.5,.5,z,z+.055,.07,EN) for z in(0,.945)]+[('holz',-.035,.035,.05,.95,.05,EN)])
fern('fensterstein',[('glas',-.45,.45,.03,.97,.012,gl),('holz',-.03,.03,.03,.97,.05,EN),('holz',-.45,.45,.66,.70,.05,EN)]+[('stein',s*.58-.09,s*.58+.09,-.05,1.05,.09,(.98,.95,.90)) for s in(-1,1)]+[('stein',-.7,.7,z,z+.09,.15,(1,.98,.94)) for z in(-.09,1.04)])
fern('tuer',[('holz',-.55,.55,0,2.1,.03,(1,1,1)),('glasklar',-.5,.5,2.12,2.44,.02,(.25,.33,.36)),('stein',-.75,.75,2.46,2.66,.12,(1,.98,.94))]+[('stein',s*.63-.09,s*.63+.09,0,2.5,.1,(.98,.95,.90)) for s in(-1,1)])
fern('auslage',[('schauglas',-.48,.48,.02,.98,.012,[(.10,.13,.14)]*2+[(.42,.50,.52)]*2)]+[('holz',x-.02,x+.02,0,1,.06,(1,1,1)) for x in(-.48,-.16,.16,.48)]+[('holz',-.5,.5,z,z+.04,.07,(1,1,1)) for z in(0,.96)])
# Gaube und Zwerchhaus fern: gleicher Umriss aus wenigen Flächen
G.g='gaube_fern'; w,h,dp=1.35,1.3,2.6; dk=(.50,.36,.26); G.add('putz',[[(-w/2,0,-.6),(w/2,0,-.6),(w/2,0,h),(-w/2,0,h)]],None,(1,1,1)); G.add('putz',np.array([[(-w/2,0,h),(w/2,0,h),(0,0,h+.62)]]),None,(1,1,1))
G.add('putz',[[(-w/2,dp,-.6),(-w/2,0,-.6),(-w/2,0,h),(-w/2,dp,h)],[(w/2,0,-.6),(w/2,dp,-.6),(w/2,dp,h),(w/2,0,h)]],None,(.86,.86,.86)); G.quad('glas',[(-.33,-.03,.24),(.33,-.03,.24),(.33,-.03,1.12),(-.33,-.03,1.12)],None,gl)
[G.quad('holz',[(x-b,-y,z0),(x+b,-y,z0),(x+b,-y,z1),(x-b,-y,z1)],None,c) for x,b,z0,z1,y,c in((-.36,.045,.2,1.16,.06,EN),(.36,.045,.2,1.16,.06,EN),(0,.025,.24,1.12,.05,EN),(0,.36,1.1,1.18,.06,EN),(0,.36,.16,.25,.06,EN),(-w/2+.07,.07,-.4,h,.07,dk),(w/2-.07,.07,-.4,h,.07,dk),(0,w/2,h-.11,h+.01,.07,dk))]
G.add('ziegel',[[(-w/2-.22,-.25,h-.13),(0,-.25,h+.68),(0,dp,h+.68),(-w/2-.22,dp,h-.13)][::-1],[(w/2+.22,-.25,h-.13),(w/2+.22,dp,h-.13),(0,dp,h+.68),(0,-.25,h+.68)]],np.array([[(0,.3),(1,.3),(1,0),(0,0)]]*2)*1.4,(1,1,1))
for n,mt in(('balken','holz'),('stein','stein')):
    G.g=n+'_fern'; G.add(mt,[[(-.5,-1,-.5),(.5,-1,-.5),(.5,-1,.5),(-.5,-1,.5)]],None,(1,1,1) if mt=='holz' else (1,1,1)); G.add(mt,[[(-.5,0,.5),(-.5,-1,.5),(.5,-1,.5),(.5,0,.5)],[(-.5,0,-.5),(.5,0,-.5),(.5,-1,-.5),(-.5,-1,-.5)]],None,(.85,.85,.85))
G.g='schnitz_fern'; G.add('schnitz',[[(-.5,-1,-.5),(.5,-1,-.5),(.5,-1,.5),(-.5,-1,.5)]],[[(0,1),(1,1),(1,.5),(0,.5)]],(1,1,1))
G.g='baum_fern'; G.tube('holz',[(0,0,0),(-.05,.05,3.6),(0,0,5.3)],[.34,.2,.12],5,k); krone(12,.80,6)
exec(open('deko.py').read()); exec(open('grossmod.py').read())
exec(open('wallmod.py').read())
O=build(G); print({o.name:len(o.data.polygons) for o in O}); export('stadt_module.glb')
# --- Marktplatz
bpy.ops.wm.read_factory_settings(use_empty=True); geo.STEIN=[.88,.95,.82]; geo.MATS.clear(); G.d.clear(); sk=1.12
haus0=stadt.haus; stadt.BAENKE=(); stadt.boden=lambda:None; stadt.johannis=lambda *a:None; stadt.haus=lambda *a,**k:None; stadt.gehweg=lambda *a:None
br=stadt.brunnen; stadt.brunnen=lambda x,y:None; la=stadt.laterne; ti=stadt.tisch; ba=stadt.baum; ra=stadt.rad; gu=stadt.gully; sae=stadt.saeule
inrat=[False]; stadt.laterne=lambda x,y,z=0,arm=False: la(x,y,z,arm) if arm else None; stadt.tisch=lambda *a:None; stadt.baum=lambda *a:None; stadt.rad=lambda x,y,r: ra(x,y,r) if y>-5 else None; stadt.gully=lambda *a:None
# Rathaus skaliert, Rest unskaliert um den Brunnen
bx=stadt.Geo.box; alles0=stadt.alles; rat=stadt.rathaus
rat(); 
RF={'sandstein':(.80,.72,.92),'bruchstein':(.98,.99,1.0),'stein':(.77,.66,.88)}   # dunkelroter Sandstein nur am Rathaus, Kalkstein kühler. Kein Wert über 1: Abgeschnittene Farben ändern unten an der Wand ihr Verhältnis, und der Wandshader zieht dann die Steine lang
for kk in list(G.d):
    f_=next((np.array(v) for k_,v in RF.items() if k_ in kk),np.ones(3))
    for n in(3,4): G.d[kk][n]=[((X-[-2,0,0])*[sk,sk,sk]+[-2,0,0],u,np.asarray(c)*f_) for X,u,c in G.d[kk][n]]
stadt.rathaus=lambda:None; br(-2,-14.5*sk); alles0()
O=build(G)
K=Geo(); K.g='kollision'
def kb(x0,x1,y0,y1,z0,z1): K.box('neutral',((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0),abs(y1-y0),z1-z0),.001)
K.push(T(-2+2*sk,0,0,s=sk))
[kb(*q) for q in((-20,-4,0,14,0,22),(-4,7.9,0,.35,0,22),(10.1,16,0,.35,0,22),(7.9,10.1,0,.35,6.0,22),(7.9,10.1,0,.35,0,2.28),(15.65,16,0,14,0,22),(-4,16,13.65,14,0,22),(-4,16,0,14,12,22))]; kb(-15.5,12.5,-3.2,0,0,2.25); kb(-6.4,12.5,-3.4,-3.0,2.25,3.3); kb(-15.5,-13,-3.4,-3.0,2.25,3.3); kb(-13,-6.4,-3.4,-2.8,2.2,3.2)
for x in(-12.95,-9.45,-6.45): kb(x-.26,x+.26,-3.77,-3.0,0,6.9)
# Laube: Pfeiler zwischen den Bögen und Seitenwände, der Durchgang auf der Rampe bleibt frei
for a,b in((-13,-12.55),(-9.75,-9.15),(-8,-7.85),(-6.75,-6.4)): kb(a,b,-3.4,-2.8,2.2,6.9)
for x0,x1,yy in((-13,-12.5,((-.7,0),(-3.3,-2.5))),(-6.9,-6.4,((-.8,0),(-3.3,-2.6)))): [kb(x0,x1,a,b,2.2,6.9) for a,b in yy]
for sg,x0 in((1,12.5),(-1,-15.5)):
    a,b=x0,x0+sg*4.68; f=[(a,-3.2,2.25),(b,-3.2,0),(b,0,0),(a,0,2.25)]; K.add('neutral',[f if sg>0 else f[::-1]]); kb(min(a,b),max(a,b),-3.25,-2.85,0,1.6); kb(min(b,b+sg*.9),max(b,b+sg*.9),-3.45,-2.6,0,2.2)
K.pop(); K.push(T(-2,-14.5*sk,0)); kk=1/math.cos(22.5*D2); K.lathe('neutral',[(4.35*kk,0),(3.05*kk,.99),(2.70*kk,.99),(2.70*kk,2.0),(.5,2.0),(.5,7)],n=8,rot=22.5)
K.pop()
for x,y,r in((-17.5,-22.5,.8),(15.6,-11.9,.35),(16.2,-12.5,.35),(2.9,-19.6,.12)): K.lathe('neutral',[(r,0),(r,3)],(x,y,0),10)
for x,y,rz,w,d in((13,-14.5,-60,2.9,1.5),(14.2,-20.6,-85,2.9,1.5),(8.2,-22.5,24,2,1.4)): K.push(T(x,y,0,rz=rz)); kb(-w/2,w/2,-d/2,d/2,0,1.0); K.pop()
q=build(K)[0]; q.name='kollision-colonly'; q.data.materials.clear()
while q.data.color_attributes: q.data.color_attributes.remove(q.data.color_attributes[0])
O=[]
export('stadt_markt.glb'); print('markt',sum(len(o.data.polygons) for o in O))
