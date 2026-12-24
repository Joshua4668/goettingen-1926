# ================= Türme, Giebelfronten, Tafeln, Denkmale =================
def stumpf(c,zb,n,rot,mat,col,r0,z0,r1,z1,sx=1.,sy=1.):
    """Pyramidenstumpf, r = Abstand Mitte-Seitenfläche"""
    f=1/math.cos(math.pi/n); k=kach(c[0],c[1]); a=[rot+math.pi/n*(2*i+1) for i in range(n)]
    for i in range(n):
        p=lambda j,r,z:(lambda X,Y:np.array([c[0]+X*math.cos(rot)-Y*math.sin(rot),c[1]+X*math.sin(rot)+Y*math.cos(rot),zb+z]))(math.cos(a[j%n]-rot)*r*f*sx,math.sin(a[j%n]-rot)*r*f*sy); P=[p(i,r0,z0),p(i+1,r0,z0),p(i+1,r1,z1),p(i,r1,z1)]
        if r1<.02: q=np.array(P[:3]); m=np.cross(q[1]-q[0],q[2]-q[0]); m/=np.linalg.norm(m); tri(k,mat,q,m,np.array([(0,0),(2*r0*math.tan(math.pi/n)/TILE.get(mat,1.5),0),(r0*math.tan(math.pi/n)/TILE.get(mat,1.5),-(z1-z0)/TILE.get(mat,1.5))]),lin(col))
        else: viereck(k,mat,P,col)
def seiten(c,zb,n,rot,r):
    for i in range(n):
        a=rot+2*math.pi*(i+1)/n; m=np.array([math.cos(a),math.sin(a),0]); yield Fas(kach(c[0],c[1]),np.array([c[0],c[1],zb])+m*r,np.cross(UP,m),m)
def achse(fp):
    q=np.array(fp.minimum_rotated_rectangle.exterior.coords); e=q[1]-q[0]; l=[np.hypot(*(q[1]-q[0])),np.hypot(*(q[2]-q[1]))]; return math.atan2(e[1],e[0]),l
def sockel(c,r,rot,zb,h=6):
    f=math.sqrt(2)*r; p=[np.array([c[0]+math.cos(rot+math.pi/4+i*math.pi/2)*f,c[1]+math.sin(rot+math.pi/4+i*math.pi/2)*f]) for i in range(4)]
    for a,b in zip(p,p[1:]+p[:1]): KOL[kach(*c)].append(np.array([[*a,zb-1.5],[*b,zb-1.5],[*b,zb+h],[*a,zb-1.5],[*b,zb+h],[*a,zb+h]]))
def uhr(F,z,r=.9,y=.06):
    t=np.linspace(0,2*np.pi,25); P=[F.p(0,z,y)]+[F.p(math.sin(q)*r,z+math.cos(q)*r,y) for q in t]
    for i in range(24):
        q=np.array([P[0],P[i+2],P[i+1]]); tri(F.k,'neutral',q,F.n,np.zeros((3,2))+.3,lin((.93,.91,.84)))
    F.balken(0,z,0,z+r*.8,.07*r+.03,y+.04,(.1,.1,.1)); F.balken(0,z,r*.5,z-.25*r,.08*r+.03,y+.04,(.1,.1,.1)); [F.balken(math.sin(q)*r*.84,z+math.cos(q)*r*.84,math.sin(q)*r*.98,z+math.cos(q)*r*.98,.05,y+.03,(.1,.1,.1)) for q in np.arange(12)*math.pi/6]
def turm(c,rot,r,mat,col,teil,fen=()):
    zb=float(hz([c[0]],[c[1]])[0]); sockel(c,r,rot,zb)
    for n,m_,co,r0,z0,r1,z1 in teil: stumpf(c,zb,n,rot,m_ or mat,co or col,r0,z0,r1,z1)
    for n,rr,z,b,h in fen: [F.modul('gotik',0,z,b,h) for F in seiten(c,zb,n,rot,rr)]
    return zb
DK=(.62,.70,.76); GR=(.60,.79,.71); GOLD=(.9,.72,.3)
def helm(c,rot,n,zb,z0,W,prof,mat,col,sx=1.,sy=1.):
    for (r0,h0),(r1,h1) in zip(prof,prof[1:]): stumpf(c,zb,n,rot,mat,col,r0*W,z0+h0*W,max(r1*W,.005),z0+h1*W,sx,sy)
def spitze(c,z,h=2.0): ins(kach(*c),'balken',UP*h,(-.06,0,0),(0,.06,0),(*c,z+h/2),lin(GOLD)); k=kach(*c); stumpf(c,z,8,0,'neutral',GOLD,.05,.0,.26,.22); stumpf(c,z,8,0,'neutral',GOLD,.26,.22,.05,.46); ins(k,'wetterfahne',(1.5,0,0),(0,1.5,0),UP*1.5,(*c,z+h-.6),(1,1,1))
def fiale(p,zb,z0,h,b,col): stumpf(p,zb,4,0,'stein',col,b,z0,b,z0+h*.5); stumpf(p,zb,4,0,'stein',col,b*1.3,z0+h*.5,b*1.3,z0+h*.55); stumpf(p,zb,4,math.pi/4*0,'stein',col,b*.95,z0+h*.55,0,z0+h)
def giebelwand(F,uc,b,z,h,y,mat,col,rand): dreieck(F,uc,b,z,h,y,col,mat); [F.balken(uc+s*b/2,z+.05,uc,z+h+.1,.34,y+.18,rand,'stein') for s in(-1,1)]
def kasten(c,rot,l,b,z0,z1,mat,col): zb=float(hz([c[0]],[c[1]])[0]); r=min(l,b)/2; stumpf(c,zb,4,rot,mat,col,r,z0,r,z1,l/2/r,b/2/r); return zb
JW=(.90,.84,.77); JA=(.90,.79,.74); JG=(.70,.60,.56); JD=(.78,.84,.94)
def johannis():
    rot=math.radians(-2); c=(-51.4,15.8); L_,B_=9.0,23.0; zb=kasten(c,rot,L_,B_,-1.5,27.,'bruchstein',JW); sockel(c,4.4,rot,zb); sockel((c[0]-.25,c[1]+7),4.4,rot,zb); sockel((c[0]+.25,c[1]-7),4.4,rot,zb)
    e=np.array([math.cos(rot),math.sin(rot)]); f=np.array([-e[1],e[0]]); P=lambda x,y:np.array(c)+e*x+f*y; stumpf(c,zb,4,rot,'stein',JG,L_/2+.35,26.7,L_/2+.35,27.3,1,(B_/2+.35)/(L_/2+.35)); stumpf(c,zb,4,rot,'stein',JG,L_/2+.12,4.3,L_/2+.12,4.7,1,(B_/2+.12)/(L_/2+.12)); stumpf(c,zb,4,rot,'neutral',(.5,.48,.46),L_/2,27.0,.01,27.6,1,B_/L_)
    F=Fas(kach(*c),np.r_[P(-L_/2,0),zb],np.r_[-f,0],np.r_[-e,0])     # Westseite
    for u in(-8.6,-3.6,3.6,8.6): F.modul('gotik',u,23.2,1.0,2.6,JG); F.modul('gotik',u,28.4,1.0,2.4,JG)
    F.modul('torblatt_spitz',0,.3,4.0,4.9,(.72,.55,.42)); [F.modul('torbogen_spitz',0,.3,4.0*q,4.9*q,JG,y=yy) for q,yy in((1.0,.0),(1.10,.16),(1.21,.32))]; giebelwand(F,0,5.6,5.1,3.6,.42,'bruchstein',JA,JG); scheibe(F,0,6.5,.45,.50,'bleiglas',(1,1,1),JG,.16); stufen(F,0,3,5.2,4.4,1.6,.9,.16)
    for s in(-1,1):   # Eckquader und Ecktürmchen
        for x in(-1,1): q=P(x*L_/2,s*B_/2); G2=Fas(kach(*c),np.r_[P(x*L_/2,s*(B_/2-.35)),zb],np.r_[f*x,0],np.r_[e*x,0]); quader(G2,0,0,26.6,.8,JG,.06,.6); G3=Fas(kach(*c),np.r_[P(x*(L_/2-.35),s*B_/2),zb],np.r_[-e*s,0],np.r_[f*s,0]); quader(G3,0,0,26.6,.8,JG,.06,.6)
    for y0,W_,nord in((7.2,8.7,1),(-7.0,9.15,0)):
        m=P(0,y0); a=W_/2-.35; stumpf(m,zb,8,rot,'bruchstein',JA,a,27,a,37.2); stumpf(m,zb,8,rot,'stein',JG,a+.10,36.9,a+.45,37.5); stumpf(m,zb,8,rot,'stein',JG,a+.45,37.5,a+.1,38.0); stumpf(m,zb,8,rot,'bruchstein',JA,a-.06,37.6,a-.06,45.9)
        for G_ in seiten(m,zb,8,rot,a+.01): G_.modul('gotik',0,29.6,1.45,6.6,JG); G_.modul('gotik',0,39.0,1.75,6.2,JG); G_.modul('gotik',0,38.7,2.2,6.9,JG,y=-.10); w_=a*math.tan(math.pi/8); [G_.balken(s*w_,27.2,s*w_,36.9,.34,.12,JG,'stein') for s in(-1,1)]; [G_.balken(s*(w_-.02),38,s*(w_-.02),45.8,.34,.10,JG,'stein') for s in(-1,1)]
        for q in((-1,0),(0,1),(1,0)) if nord else ((-1,0),(0,-1),(1,0)):   # Giebel, die ins Achteck laufen
            d_=e*q[0]+f*q[1]; o_=m+e*q[0]*L_/2 if q[0] else P(0,q[1]*B_/2); G_=Fas(kach(*c),np.r_[o_,zb],np.cross(UP,np.r_[d_,0]),np.r_[d_,0]); giebelwand(G_,0,W_-1.2,27.2,5.2,-.05,'bruchstein',JW,JG); kr=[(-1,L_/2)] ; p0=np.r_[o_-d_*.0,zb]
            for s in(-1,1): A_=p0+np.cross(UP,np.r_[d_,0])*s*(W_-1.2)/2+UP*27.2; Z_=p0+UP*32.4; D_=np.r_[-d_*1.6,0]; v_=[A_,Z_,Z_+D_*1.0,A_+D_]; viereck(kach(*c),'ziegel',v_ if s<0 else v_[::-1],(.9,.8,.76))
        for x in(-1,1): fiale(P(x*(L_/2-.45),(B_/2-.45)*(1 if nord else -1)),zb,27.2,6.8,.36,JG); fiale(P(x*(L_/2-.45),y0-(W_/2-.2)*(1 if nord else -1)),zb,27.2,5.6,.30,JG)
        if nord:
            stumpf(m,zb,8,rot,'holz',(.55,.52,.52),a+.35,45.7,a+.35,46.0); stumpf(m,zb,8,rot,'holz',(.42,.36,.36),a-.35,46,a-.35,48.4)
            for G_ in seiten(m,zb,8,rot,a+.30): w_=(a+.3)*math.tan(math.pi/8); HB=(.66,.72,.80); [G_.balken(-w_,z_,w_,z_,.13,.12,HB) for z_ in(46.1,47.15,48.4)]; [G_.balken(x_,46,x_,48.4,.16,.12,HB) for x_ in(-w_,0,w_)]; [G_.balken(s*.12,46.2,s*(w_-.1),47.05,.09,.08,HB) or G_.balken(s*(w_-.1),46.2,s*.12,47.05,.09,.08,HB) for s in(-1,1)]
            helm(m,rot,8,zb,48.3,W_,[(.55,0),(.56,.02),(.33,.12),(.21,.25),(.155,.32),(.155,.40),(.19,.41),(.11,.43),(0,1.36)],'schiefer',JD); spitze(tuple(m),zb+60.0,3.2)
        else:
            helm(m,rot,8,zb,45.8,W_,[(.53,0),(.42,.08),(.30,.16),(.16,.27),(.135,.28)],'schiefer',JD); [G_.balken(s*.42,48.3,s*.42,50.9,.13,.13,(.45,.40,.40)) or G_.balken(-.5,48.9,.5,48.9,.10,.10,(.45,.40,.40)) for G_ in seiten(m,zb,8,rot,1.1) for s in(-1,1)]; stumpf(m,zb,8,rot,'holz',(.30,.26,.28),.75,48.3,.75,50.9); helm(m,rot,8,zb,45.8,W_,[(.16,.56),(.17,.57),(.12,.68),(.05,.76),(.01,.82)],'schiefer',JD); spitze(tuple(m),zb+53.2,2.6)
            G_=list(seiten(m,zb,8,rot,a))[7]; uhr(G_,43.6,.85,.30)
def jacobi():
    c=(89.8,234.4); rot=achse(name['St. Jacobi'])[0]; S1=(.80,.72,.68); SR_=(.80,.72,.68); W=9.7; a=W/2
    zb=turm(c,rot,a,'bruchstein',S1,[(4,None,None,a,-1.5,a,26),(4,'stein',SR_,a+.25,25.7,a+.25,26.3),(8,None,(.70,.64,.62),a-.35,26,a-.35,37.3),(8,'stein',SR_,a-.2,37.1,a-.05,37.7),(8,None,None,a-.45,37.5,a-.45,48.0),(8,'stein',SR_,a-.45,47.7,a+.40,48.3),(8,'stein',SR_,a+.40,48.3,a-.3,48.9),(8,None,None,a-.65,48.6,a-.65,58.0),(8,'stein',SR_,a-.6,57.8,a-.15,58.3),(8,'putz',(.95,.92,.83),a-.68,58.2,a-.68,61.6)])
    helm(c,rot,8,zb,58.3,W,[(.45,.345),(.50,.37),(.43,.49),(.39,.65),(.27,.79),(.19,.85),(.089,.91),(.087,1.13),(.10,1.14),(.08,1.19),(.04,1.25),(.0,1.29)],'neutral',GR); spitze(c,zb+70.4,3.0)
    for i,F in enumerate(seiten(c,zb,8,rot,a-.44)): F.modul('gotik',0,39.0,1.75,7.6,SR_); F.modul('gotik',0,49.8,1.6,7.0,SR_,y=-.20); w_=(a-.44)*math.tan(math.pi/8); [F.balken(s*w_,37.7,s*w_,47.6,.32,.12,SR_,'stein') for s in(-1,1)]; [F.balken(s*(w_-.08),48.9,s*(w_-.08),57.8,.30,.0+.08,SR_,'stein',y=-.18) for s in(-1,1)]; giebelwand(F,0,3.3,27.0,4.6,.25,'bruchstein',SR_,SR_)
    for z_ in(48.1,58.1):
        for i in range(8): q=rot+math.pi/8*(2*i+1); d=np.array([math.cos(q),math.sin(q),0]); o=np.array([*c,zb+z_]); ins(kach(*c),'balken',d*1.3,np.cross(UP,d)*.24,UP*.26,o+d*(a/math.cos(math.pi/8)+.35),lin(SR_))
    for F in seiten(c,zb,8,rot,a-.66): w_=(a-.66)*math.tan(math.pi/8); HB=(.46,.30,.28); [F.balken(-w_,z_,w_,z_,.17,.10,HB) for z_ in(58.5,59.3,60.1,60.9,61.55)]; [F.balken(x_,58.4,x_,61.6,.20,.12,HB) for x_ in(-w_+.05,0,w_-.05)]
    for i,F in enumerate(seiten(c,zb,4,rot,a+.01)):
        [F.balken(s*(a-.55),-1,s*(a-.55),25.5,1.15,.75,SR_,'stein') for s in(-1,1)]; aussen=F.n[:2]@(np.array(name['St. Jacobi'].centroid.coords[0])-c)<0
        if aussen and abs(F.n[:2]@np.array([math.cos(rot),math.sin(rot)]))>.9: F.modul('gotik',0,9.5,3.4,13.5,SR_); F.modul('torblatt_spitz',0,.2,3.4,4.6,(.60,.44,.34)); [F.modul('torbogen_spitz',0,.2,3.4*q,4.6*q,SR_,y=.25*k) for k,q in enumerate((1,1.12,1.24))]; giebelwand(F,0,5.4,5.0,3.4,.55,'bruchstein',S1,SR_); stufen(F,0,3,5,4.4,1.8,1.1,.16)
        elif aussen or 1: F.modul('gotik',0,11,1.9,9.5,SR_)
    for i in range(4): q=rot+math.pi/4+i*math.pi/2; fiale((c[0]+math.cos(q)*(a-.4)*1.414,c[1]+math.sin(q)*(a-.4)*1.414),zb,26.2,7.0,.42,SR_)
def albani():
    c=(464.4,86.1); rot=achse(name['St. Albani'])[0]; lx,ly=8.4,10.7
    if abs(math.cos(rot))<.7: rot-=math.pi/2
    AS=(.84,.79,.71); AQ=(.74,.65,.61); r=lx/2; sy_=ly/lx; zb=float(hz([c[0]],[c[1]])[0]); sockel(c,4.4,rot,zb); stumpf(c,zb,4,rot,'bruchstein',AS,r,-1.5,r,28.4,1,sy_)
    for z_,o_,h_ in((22.0,.18,.4),(28.2,.35,.6)): stumpf(c,zb,4,rot,'stein',AQ,r+o_*.4,z_,r+o_,z_+h_*.6,1,sy_); stumpf(c,zb,4,rot,'stein',AQ,r+o_,z_+h_*.6,r,z_+h_,1,sy_)
    helm(c,rot,4,zb,28.7,1.,[(r*1.04,0),(r*.96,.5),(r*.88,1.2),(r*.81,2.3),(r*.73,3.4),(r*.59,4.7),(r*.39,5.8),(r*.20,6.6),(.62,6.75)],'schiefer',DK,1,sy_*1.0); stumpf(c,zb,4,rot,'holz',(.55,.48,.44),.62,35.2,.62,36.9); helm(c,rot,4,zb,36.9,1.,[(.85,0),(.80,.12),(.52,.55),(.10,1.0),(.02,1.3)],'schiefer',DK); spitze(c,zb+38.0,2.2)
    e=np.array([math.cos(rot),math.sin(rot),0]); f=np.array([-e[1],e[0],0])
    for n_,h_,b_ in((e,lx/2,ly),(-e,lx/2,ly),(f,ly/2,lx),(-f,ly/2,lx)):
        F=Fas(kach(*c),np.array([*c,zb])+n_*(h_+.01),np.cross(UP,n_),n_); [quader(F,s*(b_/2-.42),0,28,.85,AQ,.07,.55) for s in(-1,1)]; fx=(-2.3,2.3) if abs(n_[0])>.7 else (0,); [F.modul('gotik',x,23.0,1.6,4.6,AQ) for x in fx]; abs(n_[0])<=.7 and F.modul('gotik',0,15.5,1.5,5.2,AQ)
def marien():
    c=(-308.6,-38.8); rot=achse(name['Sankt Marien'])[0]; P=(.93,.87,.82); R=(.70,.55,.52); lx,ly=5.8,4.5
    if abs(math.cos(rot))<.7: rot-=math.pi/2
    for a,b,za,ze in(((-306.10,-36.14),(-306.44,-39.06),18.61,16.31),((-306.53,-39.9),(-306.77,-41.91),None,None)):   # Neben dem Turm haben Hauptschiff und südliches Seitenschiff in den Daten keine Westwand
        a,b=np.array(a),np.array(b); L=np.linalg.norm(b-a); d=np.r_[(b-a)/L,0]; z=float(hz([a[0]],[a[1]])[0]); T=min((T for T in TEILE if T['kirche']),key=lambda T:T['fp'].distance(Point((a+b)/2))); za,ze=za or T['ztop'],ze or T['ztop']
        rest(kach(*a),np.r_[a,z],d,np.array([d[1],-d[0],0]),[Polygon([(0,-1.2),(L,-1.2),(L,ze-z),(0,za-z)])],'bruchstein',lin(T['st']['kf']))
    r=lx/2; sy_=ly/lx; zb=float(hz([c[0]],[c[1]])[0]); sockel(c,2.6,rot,zb); stumpf(c,zb,4,rot,'putz',P,r,-1.5,r,20.2,1,sy_); stumpf(c,zb,4,rot,'stein',R,r+.14,13.5,r+.14,13.85,1,(ly/2+.14)/(r+.14)); stumpf(c,zb,4,rot,'stein',R,r+.2,19.9,r+.35,20.3,1,(ly/2+.3)/(r+.3))
    helm(c,rot,4,zb,20.2,1.,[(r*1.20,0),(r*.95,.55),(r*.80,1.45),(r*.78,5.3),(r*.86,5.4),(r*.66,6.3),(r*.28,8.1)],'schiefer',(.72,.78,.88),1,sy_); stumpf(c,zb,4,rot,'neutral',(.62,.70,.76),.72,28.2,.72,29.5); helm(c,rot,8,zb,29.5,1.,[(1.0,0),(.95,.1),(.72,.7),(.12,1.45)],'neutral',(.66,.74,.80)); spitze(c,zb+30.8,2.4)
    e=np.array([math.cos(rot),math.sin(rot),0]); f=np.array([-e[1],e[0],0])
    for n_,h_,b_ in((e,lx/2,ly),(-e,lx/2,ly),(f,ly/2,lx),(-f,ly/2,lx)):
        F=Fas(kach(*c),np.array([*c,zb])+n_*(h_+.01),np.cross(UP,n_),n_); [F.balken(s*(b_/2-.30),0,s*(b_/2-.30),19.9,.62,.08,R,'stein') for s in(-1,1)]; F.modul('gotik',0,14.6,1.5,4.2,R); F.modul('gotik',0,9.0,.7,2.0,R); F.modul('reittor',0,0,.95,.88,R,y=.02)
        o_=np.array([*c,zb])+n_*(h_*.785+.03); uhr(Fas(kach(*c),o_,np.cross(UP,n_),n_),23.7,.95)
def michael():
    MB=(.84,.75,.67); MW=(.93,.82,.75); KU=(.62,.78,.70); po=name['St. Michael']; e=kante(po,(140,-225)); _,p,d,n,L=e; b=13.2; c0=np.array([103.6,-211.4]); m=p+d*min(max((c0-p)@d,b/2),max(L-b/2,b/2)); zb=float(hz([m[0]+n[0]],[m[1]+n[1]])[0]); F=Fas(kach(*m),np.r_[m+n*.05,zb],np.r_[d,0],np.r_[n,0]); k=F.k; T_=12.7
    viereck(k,'bruchstein',[F.p(-b/2,-1.5,.0),F.p(b/2,-1.5,.0),F.p(b/2,T_,.0),F.p(-b/2,T_,.0)],MB); [viereck(k,'bruchstein',[F.p(s*b/2,-1.5,0),F.p(s*b/2,-1.5,-3.2),F.p(s*b/2,T_,-3.2),F.p(s*b/2,T_,0)][::1 if s>0 else -1],MB) for s in(-1,1)]; viereck(k,'neutral',[F.p(-b/2,T_,0),F.p(b/2,T_,0),F.p(b/2,T_,-3.2),F.p(-b/2,T_,-3.2)],(.5,.5,.45)); sockel(m-n*b/2+n*.05,b/2,math.atan2(d[1],d[0]),zb)
    [quader(F,s*(b/2-.45),0,T_-.6,.9,MW,.12,.5) for s in(-1,1)]; [F.balken(x,.9,x,T_-.6,.62,.14,MW,'stein') for x in(-2.35,2.35)]; band(F,-b/2,b/2,.45,.9,.18,MW); band(F,-b/2,b/2,6.5,.35,.24,MW); band(F,-b/2-.2,b/2+.2,T_-.25,.55,.50,MW); band(F,-b/2-.35,b/2+.35,T_+.08,.18,.72,MW)
    for x in(-4.3,4.3): fen(F,'fensterstein',x,2.0,1.5,3.3,(1,1,1)); band(F,x-1.2,x+1.2,5.75,.25,.30,MW)
    F.modul('tuer',0,.5,1.75,1.45,(.44,.32,.26),y=.03); [F.balken(s*1.45,.5,s*1.45,4.6,.45,.30,MW,'stein') for s in(-1,1)]; band(F,-1.9,1.9,4.75,.35,.42,MW); [F.balken(math.sin(q)*1.75,4.9+math.cos(q)*1.05-.1,math.sin(q+.35)*1.75,4.9+math.cos(q+.35)*1.05-.1,.24,.46,MW,'stein') for q in np.arange(-1.4,1.3,.35)]; stufen(F,0,3,4.6,3.6,1.6,.9,.165)
    for x in(-4.3,0,4.3): fen(F,'fensterstein',x,8.0,1.35,2.5,(1,1,1)); [F.balken(x+s*1.1,11.05,x,11.7,.20,.32,MW,'stein') for s in(-1,1)]; band(F,x-1.1,x+1.1,11.0,.18,.28,MW)
    for s in(-1,1):   # Voluten und Obelisken
        q=np.linspace(0,1,9); L_=[(s*(b/2-.9-(b/2-3.3)*v_),T_+.1+3.6*v_**2.2) for v_ in q]
        for (x0,z0),(x1,z1) in zip(L_,L_[1:]): P_=[F.p(x0,T_,-.05),F.p(x1,T_,-.05),F.p(x1,z1,-.05),F.p(x0,z0,-.05)]; viereck(k,'bruchstein',P_ if s<0 else P_[::-1],MB); P2=[F.p(x0,T_,-.7),F.p(x1,T_,-.7),F.p(x1,z1,-.7),F.p(x0,z0,-.7)]; viereck(k,'bruchstein',P2[::-1] if s<0 else P2,MB); F.balken(x0,z0,x1,z1,.34,.62,MW,'stein',y=-.55)
        scheibe(F,s*(b/2-1.3),T_+.75,.55,.15,'neutral',MW,MW,.2); F.modul('obelisk',s*(b/2-.35),T_+.1,1.1,1.25,MW,y=-.35)
    W=4.7; r=W/2; ct=m-n*(r-.25); rt=math.atan2(d[1],d[0]); stumpf(ct,zb,4,rt,'bruchstein',MB,r,T_-.5,r,21.7)
    for z_ in(16.6,21.5): stumpf(ct,zb,4,rt,'stein',MW,r+.1,z_,r+.45,z_+.35); stumpf(ct,zb,4,rt,'stein',MW,r+.45,z_+.35,r,z_+.55)
    for G_ in seiten(ct,zb,4,rt,r+.01): [G_.balken(s*(r-.32),T_,s*(r-.32),21.5,.62,.16,MW,'stein') for s in(-1,1)]; scheibe(G_,0,14.6,.72,.10,'bleiglas',(1,1,1),MW,.26); fen(G_,'rundfenster',0,17.5,1.5,3.4,MW); giebelwand(G_,0,W+.3,21.9,1.25,.32,'bruchstein',MB,MW)
    helm(ct,rt,4,zb,22.0,W,[(.56,0),(.50,.1),(.46,.24),(.36,.42),(.2,.56),(.15,.57)],'schiefer',DK); helm(ct,rt,8,zb,22.0,W,[(.15,.56),(.15,.9),(.19,.92),(.13,1.1),(.03,1.25)],'neutral',KU); spitze(tuple(ct),zb+27.7,2.2); return n
def kante(poly,ziel):
    r=np.array(poly.simplify(1).exterior.coords)[:-1]; r=r if poly.exterior.is_ccw else r[::-1]; b=None
    for p,q in zip(r,np.roll(r,-1,0)):
        L=np.hypot(*(q-p)); d=(q-p)/L; n=np.array([d[1],-d[0]]); m=(p+q)/2; v=np.array(ziel)-m; s=(v@n)/np.hypot(*v)
        if L>9 and s>.5 and (b is None or L*s>b[0]): b=(L*s,p,d,n,L)
    return b
def giebelfront(poly,ziel,w,h,giebel,saeulen,farbe=(.95,.90,.80),tief=.9,relief=False,tueren=3):
    e=kante(poly,ziel)
    if e is None: print('keine Kante'); return
    _,p,d,n,L=e; w=min(w,L-.5); cc=np.array(poly.centroid.coords[0]); m=p+d*min(max((cc-p)@d,w/2),L-w/2); zb=float(hz([m[0]+n[0]],[m[1]+n[1]])[0]); F=Fas(kach(*(m+n*.2)),np.r_[m,zb],np.r_[d,0],np.r_[n,0]); k=F.k; a=lambda u,z,y:F.p(u,z,y)
    F.bel=[]; [F.balken(-w/2-.3*i,.09+.17*(2-i),w/2+.3*i,.09+.17*(2-i),.18,tief+.35*(i+1),(.86,.76,.66),'stein') for i in range(3)]
    for i in range(saeulen): x=-w/2+.5+(w-1)*i/(saeulen-1); F.balken(x,.5,x,h-.9,.72,.5,farbe,'stein',y=tief-.5); F.balken(x-.5,h-.8,x+.5,h-.8,.3,.65,farbe,'stein',y=tief-.6); F.balken(x-.48,.7,x+.48,.7,.3,.62,farbe,'stein',y=tief-.56)
    F.balken(-w/2-.2,h-.35,w/2+.2,h-.35,.65,tief+.15,farbe,'stein'); F.balken(-w/2-.4,h,w/2+.4,h,.16,tief+.4,farbe,'stein')
    G_=np.array([a(-w/2-.1,h+.08,tief),a(w/2+.1,h+.08,tief),a(0,h+giebel,tief)]); tri(k,'putz',G_,F.n,np.array([(0,0),(w/3.2,0),(w/6.4,-giebel/3.2)]),lin(np.array(farbe)*.9))
    for s in(-1,1): F.balken(s*(w/2+.4),h+.1,0,h+giebel+.1,.28,tief+.35,farbe,'stein'); q=[a(s*(w/2+.4),h+.2,tief+.35),a(s*(w/2+.4),h+.2,-2.5),a(0,h+giebel+.25,-2.5),a(0,h+giebel+.25,tief+.35)]; viereck(k,'schiefer',q[::-1] if s<0 else q,(.85,.9,.95))
    if relief: [F.modul('rosette',x*w*.16,h+.35,1.3*(1-abs(x)*.22),2.0*(1-abs(x)*.25),(1,.97,.9),y=tief) for x in(-2,-1,0,1,2)]
    for i in range(tueren): x=(i-(tueren-1)/2)*(w-1)/(max(saeulen-1,1))*1.0; F.modul('portal',x,.5,.85,min(1.0,(h-2)/3.8),(.42,.30,.22),y=.05)
    return F
def denkmale():
    def setz(typ,x,y,ziel,r=1.6):
        z=float(hz([x],[y])[0]); v=np.array(ziel,float)-[x,y]; v/=np.hypot(*v); a=np.array([-v[1],v[0]]); ins(kach(x,y),typ,(*a,0),(-v[0],-v[1],0),UP,(x,y,z),(1,1,1)); sockel((x,y),r,0,z,3)
    setz('denkmal',271,87,(262,60)); setz('hirte',*lok(9.92725,51.53291),(-380,-40),1.4); setz('denkmal2',146,-313,(146,-340),1.5)
def tafeln():
    n=0; seg=[LineString([F.o[:2],F.o[:2]+F.d[:2]*w]) for F,w,he,ge in WFR]; tr=STRtree(seg); O=[(t.get('name',''),g[0]) for t,g,i in W if t.get('historic')=='memorial']
    for k,v in TAF.items():
        if not k.startswith('tafel'): continue
        nn=v['person'].split(' '); f=[p for q,p in O if nn[-1] in q and (nn[0][:3] in q or len(nn[-1])>5) and not('Denkmal' in q or 'denkmal' in q)]
        if v['person'].endswith('Grimm'): f=[(p[0]+(.7 if nn[0]=='Jacob' else -.7),p[1]) for q,p in O if 'Grimm' in q]
        if v['person']=='Clemens Brentano': f=[(89,40)]
        if 'Bürger' in v['person']: f=[(168,-23)]
        if 'Voß' in v['person']: f=[(164,65)]
        if 'Fallersleben' in v['person']: f=[(-122,2)]
        if 'Heine' in v['person']: f=[]
        for p in f[:1]:
            j=tr.query_nearest(Point(p))
            if not len(j) or seg[j[0]].distance(Point(p))>14: continue
            F,w,he,ge=WFR[j[0]]; u=min(max((np.array(p)-F.o[:2])@F.d[:2],.8),w-.8); F.bild('schilder2',v['u'],u,ge+.42 if he>5 else 2.4,.86,.34,.17,(.80,.78,.74),'tafel'); n+=1
    print('Gedenktafeln',n)
def synagoge(T):
    e=kante(T['fp'],T['ziel']); _,p,d,n,L=e; m=p+d*L/2; zb=float(hz([m[0]],[m[1]])[0]); F=Fas(kach(*m),np.r_[m,zb],np.r_[d,0],np.r_[n,0]); rot=math.atan2(d[1],d[0]); BS=(1,.94,.88); ST=(.93,.86,.74)
    for s in(-1,1):
        c=m+d*s*(L/2-1.5)+n*.1; turm(tuple(c),rot,1.75,'backstein',BS,[(4,None,None,1.75,-1.5,1.75,15.2),(4,'stein',ST,1.95,14.9,1.95,15.3),(8,'schiefer',DK,1.85,15.3,1.75,16.6),(8,'schiefer',DK,1.75,16.6,1.0,18.2),(8,'schiefer',DK,1.0,18.2,0,20)],[(4,1.76,10.6,.9,3)])
    F.modul('portal',0,0,1.15,1.1,(.36,.24,.18),y=.05); z=8.4; r=1.35; t=np.linspace(0,2*np.pi,25); P=[F.p(0,z,.08)]+[F.p(math.sin(q)*r,z+math.cos(q)*r,.08) for q in t]
    for i in range(24): tri(F.k,'glas',np.array([P[0],P[i+2],P[i+1]]),F.n,np.zeros((3,2)),lin((.35,.46,.56))); a,b=t[i],t[i+1]; F.balken(math.sin(a)*(r+.1),z+math.cos(a)*(r+.1),math.sin(b)*(r+.1),z+math.cos(b)*(r+.1),.26,.2,ST,'stein')
    for w0 in(0,math.pi):
        q=[(math.sin(w0+i*2*math.pi/3)*r*.92,z+math.cos(w0+i*2*math.pi/3)*r*.92) for i in range(3)]; [F.balken(*a,*b,.09,.15,ST) for a,b in zip(q,q[1:]+q[:1])]
