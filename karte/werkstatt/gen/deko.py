# ================= Kleinteile nach recherche/deko.json; Vorderseite -y, Ursprung unten Mitte =================
H1=(.66,.48,.31); H2=(.55,.40,.27); H3=(.78,.62,.42); HD=(.42,.31,.25); EI=(.24,.23,.27); ZI=(.66,.69,.71); ZD=(.50,.54,.57); JU=(.76,.64,.44); GO=(.88,.69,.33); LE=(.93,.90,.81); RO=(.74,.24,.18); GR=(.28,.42,.33); BL=(.30,.42,.56)
rz=np.random.default_rng(77); cyl=lambda m,p,q,r,n=6,c=H2,r2=None: G.tube(m,[p,q],[r,r if r2 is None else r2],n,c); kugel=lambda m,c,r,col,n=7,sq=(1,1,1): G.ball(m,c,r,n,col,sq)
def ring(m,c,r,d,col,n=12,ax='z',a0=0,a1=360):
    t=np.radians(np.linspace(a0,a1,n+1)); s,k=np.sin(t)*r,np.cos(t)*r; o=0*t; P={'z':np.c_[k,s,o],'y':np.c_[k,o,s],'x':np.c_[o,k,s]}[ax]; G.tube(m,P+np.array(c),d,5,col)
def rad_(c,r,ax='x',n=8,col=(.50,.33,.22)):
    ring('holz',c,r,.045,col,14,ax); ring('metall',c,r+.035,.022,EI,14,ax); kugel('holz',c,.09,col,6)
    for i in range(n): a=i*2*np.pi/n; d=np.array([0,np.cos(a),np.sin(a)] if ax=='x' else [np.cos(a),0,np.sin(a)]); cyl('holz',c,np.array(c)+d*r,.026,5,col)
def lat(c,s,col=H1,b=.012,rot=0): G.push(T(*c,rz=rot)); G.box('holz',(0,0,0),s,b,col); G.pop()
def tuch(P,frei,col,mat='tuch'):   # P (n,m,3), frei (n,m) 0 fest .. 1 frei
    P=np.asarray(P,float); f=np.asarray(frei,float); n,m=P.shape[:2]; U=np.stack([np.broadcast_to(np.arange(m)*.35,(n,m)),1-f],-1); q=[];u=[]
    for i in range(n-1):
        for j in range(m-1): q.append([P[i,j],P[i,j+1],P[i+1,j+1],P[i+1,j]]); u.append([U[i,j],U[i,j+1],U[i+1,j+1],U[i+1,j]])
    G.add(mat,q,u,col)
def kiste1(c,s,rot=0,col=H1,voll=None,nf=22):
    b,t,h=s; G.push(T(*c,rz=rot)); f_=G.kram('kiste_alt' if col==H2 else 'kiste'); f_.__enter__(); G.box('holz',(0,0,.02),(b,t,.03),.006,col)
    for z in(h*.28,h*.76): [G.box('holz',(0,q*(t/2-.012),z),(b,.022,h*.38),.007,col) for q in(-1,1)]; [G.box('holz',(q*(b/2-.012),0,z),(.022,t-.04,h*.38),.007,tuple(v*.9 for v in col)) for q in(-1,1)]
    [G.box('holz',(q*(b/2-.03),w*(t/2-.035),h/2),(.04,.04,h),.006,tuple(v*.85 for v in col)) for q in(-1,1) for w in(-1,1)]
    f_.__exit__()
    if voll:
        for i in range(nf): x,y=rz.uniform(-.42,.42)*b,rz.uniform(-.38,.38)*t; f=voll[i%len(voll)]; stadt.frucht((x,y,h*.80+rz.uniform(0,.05)),rz.uniform(.038,.055)*(1 if len(voll)>1 else 1.6),6,np.array(f)*rz.uniform(.85,1.12))
    G.pop()
g=lambda n:setattr(G,'g',n)
# --- gross
g('baeckerkarren'); G.box('holz',(0,0,.74),(1.12,.76,.52),.03,(.93,.85,.66)); [G.box('holz',(0,-.39,z),(1.16,.04,.05),.01,(.62,.24,.17)) for z in(.50,.98)]; [G.box('holz',(x,-.39,.74),(.05,.04,.5),.01,(.62,.24,.17)) for x in(-.55,0,.55)]
G.box('holz',(.28,0,1.03),(.60,.82,.05),.012,(.62,.24,.17)); G.push(T(-.28,.38,1.02,rx=62)); G.box('holz',(0,-.38,0),(.58,.78,.04),.012,(.62,.24,.17)); G.pop(); rad_((-.05,-.45,.40),.36,'y'); rad_((-.05,.45,.40),.36,'y'); [cyl('holz',(.55,s*.3,.86),(1.05,s*.3,.98),.024,6,H2) for s in(-1,1)]; cyl('holz',(1.05,-.32,.98),(1.05,.32,.98),.024,6,H2); cyl('holz',(.45,0,.5),(.52,0,.02),.03,5,HD)
for i in range(7): G.push(T(-.45+.055*i,rz.uniform(-.2,.2),1.02+.04*(i%2),rz=rz.uniform(-60,60))); kugel('stoff',(0,0,0),.075,(.80,.52,.27),7,(1.9,1,.8)); G.pop()
g('leiterwagen'); G.box('holz',(0,0,.78),(2.4,.9,.06),.015,H2); [G.box('holz',(x,0,.70),(.10,1.0,.10),.02,HD) for x in(-.85,.85)]
for s in(-1,1):
    for z,o in((.82,.46),(1.44,.66)): cyl('holz',(-1.25,s*o,z),(1.25,s*o,z),.036,6,H1)
    [cyl('holz',(x,s*.45,.80),(x,s*.67,1.50),.020,5,H3) for x in np.linspace(-1.1,1.1,9)]; rad_((-.85,s*.62,.38),.34,'y'); rad_((.85,s*.62,.46),.42,'y',10)
cyl('holz',(-1.2,0,.66),(-2.1,.1,.08),.045,6,H2)
g('pritschenwagen'); G.box('holz',(0,0,.90),(2.8,1.5,.08),.02,(.46,.37,.31)); [G.box('holz',(0,s*.74,1.04),(2.8,.04,.20),.012,(.50,.24,.18)) for s in(-1,1)]; G.box('holz',(1.38,0,1.04),(.04,1.5,.2),.012,(.50,.24,.18)); G.box('holz',(-1.2,0,1.36),(.35,1.3,.06),.015,H2); [G.box('holz',(-1.2,s*.5,1.14),(.3,.08,.40),.015,HD) for s in(-1,1)]
for s in(-1,1): rad_((-.95,s*.86,.42),.38,'y',10,(.58,.24,.18)); rad_((.95,s*.86,.42),.38,'y',10,(.58,.24,.18))
cyl('holz',(-1.4,0,.7),(-2.2,0,.10),.05,6,H2)
g('bollerwagen'); G.box('holz',(0,0,.32),(.85,.45,.04),.01,H3); [G.box('holz',(0,s*.22,.44),(.85,.03,.22),.01,H3) for s in(-1,1)]; [G.box('holz',(s*.41,0,.44),(.03,.42,.22),.01,H1) for s in(-1,1)]
for x in(-.28,.28):
    for s in(-1,1): G.push(T(x,s*.27,.15,rx=90)); G.lathe('holz',[(.001,.03),(.14,.03),(.14,-.03),(.001,-.03)],n=10,col=(.58,.36,.24)); G.pop()
cyl('holz',(-.42,0,.28),(-1.05,.05,.62),.018,5,H2); cyl('holz',(-1.05,-.10,.62),(-1.05,.20,.62),.018,5,H2)
g('kistenstapel'); kiste1((-.33,.0,0),(.60,.42,.32),3,H1,[(.78,.26,.18),(.70,.62,.24)]); kiste1((.34,-.03,0),(.60,.42,.32),-7,H3); kiste1((-.12,.02,.32),(.60,.42,.32),9,H2,[(.50,.64,.30)],9); kiste1((-.05,.0,.64),(.46,.34,.26),-14,H3)
g('holzstapel'); f_=G.kram('rinde',deckel='stirn'); f_.__enter__()
for j in range(7):
    for i in range(12-(j%2)-(2 if j==6 else 0)):
        x=-.84+.152*i+(.076 if j%2 else 0)+rz.uniform(-.01,.01); z=.075+.135*j; q=rz.uniform(.062,.078); G.push(T(x,rz.uniform(-.03,.03),z,rx=90)); c_=np.array((.52,.40,.30))*rz.uniform(.85,1.15); G.lathe('holz',[(q,-.20),(q,.20)],n=7,col=tuple(c_),rot=rz.uniform(0,90)); G.lathe('holz',[(q,.20),(.001,.205)],n=7,col=tuple(np.array((.88,.72,.48))*rz.uniform(.85,1.08))); G.pop()
[cyl('holz',(s*.95,y,0),(s*.98,y,1.15),.035,6,HD) for s in(-1,1) for y in(-.12,.12)]; f_.__exit__()
g('regentonne'); f_=G.kram('tonne',deckel='deckel',mal=2); f_.__enter__(); G.lathe('holz',[(.27,0),(.31,.45),(.29,.95),(.25,.95),(.25,.86)],n=14,col=H2); f_.__exit__(); G.lathe('wasser',[(.25,.86),(.001,.86)],n=14,col=(.35,.45,.48)); f_=G.kram('eisen',mal=2); f_.__enter__(); [G.lathe('metall',[(r+.012,z),(r+.012,z+.05)],n=14,col=EI) for z,r in((.10,.283),(.45,.31),(.82,.297))]; f_.__exit__()
g('buecherkarren'); BU=[(.60,.24,.19),(.27,.36,.50),(.80,.67,.43),(.34,.46,.35),(.52,.36,.26)]
for z,y in((.55,-.18),(.86,.10)):
    G.push(T(0,y,z,rx=22)); f_=G.kram('wagen'); f_.__enter__(); G.box('holz',(0,0,-.02),(1.5,.34,.03),.01,(.38,.49,.39)); G.box('holz',(0,-.17,.05),(1.5,.03,.12),.01,(.38,.49,.39)); f_.__exit__(); f_=G.kram('buch'); f_.__enter__(); x=-.70
    while x<.68: b,h=rz.uniform(.03,.055),rz.uniform(.17,.25); G.push(T(x+b/2,-.02,0,ry=rz.choice([0,0,0,0,0,0,14]))); c_=BU[int(rz.integers(5))]; G.box('stoff',(0,0,h/2),(b,.17,h),.004,c_); G.pop(); x+=b+.004
    f_.__exit__(); G.pop()
f_=G.kram('wagen'); f_.__enter__(); [G.box('holz',(s*.72,y,.45),(.05,.05,.9),.01,(.34,.44,.35)) for s in(-1,1) for y in(-.25,.25)]; f_.__exit__(); rad_((-.55,-.32,.16),.13,'y',5); rad_((-.55,.32,.16),.13,'y',5)
for nm,ca,cb in(('marktschirm',(.90,.82,.62),(.82,.74,.55)),('marktschirm2',(.36,.52,.44),(.90,.84,.68)),('marktschirm3',(.76,.32,.24),(.90,.84,.68))):
    g(nm); G.push(T(0,0,0,rx=2.5,ry=2)); cyl('holz',(0,0,0),(0,0,2.55),.035,7,H1); [G.box('holz',(0,0,.05),(1.0,.09,.08),.02,HD),G.box('holz',(0,0,.05),(.09,1.0,.08),.02,HD)]
    for i in range(8):
        a,b=i*np.pi/4,(i+1)*np.pi/4; p=lambda q,r,z:(math.cos(q)*r,math.sin(q)*r,z); m=(a+b)/2; C_=ca if i%2 else cb
        tuch([[p(a,.02,2.56),p(m,.02,2.56),p(b,.02,2.56)],[p(a,.75,2.30),p(m,.70,2.25),p(b,.75,2.30)],[p(a,1.35,2.02),p(m,1.27,1.98),p(b,1.35,2.02)],[p(a,1.36,1.84),p(m,1.28,1.77),p(b,1.36,1.84)]],[[0]*3,[.05]*3,[.25]*3,[.8]*3],C_); cyl('holz',(0,0,2.46),p(a,1.32,2.03),.012,4,HD)
    G.pop()
g('fahrradstaender'); [G.box('holz',(0,y,z),(2.4,.08,.08),.015,H2) for y,z in((-.1,.08),(.1,.32))]; [G.box('holz',(x+s,0,.2),(.04,.32,.32),.008,H1) for x in(-1.,-.5,0,.5,1.) for s in(-.05,.05)]
g('pumpe'); gu=(.27,.43,.35); G.lathe('metall',[(.20,0),(.20,.10),(.14,.16),(.12,.9),(.16,.95),(.12,1.0),(.11,1.5),(.17,1.55),(.17,1.64),(.10,1.72),(.05,1.80),(.001,1.88)],n=12,col=gu); G.tube('metall',[(0,-.08,1.08),(0,-.38,1.06),(0,-.44,.92)],[.05,.045,.04],7,gu); G.tube('metall',[(0,.05,1.45),(.02,.34,1.52),(.03,.52,1.20),(.03,.55,.72)],[.03,.028,.026,.03],6,(.22,.33,.28)); kugel('metall',(.03,.55,.68),.05,GO,7)
[G.box('stein',(s*.35,-.72,.25),(.12,1.0,.5),.03,(.86,.78,.68)) for s in(-1,1)]; [G.box('stein',(0,-.72+s*.48,.25),(.80,.12,.5),.03,(.86,.78,.68)) for s in(-1,1)]; G.quad('wasser',[(-.3,-1.16,.42),(.3,-1.16,.42),(.3,-.28,.42),(-.3,-.28,.42)],None,(.35,.47,.50))
g('malerbock')
for x in(-.95,.95): [cyl('holz',(x+s*.05,w*.28,0),(x+s*.02,w*.08,1.18),.03,5,H3) for s in(-1,1) for w in(-1,1)]; G.box('holz',(x,0,1.18),(.10,.62,.07),.015,H3)
[G.box('holz',(.02*i,-.13+.26*i,1.24),(2.6,.24,.045),.012,H1) for i in(0,1)]; [G.lathe('metall',[(.08,1.265),(.10,1.44),(.095,1.44)],(x,0,0),9,ZI) for x in(-.4,.5)]; [G.lathe('stoff',[(.09,1.42),(.001,1.42)],(x,0,0),9,c_) for x,c_ in((-.4,GR),(.5,GO))]
# --- mittel
def kanne(x,y,deckel=True,rot=0): G.lathe('metall',[(.14,0),(.15,.04),(.15,.40),(.09,.50),(.09,.55),(.11,.57)],(x,y,0),11,ZI); deckel and G.lathe('metall',[(.115,.57),(.11,.60),(.03,.63),(.001,.66)],(x,y,0),10,ZD); not deckel and G.lathe('stoff',[(.09,.53),(.001,.53)],(x,y,0),9,(.95,.94,.90)); [ring('metall',(x+s*.15,y,.42),.05,.010,ZD,7,'y') for s in(-1,1)]
g('milchkannen'); kanne(0,0); kanne(.36,-.10); kanne(.14,-.36,False); G.lathe('metall',[(.115,0),(.11,.03),(.03,.06),(.001,.08)],(.42,-.42,0),10,ZD)
def korb(c,r,h,col=(.78,.58,.35),buegel=True):
    x,y,z=c; G.lathe('holz',[(r*.76,z),(r,z+h),(r*.93,z+h),(r*.70,z+.03),(.001,z+.03)],(x,y,0),11,col); [ring('holz',(x,y,z+h*q),r*(.76+.24*q)+.004,.011,(.60,.42,.25),11) for q in(.2,.45,.7)]; ring('holz',(x,y,z+h),r,.02,(.66,.47,.28),11); buegel and ring('holz',(x,y,z+h),r*.95,.014,(.60,.42,.25),9,'y',0,180)
g('korb'); korb((0,0,0),.24,.24); [kugel('stoff',(rz.uniform(-.12,.12),rz.uniform(-.12,.12),.24+rz.uniform(0,.03)),.045,(.80,.30,.18) if i%3 else (.72,.68,.28),5) for i in range(12)]
def sack(c,rot,h,col,inhalt=None,kipp=0):
    G.push(T(*c,rz=rot,rx=kipp)); pr=[(.17,0),(.22,.06),(.225,h*.35),(.20,h*.62),(.21,h*.80),(.17,h*.92)]
    if inhalt: G.lathe('stoff',pr+[(.19,h*.94),(.20,h*.88)],n=10,col=col,sq=(1,.9)); [kugel('stoff',(rz.uniform(-.11,.11),rz.uniform(-.10,.10),h*.90+rz.uniform(0,.05)),rz.uniform(.032,.045),tuple(np.array(inhalt)*rz.uniform(.85,1.12)),5) for i in range(15)]
    else: G.lathe('stoff',pr+[(.07,h*.98),(.05,h*1.0),(.08,h*1.07),(.001,h*1.05)],n=10,col=col,sq=(1,.85))
    G.pop()
g('saecke'); sack((-.22,0,0),8,.60,JU,(.72,.56,.35)); sack((.24,.02,0),-14,.62,(.82,.72,.52),None,-6)
g('mehlsaecke'); sack((-.2,0,0),8,.64,(.95,.91,.82)); sack((.22,.03,0),-14,.60,(.92,.87,.76),None,-7)
g('kohlensaecke'); sack((-.25,0,0),4,.72,(.38,.32,.28)); sack((.26,.03,0),-10,.75,(.34,.29,.26)); sack((.02,-.36,0),20,.70,(.40,.34,.30),(.17,.16,.18),6)
for nm,f in(('obst_apfel',[(.82,.26,.18),(.78,.60,.24),(.70,.22,.16)]),('obst_kohl',[(.55,.68,.36)]),('obst_zwetschge',[(.36,.24,.46),(.30,.20,.40)])): g(nm); G.push(T(0,0,0,rx=0)); kiste1((0,0,0),(.52,.36,.20),0,H3,f,24 if len(f)>1 else 8); G.pop()
g('auslagetisch')   # schräge Kisten auf Böcken vor dem Laden
f_=G.kram('kiste_alt'); f_.__enter__(); [G.box('holz',(s*.75,y,.28),(.06,.06,.56),.012,HD) for s in(-1,1) for y in(-.25,.25)]; G.box('holz',(0,0,.55),(1.75,.70,.05),.015,H2); f_.__exit__()
for i,f in enumerate(([(.82,.26,.18),(.78,.60,.24)],[(.55,.68,.36)],[(.36,.24,.46)])): G.push(T(-.56+.56*i,0,.60+.04*(i%2),rx=14,rz=(i-1)*3)); kiste1((0,0,0),(.52,.60,.18),0,H3,f,30 if len(f)>1 or i==2 else 11); G.pop()
g('zinkwanne'); G.lathe('metall',[(.30,0),(.36,.26),(.375,.28),(.35,.28),(.29,.03)],n=14,col=ZI,sq=(1,.66)); G.lathe('stoff',[(.345,.24),(.25,.29),(.001,.33)],n=12,col=(.96,.97,.97),sq=(1,.66)); [ring('metall',(s*.37,0,.22),.06,.012,ZD,7,'x') for s in(-1,1)]
g('eimer'); G.lathe('metall',[(.10,0),(.14,.28),(.147,.28),(.135,.27),(.095,.02),(.001,.02)],n=11,col=ZI); ring('metall',(0,-.03,.26),.14,.008,ZD,9,'z',180,360)
g('schemel'); G.lathe('holz',[(.17,.41),(.17,.45),(.001,.45)],n=10,col=H1); [cyl('holz',(math.cos(a)*.10,math.sin(a)*.10,.42),(math.cos(a)*.15,math.sin(a)*.15,0),.018,5,H2) for a in(0,2.1,4.2)]
g('stuhl'); st=(.62,.42,.27); G.box('holz',(0,0,.45),(.42,.42,.045),.015,st); [cyl('holz',(s*.18,-.17,.44),(s*.20,-.20,0),.020,5,st) for s in(-1,1)]; [cyl('holz',(s*.18,.17,0),(s*.19,.23,.90),.022,5,st) for s in(-1,1)]; [G.box('holz',(0,.20+.03*i,.60+.13*i),(.38,.025,.07),.01,st) for i in range(3)]
g('truhe'); G.box('holz',(0,0,.2),(.9,.5,.40),.02,(.42,.52,.54)); G.push(T(0,0,.40,rz=90,rx=90)); G.lathe('holz',[(.25,-.45),(.25,.45)],n=16,col=(.46,.56,.58),sq=(1,.55)); G.pop(); [G.box('metall',(s*.3,-.01,.21),(.05,.53,.42),.008,EI) for s in(-1,1)]; [G.box('holz',(s*.45,0,.45),(.02,.46,.12),.005,(.42,.52,.54)) for s in(-1,1)]
g('koffer'); G.box('holz',(0,0,.21),(.6,.2,.40),.025,(.62,.40,.25)); [G.box('holz',(sx*.29,sy*.09,z),(.06,.06,.06),.012,(.84,.68,.42)) for sx in(-1,1) for sy in(-1,1) for z in(.04,.39)]; [G.box('stoff',(s*.16,0,.21),(.035,.215,.415),.005,(.42,.27,.18)) for s in(-1,1)]; ring('stoff',(0,0,.41),.07,.012,(.42,.27,.18),7,'y',0,180)
g('hackklotz'); G.lathe('holz',[(.24,0),(.22,.25),(.225,.48)],n=11,col=H2); G.lathe('holz',[(.225,.48),(.001,.485)],n=11,col=(.88,.72,.48)); cyl('holz',(.02,0,.52),(.42,0,.78),.018,5,H3); G.push(T(.0,0,.52,ry=-33)); G.box('metall',(0,0,.02),(.06,.03,.16),.006,ZI); G.pop()
for i in range(5): a=rz.uniform(0,6.28); G.push(T(math.cos(a)*rz.uniform(.4,.75),math.sin(a)*rz.uniform(.3,.45),.05,rz=rz.uniform(0,180))); G.box('holz',(0,0,0),(.36,.10,.09),.02,H3); G.pop()
g('blumentoepfe')
for x,y,r,h,c_ in((-.14,.08,.14,.24,(.88,.22,.18)),(.16,.05,.11,.19,(.96,.93,.86)),(.02,-.16,.085,.14,(.93,.70,.30))): G.lathe('ziegel',[(r*.72,0),(r,h*.82),(r*1.1,h*.84),(r*1.1,h),(r*.9,h),(.001,h*.92)],(x,y,0),10,(.92,.66,.52)); G.leaves((x,y,h+r*.7),(r*1.1,r*1.1,r*.9),18,r*.42,[(.42,.56,.24),(.50,.64,.28)]); G.leaves((x,y,h+r*1.1),(r*1.15,r*1.15,r*.8),12,r*.28,[c_])
for nm,c_ in(('blumen_dahlie',(.90,.36,.24)),('blumen_aster',(.64,.46,.76)),('blumen_sonne',(.96,.76,.26))):
    g(nm); G.lathe('metall',[(.12,0),(.165,.30),(.17,.30),(.001,.26)],n=11,col=ZI); G.leaves((0,0,.42),(.17,.17,.14),16,.08,[(.40,.55,.24)])
    for i in range(15): a=i*2.4; q=.045*math.sqrt(i); kugel('stoff',(math.cos(a)*q,math.sin(a)*q,.62-.35*q+rz.uniform(-.02,.03)),.048,tuple(np.array(c_)*rz.uniform(.85,1.1)),6,(1,1,.7))
g('klapptafel'); 
for s in(-1,1): G.push(T(0,s*.02,.97,rx=s*13)); G.box('holz',(0,0,-.48),(.60,.03,.95),.012,HD); G.box('stoff',(0,s*.018,-.46),(.50,.006,.80),.002,(.22,.28,.26)); [G.box('stoff',(rz.uniform(-.03,.03),s*.023,-.18-.13*i),(.34-.08*(i%2),.003,.03 if i else .055),.001,(.92,.90,.82) if i%3 else GO) for i in range(5)]; G.pop()
g('leiter'); G.push(T(0,-.95,0,rx=-15)); [cyl('holz',(s*.21,0,0),(s*.17,0,3.7),.028,5,H3) for s in(-1,1)]; [cyl('holz',(-.2,0,.3+.28*i),(.2,0,.3+.28*i),.016,5,H1) for i in range(12)]; G.pop()
# --- klein
g('brotkorb'); G.lathe('holz',[(.17,0),(.25,.12),(.235,.12),(.16,.02)],n=12,col=(.78,.58,.35),sq=(1,.7)); G.box('stoff',(0,-.02,.10),(.40,.24,.03),.012,LE)
for i in range(6): G.push(T(rz.uniform(-.13,.13),rz.uniform(-.06,.06),.15+.03*(i%2),rz=rz.uniform(-70,70))); kugel('stoff',(0,0,0),.055,(.82,.54,.28),7,(2.1,1,.85)); G.pop()
g('besen'); G.push(T(0,-.32,0,rx=-13)); cyl('holz',(0,0,.35),(0,0,1.45),.015,5,H3); [cyl('holz',(0,0,.42),(rz.uniform(-.13,.13),rz.uniform(-.07,.07),0),.010,4,(.62,.46,.28)) for i in range(16)]; ring('holz',(0,0,.36),.03,.014,JU,7); G.pop()
g('schaufel'); G.push(T(0,-.33,0,rx=-15)); cyl('holz',(0,0,.28),(0,0,1.30),.017,5,H1); G.box('metall',(0,0,.16),(.28,.025,.32),.01,ZD); G.pop()
g('buecherstapel'); z=0
for i in range(7): h=rz.uniform(.03,.05); G.push(T(rz.uniform(-.02,.02),rz.uniform(-.02,.02),z+h/2,rz=rz.uniform(-16,16))); b,t_=rz.uniform(.22,.28),rz.uniform(.15,.20); G.box('stoff',(0,0,0),(b,t_,h),.004,BU[i%5]); G.box('stoff',(.006,-.004,0),(b,t_,h*.72),.002,(.93,.88,.76)); G.pop(); z+=h
g('kohlenhaufen'); G.lathe('stoff',[(.42,0),(.22,.14),(.001,.25)],n=10,col=(.15,.14,.17))
for i in range(46): a=rz.uniform(0,6.28); q=abs(rz.normal(0,.24)); G.push(T(math.cos(a)*q,math.sin(a)*q*.8,max(.02,.25-.55*q),rz=rz.uniform(0,90),rx=rz.uniform(0,60))); s=rz.uniform(.05,.10); G.box('metall',(0,0,0),(s,s*.8,s*.7),.01,(.20,.19,.23)); G.pop()
g('laubhaufen'); la3=[(.86,.66,.26),(.66,.42,.22),(.54,.58,.27),(.78,.48,.22)]; G.lathe('blatt',[(.40,.0),(.20,.08),(.001,.12)],n=9,col=(.56,.38,.20))
for i in range(64): a=rz.uniform(0,6.28); q=abs(rz.normal(0,.30)); z=max(.012,.13-.3*q); s=.07; b=rz.uniform(0,3); G.add('blatt',[[(math.cos(a)*q-s*math.cos(b),math.sin(a)*q-s*math.sin(b),z),(math.cos(a)*q+s*.5*math.sin(b),math.sin(a)*q-s*.5*math.cos(b),z+.02),(math.cos(a)*q+s*math.cos(b),math.sin(a)*q+s*math.sin(b),z+.01),(math.cos(a)*q-s*.5*math.sin(b),math.sin(a)*q+s*.5*math.cos(b),z+.025)]],np.zeros((1,4,2)),la3[i%4])
g('huepfkaesten')
for i,(x,y) in enumerate(((0,0),(0,.45),(-.225,.9),(.225,.9),(0,1.35),(-.225,1.8),(.225,1.8))):
    for a,b in(((-.22,-.22),(.22,-.22)),((.22,-.22),(.22,.22)),((.22,.22),(-.22,.22)),((-.22,.22),(-.22,-.22))): j=rz.uniform(-.015,.015,4); G.push(T((x+(a[0]+b[0])/2),y+(a[1]+b[1])/2,.030)); d=np.array(b)-a; G.pop(); p,q=np.array([x+a[0]+j[0],y+a[1]+j[1]]),np.array([x+b[0]+j[2],y+b[1]+j[3]]); u=(q-p)/np.linalg.norm(q-p); nn=np.array([-u[1],u[0]])*.014; G.add('stoff',[[(*(p-nn),.03),(*(q-nn),.03),(*(q+nn),.03),(*(p+nn),.03)]],None,(.95,.93,.88))
# --- Wand
for nm,offen in(('kellerluke',0),('kellerluke_offen',1)):
    g(nm); gr_=(.34,.46,.38); G.box('stein',(0,-.38,.06),(1.3,.84,.14),.03,(.86,.78,.68)); [G.add('holz',[[(s*.58,0,.05),(s*.58,-.76,.05),(s*.58,-.76,.13),(s*.58,0,.36)][::s]],None,gr_) for s in(-1,1)]
    G.quad('stoff',[(-.56,-.74,.12),(.56,-.74,.12),(.56,-.02,.33),(-.56,-.02,.33)],None,(.10,.09,.12))
    for s in(-1,1):
        if offen and s>0: G.push(T(.60,-.38,.24,ry=-12)); [G.box('holz',(.04,-.25+.25*i,.28),(.035,.24,.56),.01,gr_) for i in range(3)]; G.pop(); continue
        G.push(T(s*.29,-.38,.245,rx=16)); [G.box('holz',(-.19+.19*i,0,.02),(.185,.76,.04),.01,tuple(np.array(gr_)*(1+.08*(i%2)))) for i in range(3)]; [G.box('metall',(0,y,.045),(.54,.05,.012),.004,EI) for y in(-.24,.24)]; ring('metall',(-s*.18,-.05,.05),.045,.010,EI,8); G.pop()
g('kellerfenster'); G.box('stein',(0,-.04,.36),(.78,.12,.09),.02,(.90,.82,.72)); G.box('stein',(0,-.05,.0),(.78,.14,.08),.02,(.90,.82,.72)); [G.box('stein',(s*.35,-.04,.18),(.09,.11,.30),.02,(.88,.80,.70)) for s in(-1,1)]; G.quad('stoff',[(-.31,-.012,.03),(.31,-.012,.03),(.31,-.012,.33),(-.31,-.012,.33)],None,(.12,.11,.15)); [cyl('metall',(-.24+.12*i,-.05,.02),(-.24+.12*i,-.05,.34),.012,5,EI) for i in range(5)]
g('prellstein'); G.push(T(0,0,0,ry=6)); G.lathe('stein',[(.19,0),(.17,.12),(.12,.46),(.09,.56),(.001,.62)],n=9,col=(.86,.76,.66)); G.pop()
g('aushang'); G.box('holz',(0,-.05,.0),(.82,.10,.92),.02,HD); G.box('stoff',(0,-.105,0),(.72,.01,.80),.002,(.50,.40,.30)); [G.push(T(x,-.115,z,ry=rt)) or G.box('stoff',(0,0,0),(b,.006,h),.001,c_) or G.pop() for x,z,b,h,rt,c_ in((-.2,.18,.24,.32,3,(.95,.91,.80)),(.12,.2,.26,.26,-2,(.90,.80,.60)),(-.18,-.2,.28,.24,-4,(.86,.88,.84)),(.16,-.14,.22,.34,5,(.95,.91,.80)),(.02,.05,.2,.16,-7,(.82,.50,.40)))]; [G.push(T(0,-.12,.52,rx=-28)) or G.box('holz',(0,0,0),(.95,.26,.03),.01,HD) or G.pop()]
g('bettzeug'); [G.push(T(s*.23,-.10,-.06+.02*s,rx=8,rz=3*s)) or G.box('stoff',(0,-.02,-.16),(.46,.14,.56),.06,c_) or G.box('stoff',(0,.05,.12),(.46,.30,.13),.055,c_) or G.pop() for s,c_ in((-1,(.95,.94,.90)),(1,(.78,.83,.90)))]
g('briefkasten'); G.box('metall',(0,-.11,1.25),(.34,.20,.52),.03,(.24,.36,.60)); G.box('metall',(0,-.12,1.54),(.40,.26,.07),.03,(.24,.36,.60)); G.box('metall',(0,-.215,1.44),(.24,.02,.035),.005,(.08,.09,.12)); G.box('stoff',(0,-.214,1.22),(.20,.01,.22),.003,(.95,.92,.82))
g('rinne'); a=np.radians(np.linspace(180,360,6)); pr=[(math.cos(q)*.08-.0,math.sin(q)*.08) for q in a]
for i in range(5): (y0,z0),(y1,z1)=pr[i],pr[i+1]; G.add('metall',[[(-.5,y0,z0),(.5,y0,z0),(.5,y1,z1),(-.5,y1,z1)],[(-.5,y1,z1),(.5,y1,z1),(.5,y0,z0),(-.5,y0,z0)]],None,(1,1,1))
g('rohr'); [G.tube('metall',[(0,0,z),(0,0,z+.166)],.052,7,(1,1,1)) for z in np.arange(6)/6]; [G.lathe('metall',[(.062,z),(.062,z+.006)],n=7,col=(.8,.8,.8)) for z in(.2,.5,.8)]; G.lathe('metall',[(.064,0),(.064,.13)],n=7,col=(.55,.55,.58)); G.tube('metall',[(0,0,.0),(0,-.14,-.004)],.055,7,(.55,.55,.58))
g('putzloch'); m=11; a=np.linspace(0,2*np.pi,m,endpoint=False); q=.5*rz.uniform(.72,1.05,m); P=[(math.cos(b)*r_,-.004,.5+math.sin(b)*r_) for b,r_ in zip(a,q)]
for i in range(m): p0,p1=np.array(P[i]),np.array(P[(i+1)%m]); G.add('backstein',np.array([[(0,-.004,.5),p1,p0]])[:,::-1],np.array([[(p0[0]*.8+.5,p0[2]*.8),(p1[0]*.8+.5,p1[2]*.8),(.5,.4)]]),(1.25,1.15,1.05)); d=lambda p,s,y:np.array([p[0]*s,y,.5+(p[2]-.5)*s]); G.add('putz',[[d(p0,.96,-.004),d(p1,.96,-.004),d(p1,1.02,-.026),d(p0,1.02,-.026)][::-1],[d(p0,1.02,-.026),d(p1,1.02,-.026),d(p1,1.16,0),d(p0,1.16,0)][::-1]],None,(1.0,1.0,1.0))
# --- über Kopf
def kette(L,dh,n): t=np.linspace(-.5,.5,n); return np.c_[t*L,0*t,-dh*(1-4*t*t)]
g('leine')     # Einheit: Breite 1 in x, wird auf den Abstand gestreckt; Höhen in m
K_=kette(1,.24,13); G.tube('stoff',K_,.0,3,JU) if 0 else [G.add('stoff',[[K_[i]+(0,0,-.006),K_[i+1]+(0,0,-.006),K_[i+1]+(0,0,.006),K_[i]+(0,0,.006)],[K_[i]+(0,-.006,0),K_[i+1]+(0,-.006,0),K_[i+1]+(0,.006,0),K_[i]+(0,.006,0)]],None,JU) for i in range(12)]
x=-.36; farb=[LE,(.62,.71,.84),LE,(.82,.46,.40),LE,(.90,.84,.70),(.58,.68,.60)]
for i,(b,h) in enumerate(((.12,.75),(.07,.5),(.13,.95),(.06,.45),(.10,.6),(.12,.8))):
    zz=lambda u:-.24*(1-4*u*u); xs=np.linspace(x,x+b,4); hh=[0,.33,.66,1.]; tuch([[(q+ .004*math.sin(k_*3+q*40),.02*math.sin(q*60)*k_,zz(q)-h*k_) for q in xs] for k_ in hh],[[k_]*4 for k_ in hh],farb[i%7]); x+=b+.022
g('girlande'); K_=kette(1,.42,17)
for i in range(16): G.leaves((K_[i]+K_[i+1])/2,(.034,.10,.10),9,.055 if 0 else .05,[(.32,.47,.25),(.42,.58,.30)]) 
[tuch([[(q-.012,-.05,-.42*(1-4*q*q)-.05),(q+.012,-.05,-.42*(1-4*q*q)-.05)],[(q-.02,-.06,-.42*(1-4*q*q)-.42),(q+.004,-.06,-.42*(1-4*q*q)-.46)]],[[0,0],[1,1]],(.92,.84,.60)) for q in(-.25,0,.25)]
for nm,F3 in(('fahne_a',[(.26,.42,.70),(.95,.93,.88),(.88,.70,.32)]),('fahne_b',[(.30,.52,.36),(.95,.93,.88),(.24,.22,.26)]),('fahne_c',[(.72,.24,.22),(.95,.93,.88),(.30,.44,.36)]),('fahne_stadt',[(.20,.18,.21),(.92,.72,.26)])):
    g(nm); a=math.radians(40); e=np.array([0,-math.cos(a),math.sin(a)]); G.tube('holz',[(0,0,0),tuple(e*2.5)],.028,6,H3); kugel('metall',tuple(e*2.55),.06,GO,8); G.box('metall',(0,-.04,0),(.16,.12,.16),.02,EI); n=len(F3)
    for s in range(n):     # Tuch hängt an der Stange, Bahnen quer
        t0=.62+.62*(s/n)*2.4/1.0*.75; rows=[]; fr=[]
        for k_ in np.linspace(0,1,6): rows.append([tuple(e*(.75+1.65*(s+u)/n)+np.array([.05*math.sin(k_*5+u*2),0,-k_*1.75])) for u in(0,.5,1)]); fr.append([k_]*3)
        tuch(rows,fr,F3[s])
g('drahtmast'); G.tube('metall',[(0,0,-.6),(0,0,2.5)],.045,6,(.36,.35,.38)); [G.box('metall',(0,0,z),(1.3-.25*i,.06,.07),.01,(.36,.35,.38)) for i,z in enumerate((1.7,2.05,2.4))]; [G.lathe('stoff',[(.04,0),(.055,.05),(.03,.08),(.04,.11),(.001,.14)],(x*(1-.2*i),0,z+.03),7,(.95,.94,.90)) for i,z in enumerate((1.7,2.05,2.4)) for x in(-.58,-.2,.2,.58)]
g('draht'); K_=kette(1,1.0,15); [G.add('metall',[[K_[i]+(0,-.008,0),K_[i+1]+(0,-.008,0),K_[i+1]+(0,.008,0),K_[i]+(0,.008,0)],[K_[i]+(0,0,-.008),K_[i+1]+(0,0,-.008),K_[i+1]+(0,0,.008),K_[i]+(0,0,.008)]],None,(.30,.28,.32)) for i in range(14)]
g('kranbalken'); G.box('holz',(0,-.45,0),(.18,1.5,.20),.03,(.50,.38,.28)); G.push(T(0,-1.0,-.18,ry=90)); G.lathe('holz',[(.12,-.03),(.09,0),(.12,.03)],n=10,col=H2); G.pop(); cyl('stoff',(0,-1.1,-.18),(0,-1.1,-2.3),.012,4,JU); ring('metall',(0,-1.1,-2.38),.06,.014,EI,7,'x',-60,200)
# Zunftzeichen, Aufhängung im Ursprung, schwingen
def arm_(): pass
g('zunftarm'); G.tube('metall',[(0,0,.0),(0,-1.05,.0)],.022,6,EI); w=np.linspace(0,1,9); G.tube('metall',np.c_[0*w,-.05-.75*w,-.55+.55*np.sin(w*np.pi/2)],.016,5,EI); w=np.linspace(0,1.7*np.pi,12); G.tube('metall',np.c_[0*w,-.34-.13*np.cos(w)*(1-w/8),.17+.13*np.sin(w)*(1-w/8)],.013,4,EI); kugel('metall',(0,-1.07,0),.035,GO,7); G.box('metall',(0,-.02,-.2),(.09,.04,.62),.01,EI)
hk=lambda:[cyl('pmetall',(0,s*.16,0),(0,s*.16,-.16),.008,4,EI) for s in(-1,1)]
def pk(c,r,d,col,n=12,a0=0,a1=360): t=np.radians(np.linspace(a0,a1,n+1)); G.tube('pmetall',np.c_[0*t+c[0],np.cos(t)*r+c[1],np.sin(t)*r+c[2]],d,6,col)
g('z_brezel'); hk(); t=np.linspace(-.35,2*np.pi-1.2+.35,20); tt=np.linspace(0,1,26); X_=np.array([(.30*math.sin(2*np.pi*(q-.5)*1.0)*(1.0 if .2<q<.8 else .75),.0) for q in tt]); 
pk((0,-.13,-.40),.15,.045,(.86,.62,.30),12,20,300); pk((0,.13,-.40),.15,.045,(.86,.62,.30),12,-120,160); cyl('pmetall',(0,-.06,-.52),(0,.12,-.28),.040,6,(.86,.62,.30)); cyl('pmetall',(0,.06,-.52),(0,-.12,-.28),.040,6,(.86,.62,.30)); [kugel('pmetall',(-.045,y,z),.014,(.96,.93,.86),5) for y,z in((-.22,-.33),(-.2,-.5),(.2,-.33),(.22,-.48),(0,-.42))]
g('z_stiefel'); hk(); G.box('pholz',(0,.04,-.34),(.12,.18,.36),.03,(.58,.32,.20)); G.box('pholz',(0,-.06,-.56),(.13,.38,.12),.04,(.58,.32,.20)); G.box('pholz',(0,.09,-.635),(.13,.12,.05),.01,(.34,.22,.17)); G.box('pholz',(0,.04,-.18),(.14,.20,.05),.012,GO)
g('z_schluessel'); hk(); pk((0,0,-.27),.10,.028,GO); cyl('pmetall',(0,0,-.37),(0,0,-.78),.028,7,GO); [G.box('pmetall',(0,-.07,z),(.04,.12,.05),.008,GO) for z in(-.74,-.64)]
g('z_buch'); hk(); [G.push(T(0,0,-.40,rx=s*16)) or G.box('pholz',(0,s*.13,0),(.045,.25,.40),.01,(.62,.24,.20)) or G.box('pholz',(-.028,s*.12,0),(.02,.21,.35),.004,(.95,.91,.80)) or G.box('pholz',(.028,s*.12,0),(.02,.21,.35),.004,(.95,.91,.80)) or G.pop() for s in(-1,1)]
g('z_traube'); hk(); [kugel('pmetall',(rz.uniform(-.04,.04),y,z),.062,(.50,.32,.60),6) for z,k_ in((-.28,4),(-.37,3),(-.46,2),(-.55,1)) for y in (np.arange(k_)-(k_-1)/2)*.10]; [G.box('pholz',(0,s*.12,-.20),(.03,.18,.12),.02,(.46,.62,.32)) for s in(-1,1)]
g('z_schere'); hk(); [pk((0,s*.09,-.62),.065,.020,GO) or cyl('pmetall',(0,s*.05,-.56),(0,-s*.08,-.20),.022,5,ZI) for s in(-1,1)]
g('z_uhr'); hk(); G.push(T(0,0,-.40,rz=90,rx=90)); G.lathe('pmetall',[(.20,-.05),(.23,-.03),(.23,.03),(.20,.05)],n=16,col=GO); [G.lathe('pmetall',[(.20,s*.05),(.001,s*.052)][::s],n=16,col=(.96,.94,.86)) for s in(-1,1)]; G.pop(); [G.box('pmetall',(s*.058,0,-.35),(.008,.018,.14),.002,EI) or G.box('pmetall',(s*.058,.04,-.40),(.008,.10,.018),.002,EI) for s in(-1,1)]
g('z_schild'); hk(); G.box('pholz',(0,0,-.42),(.05,.56,.48),.05,(1,1,1)); [G.box('pmetall',(s*.03,0,-.42),(.008,.44,.05),.003,GO) for s in(-1,1)]; [G.box('pmetall',(s*.03,0,-.31),(.008,.30,.035),.003,GO) for s in(-1,1)]; [G.box('pmetall',(s*.03,0,-.53),(.008,.34,.035),.003,GO) for s in(-1,1)]
# --- Dach
g('first'); [G.lathe('ziegel',[(.15,-.5+i/3-.01),(.165,-.5+i/3),(.142,-.5+(i+1)/3)],n=8,col=(1,1,1)) for i in range(0)]
for i in range(3):
    x0,x1=-.5+i/3-.012,-.5+(i+1)/3; a=np.radians(np.linspace(-12,192,6))
    for j in range(5): p=lambda x,r,q:(x,math.cos(q)*r,math.sin(q)*r*.85-.03); G.add('ziegel',[[p(x0,.185,a[j]),p(x0,.185,a[j+1]),p(x1,.150,a[j+1]),p(x1,.150,a[j])]],[[(.05,.20),(.10,.20),(.10,.06),(.05,.06)]],(1.12,1.08,1.04) if i%2 else (.96,.94,.94)); G.add('ziegel',np.array([[p(x0,.185,a[j+1]),p(x0,.185,a[j]),(x0,0,-.03)]]),None,(.5,.42,.42))
g('wetterfahne'); cyl('metall',(0,0,-.3),(0,0,.95),.022,6,EI); kugel('metall',(0,0,.45),.07,GO,8); [G.box('metall',c_,s_,.01,GO) for c_,s_ in(((.10,0,.80),(.34,.02,.14)),((-.16,0,.80),(.20,.02,.04)),((.26,0,.90),(.08,.02,.12)),((.02,0,.92),(.05,.02,.12)))]
g('taubenschlag'); G.box('holz',(0,-.28,0),(.8,.55,.52),.02,(.62,.52,.40)); [G.push(T(s*.21,-.28,.36,ry=s*38)) or G.box('holz',(0,0,0),(.56,.70,.04),.01,(.50,.40,.32)) or G.pop() for s in(-1,1)]; [G.push(T(-.24+.24*i,-.56,.10-.22*j,rx=90)) or G.lathe('stoff',[(.055,0),(.001,.002)],n=9,col=(.14,.12,.16)) or G.pop() for i in range(3) for j in range(2)]; [G.box('holz',(0,-.62,z),(.8,.14,.03),.008,H3) for z in(.02,-.21)]
# --- Tiere
def taube(c,rot,pose=0,hell=0):
    G.push(T(*c,rz=rot)); k_=(.60,.64,.72) if not hell else (.92,.91,.88); G.push(T(0,0,.13,rx=-18 if pose==0 else 12)); kugel('stoff',(0,0,0),.065,k_,7,(.8,1.6,.95)); G.box('stoff',(0,.13,.0),(.055,.12,.018),.005,tuple(q*.75 for q in k_)); G.pop(); h=(0,-.10,.225) if pose==0 else (0,-.15,.06); kugel('stoff',h,.032,(.38,.52,.50) if not hell else k_,6); cyl('stoff',(0,-.07,.16),h,.026,6,(.42,.56,.54) if not hell else k_); G.box('stoff',(0,h[1]-.04,h[2]),(.012,.03,.01),.002,(.9,.6,.3)); [cyl('stoff',(s*.02,0,.08),(s*.02,-.01,0),.005,4,(.80,.42,.34)) for s in(-1,1)]; G.pop()
g('tauben'); [taube((x,y,0),r_,p_,h_) for x,y,r_,p_,h_ in((0,0,20,1,0),(.42,.15,140,0,0),(-.35,.30,260,1,1),(.10,.62,190,0,0),(-.62,-.12,60,1,0),(.75,-.30,-40,1,0),(.55,.62,100,0,1))]
for nm,c_ in(('katze_rot',(.86,.56,.32)),('katze_grau',(.60,.58,.58))):
    g(nm); kugel('stoff',(0,.03,.13),.105,c_,8,(.85,1.05,1.25)); kugel('stoff',(0,-.05,.20),.075,c_,7,(.9,.9,1.3)); kugel('stoff',(0,-.08,.33),.062,c_,8); [G.lathe('stoff',[(.026,0),(.001,.055)],(s*.035,-.075,.375),5,c_) for s in(-1,1)]; [cyl('stoff',(s*.035,-.09,.18),(s*.035,-.12,.01),.020,5,c_) for s in(-1,1)]; w=np.linspace(0,1,7); G.tube('stoff',np.c_[.10*np.sin(w*2.6),.12+.10*w-.22*w*w,.03+.02*w],[.024]*6+[.014],5,tuple(q*.85 for q in c_)); kugel('stoff',(0,-.115,.10),.045,(.96,.93,.87),6,(1,.6,1.4))
g('huehner')
for x,y,r_,c_ in((0,0,30,(.74,.44,.24)),(.6,.25,200,(.95,.92,.85)),(-.5,.5,110,(.74,.44,.24))): G.push(T(x,y,0,rz=r_)); kugel('stoff',(0,0,.18),.10,c_,8,(.85,1.25,1)); kugel('stoff',(0,-.13,.32),.045,c_,7); cyl('stoff',(0,-.08,.22),(0,-.13,.32),.045,6,c_); [G.push(T(s*.02,.13,.24,rx=-40,rz=s*8)) or G.box('stoff',(0,0,.06),(.015,.09,.18),.006,tuple(q*.7 for q in c_)) or G.pop() for s in(-1,0,1)]; G.box('stoff',(0,-.13,.375),(.012,.05,.04),.006,(.86,.20,.15)); G.box('stoff',(0,-.18,.315),(.016,.035,.016),.004,(.92,.70,.30)); [cyl('stoff',(s*.03,0,.10),(s*.03,0,0),.007,4,(.90,.66,.30)) for s in(-1,1)]; G.pop()
# --- Effekte (Bewegung im Shader; Nummer der Karte in UV-Ganzzahl, V gespiegelt)
for nm,n in(('rauch',9),('dampf',6),('wirbel',14)):
    g(nm)
    for i in range(n): e_=.5; G.add(nm,[[(-e_,i*.004,-e_),(e_,i*.004,-e_),(e_,i*.004,e_),(-e_,i*.004,e_)]],[[(i+.02,1.),(i+.98,1.),(i+.98,0.),(i+.02,0.)]],[(1,1,1)] if nm!='wirbel' else [la3[i%4]])

g('vogel'); [G.add('vogel',[[(0,-.14,0),(s*.20,-.06,0),(s*.42,.06,0),(0,.10,0)][::s]],np.zeros((1,4,2)),(1,1,1)) for s in(-1,1)]; G.add('vogel',[[(-.05,.08,0),(.05,.08,0),(.07,.24,0),(-.07,.24,0)],[(-.035,-.13,.002),(.035,-.13,.002),(.02,-.24,.002),(-.02,-.24,.002)]],np.zeros((2,4,2)),(1,1,1))
