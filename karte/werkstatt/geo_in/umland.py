# ================= Umland: einfache Häuser und Landschaft bis zum Horizont (läuft am Ende von bauen.py) =================
# Drei Teile, alle mit einem einzigen Material (karte/shader/umland.gdshader):
#   nah:  je Kachel der begehbaren Karte eine einfache Fassung, sichtbar, solange die ausgearbeitete Kachel nicht geladen ist
#   fern: echte Häuser bis zum Rand der Geländedaten, danach gedachte Vororte, die in Felder übergehen
#   land: Leinetal und Hainberg bis zum Horizont, nur der Form nach
# UV: Wand (Fensterachsen ab 0, Geschosse ab 0; ab 100 mit Fachwerk), Dach -10, Boden -100, Laub -200
UMZ=collections.Counter(); sh_b=ZZ.shape; UN=os.environ.get('UMLAND_AUS','../gen/umland_out'); shutil.rmtree(UN,ignore_errors=True); os.makedirs(UN)
MITTEL=dict(putz=(.925,.909,.891),ziegel=(.417,.118,.057),schiefer=(.165,.196,.253),backstein=(.434,.117,.068),klinker=(.674,.537,.282),bruchstein=(.571,.466,.278),sandstein=(.63,.415,.274),pflaster=(.30,.25,.20),gras=(.150,.205,.055))
class Netz:
    def __init__(s): s.P,s.N,s.U,s.C,s.I,s.n=[],[],[],[],[],0
    def dazu(s,P,N,U,C,I):
        P=np.asarray(P,float); n=len(P); s.P.append(P); s.N.append(np.broadcast_to(np.asarray(N,float),(n,3))); s.U.append(np.broadcast_to(np.asarray(U,float),(n,2))); s.C.append(np.broadcast_to(np.asarray(C,float),(n,3))); s.I.append(np.asarray(I).ravel()+s.n); s.n+=n
    def fertig(s,name): return (name,'umland',*(np.concatenate(q) for q in(s.P,s.N,s.U,s.C,s.I)))
def flach_ear(r,n):
    """Ebenes Vieleck im Raum in Dreiecke zerlegen, Drehsinn passend zur Normalen n"""
    a=int(np.argmax(np.abs(n))); u=np.delete(r,a,1); ix=earcut.triangulate_float64(u,np.array([len(u)],np.uint32)).reshape(-1,3)
    if len(ix) and np.cross(r[ix[0,1]]-r[ix[0,0]],r[ix[0,2]]-r[ix[0,0]])@n<0: ix=ix[:,::-1]
    return ix
def haus_einfach(M,T):
    st=T['st']; fp=T['fp']; mat=st.get('mat') or ('bruchstein' if T['kirche'] else 'backstein' if st.get('typ')=='backstein' else 'putz'); tint=(1,.95,.9) if mat in('backstein','klinker') else st.get('kf',(.9,.8,.7)) if T['kirche'] else st['inf']; cw=np.array(MITTEL.get(mat,MITTEL['putz']))*lin(tint)
    cd=np.array(MITTEL['schiefer' if st.get('schiefer') else 'ziegel'])*lin(st['dach'])*(1. if st.get('schiefer') else 1.25); fach=st['art']=='fach'; he=max(2.4,T['ztop']-T['zb']); g=max(1,int(round(he/2.95))); aus=np.array(fp.representative_point().coords[0])
    for w in T['wall']:
        r=np.asarray(w[0],float); n=newell(r)
        if abs(n[2])>.3 or len(r)<3: continue
        n=np.array([n[0],n[1],0.]); n/=np.linalg.norm(n); d=np.cross(UP,n); u=(r-r[0])@d; b=u.max()-u.min(); m=r[:,:2].mean(0); m=r[0,:2]+d[:2]*(u.max()+u.min())/2
        if b<.5 or r[:,2].max()-r[:,2].min()<.4: continue
        if fp.contains(Point(m+n[:2]*.15)): n=-n; d=-d; u=-u
        if any(FALLE[j] is not fp and FALLE[j].contains(Point(m+n[:2]*.4)) and FALLH[j]>r[:,2].max()-.8 for j in TFA.query(Point(m+n[:2]*.4))): UMZ['verdeckt']+=1; continue
        a=max(1,round(b/2.15)) if b>1.6 and not T['kirche'] else 0; r=r.copy(); r[:,2]=np.where(r[:,2]<T['zb']+.3,T['zb']-1.5,r[:,2]); U=np.c_[(u-u.min())/b*a if a else np.zeros(len(r)),(r[:,2]-T['zb'])/he*g+(100 if fach else 0)]; M.dazu(r,n,U,cw*(.96+.08*((m[0]*7.3+m[1]*3.1)%1)),flach_ear(r,n)); UMZ['wand']+=1
    for w in T['roof']:
        r=np.asarray(w[0],float); n=newell(r)
        if len(r)<3 or np.linalg.norm(n)<.5: continue
        n=n if n[2]>=0 else -n; M.dazu(r,n,(-10,0),cd*(.94+.12*((r[0,0]*5.1+r[0,1]*2.7)%1)),flach_ear(r,n)); UMZ['dach']+=1
    UMZ['haus']+=1
# ---------- Häuser: TEILE liegen in ausgearbeiteten Kacheln, FERNE dahinter; dazu die Kirchtürme, die sonst eigene Bauteile sind
for T in FERNE: T['aussen']=True; T['st']=stil(T,[]); T['st']['art']='kirche' if T['kirche'] else T['st']['art']
TUERME=[]
for h in H:
    if not h.get('roof') or not h.get('ground') and not h.get('wall'): continue
    try: f=unary_union([Polygon(r[0][:,:2]).buffer(0) for r in (h['ground'] or h['roof'])])
    except Exception: continue
    if f.is_empty or not any(math.hypot(f.centroid.x-x,f.centroid.y-y)<.25 for x,y in TURMZ): continue
    f=max(teile(f),key=lambda q:q.area); c=f.centroid; wl=[[q-[0,0,Z0] for q in w] for w in h['wall']]; rf=[[q-[0,0,Z0] for q in w] for w in h['roof']]; TUERME.append(dict(id='TURM',wall=wl,roof=rf,fp=f,zb=float(hz([c.x],[c.y])[0]),kirche=True,ztop=max(r[0][:,2].max() for r in rf),st=dict(art='kirche',mat='bruchstein',kf=(.90,.80,.72),dach=(.9,.95,1.),schiefer=True)))
ALLE=TEILE+TUERME+FERNE; FALLE=[T['fp'] for T in ALLE]; FALLH=[T['ztop'] for T in ALLE]; TFA=STRtree(FALLE); shapely.prepare(FALLE); print('Umland: Häuser nah',len(TEILE),'Türme',len(TUERME),'fern',len(FERNE))
KACH={(int(x//K),int(y//K)) for x in np.arange(org[0],org[0]+(sh_b[0]-1)*2,K) for y in np.arange(org[1],org[1]+(sh_b[1]-1)*2,K) if BODEN.intersects(box(x,y,x+K,y+K))}
# ---------- Gelände: innerhalb der Daten gemessen, dahinter Leinetal im Westen und Hainberg im Osten, nur ungefähr
_fx=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def huegel(x,y):
    s=np.sin; w=30*s(x*.0021+y*.0013+1.)+22*s(x*.0009-y*.0024+.4)+14*s(x*.0043+y*.0037)
    ost=_fx(x+.10*np.abs(y),900,3400)*(150+w)+_fx(x,3200,5200)*50; west=_fx(-x,3000,5600)*(125+1.2*w); nord=_fx(y+.45*x,2300,5200)*(95+w); sued=_fx(-y+.25*x,3600,6200)*(80+w); return np.maximum.reduce([ost,west,nord,sued])+3*s(x*.006+y*.004)
def land(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); cx,cy=np.clip(x,-780,1180),np.clip(y,-1480,1480); d=np.hypot(x-cx,y-cy); return hz(cx,cy)*np.exp(-d/900)+(huegel(x,y)-1.)*_fx(d,0,900)
def zelle(M,x0,y0,l,n,farbe,rock=3.,dz=0.,f=land):
    """Bodenstück mit Schürze an allen Rändern, damit zwischen groben und feinen Stücken kein Spalt bleibt"""
    g=np.linspace(0,l,n+1); a,b=np.meshgrid(x0+g,y0+g,indexing='ij'); z=f(a,b)+dz; e=l/n; a_,b_=np.meshgrid(x0+np.arange(-1,n+2)*e,y0+np.arange(-1,n+2)*e,indexing='ij'); q=f(a_,b_); gx_=(q[2:,1:-1]-q[:-2,1:-1])/(2*e); gy_=(q[1:-1,2:]-q[1:-1,:-2])/(2*e); N=np.stack([-gx_,-gy_,np.ones_like(gx_)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); P=np.stack([a,b,z],-1); C=farbe(a,b); i=np.arange((n+1)**2).reshape(n+1,n+1)
    M.dazu(P.reshape(-1,3),N.reshape(-1,3),(-100,0),C.reshape(-1,3),np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1)); m=n+1
    for r in(i[:,0],i[-1,:],i[::-1,-1],i[0,::-1]): p=P.reshape(-1,3)[r]; t=np.arange(m-1); M.dazu(np.r_[p,p-UP*rock],np.r_[N.reshape(-1,3)[r]]*0+UP if 0 else np.tile(UP,(2*m,1)),(-100,0),np.tile(C.reshape(-1,3)[r],(2,1)),np.stack([t+m,t+m+1,t+1,t+m,t+1,t],-1))
GRAS,PFL=np.array(MITTEL['gras']),np.array(MITTEL['pflaster'])
def wiese(a,b): t=(np.sin(a*.031+b*.017)+np.sin(b*.043-a*.021)+2)/4; return GRAS*(.85+.35*t)[...,None]
def feldflur(a,b):
    """Felder als Flickenteppich, Wald auf dem Hainberg"""
    i,j=np.floor((a*.94+b*.34)/190),np.floor((b*.94-a*.34)/120); q=np.abs(np.sin(i*12.99+j*78.23)*437.58)%1; F_=np.array([GRAS*1.05,GRAS*.85,(.42,.33,.13),(.34,.30,.11),(.23,.16,.09),GRAS*1.25,(.36,.36,.12)]); C=F_[(q*len(F_)).astype(int)]; w=_fx(a+.1*np.abs(b),1500,2300)*(np.sin(a*.0031+b*.0023)>-.55); w=np.maximum(w,(np.sin(a*.0017+2)*np.sin(b*.0021+1)>.72)*1.); return C*(1-w[...,None])+np.array((.045,.085,.030))*w[...,None]
# ---------- nah: einfache Fassung je Kachel
NAH={k:Netz() for k in KACH}; FERNN=collections.defaultdict(Netz); FK=240; fk=lambda x,y:(int(math.floor(x/FK)),int(math.floor(y/FK)))
def stadtboden(a,b):
    q=lambda M:M[np.clip(np.round(a-org[0]).astype(int),0,M.shape[0]-1),np.clip(np.round(b-org[1]).astype(int),0,M.shape[1]-1)][...,None]; g=q(_gm); w=q(_wm); return (PFL*(1-g)+GRAS*g)*(1-w)+np.array((.02,.045,.05))*w
_gm=cv2.GaussianBlur(garten.astype(np.float32),(0,0),3.); _wm=cv2.GaussianBlur(wasser.astype(np.float32),(0,0),2.)
for k in KACH: zelle(NAH[k],k[0]*K,k[1]*K,K,10,stadtboden,dz=-.25,f=hz)
for T in TEILE+TUERME: c=T['fp'].centroid; k=kach(c.x,c.y); haus_einfach(NAH[k] if k in NAH else FERNN[fk(c.x,c.y)],T)
# ---------- fern: Boden, Straßen, echte Häuser
RAND_X,RAND_Y=(-800,1200),(-1520,1520); ZF=[]
for a in range(RAND_X[0],RAND_X[1],K):
    for b in range(RAND_Y[0],RAND_Y[1],K):
        if (a//K,b//K) not in KACH: innen_=max(abs(a+40),abs(b+40))<900; zelle(FERNN[fk(a+1,b+1)],a,b,K,8 if innen_ else 4,wiese if innen_ else lambda x,y:feldflur(x,y))
for T in FERNE: c=T['fp'].centroid; haus_einfach(FERNN[fk(c.x,c.y)],T)
KU=unary_union([box(k[0]*K,k[1]*K,(k[0]+1)*K,(k[1]+1)*K) for k in KACH]); shapely.prepare(KU)
def band(L,b,farbe):
    L=L.difference(KU)
    for l in getattr(L,'geoms',[L]):
        if l.geom_type!='LineString' or l.length<6: continue
        n=max(1,int(math.ceil(l.length/10))); Q=np.array([l.interpolate(q,normalized=True).coords[0][:2] for q in np.linspace(0,1,n+1)]); d=np.gradient(Q,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]; v=np.stack([-d[:,1],d[:,0]],1)*b/2; R_=[np.c_[Q+s*v,land(*(Q+s*v).T)+.22] for s in(1,0,-1)]; P=np.concatenate(R_); m=n+1; t=np.arange(n)
        for i in(0,1): FERNN[fk(*Q[n//2])].dazu(np.r_[R_[i],R_[i+1]],UP,(-100,0),farbe,np.stack([t,t+m,t+m+1,t,t+m+1,t+1],-1))
        UMZ['strasse']+=1
for t,g,i in W:
    if t.get('highway') in('residential','tertiary','secondary','primary','unclassified','living_street') and len(g)>1: band(LineString([q[:2] for q in g]),8,PFL)
    elif t.get('railway')=='rail' and len(g)>1 and not t.get('tunnel'): band(LineString([q[:2] for q in g]),4,PFL*np.array((.62,.52,.48)))
# ---------- gedachte Vororte: Häuserzeilen, die nach außen dünner werden; Bäume zwischen den Häusern
def haus_gedacht(x,y,w,r):
    l,b,ze=r.uniform(9,14),r.uniform(8,10.5),float(r.choice([3.4,6.2,6.4,8.9])); R4=np.array(rechteck((x,y),w,l,b).exterior.coords)[:-1]; zb=float(land([x],[y])[0]); wl,rf=satteldach(R4,zb-2.,zb+ze,r.uniform(.9,1.3)); T=dict(id=f'V{x:.0f}_{y:.0f}',wall=wl,roof=rf,fp=Polygon(R4),zb=zb,innen=False,kirche=False,fn='31001_1000',ztop=zb+ze,aussen=True,klein=False); T['st']=stil(T,[]); return T
stadtnah=lambda x,y:max(0.,max(abs(x),abs(y))-880)
for a in range(-1800,1900,24):
    for b in range(-1900,1900,30):
        e=stadtnah(a,b)
        if e<=0: continue
        r=rng(f'vorort{a}_{b}'); w=.6*math.sin(math.floor(a/240)*2.1+math.floor(b/240)*1.3); dicht=.80*math.exp(-e/330)*(.35 if a>1150 else 1.)
        if (math.sin(math.floor(a/120)*3.7+math.floor(b/150)*5.1)<-.35) or r.random()>dicht or b//30%3==2: continue
        x,y=a+r.uniform(-3,3),b+r.uniform(-3,3); T=haus_gedacht(x,y,w,r)
        if any(FALLE[j].intersects(T['fp']) for j in TFA.query(T['fp'].buffer(2))): continue
        haus_einfach(FERNN[fk(x,y)],T); UMZ['gedacht']+=1
# ---------- land: Tal und Berge in groben Feldern, je weiter desto größer
LAND=Netz(); 
for ring_,l in((2400,240),(4800,480),(7200,800)):
    for a in np.arange(-ring_,ring_,l):
        for b in np.arange(-ring_,ring_,l):
            innen_=ring_==2400 and RAND_X[0]-1<=a and a+l<=RAND_X[1]+1 and RAND_Y[0]-1<=b and b+l<=RAND_Y[1]+1 or ring_==4800 and max(abs(a+l/2),abs(b+l/2))<2400 or ring_==7200 and max(abs(a+l/2),abs(b+l/2))<4800
            if not innen_: zelle(LAND,a,b,l,6,feldflur,rock=25.,dz=-.6 if ring_==2400 else -3.)
# Bismarckturm auf dem Hainberg, 31 m hoch, Lage ungefähr
bx_,by_=2750.,-1500.; z_=float(land([bx_],[by_])[0]); e_=[(math.cos(q*math.pi/4),math.sin(q*math.pi/4)) for q in range(9)]
for r0,r1,h0,h1 in((9,9,-4,12),(5.5,5.5,12,31),(6.6,0.1,31,36)):
    for p,q in zip(e_,e_[1:]): P=np.array([[bx_+p[0]*r0,by_+p[1]*r0,z_+h0],[bx_+q[0]*r0,by_+q[1]*r0,z_+h0],[bx_+q[0]*r1,by_+q[1]*r1,z_+h1],[bx_+p[0]*r1,by_+p[1]*r1,z_+h1]]); n=np.array([p[0]+q[0],p[1]+q[1],0.]); LAND.dazu(P,n/np.linalg.norm(n),(-10,0),MITTEL['sandstein'],[0,1,2,0,2,3])
# ---------- Bäume: ein einfacher Baum, tausendfach gesetzt
BM=Netz(); r=rng('fernbaum')
def kugel_(m,q,c):
    t=(1+5**.5)/2; V=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)])/math.hypot(1,t); F_=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]); P=np.array(m)+V*q*(1+r.uniform(-.13,.13,(12,1)))*np.array((1,1,.88)); BM.dazu(P,V,(-200,0),np.array(c)*(.75+.35*(V[:,2:]+1)/2),F_)
kugel_((0,0,6.6),2.5,(.17,.28,.055)); kugel_((1.5,.5,4.9),1.9,(.14,.24,.05)); kugel_((-1.4,-.4,5.1),2.0,(.20,.30,.06))
for i in range(4): a,b=i*math.pi/2,(i+1)*math.pi/2; BM.dazu([[.24*math.cos(a),.24*math.sin(a),-1],[.24*math.cos(b),.24*math.sin(b),-1],[.16*math.cos(b),.16*math.sin(b),5],[.16*math.cos(a),.16*math.sin(a),5]],[math.cos((a+b)/2),math.sin((a+b)/2),0],(-10,0),(.10,.065,.045),[0,1,2,0,2,3])
BAEUME=collections.defaultdict(list)
def baum_fern(x,y,s,nah=False): z=float((hz if nah else land)(np.array([x]),np.array([y]))[0]); k=kach(x,y); BAEUME[('n',*k) if nah and k in KACH else ('f',*fk(x,y))].append((x,z,-y,s))
for k_ in INS:
    for typ,g in(('baum',1.),('linde',1.25)): [baum_fern(o_[9],o_[10],float(np.linalg.norm(o_[6:9]))*(1. if typ=='baum' else 1.2),True) for o_ in INS[k_].get(typ,[]) if kach(o_[9],o_[10]) in KACH]
for t,g,i in W:
    if t.get('natural')=='tree' and not BODEN.contains(Point(g[0])) and not KU.contains(Point(g[0])): baum_fern(g[0][0],g[0][1],rng(f'fb{g[0][0]:.1f}{g[0][1]:.1f}').uniform(.8,1.35))
for a in range(-1500,1700,17):
    for b in range(-1700,1700,17):
        r=rng(f'fgarten{a}_{b}'); e=stadtnah(a,b); wald=a+.1*abs(b)>1450+120*math.sin(b*.006)
        if r.random()>(.62 if wald else .34*math.exp(-e/500)): continue
        x,y=a+r.uniform(0,17),b+r.uniform(0,17); q=Point(x,y)
        if KU.contains(q) or any(FALLE[j].distance(q)<2.6 for j in TFA.query(q.buffer(2.6))): continue
        baum_fern(x,y,r.uniform(.75,1.3)*(1.35 if wald else 1.))
# ---------- Schreiben
def sch(datei,Ms): schreibe(f'{UN}/{datei}.glb',[M.fertig(n) for n,M in Ms if M.n]); print('Umland',datei,sum(sum(len(i) for i in M.I) for _,M in Ms)//3,'Dreiecke',os.path.getsize(f'{UN}/{datei}.glb')//1024,'KB')
sch('nah',[(f'k_{k[0]}_{k[1]}',M) for k,M in sorted(NAH.items())]); sch('fern',[(f'f_{k[0]}_{k[1]}',M) for k,M in sorted(FERNN.items())]+[('land',LAND)]); sch('baum',[('baum',BM)])
json.dump({f'{k[0]}_{k[1]}_{k[2]}':[[round(float(v),2) for v in b] for b in q] for k,q in sorted(BAEUME.items())},open(f'{UN}/baeume.json','w'),separators=(',',':')); print('Umland',dict(UMZ),'Bäume',sum(map(len,BAEUME.values())),round(time.time()-t0,1),'s')
