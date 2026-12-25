import numpy as np, math
from geo import *
G=Geo(); R=np.random.default_rng(1926)
DK=(.33,.22,.15); OX=(.42,.16,.11); GR=(.30,.30,.24); SCHW=(.20,.16,.13)
GL=(.10,.15,.19); SAND=(1.0,.93,.88)
def fenster(x,z,w,h,y,fr=(.93,.90,.82),teil=2,quer=2,laden=None,blumen=False,mat='holz',licht=False):
    """Fenster, Mitte unten bei (x,z), Glas liegt hinter y"""
    n=3; X=np.linspace(x-w/2,x+w/2,2); cols=[(.06,.10,.14),(.30,.42,.50)]
    G.add('licht' if licht else 'glas',[[(X[0],y+.06,z),(X[1],y+.06,z),(X[1],y+.06,z+h),(X[0],y+.06,z+h)]],None,[[(1,.70,.36) if licht else cols[0]]*2+[(1,.8,.5) if licht else cols[1]]*2])
    t=.085
    for sx in(-1,1): G.box(mat,(x+sx*(w/2-t/2),y,z+h/2),(t,.13,h),.015,fr)
    for zz in(z+t/2,z+h-t/2): G.box(mat,(x,y,zz),(w,.13,t),.015,fr)
    for i in range(1,teil): G.box(mat,(x-w/2+w*i/teil,y+.01,z+h/2),(.055,.09,h),.012,fr)
    for i in range(1,quer): G.box(mat,(x,y+.02,z+h*(i/quer if quer!=2 else .64)),(w,.07,.045),.01,fr)
    if laden:
        for sx in(-1,1):
            G.push(T(x+sx*(w/2+.02),y-.12,z+h/2,rz=sx*float(R.uniform(4,22)))); lw=w*.48; G.box('holz',(sx*lw/2,0,0),(lw,.045,h),.012,laden,along=2)
            for q in(-.3,.3): G.box('holz',(sx*lw/2,-.03,q*h),(lw*.92,.04,.07),.01,tuple(c*.8 for c in laden))
            G.pop()
    if blumen:
        G.box('holz',(x,y-.22,z-.05),(w*.98,.22,.20),.02,(.36,.25,.17)); n=26
        G.leaves((x,y-.24,z+.10),(w*.5,.17,.14),n*2,.075,[(.28,.42,.14),(.36,.52,.18)]); G.leaves((x,y-.28,z+.13),(w*.5,.18,.15),n*2,.055,[(.85,.16,.14),(.95,.45,.40),(.95,.85,.75)] if R.random()<.7 else [(.72,.30,.60),(.98,.80,.25)])
def fach(w,z0,z1,infill,holz,fens=(),fw=.78,streben=True,koepfe=True,laden=None,frame=(.93,.90,.82),blum=.5,bay=1.15,ladenp=.5):
    """Fachwerkgeschoss in lokaler Ebene y=0"""
    n=max(2,int(round(w/bay))); b=w/n; H=z1-z0; zs=z0+.92; zh=z1-.36; ops=[]
    fs=[i for i in fens if 0<=i<n]
    ops=[(i*b+b/2-fw/2,i*b+b/2+fw/2,zs,zh) for i in fs]; G.wall('putz',0,w,z0,z1,0,ops,.12,infill)
    d=.13; yb=-.02
    G.box('holz',(w/2,yb,z0+.12),(w+.06,d+.08,.24),.03,holz); G.box('holz',(w/2,yb,z1-.09),(w+.04,d+.02,.19),.03,holz)
    for i in range(n+1): G.box('holz',(min(max(i*b,.10),w-.10),yb,(z0+z1)/2),(.19*R.uniform(.9,1.1),d,H-.30),.025,holz)
    for i in range(n):
        x0,x1=i*b+.09,(i+1)*b-.09; f=i in fs
        G.box('holz',(i*b+b/2,yb,zs-.075),(b-.16,d-.01,.15),.02,holz)
        if f:
            G.box('holz',(i*b+b/2,yb,zh+.055),(b-.16,d-.01,.11),.02,holz)
            for sx in(-1,1):
                g=(b-.18-fw)/2
                if g>.05: G.box('holz',(i*b+b/2+sx*(fw/2+g/2),yb+.01,(zs+zh)/2),(g,d-.03,zh-zs),.012,holz)
            fenster(i*b+b/2,zs,fw,zh-zs,.02,frame,laden=laden if laden and R.random()<ladenp else None,blumen=R.random()<blum)
            if streben and R.random()<.75:
                for sx in(-1,1): G.beam((i*b+b/2+sx*(b/2-.12),yb,zs-.18),(i*b+b/2+sx*.10,yb,z0+.26),.13,d-.02,col=holz)
        elif streben:
            lo,hi=(x0,x1) if i<n/2 else (x1,x0); G.beam((lo+(hi-lo)*.08,yb+.004,z0+.26),(hi-(hi-lo)*.08,yb+.004,z1-.2),.17,d-.015,col=holz)
    if koepfe:
        for i in range(n+1):
            x=min(max(i*b,.10),w-.10); G.box('holz',(x,.02,z0-.11),(.20,.50,.19),.03,tuple(c*.92 for c in holz)); 
            G.beam((x,.16,z0-.62),(x,-.10,z0-.20),.15,.15,col=holz,up=(1,0,0))
def giebel(w,z0,h,infill,holz,y=0,fen=True):
    m=6; 
    for i in range(m):
        a,b=i/m,(i+1)/m; q=lambda t:(w/2*t,z0+h*t); F=[]
        xa,za=q(a); xb,zb=q(b); G.add('putz',[[(xa,y,za),(w-xa,y,za),(w-xb,y,zb),(xb,y,zb)]] if b<1 else [[(xa,y,za),(w-xa,y,za),(w/2+.001,y,zb),(w/2-.001,y,zb)]],None,infill)
    for k in(0,.36,.66): 
        xx=w/2*k; G.box('holz',(w/2,y-.02,z0+h*k+.09),(w-2*xx-.1,.14,.18),.025,holz)
    G.beam((.05,y-.02,z0),(w/2,y-.02,z0+h-.05),.2,.14,col=holz); G.beam((w-.05,y-.02,z0),(w/2,y-.02,z0+h-.05),.2,.14,col=holz)
    for k0,k1,N in((0,.36,4),(.36,.66,3),(.66,1,1)):
        lo=w/2*k0; W=w-2*lo
        for i in range(1,N+1):
            x=lo+W*i/(N+1); top=min(z0+h*k1,z0+h*min(x,w-x)/(w/2)-.1)
            if top>z0+h*k0+.4: G.box('holz',(x,y-.02,(z0+h*k0+top)/2),(.16,.13,top-z0-h*k0),.02,holz)
    if fen:
        for k,s in((.0,(-.16*w,.16*w)),(.36,(0,))):
            for dx in s: 
                if h*.3>1.25: fenster(w/2+dx,z0+h*k+.5,.62,.95,y-.06)
def gaube(x,z,y,w,infill,holz,steig,dcol):
    """Dachgaube: Vorderkante an y, Dach steigt mit steig nach +y"""
    h=1.35; G.push(T(x-w/2,y,z)); G.wall('putz',0,w,0,h,0,[(w/2-.36,w/2+.36,.28,h-.14)],.1,infill)
    for a in(.07,w-.07): G.box('holz',(a,-.02,h/2),(.14,.12,h),.02,holz)
    G.box('holz',(w/2,-.02,.13),(w,.13,.14),.02,holz); G.box('holz',(w/2,-.02,h-.05),(w,.13,.12),.02,holz); fenster(w/2,.28,.72,h-.42,.02,quer=2)
    dp=(h+.6)/steig
    for sx in(0,w): G.add('putz',[[(sx,0,0),(sx,0,h),(sx,h/steig,h)]+[(sx,0,0)]][:0] or np.array([[(sx,0,0),(sx,0,h),(sx,h/steig,h)] if sx==0 else [(sx,0,0),(sx,h/steig,h),(sx,0,h)]]),None,tuple(c*.85 for c in infill))
    p=.62*w/2+.35; top=h+p; e=.2
    G.roof((-e,-.25,h-.08),(-e,(h)/steig+.3,h-.08),(w/2,top/steig+.1,top),(w/2,-.25,top),sag=0,col=dcol,row=.28)
    G.roof((w+e,h/steig+.3,h-.08),(w+e,-.25,h-.08),(w/2,-.25,top),(w/2,top/steig+.1,top),sag=0,col=dcol,row=.28)
    G.add('putz',np.array([[(0,-.0,h),(w,-.0,h),(w/2,-.0,top-.05)]]),None,infill); G.beam((-e,-.24,h-.12),(w/2,-.24,top-.04),.13,.06,col=holz); G.beam((w+e,-.24,h-.12),(w/2,-.24,top-.04),.13,.06,col=holz); G.pop()
def haus(M,w,d,ng,infill,holz,laden=None,erd='laden',schild=None,ecol=(.2,.32,.26),pitch=54,gauben=2,front='traufe',dcol=(1,1,1),markise=None,mansard=False,name='haus',erdputz=None,licht=False):
    G.g=name; G.W=M; lean=R.uniform(-.012,.012); a1,a2=R.uniform(0,6,2); amp=.035
    G.warp=lambda X:np.stack([X[...,0]+lean*X[...,2]+amp*np.sin(X[...,2]*.7+a1),X[...,1]+amp*np.sin(X[...,0]*.6+a2)*np.clip(X[...,2]/3,0,1),X[...,2]+amp*.9*np.sin(X[...,0]*.55+a1)*np.clip(X[...,2]/3,0,1)],-1)
    ze=3.3; hg=2.75; J=.22; tot=ze+ng*hg; per=.45
    G.shade=lambda X:np.clip(.70+X[...,2]*.17,.70,1)*np.clip(1-(X[...,2]-(tot-1.0))*.22*(X[...,1]<.5)*(X[...,2]<tot+.05),.72,1)
    ep=erdputz or tuple(min(1,c*1.0) for c in infill); 
    # Erdgeschoss
    if erd=='laden': do=(w/2-.6,w/2+.6,0,2.55); sw=(w/2-.6-.35-.45); ops=[(.45,.45+sw,.62,2.62),do,(w-.45-sw,w-.45,.62,2.62)]
    else:
        nx=max(2,int(w/1.9)); q=w/nx; di=int(R.integers(0,nx)); ops=[((i+.5)*q-.5,(i+.5)*q+.5,.95,2.45) if i!=di else ((i+.5)*q-.6,(i+.5)*q+.6,0,2.5,'flach') for i in range(nx)]
    G.wall('putz',0,w,0,ze,.0,ops,.30,ep,'sandstein',SAND)
    G.box('bruchstein',(w/2,.10,.22),(w+.10,.36,.44),.04) if erd!='laden' else [G.box('sandstein',((a+b)/2,.0,.31),(b-a,.16,.62),.03,SAND) for a,b in((.30,ops[0][1]+.1),(ops[2][0]-.1,w-.30))]
    for sx in(.16,w-.16): G.box('sandstein',(sx,-.01,ze/2),(.34,.14,ze),.03,SAND)
    for o in ops:
        x=(o[0]+o[1])/2; W=o[1]-o[0]; H=o[3]-o[2]
        if o[2]==0:
            G.box('holz',(x,.2,H/2),(W,.1,H),.01,ecol,along=2); 
            for sx in(-.25,.25):
                for q,hh in((.24,.28),(.68,.36)): G.box('holz',(x+sx*W,.14,H*q),(W*.36,.05,H*hh),.03,tuple(c*1.25 for c in ecol))
            G.box('holz',(x,.12,H/2),(.05,.06,H),.01,tuple(c*.7 for c in ecol)); G.ball('metall',(x+.09,.08,1.08),.045,8,(.9,.7,.3)); G.box('sandstein',(x,-.22,.08),(W+.4,.5,.16),.03,SAND)
        elif erd=='laden': fenster(x,o[2],W,H,.12,ecol,teil=3,quer=2,licht=licht)
        else: fenster(x,o[2],W,H,.12,laden=laden if R.random()<.6 else None)
    if erd=='laden':
        for x in(.30,ops[0][1]+.17,ops[2][0]-.17,w-.30): G.box('holz',(x,-.08,1.42),(.24,.12,2.84),.02,ecol); G.box('holz',(x,-.12,2.72),(.30,.16,.12),.02,tuple(c*1.2 for c in ecol))
        G.box('holz',(w/2,-.10,2.96),(w-.2,.18,.50),.03,ecol); G.box('holz',(w/2,-.16,3.24),(w,.34,.10),.03,tuple(c*1.15 for c in ecol))
        if schild is not None: k=schild; u,v=(k%4)/4,1-(k//4)/8; W=2.3; G.box('holz',(w/2,-.38,3.06),(W+.12,.08,.94),.02,ecol); G.quad('schilder',[(w/2-W/2,-.424,2.63),(w/2+W/2,-.424,2.63),(w/2+W/2,-.424,3.49),(w/2-W/2,-.424,3.49)],[(u+.002,v-.123),(u+.248,v-.123),(u+.248,v-.002),(u+.002,v-.002)])
        if markise:
            n=int(round((w-.5)/.42)); 
            for i in range(n):
                a,b=.25+(w-.5)*i/n,.25+(w-.5)*(i+1)/n; c=markise if i%2 else (.95,.91,.82); G.add('stoff',[[(a,-1.45,2.18),(b,-1.45,2.18),(b,-.22,2.72),(a,-.22,2.72)],[(a,-1.45,1.93),(b,-1.45,1.93),(b,-1.45,2.18),(a,-1.45,2.18)]],None,c)
            for x in(.3,w-.3): G.tube('metall',[(x,-.1,1.7),(x,-1.42,2.16)],.02,col=(.2,.2,.2))
    # Seiten und Rückwand EG
    G.push(T(0,d,0,rz=-90)); G.wall('putz',0,d,0,ze,0,(),.1,ep); G.pop(); G.push(T(w,0,0,rz=90)); G.wall('putz',0,d,0,ze,0,(),.1,ep); G.pop(); G.push(T(w,d,0,rz=180)); G.wall('putz',0,w,0,ze,0,(),.1,ep); G.pop()
    n=max(2,int(round(w/1.15))); 
    pat=[i for i in range(n) if (i%2==(0 if n%2 else 1) or n>5 and i in(n//2,)) ] if n>3 else list(range(n)); pat=[i for i in range(n) if i not in(0,n-1)] if n>4 else list(range(n))
    if n>6: pat=[i for i in pat if i!=n//2 or n%2==0]
    for k in range(ng):
        z0=ze+k*hg; o=J*(k+1); G.push(T(0,-o,0)); fach(w,z0,z0+hg,infill,holz,pat,laden=laden); 
        G.pop(); dd=d+o; 
        for MM in(T(0,d,0,rz=-90),T(w,-o,0,rz=90)): G.push(MM); fach(dd,z0,z0+hg,tuple(c*.93 for c in infill),holz,(1,3) if dd>6 else (),koepfe=False,bay=1.7,blum=0); G.pop()
        G.push(T(w,d,0,rz=180)); G.wall('putz',0,w,z0,z0+hg,0,(),.1,infill); G.pop()
        G.add('holz',[[(0,-o,z0),(0,0,z0),(w,0,z0),(w,-o,z0)]],None,SCHW)
    o=J*ng; y0,y1=-o,d; st=math.tan(pitch*D2); ue=.42
    if front=='traufe':
        ym=(y0+y1)/2; hr=(y1-y0)/2*st; zr=tot+hr
        if mansard:
            km=.30; ks=2.6; zk=tot+(y1-y0)*.16*ks; yk=(y1-y0)*.16; zr=zk+((y1-y0)/2-yk)*.62
            for a,b,c,dd_ in(((-.25,y0-ue,tot-.15),(w+.25,y0-ue,tot-.15),(w+.25,y0+yk,zk),(-.25,y0+yk,zk)),((-.25,y0+yk-.12,zk),(w+.25,y0+yk-.12,zk),(w+.25,ym,zr),(-.25,ym,zr)),((w+.25,y1+ue,tot-.15),(-.25,y1+ue,tot-.15),(-.25,y1-yk,zk),(w+.25,y1-yk,zk)),((w+.25,y1-yk+.12,zk),(-.25,y1-yk+.12,zk),(-.25,ym,zr),(w+.25,ym,zr))): G.roof(a,b,c,dd_,sag=.06,col=dcol)
            for sx in(0,w): 
                f=[(sx,y0,tot),(sx,y1,tot),(sx,y1-yk,zk-.05),(sx,y0+yk,zk-.05)]; g=[(sx,y0+yk,zk-.05),(sx,y1-yk,zk-.05),(sx,ym,zr-.1)]
                if sx==0: f=f[::-1]; g=g[::-1]
                G.add('putz',[f],None,infill); G.add('putz',np.array([g]),None,infill)
            for i in range(gauben): gaube(w*(i+.5)/gauben,tot+.35,y0+.02,1.25,infill,holz,ks,dcol)
        else:
            G.roof((-.28,y0-ue,tot-ue*st*.75),(w+.28,y0-ue,tot-ue*st*.75),(w+.28,ym,zr),(-.28,ym,zr),col=dcol); G.roof((w+.28,y1+ue,tot-ue*st*.75),(-.28,y1+ue,tot-ue*st*.75),(-.28,ym,zr),(w+.28,ym,zr),col=dcol)
            G.push(T(0,y1,0,rz=-90)); giebel(y1-y0,tot,hr-.15,infill,holz); G.pop(); G.push(T(w,y0,0,rz=90)); giebel(y1-y0,tot,hr-.15,infill,holz); G.pop()
            for i in range(gauben): gaube(w*(i+.5)/gauben,tot+.75,y0+.75/st+.06,1.3,infill,holz,st,dcol)
        G.box('ziegel',(w/2,ym,zr+.03),(w+.5,.30,.16),.05,dcol); cx,cy=w*R.uniform(.2,.35),ym+.9; ztop=zr+.8
        for sx in(-.24,w+.24):
            if not mansard: G.beam((sx,y0-ue,tot-ue*st*.75-.03),(sx,ym,zr),.24,.05,col=holz,up=(1,0,0)); G.beam((sx,y1+ue,tot-ue*st*.75-.03),(sx,ym,zr),.24,.05,col=holz,up=(1,0,0))
        G.box('holz',(w/2,y0-ue+.02,tot-ue*st*.75-.03 if not mansard else tot-.17),(w+.5,.10,.16),.02,holz)
    else:
        hr=w/2*st; zr=tot+hr; G.push(T(0,y0,0)); giebel(w,tot,hr-.12,infill,holz); G.pop(); G.push(T(w,y1,0,rz=180)); giebel(w,tot,hr-.12,infill,holz,fen=False); G.pop(); e=.4
        G.roof((-e,y1+.3,tot-e*st*.8),(-e,y0-.45,tot-e*st*.8),(w/2,y0-.45,zr),(w/2,y1+.3,zr),col=dcol); G.roof((w+e,y0-.45,tot-e*st*.8),(w+e,y1+.3,tot-e*st*.8),(w/2,y1+.3,zr),(w/2,y0-.45,zr),col=dcol)
        for sx in(-1,1): G.beam((w/2+sx*(w/2+e),y0-.44,tot-e*st*.8-.05),(w/2,y0-.44,zr-.02),.26,.07,col=holz)
        G.box('ziegel',(w/2,(y0+y1)/2,zr+.03),(.30,y1-y0+.7,.16),.05,dcol); cx,cy=w*.62,(y0+y1)/2+1; ztop=zr+.6
    G.box('bruchstein',(cx,cy,ztop-1.6),(.75,.75,3.4),.04,(.85,.62,.55)); G.box('sandstein',(cx,cy,ztop+.12),(.95,.95,.16),.03,SAND)
    for q in(-.16,.16): G.lathe('ziegel',[(.10,ztop+.15),(.12,ztop+.2),(.09,ztop+.6),(.11,ztop+.62)],(cx+q,cy,0),8)
    G.warp=None;G.shade=None;G.W=np.eye(4)
def rathaus():
    G.g='rathaus'; G.W=np.eye(4); G.shade=lambda X:np.clip(.72+X[...,2]*.10,.72,1); B='bruchstein'; S='sandstein'; X0,XM,X1=-20,-4,16; DP=14
    def kreuz(x,z,w,h,y,echt=False):   # echt: Glas und Holzrahmen kommen aus geo_in/grossfenster.py, damit man hineinsehen und hinausspringen kann
        for sx in(-1,1): G.box(S,(x+sx*(w/2+.12),y-.03,z+h/2),(.28,.34,h+.5),.04,(.93,.70,.62))
        G.box(S,(x,y-.05,z+h+.14),(w+.5,.40,.30),.04,(.93,.70,.62)); G.box(S,(x,y-.10,z-.13),(w+.62,.50,.24),.05,(.93,.70,.62)); [G.box(S,(x+sx*w/6,y+.05,z+h/2),(.16,.24,h),.04,(.95,.74,.66)) for sx in(-1,1)]; G.box(S,(x,y+.05,z+h*.64),(w,.24,.18),.04,(.95,.74,.66))
        for sx in() if echt else(-1,0,1): fenster(x+sx*w/3,z,w/3-.12,h,y+.18,(.30,.20,.15),teil=1 if w<2 else 2,quer=4)
    # Nordbau
    HN=11.6; ups=[-.9,4.0,8.9,13.1]; low=[(-.9,2.2,2.6),(4.0,2.2,2.6),(13.1,2.2,2.6)]
    ops=[(x-1.05,x+1.05,7.5,10.1) for x in ups]+[(x-1.05,x+1.05,3.6,6.1) for x,_,_ in low]+[(7.9,10.1,2.3,6.0,'spitz')]
    G.wall(B,XM,X1,0,HN,0,ops,.35); [kreuz(x,7.5,2.1,2.6,.0,True) for x in ups]; [kreuz(x,3.6,2.1,2.5,.0,True) for x,_,_ in low]
    G.g='rathaustuer'; G.box('holz',(9,.4,4.1),(2.2,.1,3.7),.02,(.30,.17,.10),along=2)
    for q in(8.45,9,9.55): G.box('metall',(q,.33,3.0),(.42,.03,.06),.01,(.12,.12,.12)); G.box('metall',(q,.33,4.7),(.42,.03,.06),.01,(.12,.12,.12))
    G.g='rathaus'
    t=np.linspace(0,1,13); f=lambda q:math.sqrt(max(0,1-(1-q)**2)); arc=[(7.75+2.5*q,-.05,2.3+1.75+2.15*(f(2*q) if q<=.5 else f(2-2*q))) for q in t]; G.tube(S,[(7.75,-.05,2.3)]+arc+[(10.25,-.05,2.3)],.17,8,(.93,.70,.62))
    for z,h in((6.75,.28),(HN,.34)): G.box(S,((XM+X1)/2,-.04,z),(X1-XM+.3,.42,h),.06,(.95,.74,.66)); G.box(S,(X1+.04,DP/2,z),(.42,DP+.2,h),.06,(.95,.74,.66))
    for z in np.arange(.35,HN-.3,.62):
        k=int(z/.62)%2; G.box(S,(X1-.30+.12*k,-.0,z),(.75-.24*k,.22,.58),.04,(.95,.80,.72)); G.box(S,(X1+.0,.36-.12*k,z),(.22,.75-.24*k,.58),.04,(.95,.80,.72))
    # Zinnen
    def zinnen(a,b,fix,ax):
        n=int(round((b-a)/1.30))
        G.box(S,*( (((a+b)/2,fix,HN+.45),(b-a,.40,.62)) if ax==0 else ((fix,(a+b)/2,HN+.45),(.40,b-a,.62))),.04,(.90,.62,.54))
        for i in range(n):
            c=a+(b-a)*(i+.5)/n; p=(c,fix,HN+1.18) if ax==0 else (fix,c,HN+1.18); q=(.76,.44,.98) if ax==0 else (.44,.76,.98); G.box(S,p,q,.05,(.90,.62,.54)); G.box(S,(p[0],p[1],HN+1.72),(q[0]+.12,q[1]+.12,.14),.05,(1,.8,.7))
    zinnen(XM,X1-.9,-.05,0); zinnen(.9,DP,X1+.05,1)
    for cx,cy in((X1-.05,.05),(X1-.05,DP-.1)):
        G.lathe(S,[(.02,HN-4.7),(.22,HN-4.6),(.30,HN-4.35),(.24,HN-4.15),(.46,HN-3.85),(.40,HN-3.6),(.64,HN-3.25),(.57,HN-3.0),(.82,HN-2.6),(.75,HN-2.35),(1.0,HN-1.9),(.95,HN-1.7),(.95,HN),(.95,HN+1.35),(1.12,HN+1.5),(1.12,HN+1.75),(.85,HN+1.75),(.85,HN+1.6),(.01,HN+1.6)],(cx,cy,0),18,(.92,.70,.62))
        X=G.d[('rathaus','stein')][4][-1][0]; ey=.3 if cy<DP/2 else DP-.3; q=(X[...,2]<HN+.01)&(X[...,0]<X1-.3)&((X[...,1]>ey) if cy<DP/2 else (X[...,1]<ey)); X[q,0]=X1-.3; X[q,1]=ey   # hinter der Mauer liegt der begehbare Saal: Das Türmchen endet in der Wand
        for i in range(8): a=(i*45+22.5+22.5)*D2; G.push(T(cx+math.cos(a)*.95,cy+math.sin(a)*.95,HN+2.12,rz=i*45+45+90)); G.box(S,(0,0,0),(.52,.30,.75),.05,(.90,.62,.54)); G.pop()
    zr=20.6; e=HN+.4; r0,r1=XM+1.2,X1-6.5; ym=DP/2
    for q in((( XM,.4,e),(X1-.4,.4,e),(r1,ym,zr),(XM,ym,zr)),((X1-.4,DP-.4,e),(XM,DP-.4,e),(XM,ym,zr),(r1,ym,zr)),((X1-.4,.4,e),(X1-.4,DP-.4,e),(r1,ym+.01,zr),(r1,ym-.01,zr))): G.roof(*q,sag=.16)
    G.box('ziegel',((XM+r1)/2,ym,zr+.0),(r1-XM+.3,.35,.2),.06)
    G.push(T(XM,DP-.4,0,rz=-90)); giebel(DP-.8,e,zr-e-.1,(.96,.86,.72),OX); G.wall(B,0,DP-.8,7,e,0,(),.1); G.pop()
    # Südbau
    HS=9.2; sw=[(-18.4,3.6)]; G.wall(B,X0,XM,0,HS,0,[(-19.5,-17.3,3.4,6.6),(-6.3,-4.7,3.6,6.0),(-14.2,-12.6,2.3,5.4,'spitz')],.35); kreuz(-18.4,3.4,2.2,3.2,0); kreuz(-5.5,3.6,1.6,2.4,0); G.box('holz',(-13.4,.4,3.8),(1.7,.1,3.1),.02,(.30,.17,.10),along=2)
    G.box(S,((X0+XM)/2,-.04,HS),(XM-X0+.1,.42,.3),.06,(.95,.74,.66)); G.push(T(X0,DP,0,rz=-90)); G.wall(B,0,DP,0,HS,0,[(2,3.6,3.4,5.8),(6.2,7.8,3.4,5.8),(10.4,12,3.4,5.8)],.35); [kreuz(x,3.4,1.6,2.4,0) for x in(2.8,7,11.2)]; G.pop()
    ez=HS-.1; zs=17.2; xr=X0+5.2
    for q in(((X0-.6,-.7,ez),(XM+.1,-.7,ez),(XM+.1,ym,zs),(xr,ym,zs)),((XM+.1,DP+.7,ez),(X0-.6,DP+.7,ez),(xr,ym,zs),(XM+.1,ym,zs)),((X0-.6,DP+.7,ez),(X0-.6,-.7,ez),(xr,ym-.01,zs),(xr,ym+.01,zs))): G.roof(*q,sag=.2,col=(.96,.9,.88))
    G.box('ziegel',((xr+XM)/2,ym,zs),(XM-xr,.35,.2),.06)
    st=(zs-ez)/(ym+.7)
    for x in(-16.6,-7): gaube(x,ez+1.6,1.6/st-.7,1.3,(.96,.86,.72),OX,st,(.96,.9,.88))
    G.push(T(X1,0,0,rz=90)); nops=[(a-.9,a+.9,z,z+2.5) for a in(3,7,11) for z in(3.6,7.5)]; G.wall(B,0,DP,0,HN,0,nops,.35); [kreuz(a,z,1.8,2.5,0,(a,z)!=(11,3.6)) for a in(3,7,11) for z in(3.6,7.5)]; G.pop(); G.push(T(X1,DP,0,rz=180)); G.wall(B,0,X1-X0,0,HS,0,(),.1); G.wall(B,0,X1-XM,HS,HN,0,(),.1); G.pop()
    # Rampe und Laube (1926: flaches Steindach, kein Giebel)
    zt=2.25; ya=-3.2; ko=[(x-.85,x+.85,.35,1.75,'flach') for x in(-9.6,-6.6,-2,2.2,6.4)]+[(8.9,11.1,0,1.95,'flach')]
    G.wall(B,-15.5,12.5,0,zt,ya,ko,.45,(1,.95,.92),S,(.93,.72,.64)); G.add('platten',[[(-15.5,ya,zt),(12.5,ya,zt),(12.5,0,zt),(-15.5,0,zt)]])
    for o in ko:
        c=(o[0]+o[1])/2
        if o[2]>0:
            G.quad('glas',[(o[0],ya+.4,.3),(o[1],ya+.4,.3),(o[1],ya+.4,1.8),(o[0],ya+.4,1.8)],None,(.06,.08,.1)); [G.tube('metall',[(c+q,ya+.1,.35),(c+q,ya+.1,1.75)],.025,6,(.12,.12,.12)) for q in(-.55,-.2,.2,.55)]
        else: G.box('holz',(c,ya+.4,1),(2.2,.1,2),.01,(.34,.20,.11),along=2)
    k=(-13.0,-6.4)
    def bruest(a,b,y=ya):
        G.box(S,((a+b)/2,y+.02,zt+.12),(b-a,.46,.24),.04,(.95,.74,.66)); G.wall(S,a,b,zt+.2,zt+1.0,y-.12,(),.1,(.96,.78,.70)); G.push(T(b,y+.12,0,rz=180)); G.wall(S,0,b-a,zt+.2,zt+1.0,0,(),.1,(.9,.7,.62)); G.pop(); G.box(S,((a+b)/2,y,zt+1.08),(b-a+.1,.44,.18),.05,(1,.82,.74))
        for x in np.linspace(a,b,max(2,int((b-a)/3.4)+1)): G.box(S,(x,y,zt+.62),(.46,.52,1.2),.05,(.98,.80,.72))
    bruest(-6.4,12.5); bruest(-15.5,-13.0)
    zd=6.9; aops=[(-12.4,-10.7,zt+.9,5.9,'spitz'),(-10.2,-9.1,zt+.9,5.9,'spitz'),(-8.7,-7.0,zt+.9,5.9,'spitz')]; aops=[(-12.55,-9.75,zt+.95,5.9,'rund'),(-9.15,-8.0,zt+.95,5.7,'spitz'),(-7.85,-6.75,zt+.95,5.7,'spitz')]
    innen=lambda a,b,ops,c: (G.push(T(0,0,0,rz=180)),G.wall(S,-b,-a,zt,zd,0,[(-o[1],-o[0],*o[2:]) for o in ops],0,c),G.pop())   # Rückseite, die Laube ist begehbar
    G.wall(S,-13.0,-6.4,zt,zd,ya-.1,aops,.5,(.97,.82,.74)); G.push(T(0,ya+.4,0)); innen(-12.5,-6.9,aops,(.97,.82,.74)); G.pop()
    for x,rz in((-13.0,-90),(-6.4,90)):
        G.push(T(x,0 if rz<0 else ya-.1,0,rz=rz)); G.wall(S,0,3.3,zt,zd,0,[(.7,2.5,zt+.05,5.7,'spitz')],.5,(.95,.79,.71)); G.push(T(0,.5,0)); innen(0,3.3,[(.7,2.5,zt+.05,5.7,'spitz')],(.95,.79,.71)); G.pop(); G.pop()
    for x in(-12.95,-9.45,-6.45): G.box(S,(x,ya-.26,(zd)/2),(.52,.62,zd),.05,(.98,.82,.74)); G.box(S,(x,ya-.32,zd-.2),(.66,.74,.24),.05,(1,.86,.78)); G.lathe(S,[(.26,zd+.75),(.30,zd+.85),(.20,zd+1.0),(.24,zd+1.2),(.02,zd+1.9)],(x,ya-.2,0),8,(.95,.78,.7))
    G.box(S,(-9.7,ya/2-.1,zd+.1),(7.0,3.7,.3),.06,(.98,.82,.74)); G.box(S,(-9.7,ya-.2,zd+.5),(6.8,.3,.55),.05,(.95,.76,.68)); G.box(S,(-9.7,ya-.2,zd+.80),(7.0,.42,.14),.05,(1,.86,.78))
    for x in(-13,-6.4): G.box(S,(x,ya/2-.1,zd+.5),(.3,3.4,.55),.05,(.95,.76,.68))
    # Freitreppen
    nS=13
    for i in range(nS):
        z=zt*(nS-i)/nS; w=.36
        for sg,x0 in((1,12.5),(-1,-15.5)): G.box('platten',(x0+sg*(i+.5)*w,ya/2+.16,z/2),(w+.03,2.80,z),.03,(1.05,1,.95) if 0 else (1,.97,.92))
    for sg,x0 in((1,12.5),(-1,-15.5)):
        L=nS*.36; a,b=x0,x0+sg*L
        f=[(a,ya,0),(b,ya,0),(b,ya,.55),(a,ya,zt+.75)]; G.add(B,[f if sg>0 else f[::-1]]); g=[(a,ya+.36,0),(b,ya+.36,0),(b,ya+.36,.55),(a,ya+.36,zt+.75)]; G.add(B,[g[::-1] if sg>0 else g]); G.beam((a,ya+.18,zt+.82),(b,ya+.18,.62),.18,.52,S,(1,.84,.76),.05,up=(0,-1,0))
        G.box(S,(b+sg*.42,ya+.18,.62),(.95,.80,1.24),.06,(.98,.82,.74)); loewe(b+sg*.42,ya+.18,1.24,sg)
    # Dachreiter
    cx,cy=XM+1.9,ym; z=zr-1.0; q=1.05; G.box('schiefer',(cx,cy,z+1.5),(2*q,2*q,3.2),.05,(.85,.88,.95)); G.box('holz',(cx,cy,z+3.2),(2.5,2.5,.22),.05,OX)
    for s_ in(-1,1): G.lathe('schilder',[(.0,0),(.001,0)],(0,0,0),3) if 0 else None
    G.box('holz',(cx,cy-q-.03,z+1.9),(1.55,.06,1.55),.02,(.32,.22,.20)); G.box('stoff',(cx,cy-q-.07,z+1.9),(1.38,.04,1.38),.01,(.95,.92,.82)); [G.box('metall',(cx+math.sin(a)*.54,cy-q-.10,z+1.9+math.cos(a)*.54),(.07,.02,.12 if k%3==0 else .06),.004,(.15,.12,.14)) for k,a in enumerate(np.arange(12)*30*D2)]; G.beam((cx,cy-q-.11,z+1.85),(cx+.04,cy-q-.11,z+2.38),.06,.02,'metall',(.15,.12,.14),.004); G.beam((cx-.04,cy-q-.12,z+1.92),(cx+.34,cy-q-.12,z+1.72),.07,.02,'metall',(.15,.12,.14),.004)
    for i in range(8): a=(i*45+22.5)*D2; G.box('holz',(cx+math.cos(a)*1.0,cy+math.sin(a)*1.0,z+4.25),(.18,.18,2.0),.03,(.66,.22,.20))
    G.lathe('metall',[(.001,z+4.6),(.18,z+4.55),(.32,z+4.2),(.40,z+3.7),(.52,z+3.55),(.50,z+3.55)][::-1],(cx,cy,0),12,(.75,.52,.22)); G.lathe('holz',[(1.22,z+5.15),(1.25,z+5.35)],(cx,cy,0),8,(.66,.22,.20),22.5)
    G.lathe('schiefer',[(1.55,z+5.2),(1.05,z+5.95),(.78,z+7.1),(.42,z+9.8),(.07,z+13.2)],(cx,cy,0),8,(.85,.88,.95),22.5); G.tube('metall',[(cx,cy,z+13),(cx,cy,z+15.2)],.04,6,(.3,.25,.2)); G.ball('metall',(cx,cy,z+13.6),.22,10,(.95,.72,.25)); G.quad('metall',[(cx,cy,z+14.5),(cx+.9,cy,z+14.6),(cx+.7,cy,z+14.85),(cx,cy,z+15)],None,(.9,.68,.25)); G.quad('metall',[(cx,cy,z+15),(cx+.7,cy,z+14.85),(cx+.9,cy,z+14.6),(cx,cy,z+14.5)],None,(.9,.68,.25))
    for x in(-5.2,11.9): laterne(x,ya+.0,zt+1.15,arm=True)
    for a in np.arange(-5.4,12,1.7): G.leaves((a,ya-.25,zt+1.25),(.8,.22,.2),70,.08,[(.28,.42,.14),(.36,.50,.18)]); G.leaves((a,ya-.32,zt+1.28),(.8,.24,.22),60,.06,[(.88,.18,.14),(.95,.4,.35),(.95,.6,.55)])
    G.shade=None
def loewe(x,y,z,sg):
    c=(.90,.76,.66); m='sandstein'; G.push(T(x,y,z,rz=0 if sg>0 else 180)); G.ball(m,(-.12,0,.32),.34,10,c,(1.25,.75,.85)); G.ball(m,(.18,0,.55),.30,10,c,(.8,.85,1.25)); G.ball(m,(.30,0,.98),.30,10,(.82,.62,.52),(.8,1,1.05)); G.ball(m,(.44,0,1.0),.19,10,c,(1.1,.9,.95)); G.ball(m,(.60,0,.94),.10,8,c)
    for s in(-1,1): G.tube(m,[(.28,s*.17,.6),(.36,s*.18,.3),(.40,s*.18,.07),(.54,s*.18,.05)],[.11,.09,.08,.07],8,c); G.ball(m,(-.18,s*.22,.2),.2,8,c,(1.1,.7,.9)); G.ball(m,(.24,s*.18,1.24),.07,6,c)
    G.tube(m,[(-.5,0,.2),(-.62,.12,.35),(-.5,.2,.6),(-.35,.16,.68)],[.05,.05,.05,.09],6,c); G.pop()
def brunnen(x,y):
    """Stand um 1910: drei hohe Stufen mit halbrunden Ecksteinen, dunkle Schale, breite Eisenlaube"""
    G.g='brunnen'; G.push(T(x,y,0)); S='sandstein'; n=8; ro=22.5; k=1/math.cos(22.5*D2); gr=(1.0,.96,.89); z=0; es=(.96,.87,1.0)
    for i in range(3):
        r=(4.0-.50*i)*k; G.lathe('platten',[(r,z),(r,z+.24),(r+.03,z+.26),(r+.02,z+.31),(r-.04,z+.33),(r-.75,z+.33)],n=n,rot=ro,col=gr)
        for q in range(8):
            a=q*45+22.5; G.push(T(math.cos(a*D2)*(r-.12),math.sin(a*D2)*(r-.12),z,rz=a)); G.box(S,(0,0,.21),(.80,.38,.42),.04,es); G.push(T(0,0,.42,rx=0)); t=np.radians(np.linspace(0,180,9))
            P=[(math.cos(w)*.19,math.sin(w)*.17) for w in t]; G.add(S,[[(-.40,o[0],o[1]),(.40,o[0],o[1]),(.40,p[0],p[1]),(-.40,p[0],p[1])][::-1] for p,o in zip(P,P[1:])],None,es); G.add(S,[[(e,0,0),(e,p[0],p[1]),(e,o[0],o[1]),(e,0,0)][::(1 if e>0 else -1)] for p,o in zip(P,P[1:]) for e in(-.40,.40)],None,es); G.pop(); G.pop()
        z+=.33
    r=2.5*k; c=(.96,.87,1.0); G.lathe(S,[(r+.20,z),(r+.20,z+.12),(r+.02,z+.20),(r-.03,z+.26),(r-.03,z+.56),(r+.08,z+.64),(r+.14,z+.70),(r+.14,z+.80),(r-.05,z+.84),(r-.30,z+.82),(r-.30,z+.2)],n=n,rot=ro,col=c)
    for i in range(8):
        a=i*45+22.5; G.push(T(math.cos(a*D2)*r,math.sin(a*D2)*r,0,rz=a)); G.box(S,(0,0,z+.42),(.42,.46,.84),.05,c); G.box(S,(.0,0,z+.90),(.54,.58,.12),.04,(1.01,.92,1.05)); G.push(T(.25,0,z+.46,rx=9 if i%2 else -9)); G.box(S,(0,0,.06),(.08,.34,.30),.03,(.84,.74,.84)); G.box(S,(0,0,-.13),(.075,.22,.14),.03,(.84,.74,.84)); G.pop(); G.pop()
    dm=(.30,.32,.29); G.lathe('wasser',[(.01,z+.62),(1.2,z+.625),(r-.28,z+.62)][::-1],n=24,col=(.16,.34,.36)); G.lathe(S,[(.62,z+.2),(.62,z+.72),(.74,z+.80),(.52,z+.90)],n=8,rot=ro,col=c)
    G.lathe('metall',[(.50,z+.88),(.30,z+1.0),(.22,z+1.15),(.30,z+1.24),(.20,z+1.32),(.26,z+1.42),(.60,z+1.52),(.98,z+1.70),(1.08,z+1.76),(1.08,z+1.84),(1.0,z+1.84),(.9,z+1.78),(.45,z+1.74)],n=20,col=dm)
    for i in range(20): a=i*18*D2; G.ball('metall',(math.cos(a)*1.08,math.sin(a)*1.08,z+1.74),.055,6,(.42,.44,.38))
    G.lathe(S,[(.48,z+1.70),(.48,z+1.92),(.40,z+1.96),(.40,z+2.12),(.33,z+2.16),(.33,z+2.26),(.01,z+2.27)],n=8,rot=ro,col=c); G.lathe('wasser',[(.98,z+1.805),(.45,z+1.81)],n=16,col=(.18,.38,.40))
    for i in range(6):
        a=(i*60+15)*D2; t=np.linspace(0,1,9); p=np.stack([math.cos(a)*(1.05+.75*t),math.sin(a)*(1.05+.75*t),z+1.80+.16*t-1.34*t*t],1); G.tube('wasser',p,np.linspace(.014,.030,9),6,(.80,.92,.95)); G.lathe('wasser',[(.15,z+.632),(.10,z+.645),(.13,z+.632)],(math.cos(a)*1.8,math.sin(a)*1.8,0),10,(.85,.94,.96))
    zf=z+2.27; liesel(zf); top=7.10; ei=(.17,.20,.18); gold=(.88,.66,.24); blg=[(.24,.32,.26),(.30,.40,.31),(.36,.46,.35)]
    zb=z+1.78; zk=4.55; zd=5.55
    for i in range(4):     # vier Stützenbündel weit außen, davor je ein offener Bogen
        a=(i*90+45)*D2; d=np.array([math.cos(a),math.sin(a)]); e=np.array([-d[1],d[0]]); R0=.90
        for w in(-.055,.055): G.tube('metall',[(d[0]*R0+e[0]*w,d[1]*R0+e[1]*w,zb),(d[0]*R0+e[0]*w,d[1]*R0+e[1]*w,zk)],.018,5,ei)
        w=np.linspace(0,7*np.pi,46); zz=np.linspace(zb+.05,zk,46); G.tube('metall',np.c_[d[0]*(R0+.07*np.cos(w))+e[0]*.10*np.sin(w),d[1]*(R0+.07*np.cos(w))+e[1]*.10*np.sin(w),zz],.012,5,(.24,.31,.24)); G.leaves((d[0]*R0,d[1]*R0,(zb+zk)/2),(.13,.13,(zk-zb)*.50),70,.055,blg)
        a2=a+np.pi/2; p0,p1=np.array([math.cos(a),math.sin(a)])*R0,np.array([math.cos(a2),math.sin(a2)])*R0; t=np.linspace(0,1,13); bg=np.sin(np.pi*t); q=p0[None]*(1-t)[:,None]+p1[None]*t[:,None]; q=q*(1+.24*bg)[:,None]; G.tube('metall',np.c_[q,zk+.42*bg],.022,5,ei); [G.leaves((u[0],u[1],zk+.06+.42*b_),(.16,.16,.10),16,.06,blg) for u,b_ in zip(q[::2],bg[::2])]
        t=np.linspace(0,1,12); rr=R0*np.cos(t*np.pi/2)**.75*(1+.10*np.sin(np.pi*t)); G.tube('metall',np.c_[d[0]*rr,d[1]*rr,zk+(zd-zk)*np.sin(t*np.pi/2)],.020,5,ei)
        for s in(1,-1): w=np.linspace(0,1.6*np.pi,14); q_=.17*(1-w/7); G.tube('metall',np.c_[d[0]*(R0+.05+q_*np.cos(w))+e[0]*s*.06,d[1]*(R0+.05+q_*np.cos(w))+e[1]*s*.06,zk+.10+q_*np.sin(w)],.014,5,ei)
    u=R_kuppel(150); G.leaves((0,0,zk+.02),(1.0,1.0,1.02),10,.05,blg) if False else [G.leaves((x*.92,y*.92,zk+.05+(zd-zk)*h),(.15,.15,.09),7,.075,blg if j%9 else [gold]) for j,(x,y,h) in enumerate(u)]
    G.tube('metall',[(0,0,zd-.1),(0,0,top-.05)],[.045,.014],6,ei); G.ball('metall',(0,0,zd+.42),.10,8,gold); G.leaves((0,0,zd+.10),(.26,.26,.22),40,.07,blg); G.leaves((0,0,zd+.75),(.10,.10,.30),22,.05,blg+[gold])
    [G.quad('metall',[(0,0,top-.42),(s*.16,0,top-.28),(0,0,top),(s*.05,0,top-.28)],None,gold) or G.quad('metall',[(0,0,top-.42),(s*.05,0,top-.28),(0,0,top),(s*.16,0,top-.28)],None,gold) for s in(-1,1)]
    G.pop()
def R_kuppel(n):
    i=np.arange(n)+.5; h=i/n; a=i*2.39996; r=np.sqrt(np.clip(1-h**2,0,1)); return [(math.cos(q)*p,math.sin(q)*p,k) for q,p,k in zip(a,r,h) if h[0]>=0 and (k>.28 or abs(((math.degrees(q)-45)%90)-45)>24)]
def liesel(z):
    """Gänseliesel, Blick nach -Y; Gans im rechten Arm, Korb mit Gans links, Gans am Boden"""
    b=(.46,.34,.20); m='bronze'; h=(.36,.25,.15); G.push(T(0,0,z,s=.80))
    G.lathe(m,[(.27,.02),(.29,.05),(.25,.30),(.19,.58),(.145,.80),(.125,.88),(.15,.98),(.165,1.08),(.13,1.17),(.05,1.21),(.045,1.29)],n=14,col=b,sq=(1,.82))
    for i in range(9): a=i*40*D2; G.tube(m,[(math.cos(a)*.27,math.sin(a)*.22,.04),(math.cos(a)*.22,math.sin(a)*.18,.4),(math.cos(a)*.14,math.sin(a)*.115,.82)],[.03,.024,.01],6,b)
    G.ball(m,(0,-.03,1.365),.10,12,b,(.86,.92,1.1)); G.ball(m,(0,.025,1.405),.118,12,h,(.98,.92,.95)); G.ball(m,(0,.135,1.36),.065,8,h); G.ball(m,(0,-.128,1.355),.018,6,b); [G.ball(m,(s*.036,-.118,1.385),.011,6,(.12,.09,.06)) for s in(-1,1)]; [G.tube(m,[(s*.09,.0,1.36),(s*.12,-.04,1.24),(s*.10,-.10,1.12)],[.03,.03,.018],6,h) for s in(-1,1)]; G.ball(m,(0,0,1.12),.17,10,b,(1.05,.72,.55))
    G.tube(m,[(-.15,0,1.12),(-.24,-.05,.96),(-.19,-.16,.88),(-.10,-.20,.92)],[.06,.055,.045,.038],8,b); G.tube(m,[(.15,0,1.12),(.23,.02,.94),(.26,-.03,.76)],[.06,.052,.038],8,b)
    def gans(x,y,zz,s,rz):
        G.push(T(x,y,zz,rz=rz,s=s)); g=(.56,.46,.32); G.ball(m,(0,0,.17),.16,10,g,(.8,1.35,.8)); G.tube(m,[(0,-.17,.2),(0,-.25,.32),(0,-.23,.45),(0,-.27,.50)],[.06,.042,.034,.04],8,g); G.tube(m,[(0,-.28,.50),(0,-.37,.475)],[.028,.008],6,(.7,.5,.25)); G.tube(m,[(0,.18,.2),(0,.30,.26)],[.07,.01],6,g); G.pop()
    gans(-.17,-.14,.78,.9,30); gans(.30,-.08,.0,.95,-25); gans(-.28,-.10,.0,.85,50); G.lathe(m,[(.10,.50),(.13,.56),(.14,.68),(.12,.68)],(.28,-.04,0),10,h); G.tube(m,[(.16,-.04,.67),(.22,-.04,.80),(.34,-.04,.80),(.40,-.04,.67)],.012,5,h); gans(.28,-.02,.56,.6,0); G.pop()
def laterne(x,y,z=0,arm=False):
    e=(.13,.17,.15); G.push(T(x,y,z)); h=3.1 if not arm else .75
    if not arm: G.lathe('metall',[(.24,0),(.24,.12),(.17,.2),(.15,.55),(.19,.6),(.10,.72),(.065,.9),(.055,2.2),(.085,2.25),(.05,2.35),(.045,h),(.10,h+.06),(.05,h+.12)],n=10,col=e); G.tube('metall',[(-.32,0,2.75),(.32,0,2.75)],.018,6,e); [G.ball('metall',(s*.33,0,2.75),.035,6,e) for s in(-1,1)]
    else: G.tube('metall',[(0,0,-.1),(0,0,h)],.04,8,e)
    G.lathe('licht',[(.13,h+.16),(.21,h+.62)],n=4,rot=45,col=(1,.80,.48))
    for i in range(4): a=(45+90*i)*D2; G.tube('metall',[(math.cos(a)*.135,math.sin(a)*.135,h+.13),(math.cos(a)*.218,math.sin(a)*.218,h+.64)],.016,5,e)
    G.lathe('metall',[(.16,h+.10),(.16,h+.16)],n=4,rot=45,col=e); G.lathe('metall',[(.29,h+.62),(.25,h+.68),(.11,h+.84),(.10,h+.92),(.13,h+.94),(.02,h+1.03),(.01,h+1.14)],n=4,rot=45,col=e); G.pop()
def baum(x,y,h=8.5,r=2.7):
    k=(.42,.32,.24); g=R; G.tube('holz',[(x,y,0),(x+.05,y,h*.2),(x-.05,y+.05,h*.42),(x,y,h*.62)],[.34,.24,.20,.12],9,k)
    for i in range(7): a=i*.9+g.random(); q=r*.62; G.tube('holz',[(x,y,h*(.34+.03*i)),(x+math.cos(a)*q*.5,y+math.sin(a)*q*.5,h*(.47+.03*i)),(x+math.cos(a)*q,y+math.sin(a)*q,h*(.56+.03*i))],[.10,.07,.03],6,k)
    for i in range(15):
        a=i*2.4; t=(i+.5)/15; rr=r*math.sin(math.pi*(.18+.75*t))*.68; c=np.array([x+math.cos(a)*rr,y+math.sin(a)*rr,h*(.48+.50*t)]); G.ball('blatt',c,r*.33,8,(.15,.24,.08)); G.leaves(c,r*.47,420,.17,[(.48,.62,.20),(.58,.70,.24),(.70,.76,.28),(.40,.54,.18)])
def rad(x,y,rz):
    G.push(T(x,y,0,rz=rz,rx=-9)); e=(.10,.11,.12); 
    for cx in(-.55,.55):
        a=np.linspace(0,2*np.pi,25); G.tube('stoff',np.c_[cx+.34*np.cos(a),0*a,.36+.34*np.sin(a)],.020,6,(.12,.11,.10)); [G.tube('metall',[(cx,0,.36),(cx+.33*math.cos(b),0,.36+.33*math.sin(b))],.004,3,(.6,.6,.6)) for b in np.arange(12)*np.pi/6]
    for p in([(-.55,0,.36),(-.2,0,.88)],[(-.55,0,.36),(-.05,0,.34)],[(-.05,0,.34),(-.22,0,.95)],[(-.05,0,.34),(.36,0,.86)],[(-.2,0,.88),(.36,0,.92)],[(.36,0,1.02),(.42,0,.75),(.55,0,.36)]): G.tube('metall',p,.018,6,e)
    G.box('holz',(-.24,0,1.0),(.28,.17,.07),.03,(.36,.20,.10)); G.tube('metall',[(.12,.28,.98),(.30,.24,1.05),(.36,0,1.05),(.30,-.24,1.05),(.12,-.28,.98)],.014,6,(.6,.6,.58)); G.pop()
def frucht(c,r,n,col,sq=(1,1,1)):
    """Kugel aus der Obstkiste, bekommt je nach Farbe die gemalte Schale von Apfel, Kohl oder Pflaume. Anderes wird eingefärbt."""
    o,g,b=col; feld=('apfel',(1,1,1)) if o>1.9*g and o>.5 else ('kohl',(1,1,1)) if g>o*1.05 and g>1.3*b else ('pflaume',(1,1,1)) if b>g*1.3 else ('kohl',(1,.80,.42)) if o>g and g>1.8*b and o<1.5*g else ('sandstein',np.minimum(np.array(col)*1.2,1),(.21,.59,.52,.73))   # Kartoffeln und Orangen: glatter Ausschnitt aus einem Stein
    with G.kram(feld[0],ton=feld[1],teil=(*feld,(0,1,0,1))[2]): G.ball('stoff',c,r,n,tuple(col),sq)
def kiste(x,y,z,rz,cols,s=.6):
    G.push(T(x,y,z,rz=rz)); k=(.62,.46,.30); f_=G.kram('kiste_alt' if rz<0 else 'kiste'); f_.__enter__(); [G.box('holz',(0,sy*s*.35,.06+.1*i),(s,.03,.085),.01,k) for i in range(3) for sy in(-1,1)]; [G.box('holz',(sx*s/2,0,.06+.1*i),(.03,s*.7,.085),.01,k) for i in range(3) for sx in(-1,1)]; G.box('holz',(0,0,.03),(s,s*.7,.04),.01,k)
    f_.__exit__()
    if cols: [frucht((R.uniform(-.42,.42)*s,R.uniform(-.28,.28)*s,.27+R.uniform(0,.07)),.068,7,np.array(cols[int(R.integers(len(cols)))])*R.uniform(.85,1.1),(1,1,.92)) for _ in range(34)]
    G.pop()
def fass(x,y):
    with G.kram('dauben',deckel='deckel',mal=2): G.lathe('holz',[(.27,0),(.33,.25),(.345,.45),(.33,.65),(.27,.9),(.24,.9),(.24,.85),(.01,.85)],(x,y,0),14,(.55,.38,.24))
    with G.kram('eisen',mal=2): [G.lathe('metall',[(r,z),(r,z+.05)],(x,y,0),14,(.25,.23,.21)) for r,z in((.315,.14),(.352,.38),(.352,.52),(.315,.72))]
def stand(x,y,rz,f,ware):
    G.push(T(x,y,0,rz=rz)); k=(.55,.40,.27); [G.box('holz',(sx*1.35,sy*.75,1.2 if sy>0 else 1.08),(.09,.09,2.4 if sy>0 else 2.16),.015,k) for sx in(-1,1) for sy in(-1,1)]
    n=8
    for i in range(n): a,b=-1.6+3.2*i/n,-1.6+3.2*(i+1)/n; c=f if i%2 else (.95,.91,.82); q=[(a,-1.15,2.02),(b,-1.15,2.02),(b,0,2.62),(a,0,2.62)]; G.add('stoff',[q,[(a,0,2.62),(b,0,2.62),(b,1.0,2.28),(a,1.0,2.28)],[(a,-1.15,1.80),(b,-1.15,1.80),(b,-1.15,2.02),(a,-1.15,2.02)]],None,c)
    G.box('holz',(0,-.25,.82),(2.8,1.1,.06),.015,k); [G.box('holz',(0,-.78,.18+.17*i),(2.8,.04,.15),.012,tuple(np.array(k)*R.uniform(.85,1.05))) for i in range(4)]
    for i,w in enumerate(ware): G.push(T(-1.0+.68*i,-.3,.86,rx=12)); kiste(0,0,0,0,w,.62); G.pop()
    G.pop()
def tisch(x,y,rz=0):
    G.push(T(x,y,0,rz=rz)); w=(.92,.88,.80); G.lathe('stoff',[(.44,.52),(.40,.74),(.01,.745)],n=14,col=w); G.tube('metall',[(0,0,0),(0,0,.72)],.03,6,(.15,.15,.15)); G.lathe('metall',[(.24,0),(.03,.06)],n=8,col=(.15,.15,.15)); G.lathe('neutral',[(.04,.745),(.05,.82),(.03,.82)],(.12,.05,0),8,(.95,.95,.92)); G.leaves((-.08,0,.88),.08,22,.04,[(.9,.3,.3),(.95,.8,.3),(.3,.45,.15)])
    for a in(20,140,260):
        G.push(T(math.cos(a*D2)*.78,math.sin(a*D2)*.78,0,rz=a-90)); k=(.45,.28,.17); [G.tube('holz',[(sx*.17,sy*.17,0),(sx*.15,sy*.15,.45)],.018,6,k) for sx in(-1,1) for sy in(-1,1)]; G.lathe('holz',[(.21,.44),(.22,.47),(.01,.48)],n=12,col=(.60,.42,.26)); q=np.linspace(0,np.pi,9); G.tube('holz',np.c_[.19*np.cos(q),.16+0*q,.46+.46*np.sin(q)**.6],.017,6,k); G.tube('holz',np.c_[.11*np.cos(q),.16+0*q,.46+.33*np.sin(q)**.6],.012,6,k); G.pop()
    G.pop()
def saeule(x,y):
    G.lathe('platten',[(.86,0),(.86,.22),(.74,.32)],(x,y,0),20,(.9,.85,.8)); G.lathe('putz',[(.70,.3),(.70,2.75)],(x,y,0),24,(.80,.74,.62)); G.lathe('metall',[(.74,2.72),(.86,2.82),(.84,2.92),(.62,3.1),(.42,3.45),(.12,3.65),(.05,3.75),(.06,3.9),(.01,4.0)],(x,y,0),20,(.22,.36,.30))
    for i,(k,z,s) in enumerate([(10,1.7,1),(11,1.7,1),(12,1.75,1),(13,1.6,1),(9,.95,.9),(10,.95,.8),(13,.9,.9),(12,.95,.8),(11,2.4,.7),(9,2.4,.7)]):
        a0=(i*83)%360*D2; da=.62*s; n=5; u,v=(k%4)/4,1-(k//4)/8; h=.40*s
        for j in range(n):
            a,b=a0+da*2*j/n,a0+da*2*(j+1)/n; ua,ub=u+.25*(j/n)*.99+.001,u+.25*((j+1)/n)*.99; q=.706+.003*(i%3); G.quad('schilder',[(x+q*math.cos(a),y+q*math.sin(a),z-h/1.1),(x+q*math.cos(b),y+q*math.sin(b),z-h/1.1),(x+q*math.cos(b),y+q*math.sin(b),z+h/1.1),(x+q*math.cos(a),y+q*math.sin(a),z+h/1.1)],[(ua,v-.123),(ub,v-.123),(ub,v-.002),(ua,v-.002)])
def karren(x,y,rz):
    G.push(T(x,y,0,rz=rz)); k=(.50,.34,.22); G.box('holz',(0,0,.78),(1.9,1.0,.06),.015,k); [G.box('holz',(0,sy*.5,.95+.17*i),(1.9,.04,.15),.012,k) for i in range(2) for sy in(-1,1)]; [G.box('holz',(sx*.95,0,.95+.17*i),(.04,1.0,.15),.012,k) for i in range(2) for sx in(-1,1)]
    for s in(-1,1):
        a=np.linspace(0,2*np.pi,21); G.tube('holz',np.c_[.52*np.cos(a),0*a+s*.62,.55+.52*np.sin(a)],.045,6,(.42,.27,.17)); [G.tube('holz',[(0,s*.62,.55),(.5*math.cos(b),s*.62,.55+.5*math.sin(b))],.022,5,(.55,.38,.24)) for b in np.arange(8)*np.pi/4]; G.beam((.9,s*.36,.74),(2.2,s*.30,.42),.07,.06,col=k)
    [G.lathe('stoff',[(.02,0),(.22,.02),(.27,.2),(.24,.5),(.10,.62),(.07,.66),(.13,.76),(.02,.74)],(a,b,.81),9,c) for a,b,c in((-.62,-.2,(.86,.76,.56)),(-.55,.27,(.78,.68,.5)),(0,-.15,(.90,.80,.60)),(.05,.3,(.82,.72,.54)),(.6,0,(.86,.75,.55)))]; G.pop()
def johannis(x,y):
    G.g='johannis'; B='bruchstein'; G.box(B,(x,y,14),(22,9,28),.1,(.92,.86,.82)); G.box('sandstein',(x,y,28.1),(22.6,9.6,.6),.1,(.95,.8,.72))
    for s,h in((-1,1.0),(1,1.18)):
        cx=x+s*6.6; G.lathe(B,[(4.4,28),(4.4,41),(4.7,41.3),(4.7,42)],(cx,y,0),8,(.95,.88,.82),22.5)
        for z in(31,36.5):
            for i in range(8): a=i*45*D2; G.push(T(cx+math.cos(a)*4.08,y+math.sin(a)*4.08,z,rz=i*45+90)); G.box('glas',(0,0,1.4),(1.1,.1,3.0),.02,(.08,.09,.11)); G.box('sandstein',(0,-.03,2.95),(1.5,.2,.3),.03,(.9,.7,.6)); [G.box('sandstein',(q*.65,-.03,1.4),(.24,.2,3.0),.03,(.9,.7,.6)) for q in(-1,1)]; G.pop()
        G.lathe('schiefer',[(4.95,41.8),(4.0,43.3),(2.6,44.6),(2.2,45.5),(2.2,48),(2.7,48.2),(1.9,49.6),(1.0,50.6),(.8,53*h),(.05,58*h)],(cx,y,0),8,(.72,.86,.88),22.5); G.ball('metall',(cx,y,58*h),.35,8,(.95,.72,.25))
    G.box('ziegel',(x,y+16,12),(16,24,24),.1); 
def boden():
    G.g='boden'; g=np.random.default_rng(4); n=96; q=np.linspace(-62,62,n+1); X,Y=np.meshgrid(q,q-10,indexing='ij'); Z=.05*np.sin(X*.23)*np.cos(Y*.19)+.025*np.sin(X*.7+1)*np.sin(Y*.6); r=np.hypot(X+2,Y+14.5); Z*=np.clip((r-5)/6,0,1)*np.clip(np.minimum(abs(X-23),1e9)/3,0,1); Z-=.03
    C=.86+.10*np.sin(X*.31+1.2)*np.sin(Y*.27)+g.uniform(-.05,.05,X.shape); V=np.stack([X,Y,Z],2); c=np.stack([C,C*.98,C*.94],2); f=lambda A:np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,4,3); P=f(V); G.add('pflaster',P,P[...,:2]/2.2,f(c))
def gehweg(x0,x1,y0,y1): G.box('platten',((x0+x1)/2,(y0+y1)/2,-.02),(x1-x0,y1-y0,.22),.03,(.98,.94,.88))
def gully(x,y): G.lathe('metall',[(.42,.03),(.40,.05),(.01,.05)],(x,y,0),18,(.34,.30,.27)); [G.box('metall',(x+q,y,.055),(.04,.62,.02),.004,(.16,.14,.13)) for q in np.arange(-.24,.3,.12)]
CR=(.98,.91,.76);OK=(.95,.76,.46);RO=(.90,.62,.50);SA=(.80,.84,.68);WE=(.98,.95,.88);BL=(.70,.80,.84);GE=(.98,.85,.52)
BAENKE=((-22.5,-16.2,0),(-22.5,-10.6,180))
def alles():
    boden(); rathaus(); johannis(0,44)
    G.W=np.eye(4); brunnen(-2,-14.5); G.g='deko'
    # Nordzeile (rechts), Front nach -X
    y=-37.; N=[(8.4,3,OK,DK,dict(schild=0,ecol=(.36,.20,.12),markise=(.78,.24,.16),gauben=2,laden=(.24,.38,.30),licht=True)),(7.0,3,WE,OX,dict(front='giebel',schild=3,ecol=(.16,.22,.36))),(9.2,2,SA,DK,dict(schild=2,ecol=(.46,.13,.11),markise=(.72,.18,.15),gauben=3,laden=(.62,.24,.16),licht=True)),(6.6,3,CR,SCHW,dict(front='giebel',erd='tuer',laden=(.26,.34,.42))),(8.0,3,RO,DK,dict(schild=5,ecol=(.34,.22,.12),gauben=2,laden=(.22,.32,.26))),(9.0,2,CR,OX,dict(erd='tuer',gauben=3))]
    for i,(w,k,inf,hz,kw) in enumerate(N): haus(T(24.5,y+w,0,rz=-90),w,9,k,inf,hz,name=f'nord{i}',dcol=[(1,1,1),(.92,.86,.84),(1.0,.92,.86)][i%3],**kw); y+=w+.06
    # Südzeile (links), Front nach +X
    y=-37.; N=[(9.0,3,CR,DK,dict(schild=1,ecol=(.14,.28,.23),gauben=2,markise=(.20,.42,.32))),(7.2,3,BL,SCHW,dict(front='giebel',schild=4,ecol=(.15,.14,.14))),(8.4,2,GE,OX,dict(schild=6,ecol=(.84,.80,.70),gauben=2,laden=(.55,.20,.15))),(7.0,3,WE,DK,dict(front='giebel',erd='tuer',laden=(.22,.36,.26))),(8.2,2,OK,DK,dict(schild=15,ecol=(.28,.20,.14),gauben=2)),(8,3,SA,OX,dict(erd='tuer',gauben=2))]
    for i,(w,k,inf,hz,kw) in enumerate(N): haus(T(-31.5,y,0,rz=90),w,9,k,inf,hz,name=f'sued{i}',dcol=[(.95,.88,.86),(1,1,1)][i%2],**kw); y+=w+.06
    # Ostzeile, Front nach +Y
    x=20.; N=[(9.4,3,WE,(.62,.58,.50),dict(mansard=True,schild=7,ecol=(.30,.20,.13),gauben=3,laden=(.30,.42,.36))),(7.2,3,RO,DK,dict(front='giebel',schild=9 if 0 else 5,ecol=(.20,.30,.36))),(8.8,2,CR,DK,dict(gauben=3,schild=2,ecol=(.20,.30,.24),markise=(.24,.40,.52))),(7.0,3,OK,OX,dict(front='giebel',erd='tuer',laden=(.26,.36,.30))),(9.4,3,SA,DK,dict(gauben=2,schild=3,ecol=(.38,.16,.12)))]
    for i,(w,k,inf,hz,kw) in enumerate(N): haus(T(x,-43,0,rz=180),w,9,k,inf,hz,name=f'ost{i}',**kw); x-=w+.06
    # Hintergrund am Straßenende
    haus(T(16,34,0),9,9,3,CR,DK,erd='tuer',name='hinten0'); haus(T(25.2,33,0),9,9,2,RO,OX,erd='tuer',name='hinten1',gauben=3); haus(T(-31,30,0),9.5,9,3,OK,DK,erd='tuer',name='hinten2'); haus(T(-21,32,0),8,9,2,WE,SCHW,erd='tuer',name='hinten3')
    G.g='boden2'; gehweg(22.6,25,-38,12.6); gehweg(-32,-29.6,-38,12.4); gehweg(-24,21,-43.6,-41.2)
    G.g='deko'
    for p in((21.9,-31),(21.9,-15),(21.9,1),(-28.9,-24),(-28.9,-7),(-9,-40.6),(9,-40.6)): laterne(*p)
    stand(13.0,-14.5,-60,(.76,.22,.16),[[(.80,.16,.12),(.70,.24,.12)],[(.90,.52,.14)],[(.44,.58,.20),(.56,.68,.26)],[(.62,.48,.30)]]); stand(14.2,-20.6,-85,(.22,.42,.34),[[(.92,.80,.30)],[(.46,.16,.34)],[(.80,.16,.12)],[(.50,.62,.24)]])
    kiste(10.7,-13.1,0,20,[(.90,.52,.14)]); kiste(10.75,-12.95,.32,5,[(.44,.58,.20)]); kiste(11.5,-18.6,0,-15,[(.62,.48,.30)]); fass(15.6,-11.9); fass(16.2,-12.5); karren(8.2,-22.5,24)
    for p in((20.2,-18.6,10),(20.3,-15.6,50),(18.3,-17.2,80),(20.1,-21.3,30)): tisch(*p)
    saeule(-17.5,-22.5); baum(-22.5,-13.5); baum(-22.8,-29,7.8,2.4); baum(17.5,-34,8.2,2.6)
    rad(5.6,-3.75,3); rad(-24.6,-13.2,80); rad(22.3,-27.2,88); gully(4,-27); gully(-14,-9); gully(16,-6)
    for bx,by,rz in(BAENKE):
        G.push(T(bx,by,0,rz=rz)); [G.box('holz',(0,-.2+.14*i,.45),(1.8,.12,.05),.015,(.34,.42,.30)) for i in range(3)]; [G.box('holz',(0,.18+.04*i,.62+.15*i),(1.8,.045,.12),.015,(.34,.42,.30)) for i in range(2)]; [G.tube('metall',[(s*.75,-.22,0),(s*.75,-.2,.44),(s*.75,.14,.44),(s*.75,.26,.86)],.028,6,(.13,.15,.14)) for s in(-1,1)]; G.pop()
    # Verbotsschild am Brunnen
    G.push(T(2.9,-19.6,0,rz=18)); G.box('holz',(0,.06,.85),(.10,.08,1.7),.015,(.35,.25,.17)); G.box('holz',(0,0,1.42),(1.12,.05,.62),.015,(.35,.25,.17)); G.quad('schilder',[(-.52,-.03,1.15),(.52,-.03,1.15),(.52,-.03,1.69),(-.52,-.03,1.69)],[(.002,1-.25-.123),(.248,1-.25-.123),(.248,1-.25-.002),(.002,1-.25-.002)]); G.pop()
    for i in range(16):   # Tauben
        a=R.uniform(0,6.28); q=R.uniform(6.2,9); X,Y=-2+q*math.cos(a),-14.5+q*math.sin(a); G.push(T(X,Y,.0,rz=R.uniform(0,360))); c=[(.52,.55,.62),(.62,.62,.66),(.80,.76,.72)][i%3]; G.ball('stoff',(0,0,.12),.085,8,c,(.75,1.35,.85)); G.ball('stoff',(0,-.11,.21),.042,7,(.32,.42,.44)); G.tube('stoff',[(0,.09,.13),(0,.22,.12)],[.04,.02],5,c); G.tube('stoff',[(0,-.145,.21),(0,-.18,.20)],[.012,.003],4,(.8,.6,.4)); G.pop()
