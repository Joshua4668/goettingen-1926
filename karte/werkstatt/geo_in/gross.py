# ================= Große Bauten nach recherche/pruefung_grossbauten.json =================
SPEZ=[]
ROT_=(.62,.45,.41); GRAU=(.76,.73,.67); CREME=(.95,.90,.79)
def quader(F,u,z0,z1,b,col,t=.08,h=.52,versatz=.2):
    n=max(1,int(round((z1-z0)/h))); h=(z1-z0)/n
    for i in range(n): bb=b*(1 if i%2 else 1-versatz); F.balken(u-bb/2,z0+h*(i+.5),u+bb/2,z0+h*(i+.5),h-.035,t,tuple(np.array(col)*(1 if i%2 else .95)),'stein')
def band(F,u0,u1,z,h,t,col,typ='stein',y=0): F.balken(u0,z,u1,z,h,t,col,typ,y)
def zahn(F,u0,u1,z,h,t,col,s=.36): [F.balken(u,z,u+s*.5,z,h,t,col,'stein') for u in np.arange(u0,u1-s*.4,s)]
def dreieck(F,uc,b,z,h,y,col,mat='putz'):
    q=np.array([F.p(uc-b/2,z,y),F.p(uc+b/2,z,y),F.p(uc,z+h,y)]); tri(F.k,mat,q,F.n,np.array([(0,0),(b/2.6,0),(b/5.2,-h/2.6)]),lin(col))
def giebel(F,uc,b,z,h,y,col,dach=(.74,.78,.82),tiefe=2.4,mat='schiefer',kr=.34):
    for s in(-1,1):
        F.balken(uc+s*(b/2+.15),z+.06,uc,z+h+.12,kr,y+.32,col,'stein'); q=[F.p(uc+s*(b/2+.3),z+.12,y+.4),F.p(uc+s*(b/2+.3),z+.12,-tiefe),F.p(uc,z+h+.30,-tiefe),F.p(uc,z+h+.30,y+.4)]; viereck(F.k,mat,q if s>0 else q[::-1],dach); q=[F.p(uc+s*(b/2+.3),z+.08,y+.4),F.p(uc+s*(b/2+.3),z+.08,y-.04),F.p(uc,z+h+.26,y-.04),F.p(uc,z+h+.26,y+.4)]; viereck(F.k,'stein',q[::-1] if s>0 else q,np.array(col)*.8)   # Unterseite des Überstands
    dreieck(F,uc,b+.6,z+.08,h+.18,y-.03,np.array(col)*.9,'stein')   # füllt den Streifen zwischen Giebelfeld und Dach
def scheibe(F,u,z,r,y,mat,col,rahmen=None,rb=.2):
    t=np.linspace(0,2*np.pi,21); P=[F.p(u,z,y)]+[F.p(u+math.sin(q)*r,z+math.cos(q)*r,y) for q in t]
    for i in range(20): tri(F.k,mat,np.array([P[0],P[i+2],P[i+1]]),F.n,np.array([(.5,.5),(.5+math.sin(t[i+1])*.5,.5-math.cos(t[i+1])*.5),(.5+math.sin(t[i])*.5,.5-math.cos(t[i])*.5)]),lin(col))
    if rahmen is not None: [F.balken(u+math.sin(t[i])*(r+rb*.4),z+math.cos(t[i])*(r+rb*.4),u+math.sin(t[i+1])*(r+rb*.4),z+math.cos(t[i+1])*(r+rb*.4),rb,y+.10,rahmen,'stein') for i in range(20)]
def stufen(F,u,n,b0,b1,t0,t1,h,col=(.80,.66,.60)):
    for i in range(n): q=i/max(n-1,1); b=b0+(b1-b0)*q; t=t0+(t1-t0)*q; F.balken(u-b/2,h*(i+.5),u+b/2,h*(i+.5),h,t,col,'stein')
    rampe(F,u,(b0+b1)/2,t0+(.28 if n<2 else (t0-t1)/(n-1)),t1,0,n*h)
def rampe(F,u,b,t0,t1,z0,z1):
    """Unsichtbare Rampe über Freitreppen, damit man hinaufgehen kann: t0 Fuß, t1 Vorderkante oben (Abstand von der Wand)"""
    q=lambda x,z,y: F.p(u+x*b/2,z,y,0); f=lambda a,b_,c,d: np.array([a,b_,c,a,c,d]); g=min(z0,0)-.4
    KOL[F.k].append(np.concatenate([f(q(-1,z0,t0),q(1,z0,t0),q(1,z1,t1),q(-1,z1,t1)),f(q(-1,z1,t1),q(1,z1,t1),q(1,z1,0),q(-1,z1,0)),f(q(1,z0,t0),q(1,g,0),q(1,z1,0),q(1,z1,t1)),f(q(-1,z0,t0),q(-1,z1,t1),q(-1,z1,0),q(-1,g,0)),f(q(-1,g,t0),q(1,g,t0),q(1,z0,t0),q(-1,z0,t0))]))
def fen(F,typ,u,z,b,h,c=(1,1,1),sohl=None,y=.0):
    F.modul(typ,u,z,b,h,c,y=y,t=1.0)
    if sohl is not None: F.balken(u-b/2-.12,z-.07,u+b/2+.12,z-.07,.14,.17,sohl,'stein')
def giebelfenster(F,Q,z,he,fm,ra,stein):
    """Verputzte Giebel: Fenster in jedem Dachgeschoss ab Höhe z, im Spitz eine Luke, am Rand ein Ortgang. Ohne sie steht über dem Gesims eine leere Fläche"""
    p=Q.buffer(-.12); co=list(Q.exterior.coords); ux,o=max(co,key=lambda c:c[1])
    while z<o-1.3:
        q=p.intersection(LineString([(-99,z+2.1),(999,z+2.1)]))
        if q.is_empty or q.bounds[2]-q.bounds[0]<1.2: break
        a,_,b,_=q.bounds; n=max(1,min(4,int((b-a)/1.9)))
        for i in range(n):
            x=(a+b)/2+(i-(n-1)/2)*1.75
            if p.contains(box(x-.5,z+.7,x+.5,z+2.1)) and F.frei(x-.5,z+.7,x+.5,z+2.1): fen(F,fm,x,z+.75,.86,1.25,ra)
        z+=2.6
    if p.contains(box(ux-.3,o-1.75,ux+.3,o-1.1)) and z>o-1.6+.4 and F.frei(ux-.3,o-1.75,ux+.3,o-1.1): fen(F,'fenster',ux,o-1.75,.5,.6,ra)
    [F.balken(a,b-.10,c,e-.10,.20,.10,stein,'stein') for (a,b),(c,e) in zip(co,co[1:]) if abs(c-a)>.3 and abs(e-b)>.3 and min(b,e)>he-1.2]
def plan(F,Q,st,w,he,H_):
    P=st['plan']; prep=Q.buffer(-.05); u0,zq,u1,_=Q.bounds
    for z,h,t,c in P.get('gurte',()):
        s=Q.intersection(LineString([(u0,z),(u1,z)])); (not s.is_empty) and s.length>.5 and band(F,s.bounds[0],s.bounds[2],z,h,t,c)
    if P.get('ecke'):
        b,t,c=P['ecke']
        for e in(u0+b/2,u1-b/2): (w>3) and (quader(F,e,max(zq,0),he-.3,b,c,t) if P.get('quader') else F.balken(e,max(zq,0),e,he-.3,b,t,c,'stein'))
    if P.get('gesims'): h,t,c=P['gesims']; band(F,u0,u1,he-h/2,h,t,c); band(F,u0,u1,he-h-.08,.14,t*.6,c)
    if P.get('zahn') and w>2: zahn(F,u0+.2,u1-.2,he-P['zahn'][0],P['zahn'][1],P['zahn'][2],P['zahn'][3],P['zahn'][4])
    r=P.get('rand',1.2); n=int(math.ceil((w-2*r)/P['achse']-.02)) if w>2.6 else 0
    if n<1 or P.get('blind') and P['blind'](F): return
    B=(w-2*r)/n
    for i in range(n):
        u=u0+r+B*(i+.5)
        for typ,z,b,h,c,sohl,paar in P['fen']:
            for dx in((-paar/2,paar/2) if paar else (0,)):
                if prep.contains(box(u+dx-b/2,z,u+dx+b/2,z+h)): fen(F,typ,u+dx,z,b,h,c,sohl)
        if P.get('verdach'): z,b=P['verdach']; prep.contains(box(u-b/2,z,u+b/2,z+.2)) and band(F,u-b/2,u+b/2,z,.18,.24,GRAU)
    if P.get('lisenen'): t,b,c=P['lisenen']; [F.balken(u0+r+B*i,max(zq,0),u0+r+B*i,he-.3,b,t,c,'stein') for i in range(1,n)]
def spez(p,n,fn): SPEZ.append((np.array(p,float),np.array(n,float),fn))
# --- Aula
def aula(F,c,w,he,Q):
    U=lambda u:c+u; b=16.9; band(F,U(-b/2),U(b/2),.45,.95,.16,ROT_)
    for i in range(9): z=1.02+.55*i; [F.balken(U(a),z+.24,U(e),z+.24,.50,.045,tuple(np.array(CREME)*(1 if i%2 else .97)),'stein') for a,e in (((-b/2,-1.45),(1.45,b/2)) if z<5.0 else ((-b/2,b/2),))]
    for u in(-6.2,-3.1,3.1,6.2): fen(F,'fenster',U(u),1.84,1.25,2.7,(1,1,1),ROT_,.05)
    band(F,U(-b/2-.05),U(b/2+.05),6.26,.70,.22,ROT_); band(F,U(-b/2-.12),U(b/2+.12),6.66,.12,.32,ROT_)
    # Tür, Verdachung, Treppe
    F.modul('tuer',U(0),.96,1.60,1.40,(.30,.42,.45),y=.03); [F.balken(U(s*1.12),.96,U(s*1.12),4.7,.42,.17,GRAU,'stein') for s in(-1,1)]; band(F,U(-1.35),U(1.35),4.75,.36,.20,GRAU); [F.balken(U(s*1.2),4.95,U(s*1.2),5.35,.26,.34,GRAU,'stein') for s in(-1,1)]; band(F,U(-1.6),U(1.6),5.48,.24,.48,GRAU)
    stufen(F,U(0),3,7.6,6.4,3.0,2.4,.16,(.80,.74,.68))
    for i in range(3): F.balken(U(-1.4),.48+.16*(i+.5),U(1.4),.48+.16*(i+.5),.16,1.9-.42*i,(.80,.74,.68),'stein')
    rampe(F,U(0),2.8,2.32,1.06,.48,.96)
    for s in(-1,1): F.balken(U(s*1.95-.55),.75,U(s*1.95+.55),.75,.56,2.0,ROT_,'stein'); F.modul('kandelaber',U(s*1.95),1.03,1,1,(1,1,1),y=1.35)
    # Obergeschosse
    for u in(-6.2,-3.1,0,3.1,6.2):
        fen(F,'fenster',U(u),7.04,1.30,2.85,(1,1,1)); [F.balken(U(u+s*.80),6.95,U(u+s*.80),9.95,.24,.12,GRAU,'stein') for s in(-1,1)]; band(F,U(u-1.0),U(u+1.0),10.18,.42,.16,GRAU); band(F,U(u-1.12),U(u+1.12),10.46,.14,.28,GRAU); band(F,U(u-.95),U(u+.95),6.93,.14,.18,GRAU)
        fen(F,'fensterstein',U(u),12.16,1.12,1.14,(1,1,1))
    for u in(-7.8,-4.7,-1.55,1.55,4.7,7.8):
        F.balken(U(u),6.74,U(u),14.0,.82,.16,CREME,'stein'); [F.balken(U(u+q),7.3,U(u+q),13.6,.09,.045,tuple(np.array(CREME)*1.05),'stein',y=.16) for q in(-.27,-.09,.09,.27)]; band(F,U(u-.50),U(u+.50),6.95,.42,.24,CREME); band(F,U(u-.50),U(u+.50),13.98,.42,.25,GRAU); band(F,U(u-.58),U(u+.58),14.24,.14,.33,GRAU)
    band(F,U(-b/2),U(b/2),14.62,.62,.22,CREME); band(F,U(-b/2),U(b/2),15.18,.52,.20,GRAU); a=STRS_AULA; F.bild('strschild',a,U(0),15.18,14.6,.44,.215); band(F,U(-b/2-.1),U(b/2+.1),15.5,.14,.34,GRAU); zahn(F,U(-b/2),U(b/2),15.68,.20,.44,GRAU,.40); band(F,U(-9.1),U(9.1),15.90,.24,.66,GRAU)
    dreieck(F,U(0),18.0,16.0,3.3,.20,(.86,.80,.68)); giebel(F,U(0),18.1,16.0,3.35,.20,GRAU,tiefe=3.0)
    st_=(.90,.87,.80); F.modul('figur_fluegel',U(0),16.05,1.45,1.42,st_,y=.34,t=1.3)
    for s in(-1,1): F.modul('figur_steht',U(s*1.75),16.05,1.15*s,1.15,st_,y=.34,t=1.2) if s>0 else F.modul('figur_steht',U(s*1.75),16.05,1.15,1.15,st_,y=.34,t=1.2); F.modul('figur_sitzt',U(s*3.3),16.05,1.1,1.0,st_,y=.34,t=1.2); F.modul('figur_sitzt',U(s*4.8),16.05,1.25,.62,st_,y=.34,t=1.1); F.balken(U(s*5.6),16.25,U(s*6.9),16.2,.36,.5,st_,'stein')
    F.modul('palmette',U(0),19.72,2.2,2.0,GRAU,y=.45); [F.modul('palmette',U(s*8.95),16.25,1.1,1.0,GRAU,y=.4) for s in(-1,1)]
# --- Alte Mensa: Fensterachsen nach den Sälen dahinter, Haustür im Süden der Ostfront. Aussehen erfunden, kein Bild gefunden
MEN=(.86,.76,.60)
def mensa(F,c,w,he,Q):
    U=lambda u:c+u; u0,u1=Q.bounds[0],Q.bounds[2]; prep=Q.buffer(-.05)
    band(F,u0,u1,.35,.9,.14,MEN); band(F,u0,u1,4.35,.30,.14,MEN); band(F,u0,u1,9.35,.24,.12,MEN); band(F,u0,u1,he-.22,.44,.40,MEN); band(F,u0,u1,he-.56,.14,.22,MEN)
    for e in(u0+.32,u1-.32): F.balken(e,0,e,he-.4,.62,.09,MEN,'stein')
    F.modul('tuer',U(0),0,1.0,.98,(.24,.34,.30),y=.03); [F.balken(U(s*.92),0,U(s*.92),2.7,.30,.16,MEN,'stein') for s in(-1,1)]; band(F,U(-1.2),U(1.2),2.82,.30,.30,MEN); band(F,U(-1.35),U(1.35),3.02,.12,.44,MEN)   # Türmaß wie das Blatt in mensa.glb
    for z,h,X in((1.0,2.1,((-2.9,1.15),(2.5,1.15),(5.0,1.15),(8.4,1.15),(12.6,1.15))),(5.25,2.6,((-3.6,1.15),(-.9,1.15),(1.8,1.15),(4.5,1.15),(7.8,1.15),(11.15,1.4),(14.0,1.15))),(10.0,1.6,((-3.6,1.1),(-.9,1.1),(1.8,1.1),(4.5,1.1),(7.8,1.1),(11.15,1.1),(14.0,1.1)))):
        for x,b in X:
            if prep.contains(box(U(x)-b/2,z,U(x)+b/2,z+h)): fen(F,'fensterstein',U(x),z,b,h,(1,1,1)); z==5.25 and band(F,U(x-b/2-.2),U(x+b/2+.2),z+h+.34,.16,.22,MEN)
# --- Auditorium
def auditorium(F,c,w,he,Q):
    U=lambda u:c+u; b=10.9; EG=(.76,.62,.55); OG=(.95,.92,.85); W_=(.72,.69,.61); T_=he
    stufen(F,U(0),7,b+2.4,b-.6,3.6,1.3,.20,(.74,.60,.55)); [F.balken(U(s*(b/2+.5)),0,U(s*(b/2+.5)),1.5,1.1,2.2,(.70,.55,.50),'stein') for s in(-1,1)]; [F.modul('kandelaber',U(s*(b/2+.5)),1.5,1,1,(1,1,1),y=1.4) for s in(-1,1)]
    for u in(-2.95,0,2.95):
        F.modul('bogentuer',U(u),1.42,1.02,1.08,W_,y=.05); fen(F,'rundfenster',U(u),7.15,1.35,2.95,W_); fen(F,'rundfenster',U(u),12.35,1.35,2.75,W_)
    [F.modul('statue_baldachin',U(u),2.1,.95,.95,(.88,.85,.78),y=.45) for u in(-4.4,-1.48,1.48,4.4)]
    band(F,U(-b/2),U(b/2),6.35,.30,.30,W_); band(F,U(-b/2),U(b/2),6.95,.16,.2,W_); [F.balken(U(u-.55),11.35,U(u+.55),11.35,1.0,.06,W_,'stein') for u in(-1.48,1.48)]; [F.balken(U(u),2.0,U(u),17.4,.34,.13,W_,'stein') for u in(-1.48,1.48)]
    scheibe(F,U(0),16.0,.62,.12,'neutral',(.95,.95,.92),W_,.2); G2=Fas(F.k,F.p(U(0),0),F.d,F.n); [G2.balken(0,16.0,x,16.0+z,.06,.18,(.15,.15,.18)) for x,z in((0,.5),(.3,-.15))]
    viereck(F.k,'putz',[F.p(U(-b/2),he-.3,.02),F.p(U(b/2),he-.3,.02),F.p(U(b/2),17.62,.02),F.p(U(-b/2),17.62,.02)],OG)   # Wand bis ans Gesims, das echte Dach fällt dort schon ab
    band(F,U(-b/2-.1),U(b/2+.1),17.5,.30,.42,W_); zahn(F,U(-b/2),U(b/2),17.18,.34,.22,W_,.55); dreieck(F,U(0),b,17.6,2.7,.10,OG); giebel(F,U(0),b,17.6,2.75,.10,W_,(1,.90,.84),4.5,'ziegel'); [F.modul('zackengiebel',U(s*(b/2-.5-q*.82)),17.95+q*.41+.14,1,1,W_,y=.25) for q in range(6) for s in(-1,1)]; F.modul('palmette',U(0),20.65,.9,1.2,W_,y=.2)
    for u,h in((-2.9,1.0),(0,1.9),(2.9,1.0)): F.balken(U(u),17.8,U(u),17.8+h*.72,.7,.05,W_,'stein',y=.1)
    for s in(-1,1):
        e=F.p(U(s*b/2),0,.05); zb=e[2]; [stumpf(e[:2],zb,8,0,'neutral',W_,r0,z0,r1,z1) for r0,z0,r1,z1 in((.36,-.5,.36,18.0),(.36,18.0,.56,18.5),(.56,18.5,.56,19.2),(.56,19.2,.05,19.3))]; [F.balken(U(s*b/2)+math.cos(a)*.5,19.2,U(s*b/2)+math.cos(a)*.5,19.6,.22,.2,W_,'stein',y=.05+math.sin(a)*.5) for a in np.arange(6)*np.pi/3]
# --- Stadttheater
def theater(F,c,w,he,Q):
    U=lambda u:c+u; b=10.0; W_=(.94,.90,.80); H=12.6
    stufen(F,U(0),2,13.7,12.9,4.6,4.0,.18,(.80,.74,.66)); [F.balken(U(-5.4),.36+.19*(i+.5),U(5.4),.36+.19*(i+.5),.19,3.6-.36*i,(.80,.74,.66),'stein') for i in range(7)]; rampe(F,U(0),10.8,3.96,1.44,.36,1.69); [F.balken(U(s*5.75),.75,U(s*5.75),.76,1.5,3.7,ROT_,'stein') or F.balken(U(s*5.75-.35),.8,U(s*5.75+.35),.8,1.6,3.7,ROT_,'stein') for s in(-1,1)]
    for i in range(8): z=1.7+.5*i; [F.balken(U(a),z+.23,U(e),z+.23,.46,.06,tuple(np.array(W_)*(1 if i%2 else .96)),'stein') for a,e in (((-b/2,-4.2),(-2.2,-1.0),(1.0,2.2),(4.2,b/2)) if z<4.6 else ((-b/2,b/2),))]
    for u in(-3.2,0,3.2): F.modul('bogentuer',U(u),1.66,1.0,.92,W_,y=.05)
    band(F,U(-b/2-.2),U(b/2+.2),5.85,.36,1.05,W_)
    for u in(-3.2,0,3.2): fen(F,'fensterstein',U(u),6.45,1.35,2.4,(1,1,1)); scheibe(F,U(u),10.2,.40,.05,'glas',(1,1,1),W_,.18)
    for u in(-4.8,-1.6,1.6,4.8): F.modul('saeule_kor',U(u),6.03,1.05,5.62,W_,y=.62); F.balken(U(u),6.05,U(u),11.6,.6,.10,W_,'stein')
    for u in(-3.2,0,3.2): band(F,U(u-1.2),U(u+1.2),6.95,.12,.10,W_,y=.62); [F.balken(U(u-1.1+.3*j),6.05,U(u-1.1+.3*j),6.9,.12,.12,W_,'stein',y=.6) for j in range(8)]
    band(F,U(-b/2-.2),U(b/2+.2),12.05,.62,1.10,W_); zahn(F,U(-b/2-.2),U(b/2+.2),12.44,.18,1.24,W_,.42); band(F,U(-b/2-.45),U(b/2+.45),12.66,.22,1.42,W_)
    dreieck(F,U(0),10.6,12.75,2.75,1.02,(.86,.80,.70)); giebel(F,U(0),10.8,12.75,2.8,1.02,W_,tiefe=2.6); s_=(.95,.91,.82)
    F.modul('figur_fluegel',U(0),12.8,1.2,1.2,s_,y=1.15,t=1.2); [F.modul('figur_sitzt',U(s*1.5),12.8,1.0,.95,s_,y=1.15) for s in(-1,1)]; [F.modul('figur_sitzt',U(s*2.8),12.8,1.1,.55,s_,y=1.15) for s in(-1,1)]
    F.modul('figur_fluegel',U(0),15.75,1.25,1.25,s_,y=.9); [F.modul('obelisk',U(s*(b/2+.7)),12.7,1,.95,W_,y=.4) for s in(-1,1)]
    for s in(-1,1):   # Seitenteile mit Nische
        u=s*(b/2+2.95)
        if abs(u)+1.6<max(c,w-c)+.2: F.balken(U(u-1.0),3.6,U(u+1.0),3.6,2.6,.07,W_,'stein'); scheibe(F,U(u),9.0,.62,.03,'putz',(.62,.55,.50),W_,.24); F.balken(U(u),6.9,U(u),9.0,1.24,.03,(.62,.55,.50)); F.modul('figur_nische',U(u),6.75,1.1,1.1,s_,y=.12); fen(F,'fensterstein',U(u),10.6,1.0,.75,(1,1,1)); band(F,U(u-2.0),U(u+2.0),5.85,.3,.16,W_)
    [quader(F,U(s*(b/2+5.2)),0,5.6,.7,(.90,.70,.60)) or quader(F,U(s*(b/2+5.2)),6.0,12.2,.7,W_) for s in(-1,1) if 0<U(s*(b/2+5.2))<w]
# --- Accouchierhaus
SB_=(.80,.69,.58)
def accou_west(F,c,w,he,Q):
    U=lambda u:c+u; b=11.1; [quader(F,U(s*(b/2-.4)),0,13.0,.8,SB_) for s in(-1,1)]; F.modul('hoftor',U(0),0,1,1,SB_,y=.02); 
    for u in(-3.9,-2.55,2.55,3.9)[:0]: pass
    for u in(-3.6,3.6): fen(F,'fensterstein',U(u),1.55,1.15,1.9,(1,1,1)); fen(F,'fensterstein',U(u),5.8,1.12,2.4,(1,1,1)); band(F,U(u-.95),U(u+.95),8.75,.18,.26,SB_); fen(F,'fensterstein',U(u),10.65,1.08,1.7,(1,1,1))
    fen(F,'fensterstein',U(0),5.8,1.25,2.4,(1,1,1)); fen(F,'fensterstein',U(0),10.65,1.08,1.7,(1,1,1)); [band(F,U(-b/2),U(b/2),z,.24,.16,SB_) for z in(4.65,9.6)]; band(F,U(-b/2-.3),U(b/2+.3),13.6,.9,.50,(.62,.46,.32)); zahn(F,U(-b/2),U(b/2),13.2,.22,.36,SB_,.5)
    dreieck(F,U(0),12.0,14.05,2.95,.1,(.95,.86,.74)); giebel(F,U(0),12.2,14.05,3.0,.1,SB_,(1,.90,.82),4.0,'ziegel'); scheibe(F,U(0),15.1,.62,.14,'glas',(1,1,1),SB_,.24)
def accou_sued(F,c,w,he,Q):
    U=lambda u:c+u; b=w; [quader(F,U(s*(b/2-.45)),0,13.0,.9,SB_) for s in(-1,1)]; [band(F,U(-b/2),U(b/2),z,.26,.16,SB_) for z in(4.65,9.6)]; band(F,U(-b/2),U(b/2),.25,.5,.12,SB_)
    for u in(-b*.38,-b*.23,b*.23,b*.38): fen(F,'fensterstein',U(u),1.55,1.18,1.9,(1,1,1)); fen(F,'fensterstein',U(u),5.8,1.12,2.45,(1,1,1)); fen(F,'fensterstein',U(u),10.65,1.08,1.75,(1,1,1))
    for u in(-1.75,0,1.75): fen(F,'rundfenster',U(u),1.4,1.15,2.5,SB_); fen(F,'rundfenster',U(u),5.7,1.15,3.0,SB_); fen(F,'fensterstein',U(u),10.65,1.08,1.75,(1,1,1))
    band(F,U(-b/2-.3),U(b/2+.3),13.6,.9,.50,(.62,.46,.32)); zahn(F,U(-b/2),U(b/2),13.2,.22,.36,SB_,.5)
# --- Reitstall
def reitstall(F,c,w,he,Q):
    U=lambda u:c+u; q_=(.94,.84,.70); g_=(.70,.50,.44); band(F,0,w,.22,.5,.12,q_); band(F,0,w,he-.16,.34,.36,q_); [quader(F,e,0,he-.4,.7,q_) for e in(.35,w-.35)]
    for u in(-18.7,-14.5,-10.3,-6.4,6.4,10.2,14.4,18.5): fen(F,'fenster',U(u),2.8,1.6,3.0,(1,1,1)); [F.balken(U(u+s*.93),2.7,U(u+s*.93),5.9,.26,.12,q_,'stein') for s in(-1,1)]; band(F,U(u-1.06),U(u+1.06),5.95,.30,.15,q_); band(F,U(u-1.12),U(u+1.12),2.68,.20,.22,q_)
    b=9.3; F.balken(U(-b/2),he/2,U(b/2),he/2,he,.30,(.90,.82,.70),'stein'); [quader(F,U(s*(b/2-.32)),0,he-.3,.62,q_,.38) for s in(-1,1)]; F.modul('reittor',U(0),0,1,1,q_,y=.31)
    F.balken(U(-2.0),6.95,U(2.0),6.95,.95,.38,(.86,.76,.62),'stein'); [band(F,U(-1.7),U(1.7),6.95+z,.035,.02,(.42,.34,.30),y=.385) for z in(-.24,-.08,.08,.24)]; band(F,U(-b/2-.5),U(b/2+.5),he-.05,.34,.75,g_); dreieck(F,U(0),10.4,he+.1,2.65,.34,(.92,.84,.70)); giebel(F,U(0),10.6,he+.1,2.7,.34,g_,(1,.90,.84),5.5,'ziegel'); F.modul('koenigswappen',U(0),he+.22,1,.95,(.92,.80,.62),y=.42,t=1.1)
# --- Michaelishaus
def michaelis(F,c,w,he,Q):
    U=lambda u:c+u; r_=(.70,.70,.66); b=w; band(F,U(-b/2),U(b/2),.68,1.36,.14,(.80,.71,.63)); ax=[-13.6,-10.9,-8.2,-5.5,-2.55,0,2.55,5.5,8.2,10.9,13.6]
    for u in ax:
        if abs(u)>.1: fen(F,'fensterstein',U(u),2.45,1.05,1.85,(1,1,1))
        fen(F,'fensterstein',U(u),5.8,1.05,2.2,(1,1,1)); abs(u)>.1 and F.modul('kellerfenster',U(u),.45,1,1,(1,1,1),y=.13)
    F.modul('tuer',U(0),1.45,1.25,1.15,(.36,.52,.55),y=.03); band(F,U(-1.0),U(1.0),4.6,.2,.4,r_); band(F,U(-b/2),U(b/2),9.35,.7,.40,r_); aufsatz(F,U(0),8.4,9.6,12.7,2.9,5.6,(.86,.72,.66),r_,(-2.55,0,2.55),1.6)
    F.balken(U(-1.3),.7,U(1.3),.7,1.4,1.7,(.72,.62,.55),'stein')
    for s in(-1,1): [F.balken(U(s*(1.3+.32*i)),.175*(7-i)/2,U(s*(1.3+.32*(i+1))),.175*(7-i)/2,.175*(7-i),1.5,(.76,.68,.62),'stein') for i in range(7)]; F.balken(U(s*1.3),2.3,U(s*3.5),.95,.05,.05,(.24,.25,.28),y=1.5); [F.balken(U(s*(1.3+.44*i)),1.4-.24*i,U(s*(1.3+.44*i)),2.3-.27*i,.03,.03,(.24,.25,.28),y=1.5) for i in range(6)]; F.modul('wandlampe',U(s*1.15),3.0)
def aufsatz(F,u,b,z0,z1,gh,tiefe,inf,rahm,fx,fh,fach=None,dachc=(1,.90,.84)):
    """höherer Mittelteil mit Giebel über der Traufe"""
    p=lambda x,z,y:F.p(u+x,z,y); k=F.k; e=b/2
    viereck(k,'putz',[p(-e,z0-.3,.06),p(e,z0-.3,.06),p(e,z1,.06),p(-e,z1,.06)],inf); viereck(k,'putz',[p(-e,z0-.3,-tiefe),p(-e,z0-.3,.06),p(-e,z1,.06),p(-e,z1,-tiefe)],np.array(inf)*.9); viereck(k,'putz',[p(e,z0-.3,.06),p(e,z0-.3,-tiefe),p(e,z1,-tiefe),p(e,z1,.06)],np.array(inf)*.9); dreieck(F,u,b,z1,gh,.06,inf)
    viereck(k,'putz',[p(e,z0-.3,-tiefe),p(-e,z0-.3,-tiefe),p(-e,z1,-tiefe),p(e,z1,-tiefe)],np.array(inf)*.9); tri(k,'putz',np.array([p(e+.35,z1-.25,-tiefe),p(-e-.35,z1-.25,-tiefe),p(0,z1+gh+.12,-tiefe)]),-F.n,np.array([(0,0),(b/2.6,0),(b/5.2,-gh/2.6)]),lin(np.array(inf)*.9))   # Rückgiebel über dem Hauptdach
    dreieck(F,u,b+.7,z1-.29,gh+.37,.03,inf)   # füllt den Streifen zwischen Giebelfeld und Dach
    for s in(-1,1): q=[p(s*(e+.35),z1-.25,.45),p(s*(e+.35),z1-.25,-tiefe),p(0,z1+gh+.12,-tiefe),p(0,z1+gh+.12,.45)]; viereck(k,'ziegel',q if s>0 else q[::-1],dachc); q=[p(s*(e+.35),z1-.29,.45),p(s*(e+.35),z1-.29,.02),p(0,z1+gh+.08,.02),p(0,z1+gh+.08,.45)]; viereck(k,'holz',q[::-1] if s>0 else q,np.array(rahm)*.7); F.balken(u+s*(e+.35),z1-.22,u,z1+gh+.12,.26,.48,rahm,'stein' if fach is None else 'balken')
    for x in fx: fen(F,'fensterstein' if fach is None else 'fenster',u+x,z0+.7,1.0 if fach is None else .8,fh,(1,1,1),None,.06)
    if fach is None: band(F,u-e,u+e,z1-.05,.35,.34,rahm); scheibe(F,u,z1+gh*.42,.42,.10,'glas',(1,1,1),rahm,.18)
    else:
        [F.balken(u-e,z,u+e,z,h_,.14,fach) for z,h_ in((z0+.1,.32),(z0+.62,.16),(z1-.1,.26),(z1+gh*.42,.18))]; [F.balken(u+x,z0,u+x,min(z1+gh-.2,z1+gh*(1-abs(x)/e)-.1),.30 if abs(x)>e-.3 else .18,.13,fach) for x in(-e+.15,-e*.5,-e*.17,e*.17,e*.5,e-.15)]; [F.balken(u+s*e*.92,z0+.75,u+s*e*.55,z1-.3,.15,.12,fach) for s in(-1,1)]; fen(F,'fenster',u,z1+.25,.8,1.2,(1,1,1),None,.06)
# --- Hardenberger Hof
def hardenberg(F,c,w,he,Q):
    HO=(.46,.32,.28); IN=(.95,.94,.91); U=lambda u:u; k=F.k; steinab=w*.68
    [F.balken(0,z,w,z,h,.13,HO) for z,h in((3.05,.24),(6.35,.32),(6.7,.2),(he-.15,.28))]; F.balken(0,.25,w,.25,.6,.14,(.86,.76,.66),'stein')
    B=1.16; n=int(w/B); xs=[w*(i)/n for i in range(n+1)]
    for x in xs:
        x=min(max(x,.12),w-.12); F.balken(x,0 if x<steinab else 6.4,x,he-.2,.18,.10,HO); F.balken(x,5.75,x,6.2,.16,.24,HO); F.balken(x,6.18,x,6.45,.2,.30,tuple(np.array(HO)*.9))
    F.balken(steinab,3.1,w,3.1,6.1,.12,(.88,.82,.72),'stein'); quader(F,steinab+.3,0,6.1,.6,(.80,.66,.56),.18); quader(F,w-.3,0,6.1,.6,(.80,.66,.56),.18)
    for i in range(5):
        x=w*(i*2+1)/10
        for dx in(-.46,.46): fen(F,'fenster',x+dx,6.85,.8,2.0,(1,1,1)); (x<steinab) and (fen(F,'fenster',x+dx,3.3,.8,1.8,(1,1,1)),fen(F,'fenster',x+dx,.6,.8,1.3,(1,1,1)))
    fen(F,'fensterstein',steinab+(w-steinab)*.62,1.4,1.7,2.4,(1,1,1),None,.13); F.modul('portal',steinab-1.5,0,.95,.92,(.42,.30,.22),y=.05); aufsatz(F,3.35,6.5,he,13.7,6.0,6.5,IN,HO,(-.5,.5),1.9,HO)
# --- Synagoge: Ostfront, Nord- und Südeingang
SYW=(1,1,1); SYD=(.60,.42,.35); SYR=(.96,.91,.80)
def syn_ost(F,c,w,he,Q):
    U=lambda u:c+u; scheibe(F,U(0),7.4,1.45,.10,'glas',(1,1,1),SYR,.36)
    for w0 in(0,math.pi): q=[(U(math.sin(w0+i*2*math.pi/3)*1.36),7.4+math.cos(w0+i*2*math.pi/3)*1.36) for i in range(3)]; [F.balken(*a,*b,.10,.18,SYR) for a,b in zip(q,q[1:]+q[:1])]
    [band(F,U(-3),U(3),z,.16,.05,SYD) for z in(.9,1.7,2.5,3.3)]; [fen(F,'rundfenster',U(u),1.4,.62,1.9,SYR) for u in(-1.2,0,1.2)]; band(F,U(-3),U(3),4.3,.3,.12,SYD)
def syn_tor(F,u):
    F.balken(u-1.35,2.1,u+1.35,2.1,4.2,.75,(.93,.80,.60),'stein'); F.modul('bogentuer',u,.15,.82,.84,SYR,y=.76); dreieck(F,u,3.0,4.2,1.5,.76,(.93,.80,.60)); giebel(F,u,3.0,4.2,1.5,.76,SYR,(1,.86,.78),.4,'ziegel',.2); [F.balken(u-.7,.05+.0*i,u+.7,.05,.14,1.5-.4*i,(.8,.72,.64),'stein') for i in range(1)]
SPF={}
def syn_rest():
    for s in(-1,1):
        c=sy(15.3,s*4.25); r_=1.72; zb=turm(tuple(c),SR,r_,'klinker',(1,.97,.93),[(4,None,None,r_,-1.5,r_,13.2),(4,'stein',SYR,r_+.16,13.0,r_+.16,13.35),(8,'klinker',(.88,.80,.72),r_-.05,13.35,1.45,14.2),(8,'klinker',(.88,.80,.72),1.45,14.2,.10,19.4),(8,'stein',SYR,.22,19.2,.05,20.0)])
        for F in seiten(tuple(c),zb,4,SR,r_+.01):
            [band(F,-r_,r_,z,.16,.05,SYD) for z in(.9,1.7,2.5,3.3,6.4,8.6)]; [F.balken(e,-.5,e,13,.32,.12,SYD,'stein') for e in(-r_+.16,r_-.16)]; fen(F,'rundfenster',0,5.0,.8,2.4,SYR); scheibe(F,0,8.0,.32,.06,'glas',(1,1,1),SYR,.14); [fen(F,'rundfenster',q,9.7,.72,2.5,SYR) for q in(-.48,.48)]; dreieck(F,0,2.6,13.35,1.7,.10,(1,.97,.93),'klinker'); giebel(F,0,2.6,13.35,1.7,.10,SYR,(.88,.80,.72),.6,'klinker',.18)
        m=sy(12.35,s*6.0); n=np.array([-math.sin(SR),math.cos(SR),0])*s; F=Fas(kach(*m),np.r_[m,float(hz([m[0]],[m[1]])[0])],np.cross(UP,n),n); syn_tor(F,0)
