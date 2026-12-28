# Straßenleben: Gruppen, Szenen, Zunftzeichen, Leinen, Rauch, Tiere (Regeln: recherche/deko.json)
# Zufall örtlich halten: Jede Fassade, jeder Baum, jeder Platz und jeder Gehweg hat eine eigene Folge DK=rng(Schlüssel).
# Keine stadtweiten Folgen, Zähler oder Obergrenzen, sonst verschiebt eine Änderung an einem Haus das Straßenleben überall.
DZ=collections.Counter(); LETZT=collections.defaultdict(list)
def fern(typ,p,m):   # gleiche Vorlage nicht zweimal in m Metern
    if any(abs(p[0]-q[0])<m and abs(p[1]-q[1])<m and math.hypot(p[0]-q[0],p[1]-q[1])<m for q in LETZT[typ]): return False
    LETZT[typ].append((float(p[0]),float(p[1]))); return True
def boden_(p): return float(hz([p[0]],[p[1]])[0])
def leg(typ,p,d,n,rot=0,sk=1.,c=(1,1,1),z=None,kipp=0,unten=True):   # Vorderseite -> n; steht am Boden, wenn z None
    a=math.radians(rot); X=d*math.cos(a)+n*math.sin(a); f=-d*math.sin(a)+n*math.cos(a); Zz=UP
    if kipp: k_=math.radians(kipp); Zz=UP*math.cos(k_)+f*math.sin(k_); f=f*math.cos(k_)-UP*math.sin(k_)
    P=np.array([p[0],p[1],(boden_(p)+(z or 0)) if unten else p[2]],float); P[2]-=.015 if unten and not z else 0
    ins(kach(P[0],P[1]),typ,X*sk,-f*sk,Zz*sk,P,lin(c) if tuple(c)!=(1,1,1) else c); DZ[typ]+=1; return P
def freiraum(p,n,mx=16.,start=.35):   # freie Strecke ab Fassade
    l=LineString([p[:2]+n[:2]*start,p[:2]+n[:2]*mx]); g=mx
    for j in TF.query(l):
        if TEILE[j]['fp'].intersects(l): g=min(g,TEILE[j]['fp'].distance(Point(p[:2]+n[:2]*start))+start)
    return g
HINDER=[]; PERS=[]
def person(art,p,f): PERS.append([art,float(p[0]),float(p[1]),math.atan2(f[0],-f[1])])
def kasten_kol(p,d,n,b,t,h):
    """Geschlossener Kasten: Ohne Deckel fällt man von oben hinein (auch von einem Dach oder aus dem Fenster) und kommt nicht mehr heraus"""
    if d[0]*n[1]-d[1]*n[0]<0: n=-n   # nur so herum zeigen Wände und Deckel nach außen
    HINDER.append((float(p[0]),float(p[1]),math.hypot(b,t)/2+.45))
    z=boden_(p); q=[np.array([*(p[:2]+d[:2]*sx*b/2+n[:2]*sy*t/2),0]) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4): a_,b_=q[i],q[(i+1)%4]; u_,o_=UP*(z-.2),UP*(z+h); KOL[kach(p[0],p[1])].append(np.array([a_+u_,b_+u_,b_+o_,a_+u_,b_+o_,a_+o_]))
    KOL[kach(p[0],p[1])].append(np.array([q[i]+UP*(z+h) for i in(0,1,2,0,2,3)]))
def wagen_kol(p,d,n,rot,sk=1.):
    """Kollision für den Handwagen samt Deichsel, gedreht wie leg() ihn stellt"""
    a=math.radians(rot); X=d*math.cos(a)+n*math.sin(a); kasten_kol(p-X*.32*sk,X,d*math.sin(a)-n*math.cos(a),1.5*sk,.62*sk,.6*sk)
def einsinken(p,r=.35):
    """So tief muss ein Gegenstand am Hang in den Boden, damit auch die Talseite aufsteht. None: zu steil, dort steht nichts."""
    z=hz_gelaende(p[0]+r*np.array([0,1,-1,0,0]),p[1]+r*np.array([0,0,0,1,-1])); t=float(z[0]-z.min()); return None if t>.18 else t if t>.06 else 0
# fas2.py stellt Fässer und Kisten auf Sockelhöhe ans Haus. Am Hang hingen sie in der Luft oder steckten im Boden.
for k_ in sorted(INS):
    for t in('fass','kisten'):
        if not INS[k_].get(t): continue
        INS[k_][t]=[a for a in INS[k_][t] if einsinken(a[9:11]) is not None]
        for a in INS[k_][t]: z=boden_(a[9:11])-max(einsinken(a[9:11]),.015); a[11]=z if abs(a[11]-z)>.05 else a[11]
BAUMP=[]; 
for k_ in sorted(INS): BAUMP+=[a[9:12] for a in INS[k_]['baum']]
BT=STRtree([Point(p[:2]) for p in BAUMP]) if BAUMP else None
def baumfrei(p,r): return BT is None or len(BT.query(Point(p[:2]).buffer(r)))==0
# (typ, x, y, rot, z)   breite, höhe vor Schaufenster ok
GL={ # vor Läden
 'kolonial':(2.7,1,[('kistenstapel',-.62,.40,4,0),('saecke',.50,.34,-8,0),('obst_apfel',.42,.84,-6,0),('milchkannen',1.05,.44,20,0)]),
 'obst':(3.2,1,[('auslagetisch',-.1,.46,2,0),('obst_kohl',1.10,.36,-8,0),('korb',1.16,.86,30,0),('klapptafel',-1.45,.62,14,0)]),
 'mehl':(2.6,1,[('mehlsaecke',-.55,.34,6,0),('schemel',.25,.38,0,0),('brotkorb',.25,.38,14,.45),('korb',.85,.40,-20,0)]),
 'cafe':(2.6,1,[('kuebel',-.85,.44,0,0),('klapptafel',.15,.55,15,0),('stuhl',.95,.42,-22,0)]),
 'bistro':(2.8,1,[('tisch',0,.75,6,0),('blumentoepfe',-1.15,.34,0,0)]),
 'buch':(3.0,1,[('buecherkarren',-.25,.44,1,0),('buecherstapel',.88,.32,-14,0),('schemel',-1.30,.36,0,0),('buecherstapel',-1.30,.36,30,.45)]),
 'blumen':(2.4,1,[('blumen_dahlie',-.50,.34,0,0),('blumen_sonne',-.08,.30,40,0),('blumen_aster',.30,.42,80,0),('blumentoepfe',-.18,.74,20,0),('eimer',.80,.36,0,0)]),
 'fass':(2.4,1,[('fass',-.45,.42,0,0),('kisten',.42,.42,-8,0),('eimer',-.02,.86,0,0)]),
 'koffer':(2.2,1,[('truhe',-.40,.38,4,0),('koffer',-.42,.36,-7,.55),('koffer',.42,.34,-8,0),('schemel',.92,.40,0,0)]),
 'zwetschge':(2.3,1,[('obst_zwetschge',-.42,.34,5,0),('obst_apfel',-.40,.33,-8,.20),('obst_kohl',.22,.36,-5,0),('saecke',.95,.36,12,0)])}
GW={ # vor Wohnhäusern und in Gassen
 'bank':(2.9,0,[('bank',0,.36,1,0),('blumentoepfe',-1.22,.30,0,0),('korb',1.16,.36,18,0)]),
 'holz':(3.2,0,[('holzstapel',-.50,.30,0,0),('hackklotz',.90,.86,0,0),('korb',.78,.34,0,0),('besen',1.32,.10,0,0)]),
 'rad':(2.4,0,[('rad',-.2,.34,2,0),('korb',1.02,.34,-20,0)]),
 'luke':(2.8,0,[('kellerluke',-.6,.02,0,0),('fass',.46,.40,0,0),('schemel',.95,.62,0,0),('eimer',1.0,.28,0,0)]),
 'wasch':(2.2,0,[('schemel',-.30,.46,0,0),('schemel',.10,.46,30,0),('zinkwanne',-.10,.46,6,.44),('eimer',.55,.40,0,0),('korb',-.80,.38,0,0)]),
 'toepfe':(2.0,0,[('kuebel',-.45,.40,0,0),('blumentoepfe',.20,.32,0,0),('eimer',.66,.30,0,0)]),
 'leiter':(2.0,0,[('leiter',0,.06,0,0),('eimer',.55,.40,0,0),('kisten',-.80,.42,9,0)]),
 'karre':(3.0,0,[('bollerwagen',-.25,.62,14,0),('saecke',.95,.34,-9,0)]),
 'kannen':(2.0,0,[('milchkannen',-.1,.42,0,0),('eimer',.60,.34,0,0)])}
def gruppe(F,u,name,G,sp,extra=True):
    b,_,T=G[name]; s=float(DK.uniform(.94,1.06))
    for t,x,y,rot,z in T:
        p=F.p(u+sp*x*s,0,y); w=sp*rot+float(DK.normal(0,2.5)); tief=einsinken(p)
        if tief is None: continue
        leg(t,p,F.d,F.n,w,s,z=(z*s-tief) or None)
        if t=='bollerwagen': wagen_kol(p,F.d,F.n,w,s)
    if extra and DK.random()<.08: leg('katze_rot' if DK.random()<.5 else 'katze_grau',F.p(u-sp*(b/2+.15),0,.45),F.d,F.n,float(DK.uniform(-60,60)))
ZUNFT=['z_brezel','z_stiefel','z_schluessel','z_buch','z_traube','z_schere','z_uhr','z_schild','z_schild']; ZS={'Bäck':'z_brezel','Schuh':'z_stiefel','Buch':'z_buch','Wein':'z_traube','Uhr':'z_uhr','Schneid':'z_schere','Tuch':'z_schere','Eisen':'z_schluessel','Schloss':'z_schluessel','Hut':'z_schild'}
SZENE=collections.Counter()
WEITSTR={'Weender Straße','Groner Straße','Barfüßerstraße','Rote Straße','Lange-Geismar-Straße','Kurze Straße','Johannisstraße','Prinzenstraße','Nikolaistraße','Theaterstraße','Neustadt','Papendiek','Jüdenstraße','Düstere Straße','Gotmarstraße','Paulinerstraße','Burgstraße'}
# Feste Abschnitte von 80 m je Straße, höchstens eine Szene im vorderen Teil, die Art wechselt reihum. Ein bloßer
# Mindestabstand würde wie Dominosteine wirken: Fällt eine Szene weg, rücken alle folgenden nach.
ABSCHN={}; BELEGT=set()
for n_ in sorted(WEITSTR):
    q=[c for a,l in NAMSTR if a==n_ for c in l.coords]
    if q: q=np.array(q)[:,:2]; e=np.ptp(q,axis=0); a=int(e[1]>e[0]); ABSCHN[n_]=(a,float(q[:,a].min()),80*e[a]/math.hypot(*e),zlib.crc32(n_.encode())%4)
def szene(F,u,tf):
    m=F.p(u,0); n_=F.sn
    if n_ not in ABSCHN: return
    a,x0,L,v=ABSCHN[n_]; nr,rest=divmod((float(m[a])-x0)/L,1)
    if rest>.6 or (n_,nr) in BELEGT or tf<8.2 or not baumfrei(F.p(u,0,2.6),3.0) or not fern('szene',m,20): return
    BELEGT.add((n_,nr)); w_=['baecker','kohle','umzug','buch'][int(nr+v)%4]; SZENE['alle']+=1; SZENE[w_]+=1; p=lambda x,y:F.p(u+x,0,y)
    if w_=='baecker': leg('baeckerkarren',p(-.6,2.7),F.d,F.n,6); leg('klapptafel',p(1.6,2.45),F.d,F.n,-14); leg('brotkorb',p(.55,2.7),F.d,F.n,12); person('arbeiter',p(-1.7,1.4),-F.d*0+F.n*.3+F.d); person('dame',p(-.75,1.45),F.n); kasten_kol(p(-.6,2.7),F.d,F.n,1.3,.9,1.3)
    if w_=='kohle': leg('pritschenwagen',p(0,2.95),F.d,F.n,2); leg('kohlensaecke',p(-.55,3.05),F.d,F.n,-6,z=.94); leg('kohlensaecke',p(.45,2.85),F.d,F.n,12,z=.94); leg('kohlenhaufen',p(-1.9,.60),F.d,F.n); leg('schaufel',p(-1.35,.08),F.d,F.n); person('arbeiter',p(-1.2,1.25),-F.d-F.n*.4); kasten_kol(p(0,2.95),F.d,F.n,2.9,1.7,1.4)
    if w_=='umzug': leg('leiterwagen',p(.2,2.7),F.d,F.n,-4); leg('truhe',p(.6,2.7),F.d,F.n,4,z=.81); leg('koffer',p(-.4,2.68),F.d,F.n,70,z=.81); leg('truhe',p(-1.6,.42),F.d,F.n,5); leg('buecherstapel',p(-1.7,.42),F.d,F.n,20,z=.56); leg('koffer',p(1.2,.36),F.d,F.n,-8); leg('stuhl',p(-2.5,.55),F.d,F.n,24); person('student',p(-.7,1.3),F.d*.6+F.n); kasten_kol(p(.2,2.7),F.d,F.n,2.6,1.3,1.5)
    if w_=='buch': leg('bollerwagen',p(.4,2.6),F.d,F.n,10); wagen_kol(p(.4,2.6),F.d,F.n,10); leg('buecherstapel',p(.4,2.6),F.d,F.n,25,z=.36); leg('klapptafel',p(-1.2,2.45),F.d,F.n,12); person('bart',p(.3,1.35),F.n)
FASS=[x for x in WFR+WFP if x[1]>2.6 and GRENZE.contains(Point(x[0].p(x[1]/2,0,1)[:2]))]; FASS.sort(key=lambda x:(round(float(x[0].o[0]),2),round(float(x[0].o[1]),2)))
for F,w,he,ge in FASS:
    if MARKT.buffer(1).contains(Point(F.p(w/2,0,1)[:2])) and False: continue
    haupt=F.sn in HAUPT; mitte=F.p(w/2,0); DK=rng(f"deko{F.st_['id']}{mitte[0]:.1f}{mitte[1]:.1f}"); tf=freiraum(mitte,F.n); la=F.laden; kn=F.kn; q0=.12; tu=sorted(getattr(F,'tueren',[])); sch=getattr(F,'schau',[]); fe=getattr(F,'fen',[])
    sperr=[(u-b/2-.45,u+b/2+.45) for u,b in tu]; frei_=lambda a,b:a>.25 and b<w-.2 and not any(a<y and b>x for x,y in sperr)
    # Gruppen am Boden
    if tf>3.0 and F.strd>2.0:
        ziel=w/10*(1.45 if la and haupt else 1.15 if la else .95 if not haupt else .70); nn=int(ziel)+(DK.random()<ziel-int(ziel)); G=GL if la else GW; gesetzt=[]
        for _ in range(nn*7):
            if nn<=0: break
            nm=list(G)[int(DK.integers(len(G)))]; b=G[nm][0]
            if w-.7<b: continue
            r_=DK.random(); u=(.35+b/2 if r_<.33 else w-.35-b/2 if r_<.66 else float(DK.uniform(b/2+.3,w-b/2-.3)))
            if not frei_(u-b/2,u+b/2) or any(abs(u-x)<b/2+y/2+1.2 for x,y in gesetzt) or tf<4.2 and nm in('holz','karre','bank','luke','bistro'): continue
            if not fern(nm,F.p(u,0),24): continue
            gruppe(F,u,nm,G,1 if DK.random()<.5 else -1); gesetzt.append((u,b)); sperr.append((u-b/2,u+b/2)); nn-=1; DZ['gruppen']+=1
        szene(F,w/2,tf)
        if not la and he>5 and tf>3.4 and DK.random()<.16 and frei_(.26,1.5) and fern('tonne',mitte,22): leg('regentonne',F.p(.52,0,.40),F.d,F.n); leg('eimer',F.p(1.02,0,.36),F.d,F.n); DK.random()<.5 and leg('besen',F.p(1.34,0,.06),F.d,F.n)
    # Wandteile
    zg=lambda u:boden_(F.p(u,0,.1))-F.o[2]
    if not la:
        for u in fe:
            if DK.random()<.30 and not any(x-.1<u<y+.1 for x,y in sperr): F.modul('kellerfenster',u,max(zg(u),0)+.06); DZ['kellerfenster_wand']+=1
        if DK.random()<.02 and len(fe)>2 and not any(abs(u-(fe[0]+fe[1])/2)<b/2+.6 for u,b in tu) and fern('aushang',mitte,120): F.modul('aushang',(fe[0]+fe[1])/2,1.65,.8,.8); DZ['aushang']+=1
    for u,b in tu:
        if b>2.2:
            for s in(-1,1): leg('prellstein',F.p(u+s*(b/2-.05),0,.16),F.d,F.n,0 if s>0 else 180)
    if haupt and tf>5 and DK.random()<.05 and frei_(w-.75,w-.25) and fern('brief',mitte,130): F.modul('briefkasten',w-.5,max(zg(w-.5),0))
    if la and he>5 and DK.random()<(.62 if haupt else .45) and fern('zunft',mitte,8.5):
        s=st_=str(F.st_.get('schild') or ''); z_=next((v for k_,v in ZS.items() if k_.lower() in s.lower()),ZUNFT[int(DK.integers(9))]); uu=[.45,w-.45] if DK.random()<.5 else [w-.45,.45]; zz=ge-.10; c_=BUNT[int(DK.integers(5))] if z_=='z_schild' else (1,1,1); uu=[(F.ueber_markise(u,zz,1.08),u) for u in uu if not F.versperrt(u,1.7,ge)]; uu=[(h>zz and any(abs(u-x)<.75 and z>ge-.2 and z<ge+2.2 for x,z in getattr(F,'ofen',[])),h>zz,i,h,u) for i,(h,u) in enumerate(uu) if h<he-.4 and not F.arm_nah(u,h)]   # am liebsten neben der Markise, sonst darüber, nie neben einem anderen Schild
        if uu: zz,u_=min(uu)[3:]; ARME.append(F.p(u_,zz,.6,zz)); F.modul('zunftarm',u_,zz,y=.02); F.modul(z_,u_,zz,1.35,1.35,c_,y=.02+.86,t=1.35); DZ['zunft']+=1
    if haupt and he>7 and w>5 and DK.random()<.07 and fern('fahne',mitte,48): F.modul(['fahne_stadt','fahne_a','fahne_b','fahne_c'][int(DK.integers(4))],w*.5,ge+.35,y=.03); DZ['fahne']+=1
    if not la and he>6 and DK.random()<.035: ob_=[x for x in getattr(F,'ofen',[]) if x[1]>3]; ob_ and F.modul('bettzeug',*ob_[int(DK.integers(len(ob_)))],y=.06)
    # über Kopf
    if he>6 and tf<15.5:
        c=F.p(w/2,0); g=c+F.n*tf; k_=(c+g)/2
        if not haupt and 2.6<tf<9.0 and fern('leine',k_,11) and DK.random()<.85:
            zz=float(DK.uniform(4.3,min(6.2,he-.6))); X=F.n*(tf-.1); ins(kach(k_[0],k_[1]),'leine',X,np.cross(UP,F.n),UP*1.05,np.array([k_[0],k_[1],F.o[2]+zz]),(1,1,1)); DZ['leine']+=1
        elif haupt and 7<tf<15 and fern('draht',k_,24): X=F.n*(tf-.1); ins(kach(k_[0],k_[1]),'draht',X,np.cross(UP,F.n),UP*.55,np.array([k_[0],k_[1],F.o[2]+min(he-.4,8.2)]),(1,1,1)); DZ['draht']+=1
# Rauch aus Schornsteinen, Laub und Wirbel unter Bäumen
for k_ in sorted(INS):
    DK=rng(f'rauch{k_}')
    for a in INS[k_]['schornstein']:
        if DK.random()<.14 and fern('rauch',a[9:12],16): ins(k_,'rauch',(1,0,0),(0,1,0),UP,a[9:12]+UP*np.linalg.norm(a[6:9])*2.15,(1,1,1)); DZ['rauch']+=1
for p in BAUMP:
    DK=rng(f'laub{p[0]:.1f}{p[1]:.1f}')
    if DK.random()<.22: a=DK.uniform(0,6.28); leg('laubhaufen',p+np.array([math.cos(a),math.sin(a),0])*.95,np.array([1.,0,0]),np.array([0,1.,0]),float(DK.uniform(0,360)),float(DK.uniform(.8,1.4)))
    if DK.random()<.10 and fern('wirbel',p,30): ins(kach(p[0],p[1]),'wirbel',(1,0,0),(0,1,0),UP,np.array([p[0]+1.5,p[1],boden_(p)+.1]),(1,1,1)); DZ['wirbel']+=1
# Plätze: Tauben, Pumpen, Marktschirme, Fahrradständer
E1,E2=np.array([1.,0,0]),np.array([0,1.,0]); PLATZ={'Wilhelmsplatz':(266,98),'Johanniskirchhof':(-20,-2),'Jacobikirchhof':(75,215),'Albanikirchhof':(430,62),'Nikolaikirchhof':(20,-268),'Theaterplatz':(424,372),'Waageplatz':(-85,330),'Kornmarkt':(88,-40)}
STRL=unary_union([l for _,l in NAMSTR]); frei_p=lambda x,y,r:not any(TEILE[j]['fp'].distance(Point(x,y))<r for j in TF.query(Point(x,y).buffer(r)))
def nahbei(c,r,abst,n=60):
    for _ in range(n):
        a=DK.uniform(0,6.28); q=r*math.sqrt(DK.uniform(0,1)); x,y=c[0]+q*math.cos(a),c[1]+q*math.sin(a)
        if frei_p(x,y,abst) and baumfrei((x,y),1.6): return np.array([x,y,0.])
for nm,c in PLATZ.items():
    DK=rng('platz'+nm)
    for i in range(3):
        p=nahbei(c,16,3.0); p is not None and leg('tauben',p,E1,E2,float(DK.uniform(0,360)))
    if nm not in('Wilhelmsplatz','Theaterplatz'):
        p=nahbei(c,18,2.2)
        if p is not None: leg('pumpe',p,E1,E2,float(DK.uniform(0,360)),z=None); kasten_kol(p,E1,E2,.7,.7,1.6); leg('milchkannen',p+np.array([1.1,.4,0]),E1,E2,30); leg('eimer',p+np.array([-.7,.5,0]),E1,E2)
DK=rng('markt')
for i in range(3): p=nahbei((52,-8),24,4); p is not None and leg('tauben',p,E1,E2,float(DK.uniform(0,360)))
MS=[]   # Schirme mit Abstand zur Bordsteinkante, nicht halb auf der Fahrbahn
for i in range(120):
    p=nahbei((50,2),24,4.2)
    if p is None or len(MS)>=6 or KANTE.distance(Point(p[0],p[1]))<1.9 or math.hypot(p[0]-63.5,p[1]+7.2)<8 or any(math.hypot(*(p-q)[:2])<4.6 for q in MS): continue
    MS.append(p); r_=float(DK.uniform(0,360)); a=math.radians(r_); dx,nx=E1*math.cos(a)+E2*math.sin(a),-E1*math.sin(a)+E2*math.cos(a); leg(['marktschirm','marktschirm2','marktschirm3'][len(MS)%3],p,dx,nx)
    for t,x,y,rt,z in [[('auslagetisch',0,.75,0,0),('saecke',-.9,-.2,10,0),('obst_kohl',.7,-.3,-8,0),('korb',.2,-.7,0,0)],[('blumen_dahlie',-.5,.8,0,0),('blumen_aster',-.05,.95,0,0),('blumen_sonne',.42,.8,0,0),('blumen_aster',-.3,.4,50,0),('blumen_dahlie',.2,.45,90,0),('schemel',.9,-.2,0,0)],[('kistenstapel',-.5,.3,5,0),('obst_apfel',.35,.75,-6,0),('obst_zwetschge',.36,.74,6,.20),('saecke',.9,.1,-12,0),('huehner',-.2,-1.1,0,0)]][len(MS)%3]: leg(t,p+dx*x+nx*y,dx,nx,rt,z=z or None)
    person('marktfrau',p-nx*.55+dx*.35,nx); person(['dame','sommer','herr'][len(MS)%3],p+nx*1.85-dx*.2,-nx); len(MS)%2 and person('maedchen',p+nx*1.95+dx*.45,-nx); HINDER.append((float(p[0]),float(p[1]),2.2))
def raeder(c,d,n,m):
    leg('fahrradstaender',c,d,n); [leg('rad',c+d*x+n*.35,d,n,90+float(DK.uniform(-4,4))) for x in (-1.,-.5,0,.5,1.)[:m]]
DK=rng('raeder')
raeder(np.array([274.6,113.2,0]),np.array([.916,.402,0]),np.array([.402,-.916,0]),4)
raeder(np.array([14.0,596.0,0]),np.array([.227,-.974,0]),np.array([-.974,-.227,0]),5)
# Hüpfkästen und Hühner in Nebenstraßen
nb_=[(n_,l) for n_,l in NAMSTR if n_ not in HAUPT and n_ not in WEITSTR and l.length>12]; DK=rng('nebenstrassen'); DK.shuffle(nb_)
for i,(n_,l) in enumerate(nb_[:60]):
    DK=rng(f'neben{i}'); p=l.interpolate(l.length*float(DK.uniform(.25,.75))); p=np.array([p.x,p.y,0.])
    if not ALT.contains(Point(p[:2])) or not frei_p(p[0],p[1],1.8): continue
    if i%3==0 and fern('huepf',p,90): leg('huepfkaesten',p,E1,E2,float(DK.uniform(0,360)),z=.03)
    elif i%3==1 and fern('huhn',p,70): leg('huehner',p,E1,E2,float(DK.uniform(0,360)))
    elif fern('taubeg',p,60): leg('tauben',p,E1,E2,float(DK.uniform(0,360)))
# Vogelschwärme um Türme und Markt
for nm,x_,y_,z_,n_ in(('Johannis',-51,16,44,11),('Jacobi',89,234,50,9),('Albani',464,86,34,8),('Marien',-308,-39,20,6),('Markt',55,-5,26,9),('Wilhelmsplatz',262,108,20,7)):
    DK=rng('vogel'+nm); zb_=float(hz([x_],[y_])[0]); [ins(kach(x_,y_),'vogel',(1,0,0),(0,1,0),UP,np.array([x_,y_,zb_+z_]),(float(DK.random()),float(DK.uniform(.28,.75)),float(DK.random()))) for _ in range(n_)]
# Gehwege für Passanten
HINDER+=[(float(a[9]),float(a[10]),.6) for k_ in INS for t_ in('kandelaber','laterne') for a in INS[k_].get(t_,())]+[(float(p[0]),float(p[1]),.75) for p in BAUMP]+[(50.2,14.2,1.3),(256.3,115.4,.9)]   # Laternenmasten, Bäume, Freitreppe der Aula und der Löwe an der Rathaustreppe
KET=[]; KN=[]; HIN=[np.array(q) for q in HINDER]; HT=STRtree([Point(q[:2]) for q in HIN]) if HIN else None
def gut_(x,y): return frei_p(x,y,.62) and baumfrei((x,y),.95) and GRENZE.exterior.distance(Point(x,y))>1.3 and (HT is None or not any(HIN[j][2]>math.hypot(HIN[j][0]-x,HIN[j][1]-y) for j in HT.query(Point(x,y).buffer(3)))) and not (MARKT.contains(Point(x,y)) and x<49)
def strecke(a,b):
    """Führt das Wegstück von a nach b an allen Hausecken, Karren und Ständen vorbei?"""
    l=LineString([a,b])
    if any(FP[j].distance(l)<.35 for j in TF.query(l.buffer(.35))): return False
    return HT is None or not any(HIN[j][2]>l.distance(Point(HIN[j][:2])) for j in HT.query(l.buffer(3)))
for i_,(n_,l) in enumerate(NAMSTR):
    if l.length<14 or not ALT.buffer(90).intersects(l): continue
    for sg in(-1,1):
        K_=[]; n0=len(KET); fl=lambda:(len(K_)>=4 and (KN.append(f'weg{i_}/{sg}/{len(KET)-n0}'),KET.append(np.array(K_))))
        for t_ in np.arange(1.5,l.length-1,3.):
            p=l.interpolate(t_); q=l.interpolate(min(t_+1,l.length)); d_=np.array([q.x-p.x,q.y-p.y]); d_/=max(np.hypot(*d_),1e-6); v_=np.array([-d_[1],d_[0],0])*sg; w_=freiraum(np.array([p.x,p.y,0.]),v_,9.,.0); o_=min(max(w_-1.95,.45),4.2) if w_<8.9 else 2.2+.5*sg; o_=.95 if n_ in stadtwall.NAMEN else o_; x,y=p.x+v_[0]*o_,p.y+v_[1]*o_
            if gut_(x,y) and (not K_ or math.hypot(K_[-1][0]-x,K_[-1][1]-y)<6.5 and strecke(K_[-1],(x,y))): K_.append((x,y))
            else:
                fl(); K_=[(x,y)] if gut_(x,y) else []
        fl()
for i,k_ in enumerate(KET):
    if len(k_)>4: g_=k_.copy(); g_[1:-1]=(k_[:-2]+k_[1:-1]*2+k_[2:])/4; g_=np.array([b if gut_(*b) else a for a,b in zip(k_,g_)]); KET[i]=g_ if all(strecke(a,b) for a,b in zip(g_,g_[1:])) else k_
KETL=[LineString(k_) for k_ in KET]; KETT=STRtree(KETL)
def weg_ab(p,r=3.):
    """Abstand zum nächsten Gehweg, damit später nichts mitten in den Weg gestellt wird"""
    q=Point(p[:2]); return min([r]+[KETL[j].distance(q) for j in KETT.query(q.buffer(r))]) if KETL else r
EN=[(i,e_,KET[i][0 if e_==0 else -1]) for i in range(len(KET)) for e_ in(0,1)]; ET=STRtree([Point(e[2]) for e in EN]); ANS=[]; DRIN=[bool(GRENZE.contains(Point(k_[0]))) for k_ in KET]   # innerhalb oder außerhalb der Grenze, niemand wechselt
for i in range(len(KET)):
    z2=[]
    for e_ in(0,1):
        p=KET[i][0 if e_==0 else -1]; z2.append([[EN[j][0],EN[j][1]] for j in ET.query(Point(p).buffer(9.5)) if EN[j][0]!=i and DRIN[EN[j][0]]==DRIN[i] and math.hypot(*(EN[j][2]-p))<9.5 and strecke(p,EN[j][2]) and not any(TEILE[m_]['fp'].distance(LineString([p,EN[j][2]]))<.4 for m_ in TF.query(LineString([p,EN[j][2]]).buffer(.4)))][:6])
    ANS.append(z2)
gz=lambda x,y:round(float(hz([x],[y])[0]),2); STEH=list(PERS); ERW=['herr','bart','arbeiter','student','dame','marktfrau','sommer']
ZUF=[rng(k_) for k_ in KN]; LOS=[float(z_.random()) for z_ in ZUF]
for i in sorted(range(len(KET)),key=lambda i:LOS[i]):
    if LOS[i]>.08: break   # Anteil der Gehwege, an denen jemand plaudert
    DK=ZUF[i]; k_=KET[i]; j=int(DK.integers(1,len(k_)-1)); m_=k_[j]; u_=k_[j+1]-k_[j-1]; u_/=np.hypot(*u_)+1e-6
    if not fern('plausch',m_,32): continue
    v_=np.array([-u_[1],u_[0]])
    for s in(1,-1):
        c=m_+v_*s*.75
        if gut_(*(c+u_*.5)) and gut_(*(c-u_*.5)):
            for r_ in(1,-1): q=c+u_*r_*.42; f_=-u_*r_; STEH.append([str(DK.choice(ERW)),q[0],q[1],math.atan2(f_[0],-f_[1])])
            break
runde=lambda k_,wall_=False:[[round(float(x),2),(steg_z(x,y) if wall_ else None) or gz(x,y),round(float(-y),2)] for x,y in k_]
def ueber_kante(k_):
    """Zusätzliche Wegpunkte dicht vor und hinter jeder Bordsteinkante, damit niemand 3 m lang schräg durch die Stufe läuft"""
    aus=[k_[0]]
    for a,b in zip(k_,k_[1:]):
        l=LineString([a,b]); L_=l.length
        if KANTE.intersects(l): aus+=[l.interpolate(s).coords[0] for s in sorted(min(max(l.project(Point(q))+v,.02),L_-.02) for q in shapely.get_coordinates(KANTE.intersection(l)) for v in(-.13,.13))]
        aus.append(b)
    return aus
def ordnen(ketten,ans,drin):
    """Gehwege außerhalb der Grenze getrennt ablegen, dort läuft nur, wer nicht der Spieler ist. Die Nummern zählen weiter: erst alle inneren, dann alle äußeren."""
    o=[i for i,q in enumerate(drin) if q]; a=[i for i,q in enumerate(drin) if not q]; nr={i:n for n,i in enumerate(o+a)}; um=lambda i:[[[nr[j],e] for j,e in q] for q in ans[i]]; return dict(ketten=[ketten[i] for i in o],anschluss=[um(i) for i in o],draussen=dict(ketten=[ketten[i] for i in a],anschluss=[um(i) for i in a]))
json.dump(dict(**ordnen([runde(ueber_kante(k_),q_.startswith('weg') and NAMSTR[int(q_[3:].split('/')[0])][0] in stadtwall.NAMEN) for k_,q_ in zip(KET,KN)],ANS,DRIN),stehende=[[a,round(float(x),2),gz(x,y),round(float(-y),2),round(float(r_),2)] for a,x,y,r_ in STEH]),open(OUT+'/wege.json','w')); print('Wege',len(KET),round(sum(len(k_) for k_ in KET)*3),'m, mit Anschluss',sum(bool(a[0]) or bool(a[1]) for a in ANS),'stehend',len(STEH))
print('Deko',sum(DZ.values()),dict(DZ),dict(SZENE))
