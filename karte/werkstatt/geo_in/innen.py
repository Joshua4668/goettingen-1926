# ================= Begehbare Häuser: Öffnungen, Räume, Treppen, Möbel =================
# Wird von bauen.py ausgeführt. fas2.py sammelt bei begehbaren Häusern Wände und Öffnungen nur ein (SPAET, OFFEN),
# haus_innen() legt danach die Räume fest, schneidet Türen und Fenster in die Wände und richtet ein.
# Hauskoordinaten: a läuft an der Türfront entlang, b in das Haus hinein, z zählt ab dem Boden vor der Haustür.
BEGEHBAR=['DENILD5500003DjQn10']   # Ecke Kornmarkt / Rote Straße
IMASS=json.load(open('../gen/innen_mass.json')); INNENRAUM=[]
DICKE=.24; HALB=.06; TB=.43; TH=2.0; TRITT=.265; STUFEN=9   # Außenwand, halbe Innenwand, halbe Türbreite, Türhöhe, Stufen je Lauf
TAPETE={'streifen':1,'muster':2,'paneel':3,'weiss':4,'sockel':0}
RE=lambda a0,b0,a1,b1:box(min(a0,a1),min(b0,b1),max(a0,a1),max(b0,b1))

def um_tueren(F,u0,z0,u1,z1,b):
    """Waagerechte Balken und der Steinsockel enden links und rechts der Haustür. None: nichts zu tun"""
    if abs(z1-z0)>.01 or z0-b/2>2.5: return None
    t=[(r[2]-.70*r[4],r[2]+.70*r[4]) for r in OFFEN if r[0] is F and r[1]=='tuer' and r[2]-.70*r[4]<max(u0,u1) and r[2]+.70*r[4]>min(u0,u1)]
    if not t: return None
    g=LineString([(min(u0,u1),0),(max(u0,u1),0)]).difference(unary_union([box(p,-1,q,1) for p,q in t])); return [(l.bounds[0],l.bounds[2]) for l in getattr(g,'geoms',[g]) if l.length>.1]

class Haus:
    def __init__(s,T,F):
        s.T,s.F=T,F; s.o,s.e1,s.e2=F.o.copy(),F.d.copy(),-F.n.copy(); s.netz=collections.defaultdict(list); s.kol=[]; s.teile=collections.defaultdict(list); s.r=rng(T['id']+'innen'); s.raeume=[]; s.lampen=[]; s.tueren=[]
    def w(s,p):
        p=np.asarray(p,float).reshape(-1,3); return s.o+p[:,:1]*s.e1+p[:,1:2]*s.e2+p[:,2:]*UP
    def v(s,p): p=np.asarray(p,float).reshape(-1,3); return p[:,:1]*s.e1+p[:,1:2]*s.e2+p[:,2:]*UP
    def l(s,p): p=np.asarray(p,float)-s.o; return np.array([p@s.e1,p@s.e2,p[2]])
    def flaeche(s,mat,P,n,uv,col,kol=True):
        """Dreiecke (k,3 Punkte, Hauskoordinaten), Vorderseite in Richtung n"""
        P=np.asarray(P,float).reshape(-1,3,3); uv=np.asarray(uv,float).reshape(-1,3,2); n=np.asarray(n,float); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])@n<0; P=np.where(f[:,None,None],P[:,::-1],P); uv=np.where(f[:,None,None],uv[:,::-1],uv)
        if mat: s.netz[mat].append((s.w(P),np.broadcast_to(s.v(n),(len(P)*3,3)),uv.reshape(-1,2),np.broadcast_to(lin(col),(len(P)*3,3))))
        if kol: s.kol.append(s.w(P))
    def vieleck(s,mat,Q,punkt,n,uv,col,kol=True):
        for q in teile(Q): v,ix=ear(q); X=v[ix].reshape(-1,2); s.flaeche(mat,[punkt(*x) for x in X],n,[uv(*x) for x in X],col,kol)
    def viereck(s,mat,p,n,col,stil=4,kol=True):
        p=np.asarray(p,float); u=p[1]-p[0]; L=np.linalg.norm(u); q=p[3]-p[0]; M=np.linalg.norm(q); uv=np.array([(0,0),(L,0),(L,M),(0,M)])+[64*stil,0]; ix=[0,1,2,0,2,3]; s.flaeche(mat,p[ix],n,uv[ix],col,kol)
    def teil(s,typ,ex,ey,ez,o,c=(1,1,1)): s.teile[typ].append(np.r_[s.v(ex)[0],s.v(ey)[0],s.v(ez)[0],s.w(o)[0],lin(c)])
    def brett(s,p,q,b,h,c,hoch=(0,0,1),typ='brett'):
        """Brett von p nach q, b breit, h dick"""
        p,q,z=np.asarray(p,float),np.asarray(q,float),np.asarray(hoch,float); x=q-p; e=x/np.linalg.norm(x); z=z-e*(z@e); z/=np.linalg.norm(z); y=np.cross(z,e)
        if typ=='balken': s.teil(typ,x,z*h,np.cross(e,z)*b,(p+q)/2+z*h/2,c)   # Rückseite nach oben, dort hat der Balken keine Fläche
        else: s.teil(typ,x,y*b,z*h,(p+q)/2,c)
    def klotz(s,g,z0,z1):
        """Kollision für ein Möbel: Grundfläche g, Höhe z0 bis z1"""
        c=np.array(g.exterior.coords)[:-1]
        for a,b in zip(c,np.roll(c,-1,0)): s.kol.append(s.w([(*a,z0),(*b,z0),(*b,z1),(*a,z0),(*b,z1),(*a,z1)]).reshape(-1,3,3))
        s.kol.append(s.w([(*c[i],z1) for i in(0,1,2,0,2,3)]).reshape(-1,3,3))

def luecke(ziel,lo,hi,sperren,halb=.12):
    """Stelle für eine Innenwand, möglichst nah am Ziel, aber nicht vor einem Fenster"""
    x=np.arange(lo,hi+.001,.02); gut=[q for q in x if not any(a-halb<q<b+halb for a,b in sperren)]; return min(gut or [ziel],key=lambda q:abs(q-ziel))

def grundriss(H,W,D,oeff,zf,dachhoehe):
    """Räume je Geschoss. oeff: Öffnungen mit Lage in Hauskoordinaten"""
    vorn=[(o['a']-o['hb'],o['a']+o['hb']) for o in oeff if abs(o['n'][1])>.9]; seite=lambda g:[(o['b']-o['hb'],o['b']+o['hb']) for o in oeff if abs(o['n'][0])>.9 and (o['a']>W/2)==g]
    ad=next(o['a'] for o in oeff if o['typ']=='tuer' and o['haupt']); b_=[(abs((x0+x1)/2-ad)+3*abs(x1-x0-2.42),x0,x1) for x0 in np.arange(ad-1.9,ad-.6,.04) for x1 in np.arange(x0+2.36,x0+2.9,.04) if x1>ad+.6 and not any(p-.10<q<e+.10 for q in(x0,x1) for p,e in vorn)]
    x0,x1=min(b_)[1:] if b_ else (ad-1.21,ad+1.21); tief=TRITT*(STUFEN-1)+1.0; k_=np.arange(1.9,D-tief-1.55,.05); hoch=lambda q:dachhoehe(x1-.6,q-.65)-zf[-1]>2.0   # der Austritt im Dach braucht Kopfhöhe
    bs=float(min([q for q in k_ if hoch(q)] or [k_[-1]],key=lambda q:abs(q-(D/2-tief/2-.15)))); be=bs+tief
    yl=luecke(be+.12,be-.9,D-2.0,seite(False)); yr=luecke(be-.35,be-1.1,D-2.2,seite(True)); I=H.innen; h=HALB; bt=min(1.3,bs-.6)
    zonen=dict(flur=RE(x0+h,0,x1-h,be),links=RE(0,0,x0-h,yl-h),rechts=RE(x1+h,0,W,yr-h),hinten=unary_union([RE(0,yl+h,x0-h,D),RE(x0+h,be+2*h,x1-h,D),RE(x0-h-.01,max(yl+h,be+2*h),x0+h+.01,D)]),kammer=RE(x1+h,yr+h,W,D))
    zonen={k_:max(teile(g.intersection(I)),key=lambda q:q.area) for k_,g in zonen.items()}
    bh=(max(yr,be)+D-DICKE)/2+.05; tueren=[('flur','links',(x0,bt),0),('flur','rechts',(x1,bt),0),('links','hinten',(x0-.85,yl),1),('hinten','kammer',(x1,bh),0),('rechts','kammer',(x1+1.0,yr),1)]   # 0: Wand läuft in b, 1: in a
    H.treppe=dict(x0=x0+h,x1=x1-h,bs=bs,be=be); loch=RE(x0+h,bs,x1-h,be); xk=luecke(x0-1.05,x0-1.4,x0-.95,[])
    dach=dict(boden=RE(xk+h,0,W,D).intersection(I),dachkammer=RE(0,0,xk-h,D).intersection(I)); return zonen,tueren,loch,dach,[('boden','dachkammer',(xk,bs+.75),0)]

def haus_innen(T,offen,spaet):
    global DH
    tuer=[r for r in offen if r[1]=='tuer']
    laenge=lambda F:max((a[5].bounds[2] for a in spaet if a[0]=='flaeche' and a[2] is F.o),default=0)
    F0=max((r[0] for r in tuer),key=laenge); H=Haus(T,F0); fp=Polygon([H.l((*p,0))[:2] for p in T['fp'].exterior.coords]).buffer(0); fp=max(teile(fp.simplify(.05)),key=lambda q:q.area); _,_,W,D=fp.bounds; H.innen=I=fp.buffer(-DICKE,join_style=2)
    # ---------- Höhen: Fußboden je Geschoss, Decke darunter 26 cm tiefer
    g=np.array(fp.exterior.coords); m=H.w(np.c_[g,np.zeros(len(g))]); zf=[max(.15,float((hz(m[:,0],m[:,1])-H.o[2]).max())-.02)]+[z+.06 for z in F0.Z]; ng=len(zf)-2; zd=[z-.26 for z in zf[1:]]
    dachfl=[(H.l(r[0][0]),(lambda n_:np.array([n_@H.e1,n_@H.e2,n_[2]])*(1 if n_[2]>0 else -1))(newell(r[0])),r) for r in T['roof']]; DT=.22
    dachhoehe=lambda a,b:min((p[2]-((a-p[0])*n[0]+(b-p[1])*n[1])/n[2]-DT/n[2] for p,n,_ in dachfl if n[2]>.05)); DH=dachhoehe
    # ---------- Öffnungen in Hauskoordinaten
    oeff=[]
    for i,(F,typ,u,z,b,h,c,y,t) in enumerate(offen):
        p=H.l(F.o+F.d*u+UP*z); n=np.array([F.n@H.e1,F.n@H.e2]); hb,z0,z1=(.54*b,0.,2.46*h) if typ=='tuer' else (.46*b,.045*h,.955*h); oeff.append(dict(i=i,F=F,typ=typ,u=u,z=z,b=b,h=h,c=c,y=y,a=p[0],b_=p[1],n=n,hb=hb,z0=p[2]+z0,z1=p[2]+z1,fz0=z+z0,fz1=z+z1,haupt=typ=='tuer' and F is F0,auf=False))
    for o in oeff: o['h_']=o['h']; o['breite']=o['b']; o['b']=o['b_']
    H.dach=[]; H.zug=[]   # Gauben, Zwerchhaus und Schornstein: innen.gd schneidet ab, was unter die Dachhaut reicht. Der Schornstein geht innen als Mauer weiter
    for k,v in INS.items():
        for typ in('gaube','zwerch','schornstein'):
            for a in v.get(typ,()):
                p=H.l(a[9:12])
                if not fp.buffer(.6).contains(Point(p[:2])): continue
                s_,n,q=min(((p-q)@n,n,q) for q,n,r in dachfl if n[2]>.05 and Polygon([H.l(x)[:2] for x in r[0]]).buffer(.7).contains(Point(p[:2]))); H.dach.append((typ,a[9:12],H.v(n)[0],s_)); H.zug+=[p] if typ=='schornstein' else []
    zonen,itueren,loch,dach,dtueren=grundriss(H,W,D,oeff,zf,dachhoehe); tr=H.treppe
    art=[dict(flur='flur',links='laden' if any(o['typ']=='tuer' and not o['haupt'] and o['a']<W/2 for o in oeff) else 'stube',rechts='stube',hinten='kueche',kammer='lager'),dict(flur='flur',links='wohnzimmer',rechts='schlafzimmer',hinten='kueche',kammer='kinderzimmer'),dict(flur='flur',links='studierstube',rechts='stube',hinten='waschkueche',kammer='schlafkammer')]
    for i in range(ng+1): H.raeume+=[dict(name=k_,art=art[min(i,2)][k_],i=i,Q=q,z0=zf[i],z1=zd[i]) for k_,q in zonen.items()]
    H.raeume+=[dict(name=k_,art=k_,i=ng+1,Q=max(teile(q),key=lambda x:x.area),z0=zf[-1],z1=None) for k_,q in dach.items()]
    # ---------- Wände, Böden, Decken
    farben=dict(flur=('paneel',[(.80,.74,.60),(.70,.76,.66)]),laden=('paneel',[(.88,.80,.62)]),stube=('streifen',[(.62,.70,.56),(.80,.68,.52),(.60,.66,.72)]),wohnzimmer=('muster',[(.60,.24,.20),(.28,.42,.38)]),schlafzimmer=('muster',[(.78,.70,.72),(.70,.76,.78)]),kinderzimmer=('streifen',[(.86,.80,.62)]),
      studierstube=('streifen',[(.52,.58,.46)]),schlafkammer=('streifen',[(.80,.74,.70)]),kueche=('sockel',[(.90,.87,.76),(.82,.88,.84)]),waschkueche=('sockel',[(.86,.88,.86)]),lager=('sockel',[(.84,.80,.72)]),dachkammer=('sockel',[(.88,.84,.74)]),boden=('sockel',[(.80,.75,.66)]))
    for R in H.raeume:
        stil,f=farben[R['art']]; col=f[int(H.r.integers(len(f)))]; ds=TAPETE[stil]*64; Q=shapely.geometry.polygon.orient(R['Q'],1); c=np.array(Q.exterior.coords); R['kanten']=[]; z0=R['z0']; dg=R['z1'] is None; oben=None if dg else R['z1']+.02
        for p,q in zip(c,c[1:]):
            L=float(np.hypot(*(q-p))); t=(q-p)/max(L,1e-9); m=np.array([-t[1],t[0]])
            if L<.02: continue
            K=dict(p=p,t=t,m=m,L=L,loecher=[],fenster=[],tueren=[]); R['kanten'].append(K)
            if dg:
                x=np.linspace(0,L,max(2,int(L/.25)+1)); z=np.array([max(dachhoehe(*(p+t*s_)),z0-.2)+.12 for s_ in x]); w_=Polygon([(0,z0-.05),(L,z0-.05)]+list(zip(x[::-1],z[::-1]))).buffer(0)
            else:
                w_=box(0,z0-.02,L,oben)
                if R['name']=='flur':   # nur am Treppenloch bis zum nächsten Fußboden, sonst sticht die Kante oben durch die Dielen
                    l_=LineString([p,q]).intersection(loch.buffer(.02)); u_=[float((np.array(x)-p)@t) for x in getattr(l_,'coords',())]
                    if len(u_)>1 and max(u_)-min(u_)>.1: w_=w_.union(box(min(u_),z0-.02,max(u_),zf[R['i']+1]))
            for o in oeff:
                if o['auf'] or o['n']@m>-.95: continue
                e=np.array([o['a'],o['b']])-p; s_=e@t; ab_=-(e@m)
                if not .02<ab_<.8 or s_-o['hb']<.05 or s_+o['hb']>L-.05 or o['z0']<z0-.2 or o['z1']>(oben if not dg else dachhoehe(*(p+t*s_))-.05): continue
                if R['name']=='flur' and o['typ']!='tuer' and s_ is not None and not RE(tr['x0'],0,tr['x1'],tr['bs']).buffer(.05).contains(Point(p+t*s_)): continue   # am Treppenlauf bleibt das Fenster zu
                o['auf']=True; o['raum']=R; o['kante']=K; o['s']=s_; K['loecher'].append(box(s_-o['hb'],max(o['z0'],z0-.05) if o['typ']=='tuer' else o['z0'],s_+o['hb'],o['z1'])); (K['tueren'] if o['typ']=='tuer' else K['fenster']).append((s_-o['hb'],s_+o['hb'],o['z0']-z0,o))
            for a_,b_,(x,y),ax in (dtueren if dg else itueren):
                if R['name'] not in(a_,b_): continue
                e=np.array([x,y])-p; s_=e@t
                if abs(e@m)<.09 and abs(t[ax==0 and 1 or 0])>.9 and TB<s_<L-TB: K['loecher'].append(box(s_-TB,z0-.05,s_+TB,z0+TH)); K['tueren'].append((s_-TB,s_+TB,0,None))
            if K['loecher']: w_=w_.difference(unary_union(K['loecher']))
            H.vieleck('innenwand',w_,lambda s_,z:(*(p+t*s_),z),(*m,0),lambda s_,z:(s_+ds,z-z0),col,False); H.vieleck(None,box(0,z0-.02,L,(oben or z0+2.4)).difference(unary_union([box(a_,z0-.1,e_,z0+(2.46 if o_ else TH)) for a_,e_,_,o_ in K['tueren']])) if K['tueren'] else box(0,z0-.02,L,(oben or z0+2.4)),lambda s_,z:(*(p+t*s_),z),(*m,0),lambda s_,z:(0,0),col)
        # Boden und Decke. Flur: ab dem ersten Stock nur vor der Treppe, darüber das Treppenloch
        bo=Q.difference(loch) if R['i']>0 else Q; de=Q.difference(loch); fl='kueche' in R['art']; holzf=(.86,.70,.50) if not dg else (.72,.58,.44)
        H.vieleck('dielen',bo,lambda a,b:(a,b,z0),(0,0,1),(lambda a,b:(a+64*fl,b)) if fl or R['i']%2 else (lambda a,b:(b,a)),(.86,.80,.70) if fl else holzf)
        if not dg: H.vieleck('innenwand',de,lambda a,b:(a,b,R['z1']),(0,0,-1),lambda a,b:(a+64*4,b),(.93,.90,.83))
    lo_=tr['x0'],tr['x1'],tr['bs'],tr['be']
    for i in range(1,ng+2): H.viereck('innenwand',[(lo_[0],lo_[2],zd[i-1]),(lo_[1],lo_[2],zd[i-1]),(lo_[1],lo_[2],zf[i]),(lo_[0],lo_[2],zf[i])],(0,1,0),(.60,.44,.30),4,False)
    # ---------- Haustüren und Fenster: Laibung nach außen, Rahmen in die Fassade
    for o in oeff:
        F=o['F']; k=F.k; M=lambda typ,u,b,h:INS[k][typ].append(np.r_[F.d*b,-F.n,UP*h,F.p(u,o['z'],o['y'],o['z']+.05),lin(o['c'])])
        if not o['auf']: ins(k,o['typ'],F.d*o['breite'],-F.n,UP*o['h_'],F.p(o['u'],o['z'],o['y'],o['z']+.05),lin(o['c'])); stat['Öffnung bleibt zu']+=1; continue
        K,R=o['kante'],o['raum']; m3=np.array([*K['m'],0]); z0=max(o['z0'],R['z0']) if o['typ']=='tuer' else o['z0']; ec=[]
        for du,z in((-1,z0),(1,z0),(1,o['z1']),(-1,o['z1'])):
            a=H.l(F.p(o['u']+du*o['hb'],0,0,o['fz0']+.05)); a[2]=z; i_=a+m3*((np.array([*K['p'],0])-a)@m3); ec.append((a,i_))
        mi=np.mean([(a+i_)/2 for a,i_ in ec],0)
        for j in range(4):
            (a,i_),(c_,d_)=ec[j],ec[(j+1)%4]; n=np.cross(c_-a,i_-a); n/=np.linalg.norm(n); n=n if n@(mi-(a+d_)/2)>0 else -n; H.viereck('dielen' if j==0 and o['typ']=='tuer' else 'innenwand',[a,c_,d_,i_],n,(.80,.64,.46) if j==0 and o['typ']=='tuer' else (.95,.92,.85),0 if j==0 and o['typ']=='tuer' else 4)
        if o['typ']=='tuer':
            M('tuerrahmen',o['u'],o['breite'],o['h_']); INS[k]['tuerblatt'].append(np.r_[F.d*o['breite'],-F.n,UP*o['h_'],F.p(o['u']-.54*o['breite'],o['z'],.0,.05),lin(o['c'])])
            a,c_=ec[0][0],ec[1][0]; H.viereck('innenwand',[a-[0,0,.2],c_-[0,0,.2],c_,a],-m3,(.72,.70,.66)); n=np.array([*(-K['m']),0]); aus=n*.62-[0,0,z0+.06]; H.viereck(None,[a,c_,c_+aus,a+aus],(0,0,1),(1,1,1))
            H.tueren.append(dict(pos=H.w((a+c_)/2)[0],n=F.n,k=k,i=len(INS[k]['tuerblatt'])-1)); q=(ec[0][1]+ec[1][1])/2; H.teil('zarge',np.array([*K['t'],0])*1.25,m3,(0,0,(o['z1']-z0)/2.03),(*q[:2],z0),(.62,.46,.32))
        else:
            M('fensterrahmen',o['u'],o['breite'],o['h_']); M('scheibe',o['u'],o['breite'],o['h_']); H.__dict__.setdefault('scheiben',[]).append((k,len(INS[k]['scheibe'])-1))
            q=(ec[0][1]+ec[1][1])/2; o['innen']=q; H.teil('fensterbrett',-np.array([*K['t'],0])*2*o['hb'],-m3,(0,0,o['z1']-o['z0']),q,(.93,.91,.85))
    for art_,*a in spaet:
        if art_=='flaeche': k,o_,d,n,Q,rest_=a; l_=[o for o in oeff if o['auf'] and o['F'].o is o_]; Q=Q.difference(unary_union([box(o['u']-o['hb'],o['fz0'],o['u']+o['hb'],o['fz1']) for o in l_])) if l_ else Q; flaeche(k,o_,d,n,Q,*rest_)
        else: k,o_,d,Q=a; l_=[o for o in oeff if o['auf'] and o['typ']=='tuer' and o['F'].o is o_]; Q=Q.difference(unary_union([box(o['u']-o['hb'],-.25,o['u']+o['hb'],o['fz1']) for o in l_])) if l_ else Q; kollision(k,o_,d,Q)
    # ---------- Dach von innen
    HO=(.44,.32,.23)
    for p,n,r in dachfl:
        if n[2]<.05: continue
        ri=np.array([H.l(x) for x in r[0]]); P=ri-n*DT; h_=np.cross((0,0,1),n); h_=h_/max(np.linalg.norm(h_),1e-9) if n[2]<.99 else np.array([1.,0,0]); v_=np.cross(n,h_); q=Polygon(np.c_[(P-P[0])@h_,(P-P[0])@v_]).buffer(0); q=q.intersection(box(-99,-99,99,99)); H.vieleck('dielen',q,lambda x,y:tuple(P[0]+h_*x+v_*y),-n,lambda x,y:(x,y),(.62,.48,.35))
        x0,y0,x1,y1=q.bounds; m_=max(2,int((x1-x0)/1.0))
        for i in range(m_):
            l_=q.buffer(-.02).intersection(LineString([(x0+(x1-x0)*(i+.5)/m_,-99),(x0+(x1-x0)*(i+.5)/m_,99)]))
            if l_.is_empty: continue
            (a,b),(c_,d)=l_.coords[0],l_.coords[-1]; f=lambda x,y:P[0]+h_*x+v_*y-n*.06; H.brett(f(a,b),f(c_,d),.13,.13,HO,n,'balken')
    treppen(H,zf,zd,ng,HO); innentueren(H,itueren,dtueren,zf,ng); einrichten(H,zf); wege(H,loch,zf,ng)
    H.fp=fp; H.zf=zf; INNENRAUM.append(H); stat['begehbar']+=1; print('begehbar',T['id'],'Räume',len(H.raeume),'Fenster offen',sum(o['auf'] for o in oeff),'von',len(oeff),'Treppe',{k_:round(float(v),2) for k_,v in tr.items()})

def treppen(H,zf,zd,ng,HO):
    t=H.treppe; x0,x1,bs,be=t['x0'],t['x1'],t['bs'],t['be']; wf=(x1-x0-.10)/2; bp=bs+TRITT*(STUFEN-1); LI=(x0,x0+wf); RI=(x1-wf,x1); mi=(x0+x1)/2; SO=(.66,.48,.32); WA=(.50,.35,.24); GE=(.58,.40,.27)
    for i in range(ng+1):
        z0,z1=zf[i],zf[i+1]; r=(z1-z0)/(2*STUFEN); zp=z0+r*STUFEN
        for (u0,u1),b0,s_,za in((LI,bs,1,z0),(RI,bp,-1,zp)):
            m=(u0+u1)/2
            for k_ in range(1,STUFEN+1):
                z=za+k_*r; b1=b0+s_*(k_-1)*TRITT
                if k_<STUFEN: H.teil('brett',(wf-.04,0,0),(0,TRITT+.035,0),(0,0,.045),(m,b1+s_*(TRITT/2-.017),z-.022),SO)
                H.teil('brett',(wf-.04,0,0),(0,.022,0),(0,0,r),(m,b1+s_*.011,z-r/2-.02),(.80,.68,.52))
            e=b0+s_*(STUFEN-1)*TRITT; ze=za+STUFEN*r
            for u in(u0+.02,u1-.02): H.brett((u,b0-s_*.06,za+r*.35),(u,e+s_*.02,ze-r*.55),.045,.32,WA)
            un=[(u0,b0+s_*.30,za-.02),(u1,b0+s_*.30,za-.02),(u1,e,ze-r-.24),(u0,e,ze-r-.24)]; H.viereck('innenwand',un,np.array([0,s_*(ze-za),-abs(e-b0)])/math.hypot(ze-za,e-b0),(.90,.86,.78))
            H.viereck(None,[(u0,b0-s_*TRITT,za),(u1,b0-s_*TRITT,za),(u1,e,ze),(u0,e,ze)],(0,0,1),(1,1,1))   # Rampe über die Stufenkanten, endet genau am Absatz
        H.vieleck('dielen',RE(x0,bp,x1,be),lambda a,b:(a,b,zp),(0,0,1),lambda a,b:(a,b),(.80,.62,.43)); H.vieleck('innenwand',RE(x0,bp,x1,be),lambda a,b:(a,b,zp-.2),(0,0,-1),lambda a,b:(a+256,b),(.90,.86,.78)); H.viereck('innenwand',[(x0,bp,zp-.2),(x1,bp,zp-.2),(x1,bp,zp),(x0,bp,zp)],(0,-1,0),(.60,.44,.30),4,False)   # ohne Kollision, sonst bleibt man an der Kante hängen
        # Geländer zwischen den Läufen und unsichtbare Sperre
        for u,b0,b1,za,ze in((LI[1]-.02,bs,bp,z0+r,zp),(RI[0]+.02,bp,bs,zp+r,z1)):
            H.brett((u,b0,za+.88),(u,b1,ze+.88),.06,.05,GE); n=10
            for j in range(n): f=(j+.5)/n; H.teil('baluster',(1,0,0),(0,1,0),(0,0,.90),(u,b0+(b1-b0)*f,za+(ze-za)*f-.03),GE)
        for u,b,z in((LI[1]-.02,bs-.03,z0),(mi,bp+.03,zp),(RI[0]+.02,bs-.03,z1)): H.teil('pfosten',(1,0,0),(0,1,0),(0,0,1),(u,b,z),GE)
        H.viereck(None,[(mi,bs-.05,z0-.05),(mi,bp+.05,z0-.05),(mi,bp+.05,zp+1.0),(mi,bs-.05,z1+1.0)],(1,0,0),(1,1,1))
    # Geländer oben rund um das Treppenloch, der Austritt rechts bleibt frei
    z=zf[ng+1]
    for a,b in(((x0-.03,bs),(x0-.03,be+.03)),((x0-.03,be+.03),(x1+.03,be+.03)),((x1+.03,be+.03),(x1+.03,bs)),((x0-.03,bs-.03),(LI[1]-.02,bs-.03))):
        a,b=np.array(a),np.array(b); L=np.hypot(*(b-a)); n=max(2,int(L/.21)); H.brett((*a,z+.92),(*b,z+.92),.06,.05,GE); H.viereck(None,[(*a,z-.1),(*b,z-.1),(*b,z+1.05),(*a,z+1.05)],(*(np.array([-(b-a)[1],(b-a)[0]])/L),0),(1,1,1))
        for j in range(n): H.teil('baluster',(1,0,0),(0,1,0),(0,0,.92),(*(a+(b-a)*(j+.5)/n),z),GE)
        for q in(a,b): H.teil('pfosten',(1,0,0),(0,1,0),(0,0,1),(*q,z),GE)

def innentueren(H,itueren,dtueren,zf,ng):
    """Rahmen und offen stehende Türblätter, die Blätter halten die Wand dahinter frei"""
    H.sperr=collections.defaultdict(list); H.durch={i:[(x,y,ax) for _,_,(x,y),ax in (dtueren if i>ng else itueren)] for i in range(ng+2)}
    for i in range(ng+2):
        for a_,b_,(x,y),ax in (dtueren if i>ng else itueren):
            e=np.array([1.,0]) if ax else np.array([0,1.]); n=np.array([-e[1],e[0]]); f=(.90,.87,.79) if i<=ng and i>0 else (.60,.44,.30); H.teil('zarge',(*e,0),(*n,0),(0,0,1),(x,y,zf[i]),f)
            for R in H.raeume:
                if R['i']!=i or R['name']!=(b_ if a_ in('flur','boden') else a_): continue
                m=n if R['Q'].contains(Point(np.array([x,y])+n*.4)) else -n
                for s_ in((-1,1) if H.r.random()<.5 else (1,-1)):
                    fuss=np.array([x,y])+e*s_*TB; g=Polygon([fuss+m*.05,fuss+e*s_*.92+m*.05,fuss+e*s_*.92+m*.34,fuss+m*.34])
                    K=next((K for K in R['kanten'] if K['m']@m>.9 and abs((np.array([x,y])-K['p'])@K['m'])<.1),None)
                    if K is None or not R['Q'].buffer(.03).contains(g): continue
                    u0,u1=sorted(((fuss-K['p'])@K['t'],(fuss+e*s_*.9-K['p'])@K['t']))
                    if any(p<u1-.02 and q>u0+.02 for p,q,*_ in K['fenster']+K['tueren']): continue
                    w_=math.radians(14); d=e*s_*math.cos(w_)+m*math.sin(w_); q=np.cross((0,0,1),(*d,0)); H.teil('innentuer',(*d,0),q,(0,0,1),(*(fuss+m*.10),zf[i]),f); H.sperr[id(R)].append(g); break

def einrichten(H,zf):
    r=H.r; HK=(1,1,1)
    for R in H.raeume:
        Q,z0=R['Q'],R['z0']; belegt=list(H.sperr[id(R)]); fest=[]; hohe=[]; stand=[]
        for K in R['kanten']:
            for a,b,_,o in K['tueren']:
                c=K['p']+K['t']*(a+b)/2; belegt.append(Polygon([K['p']+K['t']*(a-.04),K['p']+K['t']*(b+.04),K['p']+K['t']*(b+.04)+K['m']*.85,K['p']+K['t']*(a-.04)+K['m']*.85])); stand.append(c+K['m']*.5)
        if R['name']=='flur': t=H.treppe; belegt.append(RE(t['x0'],t['bs']-.75,t['x1'],t['be']))
        for p in H.zug if R['z1'] is None else ():
            g=RE(p[0]-.3,p[1]-.3,p[0]+.3,p[1]+.3); t=H.treppe
            if Q.contains(g) and not g.intersects(RE(t['x0']-.9,t['bs']-1.,t['x1']+.6,t['be']+.5)) and not any(g.intersects(x) for x in belegt):
                c=np.array(shapely.geometry.polygon.orient(g,1).exterior.coords); belegt.append(g); fest.append(g); H.klotz(g,z0,z0+3)
                for a_,b_ in zip(c,c[1:]): H.viereck('innenwand',[(*a_,z0),(*b_,z0),(*b_,DH(*b_)+.1),(*a_,DH(*a_)+.1)],(b_[1]-a_[1],a_[0]-b_[0],0),(.84,.79,.70),4,False)
        if R['name']=='boden': t=H.treppe; belegt.append(RE(t['x0']-.95,t['bs']-.95,t['x1']+.7,t['be']+.6)); stand.append(np.array([t['x1']-.5,t['bs']-.5]))
        R['stand']=stand; dg=R['z1'] is None
        def frei(g,neu=None):
            if not Q.buffer(.015).contains(g) or any(g.intersection(x).area>1e-3 for x in belegt): return False
            f=Q.buffer(-.33).difference(unary_union([x.buffer(.34) for x in fest+[g]])) if neu is None else Q
            if neu is not None or len(stand)<1: return True
            t_=teile(f); k_=[next((i for i,q in enumerate(t_) if q.distance(Point(p))<.12),-1) for p in stand]; return k_[0]>=0 and len(set(k_))==1 and t_[k_[0]].area>.9*f.area
        def ab(K,s,b,t,y=.03): p=K['p']+K['t']*s; return Polygon([p-K['t']*b/2+K['m']*y,p+K['t']*b/2+K['m']*y,p+K['t']*b/2+K['m']*(t+y),p-K['t']*b/2+K['m']*(t+y)])
        def wand(typ,gern='',c=HK,kol=True,nur=None,z=0.):
            b,t,h=IMASS[typ]; k_=[]
            for K in R['kanten']:
                if nur is not None and K is not nur: continue
                for s in np.arange(b/2+.03,K['L']-b/2-.02,.09):
                    f=[(p,q) for p,q,zs,_ in K['fenster'] if h+z>zs-.04 and p-.12<s+b/2 and q+.12>s-b/2]
                    if f or any(p-.14<s+b/2 and q+.14>s-b/2 for p,q,*_ in K['tueren']): continue
                    if dg and any(DH(*(K['p']+K['t']*(s+e*b/2)+K['m']*.05))-z0<h+z+.05 for e in(-1,1)): continue
                    w=r.random()*.5; ec=min(s-b/2,K['L']-s-b/2); fe=min([abs((p+q)/2-s) for p,q,*_ in K['fenster']],default=9)
                    if gern=='ecke': w+=2.2*min(ec,1.5)
                    if gern=='fenster': w+=min(fe,4)
                    if gern=='mitte': w+=abs(s-K['L']/2)-.3*K['L']
                    k_.append((w,s,K))
            for w,s,K in sorted(k_,key=lambda q:q[0])[:60]:
                g=ab(K,s,b,t)
                if frei(g,None if kol else 1):
                    p=K['p']+K['t']*s+K['m']*.03; H.teil(typ,-np.array([*K['t'],0]),-np.array([*K['m'],0]),(0,0,1),(*p,z0+z),c); belegt.append(g)
                    if kol: fest.append(g); H.klotz(g,z0,z0+min(h,2.1))
                    if h+z>1.15: hohe.append((K,s-b/2,s+b/2))
                    return K,s,p
        def mitte(typ,c=HK,stuehle=4,cs=HK,geschirr=False,teppich=None,rand=.55):
            b,t,h=IMASS[typ]; x0,y0,x1,y1=Q.bounds; k_=[]; cx,cy=Q.centroid.coords[0]
            for d in(0,1):
                for x in np.arange(x0+.4,x1-.3,.16):
                    for y in np.arange(y0+.4,y1-.3,.16):
                        g=RE(x-b/2,y-t/2,x+b/2,y+t/2) if not d else RE(x-t/2,y-b/2,x+t/2,y+b/2)
                        if Q.contains(g.buffer(rand,join_style=2)): k_.append((math.hypot(x-cx,y-cy)+r.random()*.3,x,y,d,g))
            for _,x,y,d,g in sorted(k_,key=lambda q:q[0])[:80]:
                if not frei(g): continue
                e1,e2=((1,0,0),(0,1,0)) if not d else ((0,1,0),(-1,0,0)); e1,e2=np.array(e1,float),np.array(e2,float); o=np.array([x,y,z0]); H.teil(typ,e1,e2,(0,0,1),o+e2*t/2,c); belegt.append(g); fest.append(g); H.klotz(g,z0,z0+h)
                if geschirr: H.teil('geschirr',e1,e2,(0,0,1),o+[0,0,.765])
                if teppich: H.teil('teppich',e1*teppich,e2*teppich,(0,0,1),o,(1,1,1))
                for q,(sx,sy) in enumerate(((0,-1),(0,1),(-1,0),(1,0))[:stuehle]):
                    v=e1*sx*(b/2+.02)+e2*sy*(t/2+.02); n=v/np.linalg.norm(v); p=o+v+n*.26; f=RE(p[0]-.24,p[1]-.24,p[0]+.24,p[1]+.24)
                    if not Q.contains(f) or any(f.intersection(x_).area>.01 for x_ in belegt): continue
                    w_=r.uniform(-.25,.25); c_,s_=math.cos(w_),math.sin(w_); n_=np.array([n[0]*c_-n[1]*s_,n[0]*s_+n[1]*c_,0]); H.teil('stuhl',np.cross(n_,(0,0,1)),n_,(0,0,1),p+n_*.22,cs); belegt.append(f)
                return o
        def auf(q,typ,h,c=HK,dx=0.,dt=.22,s=1.):
            if q: K,s_,p=q; H.teil(typ,-np.array([*K['t'],0])*s,-np.array([*K['m'],0])*s,(0,0,s),(*(p+K['t']*dx+K['m']*dt),z0+h),c)
        def bilder(n,typen=('bild1','bild2','bild3'),z=1.62):
            for _ in range(n):
                k_=[]
                for K in R['kanten']:
                    for s in np.arange(.45,K['L']-.4,.15):
                        if any(p-.5<s<q+.5 for p,q,*_ in K['fenster']+K['tueren']) or any(K is k2 and p-.42<s<q+.42 for k2,p,q in hohe): continue
                        if dg and DH(*(K['p']+K['t']*s+K['m']*.05))-z0<z+.4: continue
                        k_.append((r.random()+.12*abs(s-K['L']/2),s,K))
                if not k_: return
                _,s,K=min(k_,key=lambda q:q[0]); hohe.append((K,s-.25,s+.25)); H.teil(typen[int(r.integers(len(typen)))],-np.array([*K['t'],0]),-np.array([*K['m'],0]),(0,0,1),(*(K['p']+K['t']*s+K['m']*.005),z0+z+r.uniform(-.05,.05)))
        a=R['art']; hell=(1.25,1.2,1.1); bunt=[(1,.92,.86),(.86,.92,1.0),(1.0,.80,.76)]
        if a=='flur':
            if R['i']==0: wand('garderobe',c=HK,kol=False,z=1.62); wand('schirmstaender','ecke',kol=False)
            else: q=wand('kommode','mitte',c=(1.1,1.1,1.1)) if r.random()<.6 else None; auf(q,'blumentopf',.84)
            bilder(1 if R['i'] else 0)
        elif a=='laden':
            k_=[(sum(q-p for p,q,*_ in K['tueren']+K['fenster'])-K['L'],i,K) for i,K in enumerate(R['kanten'])]; K=min(k_,key=lambda q:q[0])[2]; q=wand('ladenregal','mitte',nur=K); q2=wand('ladenregal','mitte',nur=K)
            if q:
                s=(q[1]+q2[1])/2 if q2 else q[1]
                for s in sorted(np.arange(1.05,K['L']-1.05,.1),key=lambda x:abs(x-s)):
                    g=ab(K,s,2.0,.62,1.22)
                    if frei(g): p=K['p']+K['t']*s+K['m']*1.22; H.teil('theke',-np.array([*K['t'],0]),-np.array([*K['m'],0]),(0,0,1),(*p,z0)); belegt.append(g); fest.append(g); H.klotz(g,z0,z0+.98); break
            wand('ladenregal','ecke'); wand('truhe','fenster'); wand('eimer','ecke',kol=False); wand('schirmstaender','ecke',kol=False); bilder(2)
        elif a in('stube','wohnzimmer'):
            wand('kachelofen','ecke'); q=wand('sofa' if a=='wohnzimmer' else 'kommode','mitte'); (auf(q,'grammophon',.84,dx=.1) if a=='stube' else None); wand('standuhr','ecke') if a=='wohnzimmer' or R['i']==0 else None; wand('buffet' if a=='stube' and R['i']==0 else 'regal','mitte',c=(1.05,.9,.8)); mitte('rundtisch' if a=='wohnzimmer' else 'tisch',stuehle=4,geschirr=a=='stube',teppich=1.35); wand('sessel','fenster',c=bunt[int(r.integers(3))]); wand('naehmaschine','fenster') if a=='stube' else None; bilder(4)
        elif a=='schlafzimmer':
            q=wand('ehebett','mitte',c=(1,1,1)); wand('nachttisch','mitte',nur=q[0]) if q else None; wand('schrank','ecke'); q=wand('waschtisch','mitte'); w_=wand('kommode','fenster'); auf(w_,'tischlampe',.84); wand('truhe','fenster'); wand('stuhl','ecke',kol=False); bilder(3)
            if q: H.teil('spiegel',-np.array([*q[0]['t'],0]),-np.array([*q[0]['m'],0]),(0,0,1),(*(q[2]-q[0]['m']*.025),z0+1.55))
        elif a in('kinderzimmer','schlafkammer','dachkammer'):
            q=wand('bett','ecke',c=bunt[int(r.integers(3))]); wand('nachttisch','mitte',nur=q[0]) if q else None; wand('kommode' if a=='dachkammer' else 'schrank','ecke',c=(1.1,1.05,1.0)); wand('waschtisch','fenster') if a!='kinderzimmer' else wand('bett','ecke',c=bunt[int(r.integers(3))]); wand('stuhl','fenster',kol=False); wand('koffer','ecke',kol=False); bilder(2)
        elif a=='studierstube':
            q=wand('schreibtisch','fenster'); auf(q,'tischlampe',.78,dx=.42,dt=.24)
            if q: K,s,p=q; n=np.array([*K['m'],0]); H.teil('stuhl',np.array([*K['t'],0]),n,(0,0,1),np.array([*p,z0])+n*1.22); belegt.append(ab(K,s,.6,.5,.75))
            wand('regal','mitte'); wand('regal','mitte'); wand('bett','ecke',c=(.80,.86,.80)); wand('schrank','ecke'); wand('waschtisch','ecke'); wand('kachelofen','ecke',c=(1.3,1.0,.8)); wand('sessel','fenster'); wand('koffer','ecke',kol=False); bilder(3)
        elif a in('kueche','waschkueche'):
            wand('herd','ecke'); wand('spuele','fenster'); wand('buffet','mitte'); mitte('tisch',stuehle=2,geschirr=a=='kueche',rand=.35); wand('holzkorb','ecke',kol=False); wand('eimer','ecke',kol=False); wand('truhe','ecke') if a=='waschkueche' else None; bilder(1)
        elif a=='lager': wand('ladenregal','mitte'); wand('ladenregal','ecke'); wand('truhe','ecke'); wand('truhe','ecke',c=(.8,.74,.7)); wand('koffer','ecke',kol=False); wand('holzkorb','ecke',kol=False)
        elif a=='boden':
            for typ,g_ in(('truhe','ecke'),('truhe','mitte'),('koffer','ecke'),('koffer','mitte'),('holzkorb','ecke'),('eimer','ecke')): wand(typ,g_,kol=typ=='truhe')
            for typ in('kommode','stuhl','truhe'): mitte(typ,stuehle=0,rand=.3)
        # Fenster: Vorhänge nach Raum, auf manchen Brettern ein Blumentopf
        vor=[(.93,.90,.82),(.74,.36,.30),(.52,.62,.50),(.86,.74,.50)][int(r.integers(4))]
        for K in R['kanten']:
            for p,q,zs,o in K['fenster']:
                e,h=q-p,o['z1']-o['z0']; T_=lambda typ,c,dy=0.:H.teil(typ,-np.array([*K['t'],0])*e,-np.array([*K['m'],0]),(0,0,h),o['innen']-np.array([*K['m'],0])*dy,c)
                if a in('stube','wohnzimmer','schlafzimmer','studierstube','kinderzimmer'): T_('gardine',vor)
                elif a in('kueche','waschkueche','dachkammer'): H.teil('halbgardine',-np.array([*K['t'],0])*e,-np.array([*K['m'],0]),(0,0,h*.78),o['innen']-np.array([*K['m'],0])*.02,(.95,.93,.88))
                if r.random()<.45 and a!='lager': H.teil('blumentopf',(1,0,0),(0,1,0),(0,0,1),o['innen']+np.array([*K['t'],0])*r.uniform(-.2,.2)-np.array([*K['m'],0])*.08)
        # Licht: Deckenlampe, im Dach am First
        g=max(teile(Q.difference(RE(H.treppe['x0']-.1,H.treppe['bs'],H.treppe['x1']+.1,H.treppe['be']))),key=lambda q:q.area) if R['name'] in('flur','boden') else Q; c=g.centroid if g.contains(g.centroid) else g.representative_point(); zl=R['z1'] if not dg else min(DH(c.x,c.y),z0+3.0)
        H.teil('pendel',(1,0,0),(0,1,0),(0,0,1),(c.x,c.y,zl)); H.lampen.append((*H.w((c.x,c.y,zl-.70))[0],R['i'],Q.area)); R['fest']=fest
        # Balkendecke in den einfachen Räumen
        if not dg and a in('laden','kueche','waschkueche','lager','flur'):
            x0,y0,x1,y1=g.bounds; quer=(x1-x0)<(y1-y0); n=max(1,int(((y1-y0) if quer else (x1-x0))/.95))
            for i in range(n):
                s=(y0 if quer else x0)+((y1-y0) if quer else (x1-x0))*(i+.5)/n; l_=g.intersection(LineString([(x0-1,s),(x1+1,s)] if quer else [(s,y0-1),(s,y1+1)]))
                for l_ in getattr(l_,'geoms',[l_]):
                    if l_.length>.4: H.brett((*l_.coords[0],R['z1']-.07),(*l_.coords[-1],R['z1']-.07),.15,.15,(.42,.30,.21),typ='balken')

def wege(H,loch,zf,ng):
    """Laufweg für tests/innen.gd: von der Straße durch jeden Raum bis unters Dach, an den Möbeln vorbei"""
    import heapq; t=H.treppe; wf=(t['x1']-t['x0']-.10)/2; li,re_=t['x0']+wf/2,t['x1']-wf/2; bp=t['bs']+TRITT*(STUFEN-1); ziel=[]; H.weg=[]; H.fehlt=[]
    X0,Y0,X1,Y1=H.innen.bounds; q=.08; nx,ny=int((X1-X0)/q)+1,int((Y1-Y0)/q)+1; xx,yy=np.meshgrid(X0+np.arange(nx)*q,Y0+np.arange(ny)*q,indexing='ij')
    ht=next(K['p']+K['t']*(a+b)/2 for R in H.raeume if R['i']==0 and R['name']=='flur' for K in R['kanten'] for a,b,_,o in K['tueren'] if o); ort=np.array([ht[0],.6]); H.weg+=[(ht[0],-1.6,0.),(ht[0],-.2,zf[0]),(*ort,zf[0])]
    for i in range(ng+2):
        rs=[R for R in H.raeume if R['i']==i]; fl=unary_union([R['Q'] for R in rs]+[RE(x-(.12 if not ax else TB),y-(.12 if ax else TB),x+(.12 if not ax else TB),y+(.12 if ax else TB)) for x,y,ax in H.durch[i]]); f=fl.buffer(-.34).difference(unary_union([x.buffer(.335) for R in rs for x in R['fest']]+([loch.buffer(.3)] if i>0 else [RE(t['x0'],t['bs']-.1,t['x1'],t['be'])])+([RE(t['x0']-.4,t['bs']-.4,t['x0']+wf+.1,t['bs'])] if i>ng else [])))
        if i>ng: f=f.intersection(Polygon([(x,y) for x,y in H.innen.exterior.coords]).buffer(0)).difference(unary_union([RE(xx[a,0]-q/2,yy[0,b]-q/2,xx[a,0]+q/2,yy[0,b]+q/2) for a in range(0,nx) for b in range(0,ny) if DH(xx[a,0],yy[0,b])-zf[i]<1.95]))
        M=shapely.contains_xy(f,xx,yy); nah=lambda p:min(zip(*np.where(M)),key=lambda c:(xx[c]-p[0])**2+(yy[c]-p[1])**2); start=nah(ort); reihe=['links','hinten','kammer','rechts','flur'] if i<=ng else ['boden','dachkammer']
        for n in reihe:
            R=next(R for R in rs if R['name']==n)
            d={start:0.}; v={}; h=[(0.,start)]
            while h:
                c,s=heapq.heappop(h)
                if c>d[s]: continue
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                    k_=(s[0]+dx,s[1]+dy)
                    if 0<=k_[0]<nx and 0<=k_[1]<ny and M[k_] and (w:=c+math.hypot(dx,dy))<d.get(k_,1e9): d[k_]=w; v[k_]=s; heapq.heappush(h,(w,k_))
            if n=='flur': z=min(d,key=lambda c:(xx[c]-li)**2+(yy[c]-t['bs']+.45)**2)
            else:   # die Stelle im Zimmer, die am weitesten von allen Türen weg ist und an die man kommt
                k_=[c for c in d if R['Q'].contains(Point(xx[c],yy[c]))]
                if len(k_)*q*q<.25*f.intersection(R['Q']).area or not k_: H.fehlt.append((i,n)); continue
                z=max(k_,key=lambda c:min([math.hypot(xx[c]-w_[0],yy[c]-w_[1]) for w_ in R['stand']] or [0]))
            w=[z]
            while w[-1]!=start: w.append(v[w[-1]])
            l_=LineString([(xx[c],yy[c]) for c in w[::-1]]+([(xx[z],yy[z]+.001)] if len(w)<2 else [])).simplify(.05); H.weg+=[(x,y,zf[i]) for x,y in l_.coords]; start=z
        if i<=ng: zp=(zf[i]+zf[i+1])/2; H.weg+=[(li,t['bs']-.45,zf[i]),(li,bp+.45,zp),(re_,bp+.45,zp),(re_,t['bs']-.45,zf[i+1])]; ort=np.array([re_,t['bs']-.45])
    if H.fehlt: print('NICHT ERREICHBAR',H.fehlt)

def innen_schreiben():
    """Je Haus eine .glb (Wände, Böden, Kollision) und eine .bin (Möbel), dazu haeuser.json. Alles bekommt denselben Verzug wie die Fassaden."""
    os.makedirs(OUT+'/innen',exist_ok=True); C4_=np.array([[1,0,0],[0,0,1],[0,-1,0]]); aus={}; z=lambda p:[round(float(p[0]),3),round(float(p[2]),3),round(float(-p[1]),3)]; kn=lambda k:f'k_{k[0]}_{k[1]}'
    for H in INNENRAUM:
        ms=[]; n_=H.T['id']
        for mat,v in H.netz.items():
            P,N,U,C=(np.concatenate([np.asarray(q[i]) for q in v]) for i in range(4)); P,N,U,C=teilen(P,N,U,C,2.0); P=P+feld(P); a=np.round(np.c_[P,N,U,C],4); _,f,inv=np.unique(a,axis=0,return_index=True,return_inverse=True); ms.append((mat,mat,P[f],N[f],U[f],C[f],inv.ravel()))
        P=np.concatenate([np.asarray(q).reshape(-1,3) for q in H.kol]); P=teilen(P,P,P[:,:2],P,2.0)[0]; P=P+feld(P); _,f,inv=np.unique(np.round(P,3),axis=0,return_index=True,return_inverse=True); ms.append(('kollision-colonly',None,P[f],None,None,None,inv.ravel())); schreibe(f'{OUT}/innen/{n_}.glb',ms); hd=[]; bl=b''
        for typ,v in H.teile.items():
            a=ins_verziehen(typ,np.array(v)); M=C4_@a[:,:9].reshape(-1,3,3).transpose(0,2,1)@C4_.T; b=np.zeros((len(a),16),np.float32); b[:,[0,1,2,4,5,6,8,9,10]]=M.reshape(-1,9); b[:,[3,7,11]]=a[:,9:12]@C4_.T; b[:,12:15]=a[:,12:15]; b[:,15]=1; hd.append([typ,len(a)]); bl+=b.tobytes()
        open(f'{OUT}/innen/{n_}.bin','wb').write(bl); s_=collections.defaultdict(list); [s_[kn(k)].append(i) for k,i in H.scheiben]; q=H.w([(*p,0) for p in H.fp.exterior.coords[:-1]]); lp=np.array([l[:3] for l in H.lampen]); lp=lp+feld(lp); wg=H.w(H.weg); wg=wg+feld(wg)
        aus[n_]=dict(umriss=[[round(float(x),2),round(float(-y),2)] for x,y,_ in q],unten=round(float(H.o[2]+H.zf[0]),2),oben=round(float(H.T['ztop']+6),2),scheiben=s_,tueren=[dict(ort=z(t['pos']),aus=[round(float(t['n'][0]),3),round(float(-t['n'][1]),3)],kachel=kn(t['k']),i=t['i']) for t in H.tueren],dach=[dict(typ=t,ort=z(p+feld(p[None])[0]),n=[round(float(v),4) for v in(n[0],n[2],-n[1])],s=round(float(s),3)) for t,p,n,s in H.dach],lampen=[[*z(p),int(l[3]),round(float(l[4]),1)] for p,l in zip(lp,H.lampen)],m=hd,weg=[z(p) for p in wg])
        print('innen',n_,{m[0]:len(m[6])//3 for m in ms},sum(n for _,n in hd),'Teile',len(H.weg),'Wegpunkte')
    json.dump(aus,open(OUT+'/innen/haeuser.json','w'),ensure_ascii=False)
