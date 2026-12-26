# ================= Bauteile für Universitätsbauten, Synagoge, Reitstall =================
g('rundfenster')   # Einheit 1 x 1, echt etwa 1.3 x 2.9; Kämpfer bei .776
einheit(1.3,2.9); R=.65; zk=2.9-R; t=np.linspace(0,np.pi,11); B_=[(-R*math.cos(a),zk+R*math.sin(a)) for a in t]
for a,b in zip(B_,B_[1:]): G.add('glas',np.array([[(0,-.014,zk),(b[0],-.014,b[1]),(a[0],-.014,a[1])][::-1]]),np.array([[(.5,.78),(a[0]/1.3+.5,a[1]/2.9),(b[0]/1.3+.5,b[1]/2.9)]]))
G.quad('glas',[(-R,-.014,0),(R,-.014,0),(R,-.014,zk),(-R,-.014,zk)],[(0,0),(1,0),(1,.78),(0,.78)]); pg=[(-R,0)]+B_+[(R,0)]
for a,b in zip(pg,pg[1:]): s=1.12; G.beam((a[0]*s,-.07,zk+(a[1]-zk)*(s if a[1]>zk else 1)),(b[0]*s,-.07,zk+(b[1]-zk)*(s if b[1]>zk else 1)),.17,.16,'stein',(1,1,1),.02); G.beam((a[0]*.955,-.04,zk+(a[1]-zk)*(.955 if a[1]>zk else 1)),(b[0]*.955,-.04,zk+(b[1]-zk)*(.955 if b[1]>zk else 1)),.06,.06,'holz',EN,.008)
G.box('holz',(0,-.04,zk*.5),(.07,.06,zk),.01,EN); G.box('holz',(0,-.04,zk),(1.24,.06,.07),.01,EN); [G.box('holz',(0,-.035,z),(1.24,.045,.04),.006,EN) for z in(.75,1.5)]; ring('holz',(0,-.05,zk+.26),.22,.028,EN,12,'y'); G.box('stein',(0,-.11,-.07),(1.66,.24,.14),.03,(1,1,1)); G.pop()
def bogenmod(n,b,h,rahmen,torcol,fach,fratze=False):
    g(n); R=b/2; zk=h-R; t=np.linspace(0,np.pi,13); B_=[(-R*math.cos(a),zk+R*math.sin(a)) for a in t]
    for a,b2 in zip(B_,B_[1:]): G.add('glasklar' if fach else 'holz',np.array([[(0,-.02,zk),(b2[0],-.02,b2[1]),(a[0],-.02,a[1])][::-1]]),None,(1,1,1) if fach else torcol)
    G.quad('holz',[(-R,-.02,0),(R,-.02,0),(R,-.02,zk),(-R,-.02,zk)],None,torcol); [G.beam((0,-.05,zk),(math.cos(a)*R*.95,-.05,zk+math.sin(a)*R*.95),.05,.05,'holz',torcol,.01) for a in np.linspace(.5,np.pi-.5,4)] if fach else None
    for s in(-1,1):
        G.box('holz',(s*R*.5,-.05,zk*.28),(R*.72,.06,zk*.42),.03,tuple(min(q*1.25,1) for q in torcol)); G.box('holz',(s*R*.5,-.05,zk*.74),(R*.72,.06,zk*.40),.03,tuple(min(q*1.25,1) for q in torcol))
    G.box('holz',(0,-.06,zk*.5),(.09,.08,zk),.015,torcol); G.box('holz',(0,-.06,zk),(b,.09,.10),.015,torcol); f=rahmen
    n_=9
    for i in range(n_):   # Keilsteine
        a0,a1=np.pi*i/n_+.012,np.pi*(i+1)/n_-.012; am=(a0+a1)/2; q=1.10 if i==n_//2 else 1; r0,r1=R*.99,R+f*q; p=lambda r,a,y:(-math.cos(a)*r,y,zk+math.sin(a)*r); d=-.16 if i!=n_//2 else -.24; C=(1,1,1) if i%2 else (.92,.90,.90)
        G.add('stein',[[p(r1,a0,d),p(r0,a0,d),p(r0,a1,d),p(r1,a1,d)],[p(r0,a0,d),p(r0,a0,0),p(r0,a1,0),p(r0,a1,d)],[p(r1,a1,d),p(r1,a1,0),p(r1,a0,0),p(r1,a0,d)]],None,C)
    k=max(3,int(zk/.55))
    for s in(-1,1):
        for i in range(k): bb=f*(1.0 if i%2 else .82); G.box('stein',(s*(R+bb/2),-.08,zk*(i+.5)/k),(bb,.16,zk/k-.025),.03,(1,1,1) if i%2 else (.93,.91,.91))
        G.box('stein',(s*(R+f*.45),-.11,zk),(f*1.05,.22,.16),.03,(1,1,1))
    if fratze: G.ball('stein',(0,-.30,h+f*.55),.22,8,(.95,.92,.88),(1,.7,1.25)); [G.ball('stein',(s*.09,-.42,h+f*.62),.05,6,(.7,.66,.64)) for s in(-1,1)]; G.box('stein',(0,-.44,h+f*.36),(.18,.05,.05),.015,(.6,.55,.54))
    G.pop() if False else None
bogenmod('reittor',3.0,5.4,.5,(.42,.31,.24),False,True); bogenmod('bogentuer',1.6,3.3,.34,(.40,.28,.22),True); bogenmod('hoftor',2.4,4.0,.42,(.24,.25,.29),True)
g('saeule_kor')    # Säule 1 hoch = 5.6 m, Durchmesser .6
einheit(1,5.6); G.lathe('stein',[(.40,0),(.40,.14),(.36,.20),(.33,.26),(.30,.34),(.30,1.8),(.265,4.95),(.30,5.0),(.29,5.05),(.34,5.25),(.44,5.46)],n=14,col=(1,1,1)); G.box('stein',(0,0,5.53),(.95,.95,.14),.02,(1,1,1)); [G.box('stein',(math.cos(a)*.33,math.sin(a)*.33,5.22),(.14,.14,.26),.05,(.95,.93,.90)) for a in np.arange(8)*np.pi/4]; G.pop()
def person(col,fl=False,sitz=False,z=0,arm=1):
    if sitz: G.lathe('stein',[(.34,0),(.36,.25),(.26,.5),(.22,.8),(.25,1.0),(.10,1.12)],n=9,col=col,sq=(1.35,.8)); G.ball('stein',(0,-.05,1.24),.13,7,col); G.tube('stein',[(.2,0,.95),(.42,-.1,.7),(.55,-.12,.45)],[.07,.06,.05],6,col); return
    G.lathe('stein',[(.28,0),(.25,.25),(.21,.75),(.19,1.0),(.25,1.28),(.22,1.42),(.08,1.52)],n=10,col=col,sq=(1,.8)); G.ball('stein',(0,-.03,1.64),.13,8,col); G.tube('stein',[(-.22,0,1.38),(-.36,-.08,1.05),(-.20,-.22,.95)],[.07,.06,.05],6,col); G.tube('stein',[(.22,0,1.38),(.40,-.05,1.55),(.46,-.05,1.95)] if arm else [(.22,0,1.38),(.34,-.06,1.05),(.28,-.10,.75)],[.07,.06,.05],6,col)
    if fl: [G.add('stein',[[(s*.10,.12,1.35),(s*.62,.16,1.75),(s*.72,.16,1.25),(s*.20,.12,.75)][::s]],None,tuple(q*.94 for q in col)) for s in(-1,1)]; [G.add('stein',[[(s*.10,.12,1.35),(s*.62,.16,1.75),(s*.72,.16,1.25),(s*.20,.12,.75)][::-s]],None,tuple(q*.94 for q in col)) for s in(-1,1)]
g('figur_steht'); person((1,1,1),arm=0); g('figur_fluegel'); person((1,1,1),True); g('figur_sitzt'); person((1,1,1),sitz=True)
g('figur_nische'); G.box('stein',(0,.02,.15),(.6,.5,.3),.03,(1,1,1)); G.push(T(0,0,.3)); person((.95,.93,.90),arm=0); G.pop()
g('statue_baldachin'); G.lathe('stein',[(.24,0),(.24,.1),(.15,.16),(.15,1.1),(.26,1.25),(.26,1.35)],n=9,col=(1,1,1)); G.push(T(0,0,1.35)); person((.90,.88,.86),arm=0); G.pop(); G.lathe('stein',[(.34,3.30),(.36,3.42),(.22,3.55),(.08,3.95),(.001,4.05)],n=8,col=(1,1,1))
g('palmette')      # 1 breit, .7 hoch
for i in range(9): a=np.pi*(i+.5)/9; r=.42+.22*math.sin(a)**2; d=np.array([math.cos(a),0,math.sin(a)]); G.tube('stein',[tuple(d*.06),tuple(d*r*.6),tuple(d*r+np.array([.05*math.copysign(1,math.cos(a)) if abs(math.cos(a))>.2 else 0,0,-.02]))],[.03,.055,.03],6,(1,1,1))
G.box('stein',(0,0,-.02),(.9,.16,.12),.03,(1,1,1))
g('koenigswappen') # 4.6 breit, 1.9 hoch
G.push(T(0,-.10,.85,rx=90)); G.lathe('stein',[(.62,-.05),(.66,.05),(.58,.10),(.001,.12)],n=14,col=(1,1,1),sq=(.85,1.05)); G.pop(); G.box('stein',(0,-.24,.85),(.05,.03,1.1),.01,(.75,.70,.66)); G.box('stein',(0,-.24,.85),(.95,.03,.05),.01,(.75,.70,.66))
G.lathe('stein',[(.30,1.55),(.36,1.72),(.30,1.72),(.24,1.85),(.001,2.0)],(0,-.10,0),10,(1,1,1)); [G.ball('stein',(math.cos(a)*.33,-.10+math.sin(a)*.2,1.78),.06,5,(1,1,1)) for a in np.linspace(3.3,6.1,5)]
for s in(-1,1):
    c=(1,1,1); G.tube('stein',[(s*1.55,-.10,.35),(s*1.35,-.12,.75),(s*1.05,-.14,1.15)],[.24,.21,.20],8,c); G.ball('stein',(s*.98,-.16,1.42),.20 if s<0 else .16,8,c); [G.tube('stein',[(s*1.12,-.16,1.0+.15*k),(s*.86,-.20,1.0+.22*k),(s*.70,-.20,1.12+.2*k)],[.08,.06,.05],6,c) for k in(0,1)]; [G.tube('stein',[(s*1.5,-.12-.05*k,.4),(s*(1.35+.35*k),-.16,.2),(s*(1.2+.4*k),-.18,.02)],[.12,.09,.07],6,c) for k in(0,1)]; G.tube('stein',[(s*1.72,-.08,.35),(s*2.05,-.08,.55),(s*1.95,-.08,1.0),(s*2.15,-.08,1.15)],[.06,.05,.05,.07],6,c)
    if s<0: G.ball('stein',(s*1.05,-.10,1.36),.27,7,(.88,.84,.80),(1,.6,1))
    else: G.lathe('stein',[(.035,0),(.001,.5)],(s*.95,-.2,1.52),6,c)
G.tube('stein',[(-1.7,-.12,-.02),(-.6,-.14,-.10),(0,-.14,-.02),(.6,-.14,-.10),(1.7,-.12,-.02)],[.08]*5,6,(.95,.92,.88))
g('obelisk'); G.box('stein',(0,0,.2),(.6,.6,.4),.04,(1,1,1)); G.lathe('stein',[(.32,.4),(.20,2.1),(.001,2.4)],n=4,rot=45,col=(1,1,1))
# Bogenlampe am hohen Mast mit Querarm, wie auf den Marktfotos von 1928 und 1930 vor dem Rathaus
em_=(.16,.19,.18); g('bogenlampe'); G.lathe('metall',[(.30,0),(.30,.16),(.20,.30),(.17,.95),(.21,1.02),(.11,1.18),(.085,3.2),(.12,3.26),(.07,3.36),(.05,7.2),(.09,7.26),(.03,7.44),(.012,7.9)],n=12,col=em_)
G.tube('metall',[(0,0,6.3),(0,-.35,6.95),(0,-.95,7.25),(0,-1.55,7.18)],.032,7,em_); G.tube('metall',[(0,0,6.95),(0,-.6,6.95),(0,-1.0,7.22)],.016,6,em_); G.tube('metall',[(0,-1.5,7.2),(0,-1.5,6.72)],.012,5,em_)
G.lathe('metall',[(.03,6.74),(.10,6.70),(.13,6.58),(.27,6.50),(.28,6.46),(.13,6.47)][::-1],(0,-1.5,0),14,em_); G.lathe('licht',[(.02,6.02),(.11,6.06),(.175,6.18),(.185,6.30),(.14,6.46)],(0,-1.5,0),14,(1,.86,.60)); G.ball('metall',(0,-1.5,6.01),.03,6,em_)
g('kandelaber'); G.lathe('metall',[(.22,0),(.22,.12),(.10,.22),(.07,1.0),(.10,1.06),(.055,1.15),(.045,2.5),(.09,2.56),(.05,2.7)],n=10,col=(.25,.26,.29)); G.lathe('metall',[(.05,2.64),(.13,2.70),(.13,2.74),(.02,2.74)],n=6,col=(.25,.26,.29)); G.lathe('licht',[(.10,2.735),(.17,3.15)],n=6,col=(1,.86,.56)); [G.tube('metall',[(math.cos(a)*.105,math.sin(a)*.105,2.72),(math.cos(a)*.178,math.sin(a)*.178,3.16)],.013,5,(.25,.26,.29)) for a in np.radians(np.arange(6)*60)]; G.lathe('metall',[(.01,3.13),(.215,3.13),(.215,3.17),(.20,3.17)],n=6,col=(.25,.26,.29)); G.lathe('metall',[(.21,3.15),(.18,3.2),(.06,3.42),(.02,3.55),(.001,3.75)],n=6,col=(.25,.26,.29))
g('zinnenturm'); G.lathe('stein',[(.35,0),(.35,.86),(.42,.88),(.52,.94),(.52,.97)],n=12,col=(1,1,1)) if 0 else None
g('zackengiebel')  # nichts, Platzhalter für Kammsteine
G.lathe('stein',[(.10,0),(.12,.10),(.001,.34)],n=4,rot=45,col=(1,1,1))
# --- Holztore der Bürgerhäuser: Blatt und Bogen getrennt, damit beide eigene Farben bekommen (Einheit 1 x 1, echt 3 x 3.4)
def bogenlinie(spitz,b,h,n=12):
    R=b/2
    if spitz: hb=R*1.15; zk=h-hb; r=(R*R+hb*hb)/(2*R); a1=math.atan2(hb,r-R) if r>R else math.pi/2; t=np.linspace(0,a1,n//2+1); L=[(-R+r-r*math.cos(a),zk+r*math.sin(a)) for a in t]; return zk,L+[(-x,z) for x,z in L[::-1][1:]]
    zk=h-R; t=np.linspace(0,np.pi,n+1); return zk,[(-R*math.cos(a),zk+R*math.sin(a)) for a in t]
for nm,sp in(('rund',False),('spitz',True)):
    zk,L=bogenlinie(sp,2.4,3.1); g('torblatt_'+nm); einheit(3.,3.4)
    for a,b in zip(L,L[1:]): G.add('holz',np.array([[(0,-.03,zk),(b[0],-.03,b[1]),(a[0],-.03,a[1])][::-1]]),None,(1,1,1))
    G.quad('holz',[(-1.2,-.03,0),(1.2,-.03,0),(1.2,-.03,zk),(-1.2,-.03,zk)]); [G.box('holz',(-1.05+.3*i,-.05,zk*.5),(.27,.05,zk),.012,(1,1,1) if i%2 else (.88,.86,.84),along=2) for i in range(8)]; [G.box('metall',(s*.62,-.085,z),(.95,.02,.07),.006,(.30,.29,.33)) for s in(-1,1) for z in(.45,zk-.25)]; G.pop()
    g('torbogen_'+nm); einheit(3.,3.4); pg=[(-1.2,0)]+L+[(1.2,0)]
    for k,(w_,y_,c_) in enumerate(((.26,.20,(1,1,1)),(.10,.27,(1.25,1.2,1.1)))):
        o_=.13 if k==0 else .23
        for a,b in zip(pg,pg[1:]): f=lambda q:(q[0]*(1+o_/1.2),-y_/2,q[1]+(o_*max(0,(q[1]-zk))/(3.1-zk) if q[1]>zk else 0)); G.beam(f(a),f(b),w_,y_,'holz',c_,.02)
    G.pop()
