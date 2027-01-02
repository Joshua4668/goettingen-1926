# ================= Hinterhäuser in Höfen, in die man nur durch einen Sprung aus dem Fenster käme (läuft in bauen.py) =================
# hoefe.json: Umrisse der Höfe, gefunden von tests/hoefe.gd (bash werkzeuge/hoefe.sh). Jeder wird bis an die Nachbarwände mit Hinterhäusern gefüllt, große in mehrere geteilt.
# Die Nachbarn bleiben, wie sie sind. Nur ihre Fenster zum Hof verschwinden hinter dem neuen Dach, die darüber bleiben gemalt (hof_fenster(), gebraucht in innen.py und grossfenster.py).
HOFTEILE=[]; HOFDACH=[]
def _hof_teilen(g):
    """Große Höfe in Häuser von rund 9 m teilen, Reste kommen zum Nachbarn mit der längsten gemeinsamen Kante"""
    m=np.array(g.minimum_rotated_rectangle.exterior.coords)[:-1]; a,b=m[1]-m[0],m[3]-m[0]; n,k=(max(1,round(np.hypot(*v)/9.5)) for v in(a,b)); z=[]
    for i in range(n):
        for j in range(k): p=m[0]+a*i/n+b*j/k; z+=teile(g.intersection(Polygon([p,p+a/n,p+a/n+b/k,p+b/k])))
    while len(z)>1:
        i=min(range(len(z)),key=lambda i:z[i].area)
        if z[i].area>=22: break
        r=z.pop(i); l=[r.buffer(.02).intersection(q).area for q in z]; j=int(np.argmax(l))
        if l[j]<=0: HOFREST.append(r); continue
        u=unary_union([z[j].buffer(.005,join_style=2),r.buffer(.005,join_style=2)]).buffer(-.005,join_style=2); z[j]=max(teile(u),key=lambda q:q.area)
    return z
def _hof_dach(q,zb,ze,h,quer=False):
    """Satteldach über beliebigem Umriss, wie sattel_frei(), aber mit fester Firsthöhe und Aussparungen"""
    q=shapely.geometry.polygon.orient(q); m=np.array(q.minimum_rotated_rectangle.exterior.coords)[:-1]; L=[np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1]))]; k=0 if L[0]>=L[1] else 1; u=(m[(k+1)%4]-m[k])/L[k]; v=np.array([-u[1],u[0]]); c=m.mean(0); b=L[1-k]/2; z=lambda p:ze+h*(1-abs((np.asarray(p)-c)@v)/b); wl,rf=[],[]
    for ring in[q.exterior,*q.interiors]:
        r=np.array(ring.coords)[:-1]
        for a,e in zip(r,np.roll(r,-1,0)):
            if np.hypot(*(e-a))<.01: continue
            sa,se=(a-c)@v,(e-c)@v; o=[a]+([a+(e-a)*sa/(sa-se)] if sa*se<0 else [])+[e]; wl.append([np.array([[*a,zb],[*e,zb],*[[*p,z(p)] for p in o[::-1]]])])
    for s in(1,-1):
        for p in teile(q.intersection(Polygon([c-u*99,c+u*99,c+u*99+v*s*99,c-u*99+v*s*99]))): p=shapely.geometry.polygon.orient(p); rf.append([np.array([[*x,z(x)] for x in np.array(g.coords)[:-1]]) for g in(p.exterior,*p.interiors)])
    return wl,rf
def _hof_hoehe(q,zb):
    """Traufe und First nach den Häusern ringsum: so hoch wie die niedrigeren von ihnen, damit nichts über die Dächer ragt"""
    l=[(t['ztop'],max(r[0][:,2].max() for r in t['roof']),q.buffer(.6).intersection(t['fp']).area) for t in(TEILE[j] for j in TF.query(q.buffer(.6))) if t['roof']]; l=[x for x in l if x[2]>.15]
    if not l: return None
    l.sort(); g=np.cumsum([x[2] for x in l]); ze=l[int(np.searchsorted(g,.35*g[-1]))][0]; return float(np.clip(ze-.35,zb+3.2,zb+9.5)),max(x[1] for x in l)
HOFREST=[]; _hl=json.load(open('hoefe.json',encoding='utf8')); HOFZU=unary_union([Polygon(h['ring']) for h in _hl if h.get('zu')]).buffer(.15); _hl=[h for h in _hl if not h.get('zu')]; stat['Höfe gefüllt']=len(_hl)   # zu: schmaler Streifen vor der unsichtbaren Stadtgrenze oder zwischen zwei Hausteilen. Dort entsteht kein Haus, nur die Fenster bleiben zu
for h_ in _hl:
    ring=Polygon(h_['ring']).buffer(0); nah=[TEILE[j] for j in TF.query(ring.buffer(3))]; zb=float(hz([h_['ort'][0]],[h_['ort'][1]])[0])
    drin=[t for t in nah if t['nr'] not in BEGEHBAR and t['roof'] and t['fp'].within(ring.buffer(.3)) and max(r[0][:,2].max() for r in t['roof'])<zb+5.5]   # Schuppen mitten im Hof verschwinden unter dem neuen Dach
    g=ring.buffer(.55,join_style=2).difference(unary_union([t['fp'] for t in nah if not any(t is d for d in drin)]).buffer(.004,join_style=2))
    for g in teile(g):
        if g.intersection(ring).area<.5*g.area or g.area<1: continue   # schmale Streifen hinter dünnen Wänden
        g=g.buffer(-.04,join_style=2).buffer(.04,join_style=2); g=max(teile(g),key=lambda q:q.area,default=None)
        if g is None: continue
        st_=_hof_teilen(g); hh=[_hof_hoehe(q,zb) for q in st_]; da=[x for x in hh if x]
        for i,(q,x) in enumerate(zip(st_,hh)):
            c=q.centroid; id_=f"HOF{h_['ort'][0]:.0f}_{h_['ort'][1]:.0f}_{i}"; r=rng(id_); zb_=float(hz([c.x],[c.y])[0]); ze,top=x or (np.mean([a for a,_ in da])-.4 if da else zb_+5,max([b for _,b in da],default=zb_+9)); ze+=r.uniform(-.25,.1); m=np.array(q.minimum_rotated_rectangle.exterior.coords); b=min(np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1])))/2
            wl,rf=_hof_dach(q,zb_-1.5,ze,float(np.clip(min(b*r.uniform(.72,.9),top-ze-.2),b*.3,3.8)))
            T=dict(id=id_,nr=id_,wall=wl,roof=rf,fp=q,zb=zb_,innen=True,aussen=aussen_(c),kirche=False,fn='31001_1000',ztop=ze,neu=True,fest=True,klein=False,hof=True,teil=(0,1)); T['st']={**stil(T,[]),'id':id_,'hof':True,'keine':True,'zwerch':False,'erker':False,'balkon':False,'tor':False,'schild':'-','vor':0,'behang':False}; HOFTEILE.append(T); HOFDACH+=[(shapely.Polygon(f[0][:,:2],[y[:,:2] for y in f[1:]]).buffer(.12),f[0][0],newell(f[0])) for f in rf]
HOFU=unary_union([T['fp'] for T in HOFTEILE]).buffer(.02); HOFBAUM=STRtree([d[0] for d in HOFDACH]); shapely.prepare(HOFU)
print('Höfe',len(_hl),'Hinterhäuser',len(HOFTEILE),'Fläche',round(HOFU.area),'m²')
def hof_oben(x,y):
    """Dachhöhe über dieser Stelle, None außerhalb"""
    p=Point(x,y); z=[o[2]-((x-o[0])*n[0]+(y-o[1])*n[1])/n[2] for g,o,n in(HOFDACH[j] for j in HOFBAUM.query(p,predicate='intersects'))]; return max(z) if z else None
def hof_flug(p,n,z):
    """Wohin trägt der Sprung aus einem Fenster an dieser Stelle der Wand (p Mitte, n nach außen, z Unterkante)? 'weg' liegt hinter dem Hinterhaus, 'gemalt' führt auf oder in eines, sonst None"""
    for t in np.arange(.15,5,.3):
        q=p[:2]+n[:2]*t; h=hof_oben(*q); f=max(0,t-.65)/2.6; y=z-f-9.8*f*f   # Schwung und Fall wie in spiel/spieler.gd
        if h is not None:
            if t<1.2: return 'weg' if z<h+.1 else 'gemalt'
            j=HOFTEILE[min(range(len(HOFTEILE)),key=lambda i:HOFTEILE[i]['fp'].distance(Point(q)))]; return 'gemalt' if y>j['ztop']-.3 else None   # darunter prallt man an die Wand
        if HOFZU.contains(Point(q)): return 'gemalt'
        if t>.6 and any(TEILE[j]['ztop']>y and TEILE[j]['fp'].contains(Point(q)) for j in TF.query(Point(q))): return None
def hof_fenster(F,u,z): return hof_flug(F.o+F.d*u,F.n,F.o[2]+z)
HOFWEG=('fenster','fensterstein','rundfenster','laden','blumen','auslage','schauscheibe','tuer','scheibe','kellerfenster','tafel','aushang','efeu','spalier')
def hoefe_bauen():
    """Nach allen anderen Häusern, damit sich an deren Fassaden nichts ändert: Fenster hinter den Hinterhäusern entfernen, dann Wände und Dächer"""
    global TF
    n=0
    for k,v in INS.items():
        for typ,l in v.items():
            b=[]
            for a in l:
                h=hof_oben(a[9],a[10]) if typ not in('rauch','wirbel','vogel') else None
                if h is None: b.append(a); continue
                oben=a[11]+sum(max(0,a[i]) for i in(2,5,8))
                if (a[11]<h+.05 if typ in HOFWEG else oben<h-.05): n+=1
                else: b.append(a)
            l[:]=b
    TEILE.extend(HOFTEILE); FP.extend(T['fp'] for T in HOFTEILE); TF=STRtree(FP); shapely.prepare(FP)
    for T in HOFTEILE:
        for w in T['roof']:
            for p,q in zip(w[0],np.roll(w[0],-1,0)): KANTEN[T['id']][tuple(sorted((tuple(np.round(p,1)),tuple(np.round(q,1)))))]+=1
    for T in HOFTEILE:
        if not im_ausschnitt(*T['fp'].centroid.coords[0]): continue
        HA_AKT[0]=HA_NR.setdefault(T['id'],len(HA_NR)+1)
        for w,s_,nr_ in abschnitte(T): HA_AKT[0]=nr_; wand(T,w,s_)
        HA_AKT[0]=HA_NR[T['id']]
        IM_DACH[0]=True
        for w in T['roof']: dach(T,w,T['st'])
        IM_DACH[0]=False
    print('Höfe: Bauteile dahinter entfernt',n)
