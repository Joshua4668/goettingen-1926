# Bauen: python3 passanten.py -> figuren/passanten.glb
import os
# Passanten der 20er Jahre: je Figur ein Netz; UV.x = Körperteil (0 Rumpf, 1/2 Beine, 3/4 Arme, 5 Rock), 1-UV.y = einfärbbar
import bpy,math,numpy as np; from geo import *
from ausgabe import export
bpy.ops.wm.read_factory_settings(use_empty=True); G=Geo(); FERT=set()
def teil(nr,farbe=0):
    for kk,v in G.d.items():
        if kk[0]!=G.g: continue
        for n in(3,4):
            for i,(X,u,c) in enumerate(v[n]):
                if (kk,n,i) in FERT: continue
                FERT.add((kk,n,i)); U=np.empty_like(np.broadcast_to(u,(len(X),n,2))).copy(); U[...,0]=(nr+.5)/8; U[...,1]=.98 if farbe else .02; v[n][i]=(X,U,c)
L=lambda pr,n=14,col=(1,1,1),c=(0,0,0),sq=(1,1):G.lathe('stoff',pr,c,n,col,sq=sq)
B=lambda c,r,col,n=10,sq=(1,1,1):G.ball('stoff',c,r,n,col,sq)
R=lambda p,r,col,n=9:G.tube('stoff',p,r,n,col)
K=lambda c,s,col,b=.01:G.box('stoff',c,s,b,col)
W=(1,1,1); HAUT=(.94,.74,.60); HE=(.95,.92,.84); SW=(.24,.22,.25); BR=(.34,.23,.17); STROH=(.88,.74,.46)
def hut(typ,z,col):
    if typ=='fedora': L([(.205,z+.02),(.215,z+.035),(.20,z+.05),(.128,z+.055),(.125,z+.15),(.10,z+.185),(.03,z+.165),(.001,z+.165)],16,col,sq=(1,1.1)); L([(.131,z+.055),(.131,z+.09)],16,SW,sq=(1,1.1))
    if typ=='muetze': L([(.128,z+.0),(.155,z+.045),(.15,z+.075),(.09,z+.10),(.001,z+.105)],14,col,sq=(1,1.1)); G.push(T(0,-.125,z+.02,rx=12)); K((0,-.03,0),(.17,.11,.018),col); G.pop()
    if typ=='couleur': L([(.125,z+.0),(.13,z+.04),(.145,z+.075),(.13,z+.095),(.001,z+.10)],16,col,sq=(1,1.1)); L([(.128,z+.0),(.133,z+.03)],16,(.95,.92,.84),sq=(1,1.1)); G.push(T(0,-.125,z+.01,rx=16)); K((0,-.03,0),(.16,.09,.014),SW); G.pop()
    if typ=='glocke': L([(.168,z-.08),(.158,z-.05),(.142,z+.0),(.135,z+.07),(.10,z+.125),(.001,z+.14)],16,col,sq=(1,1.08)); L([(.150,z-.035),(.146,z-.0)],16,(.95,.90,.78),sq=(1,1.08)); B((.13,-.05,z-.01),.035,(.90,.50,.42),7,(.5,1,1))
    if typ=='tuch': L([(.105,z-.20),(.137,z-.13),(.145,z-.02),(.125,z+.07),(.07,z+.105),(.001,z+.11)],14,col,(0,.02,0),(1,1.05)); K((0,-.07,z-.23),(.09,.05,.06),col,.02)
    if typ=='melone': L([(.185,z+.03),(.195,z+.045),(.128,z+.045),(.13,z+.12),(.09,z+.165),(.001,z+.175)],16,col,sq=(1,1.1))
    if typ=='stroh': L([(.21,z+.025),(.21,z+.045),(.128,z+.045),(.128,z+.115),(.001,z+.118)],16,STROH,sq=(1,1.08)); L([(.131,z+.045),(.131,z+.08)],16,(.62,.20,.18),sq=(1,1.08))
def mensch(name,s=1.,haar=BR,h=('fedora',SW),jacke=W,hose=(.42,.38,.36),hemd=HE,rock=None,mantel=0,schuerze=None,bart=None,korb=False,stock=False,buch=False,zopf=False,kurz=False,krawatte=(.55,.16,.14),bauch=1.0,faerb=1):
    G.g=name; G.push(np.diag([s,s,s,1.]))
    # Kopf
    z=1.56; L([(.055,z-.04),(.05,z+.06)],10,HAUT); B((0,-.012,z+.135),.120,HAUT,14,(.92,.98,1.12)); B((0,.030,z+.150),.125,haar,12,(.96,.92,1.0)); B((0,-.137,z+.120),.024,(.96,.66,.54),8,(.85,1,.9))
    for q in(-1,1): B((q*.042,-.114,z+.160),.017,(.16,.12,.12),8,(.8,.5,1.25)); B((q*.112,-.005,z+.13),.028,HAUT,8,(.5,1,1.3)); K((q*.044,-.122,z+.195),(.05,.014,.012),haar,.004); B((q*.07,-.103,z+.095),.026,(.95,.62,.52),7,(1,.4,.8))
    R([(-.032,-.120,z+.078),(0,-.127,z+.070),(.032,-.120,z+.078)],.006,(.66,.30,.26),5)
    if bart: L([(.06,z-.03),(.10,z+.03),(.118,z+.10)],12,bart,(0,-.018,0),(1,1.05)); [R([(0,-.135,z+.098),(q*.05,-.128,z+.088)],[.018,.008],bart,6) for q in(-1,1)]
    if zopf: [R([(q*.10,.05,z+.10),(q*.145,.05,z+.0),(q*.14,.02,z-.12)],[.032,.028,.012],haar,7) or B((q*.142,.03,z-.09),.026,(.80,.26,.22),6) for q in(-1,1)]
    if rock and not zopf: B((0,.09,z+.09),.085,haar,9)
    if h[0]: teil(0); hut(h[0],z+.225,h[1]); teil(0,1 if h[0] in('glocke',) else 0)
    teil(0)
    # Rumpf
    if rock:
        zu=rock[0]; L([(.155,.93),(.150,1.02),(.168,1.16),(.182,1.32),(.170,1.44),(.12,1.50),(.06,1.53)],14,jacke,sq=(1,.74)); teil(0,faerb); n=18; pr=[(.158,1.0),(.20,.85),(.24,zu+.18),(.262,zu)]; L(pr,n,rock[1],sq=(1,.80)); L([(.262,zu),(.20,zu+.06)],n,tuple(np.array(rock[1])*.7),sq=(1,.80)); teil(5,rock[2]); K((0,0,.985),(.32,.24,.05),tuple(np.array(jacke)*.6),.02); L([(.075,1.505),(.105,1.46),(.13,1.40)],12,hemd,(0,-.03,0),(1,.8)); teil(0)
        if schuerze: G.add('stoff',[[(-.13,-.150,1.0),(.13,-.150,1.0),(.17,-.222,zu+.10),(-.17,-.222,zu+.10)]],None,schuerze); teil(5); K((0,.13,1.0),(.14,.05,.10),schuerze,.02); G.add('stoff',[[(-.09,-.140,1.36),(.09,-.140,1.36),(.13,-.142,1.0),(-.13,-.142,1.0)]],None,schuerze); teil(0)
    else:
        L([(.01,.84),(.15*bauch,.86),(.178*bauch,.94),(.172*bauch,1.02)],14,hose,sq=(1,.76)); teil(0); zu=mantel or .86; L([(.205 if mantel else .185*bauch,zu),(.182*bauch,1.0),(.176*bauch,1.12),(.198,1.32),(.188,1.42),(.13,1.49),(.07,1.52)],16,jacke,sq=(1,.74)); teil(5 if mantel else 0,faerb) if mantel else teil(0,faerb)
        G.add('stoff',[[(-.055,-.128,1.50),(0,-.150*bauch,1.24),(0,-.150*bauch,1.24),(.055,-.128,1.50)]],None,hemd); R([(0,-.135,1.47),(0,-.152*bauch,1.28)],[.014,.018],krawatte,6); [B((0,-.150*bauch,zz),.012,(.86,.70,.36),6) for zz in(1.06,1.15)]; [G.add('stoff',[[(q*.02,-.152*bauch,1.24),(q*.075,-.136,1.36),(q*.115,-.112,1.44),(q*.05,-.128,1.50)][::q]],None,tuple(np.array(jacke)*.78)) for q in(-1,1)]; teil(0)
        if schuerze: G.add('stoff',[[(-.13,-.158,1.30),(.13,-.158,1.30),(.17,-.165,.60),(-.17,-.165,.60)]],None,schuerze); teil(0)
    # Arme
    for q,nr in((1,3),(-1,4)):
        fest=(korb and q==1) or (buch and q==1); nr=0 if fest else nr; sx=q*.205
        if fest: P=[(sx,0,1.42),(sx+q*.03,.01,1.17),(sx-q*.02,-.20,1.10)]
        else: P=[(sx,0,1.42),(sx+q*.025,0,1.16),(sx+q*.02,-.05,.93)]
        B(P[0],.082,jacke,10); R(P,[.068,.062,.050],jacke,10); teil(nr,faerb); e=P[2]; R([e,tuple(np.array(e)+((0,-.02,-.04) if not fest else (-q*.02,-.03,0)))],[.046,.040],hemd,8); B(np.array(e)+((0,-.03,-.085) if not fest else (-q*.04,-.07,.0)),.052,HAUT,9,(.75,1,1.2) if not fest else (1,1.2,.8)); teil(nr)
        if stock and q==-1: R([(sx-.02,-.09,.86),(sx-.02,-.12,.03)],.013,BR,6); teil(nr)
        if korb and q==1: c=np.array([.27,-.08,.92]); G.lathe('holz',[(.12,0),(.165,.13),(.15,.13),(.10,.02)],tuple(c),12,(.80,.62,.38),sq=(1,.8)); a=np.linspace(0,np.pi,9); G.tube('holz',np.c_[c[0]+0*a,c[1]+np.cos(a)*.13,c[2]+.13+np.sin(a)*.14],.012,5,(.68,.50,.30)); [B(c+(np.cos(k*2.1)*.07,np.sin(k*2.1)*.05,.13),.045,((.82,.28,.20),(.55,.66,.32),(.90,.70,.34))[k%3],6) for k in range(6)]; teil(0)
        if buch and q==1: K((.17,-.17,1.12),(.05,.22,.28),(.60,.24,.20)); K((.13,-.17,1.13),(.035,.20,.26),(.30,.38,.48)); teil(0)
    # Beine
    for q,nr in((1,1),(-1,2)):
        x=q*.092; bc=hose if not rock else (.86,.74,.64); r_=(.094,.086,.070) if not rock else (.070,.060,.050)
        R([(x,0,.90),(x,0,.66),(x,0,.47)],r_,bc if not kurz else hose,10)
        if kurz: R([(x,0,.50),(x,0,.44)],[.060,.056],HAUT,9); R([(x,0,.44),(x,0,.09)],[.055,.040],(.80,.74,.62),9)
        else: R([(x,0,.48),(x,0,.26),(x,0,.085)],[.070,.064,.058] if not rock else [.050,.050,.036],bc,10)
        B((x,-.045,.055),.070,BR if not rock else (.36,.24,.22),10,(.80,1.75,.80)); teil(nr)
    G.pop()
mensch('herr',jacke=W,hose=(.40,.38,.42),h=('fedora',(.42,.36,.34)))
mensch('bart',jacke=W,mantel=.52,hose=(.34,.31,.34),h=('melone',SW),bart=(.82,.80,.78),haar=(.78,.76,.74),stock=True,bauch=1.15)
mensch('arbeiter',jacke=(.92,.88,.78),hose=(.36,.40,.50),h=('muetze',(.48,.42,.36)),schuerze=None,krawatte=(.70,.22,.18),faerb=0)
mensch('student',jacke=W,hose=(.62,.58,.52),h=('couleur',(.62,.18,.18)),haar=(.70,.50,.28),buch=True)
mensch('dame',s=.96,jacke=W,rock=(.46,W,1),h=('glocke',(.92,.92,.92)),haar=(.30,.18,.14))
mensch('marktfrau',s=.95,jacke=(.72,.36,.32),rock=(.20,(.36,.42,.54),0),schuerze=(.94,.91,.84),h=('tuch',(.88,.70,.42)),korb=True,haar=(.46,.32,.22),faerb=0)
mensch('sommer',s=.96,jacke=W,rock=(.42,W,1),h=('stroh',STROH),haar=(.80,.58,.32),korb=True)
mensch('junge',s=.74,jacke=W,hose=(.44,.38,.34),kurz=True,h=('muetze',(.40,.42,.46)),haar=(.72,.50,.28),bauch=.95)
mensch('maedchen',s=.72,jacke=W,rock=(.50,W,1),h=(None,None),zopf=True,haar=(.78,.54,.28))
O=build(G); print({o.name:len(o.data.polygons) for o in O}); export(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','passanten.glb'))
