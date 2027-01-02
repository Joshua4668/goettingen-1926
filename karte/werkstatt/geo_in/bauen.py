import json,os,sys,time,math,zlib,collections,shutil
from basis import *; from glb import schreibe; import shapely, shapely.ops, mapbox_earcut as earcut; from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
t0=time.time(); OUT=os.environ.get('AUSGABE','../gen/stadt_out'); shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/kacheln',exist_ok=True); Z0=149.0; K=80
VORSTADT=125; INNEN=FERN=ALT.buffer(3000); BODEN=ALT.buffer(150)
MARKT=box(23,-31,80,18)
exec(open('dachfest.py').read())   # feste Dächer
rng=lambda s:np.random.default_rng(zlib.crc32(s.encode()))
def hz(x,y):
    h=hoehe(x,y)-Z0; x=np.asarray(x,float);y=np.asarray(y,float); d=np.hypot(np.maximum(np.maximum(28-x,x-76),0),np.maximum(np.maximum(-30-y,y-16),0)); k=np.clip(1-d/9,0,1); k=k*k*(3-2*k); return h*(1-k)+.05*k
exec(open('vorstadt.py').read())
# ---------- Sammler je Kachel
S=collections.defaultdict(lambda:collections.defaultdict(list)); INS=collections.defaultdict(lambda:collections.defaultdict(list)); KOL=collections.defaultdict(list)
kach=lambda x,y:(int(math.floor(x/K)),int(math.floor(y/K)))
HA_AKT=[0]; HA_NR={}   # Hausnummer der laufenden Wand, siehe hausart.py
def tri(k,mat,P,N,U,C):
    if FEST_AN[0] and not IM_DACH[0]: drauf_merken(k,P,N)
    C=np.asarray(C,float)+[10.*HA_AKT[0],0,0]; S[k][mat].append((np.asarray(P,float).reshape(-1,3),np.broadcast_to(N,(len(P),3)),np.asarray(U,float),np.broadcast_to(np.asarray(C,float),(len(P),3))))
def ins(k,typ,x,y,z,o,c=(1,1,1)): INS[k][typ].append(np.r_[x,y,z,o,c])
TILE=dict(klinker=1.5,sandstein=2.4,backstein=1.5,stein=2.0,putz=3.2,bruchstein=2.6,ziegel=1.6,neutral=1.5,holz=1.6,schiefer=1.3)
def ear(q): # Shapely-Polygon -> Dreiecke
    rs=[np.array(q.exterior.coords)[:-1,:2]]+[np.array(i.coords)[:-1,:2] for i in q.interiors]; v=np.concatenate(rs); e=np.cumsum([len(r) for r in rs]).astype(np.uint32)
    return v,earcut.triangulate_float64(v,e).reshape(-1,3)
def teile(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g] if g.area>1e-4 else []
    return [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon' and q.area>1e-4]
def newell(r): 
    n=np.cross(r,np.roll(r,-1,0)).sum(0); l=np.linalg.norm(n); return n/l if l>1e-9 else np.array([0,0,0.])
# ---------- Daten vorbereiten
# Für Häuser math.hypot statt np.hypot: np.hypot rundet je Betriebssystem in der letzten Stelle anders. Gleich große
# Häuser einer Zeile bekämen dann andere Stile, und über die gemeinsame Zufallsfolge ändert sich das ganze Straßenleben.
def waende(ring2,zb,zt): # aus Grundriss
    r=np.asarray(ring2); 
    if Polygon(r).exterior.is_ccw is False: r=r[::-1]
    return [[np.array([[*a,zb],[*b,zb],[*b,zt],[*a,zt]])] for a,b in zip(r,np.roll(r,-1,0)) if np.hypot(*(b-a))>.01]
def satteldach(rect,zb,ze,steig=1.15,quer=None):
    r=np.asarray(rect); 
    if not Polygon(r).exterior.is_ccw: r=r[::-1]
    L=[math.hypot(*(r[(i+1)%4]-r[i])) for i in range(4)]; lang=0 if L[0]>=L[1] else 1
    if quer is not None: lang=quer
    a,b,c,d=np.roll(r,-lang,0); w=math.hypot(*(c-b)); h=w/2*steig; m1,m2=(b+c)/2,(a+d)/2; p=lambda q,z:np.array([*q,z])
    wl=[[np.array([p(a,zb),p(b,zb),p(b,ze),p(a,ze)])],[np.array([p(b,zb),p(c,zb),p(c,ze),p(m1,ze+h),p(b,ze)])],[np.array([p(c,zb),p(d,zb),p(d,ze),p(c,ze)])],[np.array([p(d,zb),p(a,zb),p(a,ze),p(m2,ze+h),p(d,ze)])]]
    rf=[[np.array([p(a,ze),p(b,ze),p(m1,ze+h),p(m2,ze+h)])],[np.array([p(c,ze),p(d,ze),p(m2,ze+h),p(m1,ze+h)])]]; return wl,rf
def mansarde(q,zb,ze):
    """Steiles Dach mit Rücksprung ringsum. Bei verwinkelten Grundrissen fallen erst kurze Kanten weg, dann wird der Rücksprung kleiner; flach bleibt es nur, wenn gar nichts geht"""
    for g,f in((0,1),(.8,1),(1.6,1),(.8,.65),(1.6,.65),(2.4,.8),(1.6,.4),(2.4,.4)):
        p=q.simplify(g) if g else q; w,d=_mansarde(p,zb,ze,f) if p.geom_type=='Polygon' else (0,())
        if len(d)>1:
            return w,d[:-1]+walm_frei(d[-1][0][:,:2],d[-1][0][0,2])   # flacher Deckel: oben ein sanftes Walmdach statt Teerpappe
    return sattel_frei(q.simplify(.8) if q.simplify(.8).geom_type=='Polygon' else q,zb,ze)
def walm_frei(r,z,steig=.55):
    """Walmdach über einem Ring (gegen den Uhrzeiger): jede Kante läuft zum First in der Mitte. Dreiecke, weil die Flächen bei schiefen Ringen windschief sind"""
    m=np.array(Polygon(r).minimum_rotated_rectangle.exterior.coords)[:-1]; L=[np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1]))]; k=0 if L[0]>=L[1] else 1; u=(m[(k+1)%4]-m[k])/L[k]; b=L[1-k]/2; hl=max(L[k]/2-b,0); c=m.mean(0); o=[]
    f=lambda p:np.array([*(c+u*np.clip((p-c)@u,-hl,hl)),z+b*steig]); e=lambda p:np.array([*p,z])
    for p,q in zip(r,np.roll(r,-1,0)):
        for t in([e(p),e(q),f(q)],[e(p),f(q),f(p)]):
            if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>.05: o.append([np.array(t)])
    return o
def sattel_frei(q,zb,ze,steig=.95):
    """Satteldach über beliebigem Grundriss: First längs der größten Ausdehnung, die Wände reichen bis unter die Dachfläche"""
    m=np.array(q.minimum_rotated_rectangle.exterior.coords)[:-1]; L=[np.hypot(*(m[1]-m[0])),np.hypot(*(m[2]-m[1]))]; k=0 if L[0]>=L[1] else 1; u=(m[(k+1)%4]-m[k])/L[k]; v=np.array([-u[1],u[0]]); c=m.mean(0); b=L[1-k]/2; h=min(b*steig,7.); z=lambda p:ze+h*(1-abs((np.asarray(p)-c)@v)/b)
    r=np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:-1]; wl,rf=[],[]
    for a,e in zip(r,np.roll(r,-1,0)):
        sa,se=(a-c)@v,(e-c)@v; o=[a]+([a+(e-a)*sa/(sa-se)] if sa*se<0 else [])+[e]; wl.append([np.array([[*a,zb],[*e,zb],*[[*p,z(p)] for p in o[::-1]]])])
    for s in(1,-1):
        halb=Polygon([c-u*99,c+u*99,c+u*99+v*s*99,c-u*99+v*s*99])
        for p in teile(q.intersection(halb)): e=np.array(shapely.geometry.polygon.orient(p).exterior.coords)[:-1]; rf.append([np.array([[*x,z(x)] for x in e])])
    return wl,rf
def _mansarde(q,zb,ze,f):
    r=np.array(q.exterior.coords)[:-1]; 
    if not q.exterior.is_ccw: r=r[::-1]
    mr=np.array(q.minimum_rotated_rectangle.exterior.coords); mn=min(math.hypot(*(mr[1]-mr[0])),math.hypot(*(mr[2]-mr[1]))); d=min(2.6,mn*.3)*f; e=np.roll(r,-1,0)-r; e/=np.linalg.norm(e,axis=1)[:,None]; n=np.stack([-e[:,1],e[:,0]],1); np_=np.roll(n,1,0); b=n+np_; b/=np.maximum((b*n).sum(1),.35)[:,None]; i=r+b*d
    if not Polygon(i).is_valid or Polygon(i).area<.15*q.area or not Polygon(i).exterior.is_ccw: return waende(r,zb,ze),[[np.c_[r,np.full(len(r),ze)]]]
    h=d*1.35; rf=[[np.array([[*r[j],ze],[*r[(j+1)%len(r)],ze],[*i[(j+1)%len(r)],ze+h],[*i[j],ze+h]])] for j in range(len(r))]; rf.append([np.c_[i,np.full(len(i),ze+h)]]); return waende(r,zb,ze),rf
G=collections.defaultdict(list)
TURM={'864118','864120','864853','864861','864357','864161','866152'}; TURMZ={(-51.6,8.9),(-51.1,23.0),(89.9,234.5),(89.6,234.2),(464.4,86.1),(-308.6,-38.8),(103.6,-211.4)}
raus={'31001_2463','51009_1610','31001_2460','51009_1611','51009_1750'}
name={}
for t,g,i in W:
    if 'building' in t and len(g)>3 and t.get('name'): name[t['name']]=Polygon(g).buffer(0)
for h in H:
    p=Point(h['c'])
    if not FERN.contains(p): continue
    h['fp']=unary_union([Polygon(r[0][:,:2]).buffer(0) for r in (h['ground'] or h['roof'])]).buffer(.02).buffer(-.02)
    if h['fp'].is_empty: continue
    if any(math.hypot(h['fp'].centroid.x-x,h['fp'].centroid.y-y)<.25 for x,y in TURMZ): continue
    if h['fp'].geom_type!='Polygon': h['fp']=max(h['fp'].geoms,key=lambda q:q.area)
    G[h['id']].append(h)
def rechteck(m,rot,l,b): c,s=math.cos(rot),math.sin(rot); return Polygon([(m[0]+x*c-y*s,m[1]+x*s+y*c) for x,y in((-l/2,-b/2),(l/2,-b/2),(l/2,b/2),(-l/2,b/2))])
REIT=rechteck((.4,402.1),math.atan2(-69,17),46.2,17.4)
def _synrot():
    b=min(((LineString(g).distance(Point(-222,384)),g) for t,g,i in W if t.get('name')=='Untere-Masch-Straße' and len(g)>1),key=lambda x:x[0],default=(0,[(0,0),(1,0)]))[1]; l=LineString(b); s=l.project(Point(-222,384)); p,q=l.interpolate(max(0,s-6)),l.interpolate(min(l.length,s+6)); a=math.atan2(q.y-p.y,q.x-p.x); a=(a+math.pi/2)%math.pi-math.pi/2; return a if abs(a)<math.pi/4 else (a-math.copysign(math.pi/2,a))
SM=np.array([-222.,384.]); SR=_synrot(); sy=lambda x,y:SM+np.array([x*math.cos(SR)-y*math.sin(SR),x*math.sin(SR)+y*math.cos(SR)]); SYT=dict(bet=rechteck(sy(3.1,0),SR,26.2,12),quer=rechteck(sy(7.,0),SR,8,17),haus=rechteck(sy(-13.5,0),SR,7,14)); SYN=unary_union(list(SYT.values())+[rechteck(sy(15.3,0),SR,3.6,12.2)]); print('Synagoge Drehung',round(math.degrees(SR),1)); RES=[REIT.buffer(1.),SYN.buffer(.3)]
rh=name['Altes Rathaus']; TEILE=[]; stat=collections.Counter(); weg=[]
ZU=lambda t,g:t.get('area')=='yes' or (len(g)>3 and np.allclose(g[0],g[-1]) and t.get('highway') in('pedestrian','footway','service','living_street'))
FLA=[Polygon(g).buffer(0) for t,g,i in W if t.get('highway') and len(g)>3 and ZU(t,g)]
STR=[(t,LineString(g)) for t,g,i in W if t.get('highway') in('residential','pedestrian','living_street','tertiary','secondary','primary','unclassified','service','footway') and len(g)>1 and not ZU(t,g)]; STR=strassen_1926(STR); FLA=[f for f in FLA if AN_WALL.intersects(f)]
NAMSTR=[(t['name'],l) for t,l in STR if 'name' in t]; TN=STRtree([l for _,l in NAMSTR])
ECHT=('aussen','residential','pedestrian','living_street','tertiary','secondary','primary','unclassified'); QUER=[l for t,l in STR if t['highway'] in ECHT]; TQ=STRtree(QUER)
KIR=[name[n] for n in('Sankt Johannis','St. Jacobi','St. Nikolai','St. Albani','Sankt Marien','Paulinerkirche','St. Michael') if n in name]
GROSSE=list(json.load(open('gross.json',encoding='utf8')).values())
def wand_dahinter(p,ps):
    """Anteil der Wand, den das Haus hinter einem Messrest selbst hat. Oft endet sie genau dort, dann muss der Rest bleiben, sonst klafft ein Loch"""
    H=[q for q in ps if q['fp'].area>=3]; fuss=min(w[0][:,2].min() for w in p['wall']) if p['wall'] else 0
    e=p['fp'].boundary.intersection(unary_union([q['fp'] for q in H]).buffer(.1))
    fehlt=e.difference(unary_union([LineString(w[0][:,:2]).buffer(.15) for q in H for w in q['wall'] if np.ptp(w[0][:,:2],axis=0).max()>.01 and w[0][:,2].min()<fuss+1])).length
    return 1. if e.length<.2 or fehlt<.3 else 1-fehlt/e.length
for id_,ps in G.items():
    fp=unary_union([p['fp'] for p in ps]); c=fp.centroid
    if fp.intersection(rh).area>.3*fp.area or box(8,-10,12.5,8).intersects(fp) and fp.area<60: weg.append(id_); continue
    innen=INNEN.contains(c); zb=float(hz([c.x],[c.y])[0]); fl=sum(p['fp'].area for p in ps if all(abs(newell(r[0])[2])>.97 for r in p['roof'])); A_=sum(p['fp'].area for p in ps); fn=ps[0]['fn']
    kirche=any(fp.intersection(k).area>.5*fp.area for k in KIR) or fn=='31001_3041'
    if any(fp.intersection(q).area>.06*fp.area or fp.intersection(q).area>12 for q in RES) and not(fl>.6*A_ and fp.area>480): stat['Platz gemacht']+=1; continue
    if fn in raus and A_<400 or id_.endswith('3DaF') or A_<16 and min(np.linalg.norm(np.diff(np.array(fp.minimum_rotated_rectangle.exterior.coords)[:3],axis=0),axis=1))<1.7: stat['Garage weg']+=1; continue   # auch Fahrradboxen und Müllhäuschen: schmale Klötze am Gehweg. 3DaF: Holzkasten auf dem Gehweg der Unteren Karspüle
    if innen and not kirche and (fl>.6*A_ and fp.area>480 or aussen_(c) and fp.area>300 and neubau(fp)): # moderner Block -> Altbauzeile
        stat['ersetzt']+=1; pl=[]; g=unary_union([fp]).simplify(1.2)
        if id_.endswith('003AtP'):
            q=max(teile(g),key=lambda x:x.area); r=np.array(q.exterior.coords)[:-1]; r=r if q.exterior.is_ccw else r[::-1]; m_=len(r)
            for i_ in range(m_):
                A_,B_=r[i_],r[(i_+1)%m_]; v_=B_-A_; L_=np.hypot(*v_); n_=np.array([v_[1],-v_[0]])/max(L_,1e-6)
                if 2.2<L_<5 and n_[0]>.35 and n_[1]>.35:
                    P0,P3=r[i_-1],r[(i_+2)%m_]; e0=(P0-A_)/np.hypot(*(P0-A_)); e1=(P3-B_)/np.hypot(*(P3-B_)); o1,o2=A_+e0*min(10,np.hypot(*(P0-A_))),B_+e1*min(17,np.hypot(*(P3-B_))); k_=Polygon([A_,B_,o2,o2+e0*10,o1+e1*10,o1]).buffer(0)
                    if k_.is_valid and k_.geom_type=='Polygon': pl.append(k_); ww,rf=mansarde(k_,zb-1.5,zb+10.5); TEILE.append(dict(id='ECK1617',wall=ww,roof=rf,fp=k_,zb=zb,innen=True,neu=True,kirche=False,fn='31001_1000',ztop=zb+10.5)); print('Eckhaus 16/17',round(k_.area))
                    break
        for q in teile(g):
            r=np.array(q.exterior.coords)[:-1]; r=r if q.exterior.is_ccw else r[::-1]; E=sorted(((math.hypot(*(b-a)),a,b) for a,b in zip(r,np.roll(r,-1,0))),key=lambda e:-e[0])
            for L,a,b in E:
                if L<6.5: continue
                n=max(1,round(L/8.6)); d=(b-a)/L; nn=np.array([-d[1],d[0]]); T_=10.5
                for i in range(n):
                    p0=a+d*L*i/n;p1=a+d*L*(i+1)/n; R4=np.array([p0,p1,p1+nn*T_,p0+nn*T_]); o=Polygon(R4)
                    if any(o.intersects(x) for x in RES) or o.intersection(q).area<.86*o.area or any(o.intersection(x).area>.10*o.area for x in pl): continue
                    if TQ.query(o.buffer(1.5),predicate='intersects').size: continue
                    pl.append(o); s=f'{id_}n{len(pl)}'; rr=rng(s); ze=float(rr.choice([6.1,8.9,8.9,11.6]))+rr.uniform(-.25,.25); ww,rf=satteldach(R4,zb-1.5,zb+ze,rr.uniform(1.05,1.35),quer=0 if rr.random()<.7 else 1); TEILE.append(dict(id=s,wall=ww,roof=rf,fp=o,zb=zb,innen=True,neu=True,kirche=False,fn='31001_1000',ztop=zb+ze))
        continue
    ps_=[p for p in ps if not (p['fp'].area<9 and id_.endswith('003A2e'))]   # ohne ein freistehendes dünnes Türmchen
    for nt,p in enumerate(ps_):
        splitter=len(ps)>1 and p['fp'].area<3 and not kirche and not fn.startswith('31001_3')
        dahinter=wand_dahinter(p,ps) if splitter else 0
        if dahinter==1: stat['Splitter weg']+=1; continue   # Messreste vor der Wand des Hauptteils, bekämen sonst eine zweite Fassade. An Kirchen sind es Strebepfeiler
        wl=[[q-[0,0,Z0] for q in w] for w in p['wall']]; rf=[[q-[0,0,Z0] for q in w] for w in p['roof']]; zmin=min(r[0][:,2].min() for r in rf); he=zmin-zb; q=p['fp']
        if innen and not kirche and he>12.6 and not any(np.hypot(g['ort'][0]-c.x,g['ort'][1]-c.y)<45 for g in GROSSE if 'ort' in g):   # heutige Fünf- und Sechsgeschosser auf die Traufhöhe von 1926 stauchen, das Dach bleibt wie es ist
            h2=12.6+(he-12.6)*.2; tiefer=lambda w:[np.c_[r[:,:2],np.where(r[:,2]>=zmin,r[:,2]-he+h2,np.where(r[:,2]>zb,zb+(r[:,2]-zb)*h2/he,r[:,2]))] for r in w]; wl,rf=[tiefer(w) for w in wl],[tiefer(w) for w in rf]; stat['gestaucht']+=1
        zt=max(r[0][:,2].max() for r in rf); zmin=min(r[0][:,2].min() for r in rf); he=zmin-zb; flach=all(abs(newell(r[0])[2])>.97 for r in rf)
        if not wl: wl=waende(np.array(q.exterior.coords)[:-1],zb-1.5,zmin)
        deckel=sum(Polygon(r[0][:,:2]).buffer(0).area for r in rf if abs(newell(r[0])[2])>.985)   # Teerpappe in der Dachmitte heutiger Blöcke
        if (max(math.degrees(math.acos(min(1,abs(newell(r[0])[2])))) for r in rf)<14 or deckel>60 and deckel>.3*q.area and not fn.startswith('31001_3')) and innen and not kirche and q.area>38:
            mr=np.array(q.minimum_rotated_rectangle.exterior.coords)[:-1]; a_=Polygon(mr).area; kz=min(np.hypot(*(mr[1]-mr[0])),np.hypot(*(mr[2]-mr[1]))); ze=max(zmin-(1.2 if he>7 else 0),zb+2.7); ze=min(ze,zb+13.) if aussen_(c) else min(ze,zb+13.2)
            if q.area/a_>.84 and kz<14.5: wl,rf=satteldach(mr,zb-1.5,ze,1.0)
            else: wl,rf=mansarde(q.simplify(.4),zb-1.5,ze)
            stat['Flachdach umgebaut']+=1
        TEILE.append(dict(id=id_,wall=wl,roof=rf,fp=q,zb=zb,innen=innen,kirche=kirche,fn=fn,ztop=zmin if not flach else zt,neu=False,teil=(nt,len(ps_)),splitter=dahinter>.4,klein=(he<4.0 and q.area<60 or q.area<22 and he<6) and not vorsatz(q,ps)))
def walm(poly,zb,ze,h):
    r=np.array(poly.exterior.coords)[:-1]; r=r if poly.exterior.is_ccw else r[::-1]; L=[np.hypot(*(r[(i+1)%4]-r[i])) for i in range(4)]; a,b,c,d=np.roll(r,0 if L[0]>L[1] else -1,0); w=min(L); u=(b-a)/max(L); m1=(a+d)/2+u*w*.5; m2=(b+c)/2-u*w*.5; p=lambda q,z:np.array([*q,z])
    return waende(r,zb-1.5,zb+ze),[[np.array([p(a,zb+ze),p(b,zb+ze),p(m2,zb+ze+h),p(m1,zb+ze+h)])],[np.array([p(c,zb+ze),p(d,zb+ze),p(m1,zb+ze+h),p(m2,zb+ze+h)])],[np.array([p(b,zb+ze),p(c,zb+ze),p(m2,zb+ze+h)])],[np.array([p(d,zb+ze),p(a,zb+ze),p(m1,zb+ze+h)])]]
SONDER=[]
for id_,poly,ze,hd,art_ in(('REITSTALL',REIT,7.7,9.9,'walm'),('SYNAGOGE',SYT['bet'],10.,0,'sattel'),('SYNAGOGE',SYT['quer'],10.,5.6,'walm'),('SYNAGOGE',SYT['haus'],11.,4.6,'walm')):
    c=poly.centroid; zb=float(hz([c.x],[c.y])[0]); wl,rf=walm(poly,zb,ze,hd) if art_=='walm' else satteldach(np.array(poly.exterior.coords)[:-1],zb-1.5,zb+ze,.95)
    T=dict(id=id_,wall=wl,roof=rf,fp=poly,zb=zb,innen=True,kirche=False,fn='31001_3000',ztop=zb+ze,neu=True,fest=True); TEILE.append(T); SONDER.append(T)
print(len(TEILE),'Teile',dict(stat),time.time()-t0)
_nah=ALT.buffer(VORSTADT); shapely.prepare(_nah); TEILE=[t for t in TEILE if t['id'] not in WEG]; FERNE=[t for t in TEILE if not _nah.contains(t['fp'].centroid)]; TEILE=[t for t in TEILE if _nah.contains(t['fp'].centroid)]; INNEN=FERN=_nah   # FERNE: nur einfache Häuser, siehe umland.py
for t in TEILE: t['aussen']=aussen_(t['fp'].centroid)
FP=[t['fp'] for t in TEILE]; TF=STRtree(FP); shapely.prepare(FP)
HAUPT=('Weender Straße','Groner Straße','Lange-Geismar-Straße','Kurze-Geismar-Straße','Theaterstraße','Markt','Johannisstraße','Rote Straße','Kornmarkt','Prinzenstraße','Barfüßerstraße','Jüdenstraße','Düstere Straße','Papendiek','Nikolaistraße','Goetheallee','Wilhelmsplatz','Kurze Straße','Lange Geismarstraße','Kurze Geismarstraße')
INF=[(.96,.90,.78),(.90,.75,.52),(.86,.66,.55),(.82,.84,.72),(.97,.94,.88),(.97,.94,.88),(.76,.82,.84),(.94,.85,.64),(.95,.88,.75),(.88,.81,.72),(.95,.91,.82)]
HLZ=[(.44,.31,.22),(.41,.29,.20),(.52,.23,.16),(.31,.26,.22),(.47,.36,.27),(.41,.41,.33)]
LAD=[(.24,.38,.30),(.62,.24,.16),(.26,.34,.42),(.22,.32,.26),(.50,.36,.20)]; ECK=[(.48,.29,.18),(.22,.32,.50),(.58,.20,.16),(.20,.40,.32),(.27,.25,.24),(.42,.31,.21)]; MAR=[(.78,.24,.16),(.20,.42,.32),(.24,.40,.52),(.80,.58,.22)]
lin=lambda c:np.clip(np.asarray(c,float),0,1)**2.2
UP=np.array([0,0,1.]); FAS=collections.Counter(); SCH=[]
exec(open('abstand.py').read()); exec(open('fas2.py').read())
def verwunden(ringe,o,n,f):
    """Manche Dachflächen sind leicht verdreht. Gibt zu Punkten (u, v) der Ausgleichsebene den Abstand zum echten Dach, senkrecht zur Ebene."""
    if max(np.abs((x-o)@n).max() for x in ringe)<.02: return lambda a:np.zeros(len(a))
    p=np.concatenate([a+(b-a)*np.arange(m)[:,None]/m for x in ringe for a,b in zip(x,np.roll(x,-1,0)) for m in[max(1,int(np.linalg.norm(b-a)/.5))]]); uv=f(p); _,i=np.unique(np.round(uv,2),axis=0,return_index=True); z=((p-o)@n)[i]; uv=uv[i]
    lin_,nah_=LinearNDInterpolator(uv,z),NearestNDInterpolator(uv,z); return lambda a:np.where(np.isnan(q:=lin_(a)),nah_(a),q)
def dach(T,ring,st):
    r=ring[0]; n=newell(r); 
    if n[2]<0: n=-n; r=r[::-1]
    k=kach(*r[:,:2].mean(0)); st_=n[2]
    if st_<.05: return
    e=np.concatenate([r+(np.roll(r,-1,0)-r)*t for t in(0,.25,.5,.75)]); niedrig=(e[:,2]-hz(e[:,0],e[:,1])).min()<1.8   # Schuppen am Hang: aufs Dach kann man steigen, durch nicht
    if st_>.985:
        q=Polygon(r[:,:2],[x[:,:2] for x in ring[1:]]).buffer(0); z=r[:,2].mean()
        for q in teile(q):
            v,ix=ear(q); P=np.c_[v,np.full(len(v),z)]; X=v[ix]; f=(X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0])<0; ix[f]=ix[f][:,::-1]; tri(k,'neutral',P[ix.ravel()],UP,v[ix.ravel()]/1.5,lin((.40,.36,.33)))
            if niedrig: KOL[k].append(P[ix.ravel()])
            dach_merken(k,P[ix.ravel()],UP*.01/UEBER)
        return
    h=np.cross(UP,n); h/=np.linalg.norm(h); v=np.cross(n,h); o=r[0]; f=lambda a:np.c_[(a-o)@h,(a-o)@v]; q=Polygon(f(r),[f(x) for x in ring[1:]]).buffer(0); dz=verwunden([r,*ring[1:]],o,n,f); ab=lambda x,y:o+x*h+y*v+n*float(dz(np.array([[x,y]]))[0])
    if q.is_empty: return
    if q.geom_type!='Polygon': q=max(q.geoms,key=lambda x:x.area)
    x0,v0,x1,v1=q.bounds; steil=math.degrees(math.acos(st_)); c=np.array(q.exterior.coords); ex=[]; trauf=[]
    for a,b in zip(c,c[1:]):
        if abs(a[1]-v0)<.12 and abs(b[1]-v0)<.12 and abs(b[0]-a[0])>.8:
            m=o+h*(a[0]+b[0])/2+v*v0; hinaus=-v[:2]/np.linalg.norm(v[:2]); pt=Point(m[:2]+hinaus*.45)
            if not any(shapely.intersects(FP[j],pt) and TEILE[j]['ztop']>m[2]-Z0*0-.6 for j in TF.query(pt) if FP[j] is not T['fp']): ex.append(box(min(a[0],b[0])-.12,v0-.48,max(a[0],b[0])+.12,v0+.02)); trauf.append((min(a[0],b[0]),max(a[0],b[0]),hinaus))
    if ex and T['innen']:
        q=unary_union([q]+ex); q=max(teile(q),key=lambda x:x.area)
        for g in ex: a,b_,c,e=g.bounds; viereck(k,'holz',[ab(x,y)-n*.04 for x,y in((a,b_),(a,e),(c,e),(c,b_))],np.array(st['holz'])*.6)   # Unterseite des Überstands
    w_,ix=dreiecke(q); w_=(o+w_[:,:1]*h+w_[:,1:2]*v+n*dz(w_)[:,None])[ix]; dach_merken(k,w_,n)   # feste Fläche, siehe dachfest.py
    if niedrig: KOL[k].append(w_)
    x0,v0,x1,v1=q.bounds; R_=.33 if T['innen'] else 1.32; nr=max(1,math.ceil((v1-v0)/R_)); gr=rng(T['id']+str(round(x0,1))); mat='schiefer' if st['schiefer'] else 'ziegel'; dc=lin(st['dach']); ph=int(gr.integers(4)); nn=n
    lo=v0+np.arange(nr)*R_; gx,gd=dachteile(T,r,h,v,x0,x1); lo=np.tile(lo,len(gd)); gl=np.repeat(np.arange(len(gd)),nr); bs=shapely.box(gx[gl],lo,gx[gl+1],lo+R_); cut=shapely.intersection(bs,q); PP=[];UU=[];CC=[]; RP=[]
    for i,g in enumerate(cut):
        for s in teile(g):
            if len(s.interiors)==0 and len(s.exterior.coords)==5 and s.convex_hull.area-s.area<1e-3: w_=np.array(s.exterior.coords)[:-1]; ix=np.array([[0,1,2],[0,2,3]])
            else: w_,ix=ear(s)
            X=w_[ix]; fl=(X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0])<0; ix[fl]=ix[fl][:,::-1]; ix=ix.ravel()
            t=np.clip((w_[:,1]-lo[i])/R_,0,1); P=o+w_[:,:1]*h+w_[:,1:]*v+n*dz(w_)[:,None]+n*(.03+.075*(1-t) if T['innen'] else 0*t+.03)[:,None]; row=(i+ph)%4 if T['innen'] else 0; uv=np.c_[w_[:,0]/1.6,1-(row+.01+t*(.98 if T['innen'] else 3.98))/4]; PP.append(P[ix]);UU.append(uv[ix]);CC.append(np.broadcast_to((lin(gd[gl[i]]['dach']) if gd[gl[i]] else dc)*gr.uniform(.86,1.1),(len(ix),3)))
            if T['innen']:
                e=w_[np.abs(w_[:,1]-lo[i])<1e-6][:,0]
                if len(e)>1: a,b=e.min(),e.max(); A_=ab(a,lo[i]);B_=ab(b,lo[i]); RP.append(np.array([A_,B_,B_+n*.105,A_,B_+n*.105,A_+n*.105]))
    if PP: tri(k,mat,np.concatenate(PP),n,np.concatenate(UU),np.concatenate(CC))
    if RP: RP=np.concatenate(RP); tri(k,mat,RP,-v,np.full((len(RP),2),.04),dc*.35)
    if not T['innen']: return
    kz=lambda p,q:tuple(sorted((tuple(np.round(p,1)),tuple(np.round(q,1)))))
    if (hv_ok:=(v1-v0)>1.6 and not st['klein']) or st['klein'] and v1-v0>.5:   # Schuppen bekommen nur Firstziegel, sonst bleibt oben ein Schlitz
        rr_=ring[0]
        for pa,pz in zip(rr_,np.roll(rr_,-1,0)):
            L=np.linalg.norm(pz-pa)
            if L<.7: continue
            flach_=abs(pz[2]-pa[2])<.06*L; sg=lambda s:pa+(pz-pa)*s
            if flach_ and min(pa[2],pz[2])>rr_[:,2].max()-.15 and kz(pa,pz) not in FIRST:
                FIRST.add(kz(pa,pz)); m=max(1,int(round(L/1.2))); e=(pz-pa)/L; s_=np.cross(UP,e)
                for i in range(m): a_,b_=sg(i/m),sg((i+1)/m); ins(k,'first',b_-a_,s_,UP,(a_+b_)/2+UP*.05,dc*gr.uniform(.88,1.08))
            elif hv_ok and not flach_ and KANTEN[T['id']][kz(pa,pz)]==1 and T['st']['art']!='kirche':
                e=pz-pa; e=e if e[2]>0 else -e; b0=pa if pz[2]>pa[2] else pz; x=e/np.linalg.norm(e); aus=np.cross(x,n); mm=np.append((pa+pz)[:2]/2,0); aus=aus if aus[:2]@(mm[:2]-r[:,:2].mean(0))>0 else -aus
                pt=Point(mm[:2]+aus[:2]*.4)
                if not any(shapely.intersects(FP[j],pt) and TEILE[j]['ztop']>(pa[2]+pz[2])/2-.5 for j in TF.query(pt) if FP[j] is not T['fp']): ins(k,'balken',e+x*.3,aus*.16,np.cross(x,aus)*.26*(1 if np.cross(x,aus)[2]>0 else -1),b0+e/2-n*.02+aus*.02,lin(st['holz']))
    for a,b,hin in trauf:
        if not st['klein'] and b-a>1.5: p=ab((a+b)/2,v0-.02)+n*.02; x=np.r_[h[:2],0]; q_=np.r_[hin,0]; ins(k,'rinne',(x if np.cross(q_,x)[2]>0 else -x)*(b-a+.1),-q_,UP,p+q_*.07-UP*.05,lin((.62,.64,.64)))
    for a,b,hin in trauf: # Traufbrett
        p=ab((a+b)/2,v0+.02)-n*.02; x=np.r_[h[:2],0]; L=b-a+.24; ins(k,'balken',x*L,np.r_[-hin,0]*.08 if False else np.cross(UP,x)*.08,UP*.17,p,lin(st['holz']))
    if st['klein'] or st['art']=='kirche': return
    lang=x1-x0; hv=v1-v0; zw=False
    if trauf and not st.get('keine') and st['zwerch'] and 34<steil<68 and lang>5.4 and hv>3.4 and FERTIG[('zw',T['id'])]<1:
        a,b,hin=trauf[0]; dx=np.r_[-hin[1],hin[0],0]; u=(a+b)/2+(b-a-4.2)*(float(gr.choice([-.42,.42])) if lang>8 else 0); u=(a+(b-a)*st['zwu'][0] if hin@(h[:2])*0+1 else u) if st.get('zwu') else u; P=ab(u,v0+.48); pt=Point(P[:2]+hin*3); j_=TN.query_nearest(pt); f_=min(1,(b-a-1.2)/3.6)*(st['zwu'][1] if st.get('zwu') else 1)
        if NAMSTR[j_[0]][1].distance(pt)<11 and hv*math.sin(math.radians(steil))>2.6: FERTIG[('zw',T['id'])]+=1; zw=True; ins(k,'zwerch',dx*f_,np.r_[-hin,0],UP*min(1,.25*hv*math.sin(math.radians(steil))),P+np.r_[hin*(.02+min(.34,st['vor']*2)),0],lin(np.clip(np.array(st['inf'])*1.02,0,1)))
    if trauf and not zw and not st.get('keine') and 36<steil<66 and lang>4.5 and hv>4.6 and gr.random()<.62:
        m=min(5,int(lang//3.3)); hin=trauf[0][2]; dx=np.r_[-hin[1],hin[0]]
        for i in range(m):
            u=x0+lang*(i+.5)/m; vv=v0+1.25
            if q.contains(box(u-.9,vv-.2,u+.9,vv+2.9)): P=ab(u,vv); ins(k,'gaube',np.r_[dx,0],np.r_[-hin,0],UP,P,lin((gd[int(np.searchsorted(gx,u))-1] or st)['inf']))
    if hv>3 and lang>3 and gr.random()<.42:
        u=x0+lang*gr.uniform(.2,.8); vv=v1-gr.uniform(.6,1.4)
        if q.contains(Point(u,vv)): P=ab(u,vv); ins(k,'schornstein',h if abs(h[2])<.1 else (1,0,0),np.cross(UP,h),UP,P,(1,1,1))
STI={}; GF=collections.defaultdict(list)
for T in TEILE: GF[T['id']].append(T)
def stilschluessel(T):
    """Heutige Wohnzeilen stehen mit vielen Teilen unter einer Nummer. Jeder größere Teil wird ein eigenes Haus, Anbauten folgen dem nächsten"""
    g=[o for o in GF[T['id']] if o['fp'].area>35]
    if len(g)<4 or T['kirche'] or T['fn'].startswith('31001_3'): return T['id']
    c=min(g,key=lambda o:0 if o is T else o['fp'].distance(T['fp'])+.01)['fp'].centroid; return f"{T['id']}#{c.x:.0f}_{c.y:.0f}"
SK=[stilschluessel(T) for T in TEILE]
for T,sk in sorted(zip(TEILE,SK),key=lambda q:-q[0]['fp'].area):
    if sk not in STI:
        nb=[STI[SK[j]] for j in TF.query(T['fp'].buffer(1.2)) if SK[j]!=sk and SK[j] in STI and FP[j].distance(T['fp'])<1.2]
        STI[sk]=stil(T,nb,sk); STI[sk]['id']=T['id']
    T['st']={**STI[sk],'klein':T.get('klein',False),'art':'kirche' if T['kirche'] else STI[sk]['art']}
for T in TEILE:
    if T['kirche']:
        kf,pf=(.90,.80,.70),(.80,.66,.58)
        for n_,a_,p_ in(('Sankt Johannis',(.82,.70,.65),(.76,.62,.57)),('St. Jacobi',(.92,.82,.75),(.84,.67,.62)),('St. Albani',(.84,.79,.71),(.76,.62,.57)),('St. Nikolai',(.90,.82,.73),(.84,.74,.66)),('Sankt Marien',(.86,.79,.74),(.80,.66,.60)),('St. Michael',(.84,.75,.67),(.93,.82,.75)),('Paulinerkirche',(.90,.80,.69),(.80,.64,.56))):
            if n_ in name and T['fp'].intersection(name[n_]).area>.3*T['fp'].area: kf,pf=a_,p_; T['st']['kn']=n_
        blass_=lambda c,q=.5:tuple(np.array(c)*(1-q)+np.mean(c)*q); kf,pf=blass_(kf,.3),blass_(pf)
        T['st'].update(kf=kf,pf=pf,schiefer=False,dach=(1,.92,.86))
for n_,c_ in(('St. Nikolai',(.92,.87,.77)),):
    for T in TEILE:
        if T['kirche'] and T['fp'].intersection(name[n_]).area>1 and T['fp'].centroid.x<-20: T['st'].update(kputz=True,inf=c_)
bekannt()
exec(open('marken.py').read()); exec(open('gross.py').read()); exec(open('bekannt2.py').read()); bl0={}; STRS_AULA=SJ['strassen']['_aula']
for T in TEILE: T['st']['innen']=T['innen']
for T in TEILE:
    if T.get('splitter'): T['st']={**T['st'],'klein':True,'brett':False}; stat['Splitter als glatte Wand']+=1
gb=dict(art='putz',typ='klassik',klein=False,schild='-',tor=False,erker=False,zwerch=False,balkon=False,behang=False,vor=0,keine=True,wappen=False,inschrift=None,mat=None,lp=0.)
W1_=(1,1,1); AW=(.72,.69,.61); TW=(.94,.90,.80)
P_AULA=dict(achse=3.75,rand=1.15,fen=[('fenster',1.84,1.25,2.7,W1_,ROT_,0),('fenster',7.04,1.25,2.75,W1_,GRAU,0)],gurte=[(.45,.95,.14,ROT_),(6.26,.70,.20,ROT_),(6.66,.12,.30,ROT_)],ecke=(1.2,.06,CREME),gesims=(.45,.42,GRAU),verdach=(10.2,1.75))
P_AUD=dict(achse=3.6,rand=.9,fen=[('rundfenster',1.45,1.12,2.4,AW,None,0),('rundfenster',6.35,1.30,2.95,AW,None,0),('rundfenster',11.5,1.35,2.75,AW,None,0)],gurte=[(.62,1.2,.16,(.68,.52,.48)),(5.98,.32,.24,AW),(10.9,.2,.14,AW)],ecke=(.55,.13,AW),gesims=(.45,.45,AW),zahn=(.95,.40,.20,AW,.62))
P_THE=dict(achse=3.5,rand=1.2,fen=[('rundfenster',1.7,1.45,3.2,TW,None,0),('fensterstein',6.6,1.3,2.7,W1_,None,0),('fensterstein',10.6,1.0,.75,W1_,None,0)],gurte=[(.5,1.,.14,(.80,.66,.58)),(5.85,.32,.16,TW)],ecke=(.75,.10,TW),quader=True,gesims=(.5,.5,TW))
P_ACC=dict(achse=3.7,rand=1.2,fen=[('fensterstein',1.55,1.15,1.9,W1_,None,0),('fensterstein',5.8,1.12,2.4,W1_,None,0),('fensterstein',10.65,1.08,1.75,W1_,None,0)],gurte=[(.25,.5,.12,SB_),(4.65,.26,.16,SB_),(9.6,.26,.16,SB_)],ecke=(.6,.06,SB_),gesims=(.85,.48,(.62,.46,.32)),zahn=(1.0,.2,.34,SB_,.5),blind=lambda F:F.n[0]<-.8)
P_MEN=dict(achse=3.7,rand=.9,fen=[('fensterstein',1.0,1.15,2.1,W1_,None,0),('fensterstein',5.25,1.3,2.6,W1_,None,0),('fensterstein',10.0,1.1,1.6,W1_,None,0)],gurte=[(.35,.9,.14,MEN),(4.35,.30,.14,MEN),(9.35,.24,.12,MEN)],ecke=(.62,.09,MEN),gesims=(.44,.40,MEN))
P_MIC=dict(achse=2.75,rand=.7,fen=[('fensterstein',2.45,1.05,1.85,W1_,None,0),('fensterstein',5.8,1.05,2.2,W1_,None,0)],gurte=[(.68,1.36,.14,(.80,.71,.63))],gesims=(.7,.4,(.70,.70,.66)))
P_REI=dict(achse=6.5,rand=1.6,fen=[('fenster',2.8,1.6,3.0,W1_,(.94,.84,.70),0)],gurte=[(.22,.5,.12,(.94,.84,.70))],ecke=(.7,.09,(.94,.84,.70)),quader=True,gesims=(.34,.36,(.94,.84,.70)))
ba=[(z,.16,.05,SYD) for z in(.9,1.7,2.5,3.3)]
P_BET=dict(achse=4.2,rand=.5,fen=[('rundfenster',4.85,1.85,3.9,SYR,None,0),('rundfenster',1.25,.58,1.8,SYR,None,1.15)],gurte=ba+[(4.2,.30,.14,SYD)],ecke=(.6,.14,SYD),lisenen=(.12,.5,SYD),gesims=(.25,.34,SYR),zahn=(.62,.42,.18,SYR,.62))
P_QUE=dict(achse=99,rand=.5,fen=[('rundfenster',4.7,3.0,4.6,SYR,None,0),('rundfenster',1.25,.58,1.8,SYR,None,1.2),('rundfenster',1.25,.58,1.8,SYR,None,3.6)],gurte=ba+[(4.2,.30,.14,SYD)],ecke=(.7,.16,SYD),gesims=(.25,.34,SYR),zahn=(.62,.42,.18,SYR,.62))
P_GEM=dict(achse=3.2,rand=.5,fen=[('fensterstein',1.5,1.1,2.1,W1_,None,0),('fensterstein',5.9,1.1,2.1,W1_,None,0)],gurte=[(.4,.8,.10,SYD),(4.9,.28,.12,SYD)],ecke=(.6,.12,SYD),gesims=(.3,.36,SYR))
SONDER[0]['st'].update({**gb,'mat':'bruchstein','kf':(1,.95,.86),'dach':(1,.92,.88),'schiefer':False,'plan':P_REI})
for T_,P_ in zip(SONDER[1:],(P_BET,P_QUE,P_GEM)): T_['st']={**T_['st'],**gb,'mat':'klinker','inf':(1,.97,.93),'dach':(.95,.84,.80),'schiefer':False,'plan':P_}
gz={'Universitätsaula':dict(inf=(.94,.89,.78),schiefer=True,dach=(.92,.96,1),plan=P_AULA),'Auditorium':dict(inf=(.95,.92,.85),schiefer=False,dach=(1,.90,.86),plan=P_AUD,zonen=[(-9,1.2,(.66,.50,.47),'putz'),(1.2,5.98,(.96,.90,.88),'sandstein'),(5.98,99,(.95,.92,.85),'putz')]),
 'Deutsches Theater':dict(mat='bruchstein',kf=(1,.90,.80),schiefer=True,dach=(.92,.96,1),plan=P_THE),'Accouchierhaus':dict(inf=(.95,.88,.77),schiefer=False,dach=(1,.90,.84),plan=P_ACC)}
for n_,d_ in gz.items():
    for T in TEILE:
        if T['fp'].intersection(name[n_]).area>.4*T['fp'].area: T['st']={**T['st'],**gb,**d_}
nah_=lambda lon,lat,a:min((T for T in TEILE if T['fp'].area>a and T['innen'] and not T['kirche']),key=lambda T:T['fp'].distance(Point(lok(lon,lat))))
MI=nah_(9.9325,51.53458,150); HB=nah_(9.93692,51.53597,120); ME=min((T for T in TEILE if T['innen'] and T['fp'].area>150),key=lambda T:T['fp'].distance(Point(231.6,80.3))); print('Michaelishaus',MI['id'],round(MI['fp'].area),'Hardenberg',HB['id'],round(HB['fp'].area))
for T in TEILE:
    if T['id']==MI['id']: T['st']={**T['st'],**gb,'inf':(.88,.74,.68),'schiefer':False,'dach':(.86,.78,.76),'plan':P_MIC}
    if T['id']==ME['id']: T['st']={**T['st'],**gb,'inf':(.93,.86,.72),'schiefer':False,'dach':(1,.90,.84),'plan':P_MEN}   # Alte Mensa: kein Laden im Erdgeschoss
    if T['id']==HB['id']: T['st']={**T['st'],'art':'fach','typ':'spaet','holz':(.46,.32,.28),'inf':(.95,.94,.91),'schild':'-','tor':False,'erker':False,'keine':True,'name':'Hardenberger Hof'}
    if T['kirche'] and T['fp'].intersection(name['Paulinerkirche']).area>1: T['st'].update(pauliner=True,kf=(.92,.82,.70),schiefer=False,dach=(1,.90,.84))
def hardenberg_front(F,c,w,he,Q):
    d_=np.array([16.9,10.1]); L_=float(np.hypot(*d_)); d_/=L_; G_=Fas(F.k,np.r_[184.6,337.7,F.o[2]],np.r_[d_,0],np.r_[d_[1],-d_[0],0]); hardenberg(G_,L_/2,L_,max(he,8.8),Q)
for p_ in((188.0,339.7),(196.0,344.6)): spez(np.array(p_),np.array([.513,-.858]),hardenberg_front)
bl0['@hardenberg']=(np.array([193.,342.8]),np.array([.513,-.858]))
for T_,ziel_,fn_ in((MI,(-118,160),michaelis),):
    e_=kante(T_['fp'],ziel_)
    if e_: spez(e_[1]+e_[2]*e_[4]/2,e_[3],fn_); bl0['@'+fn_.__name__]=(e_[1]+e_[2]*e_[4]/2,e_[3])
for n_ in('Auditorium','Deutsches Theater','Accouchierhaus'):
    for T in TEILE:
        if T['fp'].intersection(name[n_]).area>.4*T['fp'].area: T['innen']=True; T['st']['innen']=True
spez((258.28,118.28),(.402,-.916),aula); spez((17.23,579.67),(-.974,-.227),auditorium); spez((416.71,386.64),(.383,-.924),theater); spez((231.6,80.3),(.927,.375),mensa)
an=name['Accouchierhaus'].centroid; spez((an.x-11,an.y),(-1,0),accou_west); spez((an.x,an.y-15.5),(0,-1),accou_sued); rn=np.array(REIT.exterior.coords); ro_=np.array([.974,.227]); spez(np.array([.4,402.1])+ro_*8.7,ro_,reitstall); so_=np.array([math.cos(SR),math.sin(SR)]); spez(sy(16.2,0),so_,syn_ost)
soll_zuordnen(); exec(open('hoehen.py').read()); exec(open('anbau.py').read())
exec(open('innen.py').read()); exec(open('hoefe.py').read()); KANTEN=collections.defaultdict(collections.Counter); FEST_AN[0]=True
for T in TEILE:
    for w in T['roof']:
        for p,q in zip(w[0],np.roll(w[0],-1,0)): KANTEN[T['id']][tuple(sorted((tuple(np.round(p,1)),tuple(np.round(q,1)))))]+=1
for i,T in enumerate(TEILE):
    if not im_ausschnitt(*T['fp'].centroid.coords[0]): continue
    HA_AKT[0]=HA_NR.setdefault(T['id'],len(HA_NR)+1)
    if T['nr'] in BEGEHBAR: OFFEN,SPAET=[],[]
    for w,s_,nr_ in abschnitte(T): HA_AKT[0]=nr_; wand(T,w,s_)
    HA_AKT[0]=HA_NR[T['id']]
    offen_,OFFEN,SPAET=(OFFEN,SPAET),None,None
    IM_DACH[0]=True
    for w in T['roof']: dach(T,w,T['st'])
    IM_DACH[0]=False
    if offen_[0]: haus_innen(T,*offen_)
hoefe_bauen(); HA_AKT[0]=0; exec(open('hausart.py').read()); hausarten()
johannis(); jacobi(); albani(); marien(); michael(); denkmale(); tafeln(); syn_rest(); FEST_AN[0]=False
for T in TEILE:
    if 'gang' in T:
        stat['Durchgang']+=1; v,ix=ear(T['fp']); X=v[ix]; f=(X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0])>0; ix[f]=ix[f][:,::-1]; tri(kach(*T['fp'].centroid.coords[0]),'holz',np.c_[v,np.full(len(v),T['gang'])][ix.ravel()],-UP,v[ix.ravel()]/1.6,lin((.45,.36,.28)))
print('Sonderfronten',{k:v for k,v in FERTIG.items() if isinstance(k,str)}); print(dict(stat)); print('Häuser',time.time()-t0,dict(FAS),{t:sum(len(v.get(t,())) for v in INS.values()) for t in sorted({q for v in INS.values() for q in v})})   # v.get statt v[t]: v[t] legt leere Einträge an und ändert so die Reihenfolge in allen Kacheln
# ---------- Boden 2 m: Farbkanal r=Garten, g=Platten, b=Wasser
exec(open('bordstein.py').read())
bx=BODEN.bounds; X=np.arange(math.floor(bx[0]/K)*K,math.ceil(bx[2]/K)*K+1,2.);Y=np.arange(math.floor(bx[1]/K)*K,math.ceil(bx[3]/K)*K+1,2.); XX,YY=np.meshgrid(X,Y,indexing='ij'); ZZ=hz(XX,YY); sh=XX.shape
org=(X[0],Y[0]); ras=lambda:np.zeros((sh[0]*2,sh[1]*2),np.uint8); px=lambda g:np.round((np.asarray(g)[:,::-1]-[org[1],org[0]])*1.0).astype(np.int32)
def linien(sel,b):
    m=ras(); [cv2.polylines(m,[px(l.coords)],False,255,max(1,int(b(t)))) for t,l in sel]; return m
BR=dict(aussen=9,residential=11,pedestrian=15,living_street=11,tertiary=14,secondary=16,primary=18,unclassified=10,service=6,footway=3)
stm=linien([q for q in STR if q[0].get('name') not in stadtwall.NAMEN],lambda t:BR[t['highway']]*(1 if t['highway']!='footway' or not t.get('name') else 2.4)); [cv2.fillPoly(stm,[px(q.exterior.coords)],255) for f in FLA for q in teile(f)]; cv2.fillPoly(stm,[px(MARKT.exterior.coords)],255); cv2.fillPoly(stm,[px(KIR[0].buffer(9).exterior.coords)],255)
hm=ras(); [cv2.fillPoly(hm,[px(f.exterior.coords)],255) for f in FP]
nah=cv2.dilate(hm,np.ones((3,3),np.uint8)); was=ras(); [cv2.polylines(was,[px(g)],False,255,5) for t,g,i in W if t.get('waterway') in('canal','stream') and len(g)>1 and not t.get('tunnel')]
wallm=ras(); cv2.fillPoly(wallm,[px(ALT.buffer(-14).exterior.coords)],255)
# Freiflächen zwischen Straße und Haus (<5 m) sind auch Pflaster
ds=cv2.distanceTransform(255-stm,cv2.DIST_L2,5); garten=((ds>4)&(hm==0)).astype(np.float32); garten=cv2.GaussianBlur(garten,(0,0),1.2); garten=np.maximum(garten,((wallm==0)&(ds>1.5)).astype(np.float32)); garten=cv2.GaussianBlur(garten,(0,0),1.)
platten=cv2.GaussianBlur(((nah>0)&(ds<6)&(wallm>0)).astype(np.float32),(0,0),.9); wasser=cv2.GaussianBlur((was>0).astype(np.float32),(0,0),1.)*(cv2.dilate(stm,np.ones((3,3)))==0)
wasser=cv2.GaussianBlur(wasser.astype(np.float32),(0,0),.7)
AS={'Weender Straße','Kornmarkt','Markt','Groner Straße','Nikolaistraße','Theaterplatz','Theaterstraße','Kurze-Geismar-Straße'}; BOG={'Barfüßerstraße','Jüdenstraße','Johannisstraße','Goethe-Allee','Prinzenstraße','Wilhelmsplatz','Friedrichstraße','Obere-Masch-Straße','Paulinerstraße','Burgstraße'}
GAS={'Gasse','gasse','kirchhof','Papendiek','Mühlenstraße','Neustadt','Wendenstraße','Gotmarstraße','Zindelstraße','Ritterplan','Stumpfebiel'}
def klasse(sel): return cv2.GaussianBlur(linien([(t,l) for t,l in STR if sel(t)],lambda t:BR[t['highway']]+5).astype(np.float32)/255,(0,0),1.1)
nm=lambda t:t.get('name',''); m_as=klasse(lambda t:nm(t) in AS); m_bo=klasse(lambda t:nm(t) in BOG); m_re=klasse(lambda t:nm(t) and t['highway'] in ECHT and nm(t) not in AS|BOG and not any(g_ in nm(t) for g_ in GAS)); m_ki=((wallm==0)|(cv2.GaussianBlur((linien([(t,l) for t,l in STR if t['highway']=='footway' and not nm(t)],lambda t:4)>0).astype(np.float32),(0,0),1.)>.4)).astype(np.float32); m_ki=np.where((m_as+m_bo+m_re)>.3,0,m_ki).astype(np.float32); mk=ras(); [cv2.fillPoly(mk,[px(q.exterior.coords)],255) for q in teile(INSEL.buffer(-1.5))]; m_as=np.where(mk>0,0,m_as).astype(np.float32); m_bo=np.where(mk>0,1,m_bo).astype(np.float32); print('Straßen',sorted({nm(t) for t,_ in STR if nm(t) and ALT.contains(Point(_.coords[0]))}))
m_re=np.maximum(0,m_re-m_bo-m_as); m_bo=np.maximum(0,m_bo-m_as)
exec(open('wallboden.py').read())
smp=lambda m:cv2.remap(m,((YY-org[1])*1.).astype(np.float32),((XX-org[0])*1.).astype(np.float32),cv2.INTER_LINEAR); CR=np.stack([smp(garten),smp(platten),smp(wasser)],-1)
BU=smp(m_as)-smp(m_ki); BV=smp(m_re)-smp(m_bo)
gx,gy=np.gradient(ZZ,2.); NN=np.stack([-gx,-gy,np.ones_like(gx)],-1); NN/=np.linalg.norm(NN,axis=-1,keepdims=True)
for i in range(0,sh[0]-1,K//2):
    for j in range(0,sh[1]-1,K//2):
        a=slice(i,i+K//2+1);b=slice(j,j+K//2+1); x=XX[a,b]; n1,n2=x.shape
        if n1<2 or n2<2: continue
        k=kach(X[i]+1,Y[j]+1)
        if not BODEN.intersects(box(X[i],Y[j],X[i]+K,Y[j]+K)): continue
        if not im_ausschnitt(X[i]+K/2,Y[j]+K/2,0): continue
        if FEIN[i:i+K//2,j:j+K//2].any(): P,N_,U_,C_,I,q_=bodenraster(i,j,(garten,platten,wasser,m_as-m_ki,m_re-m_bo))
        else: id_=np.arange(n1*n2).reshape(n1,n2); I=np.stack([id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,:-1],id_[1:,1:],id_[:-1,1:]],-1).ravel(); P=np.stack([x,YY[a,b],ZZ[a,b]],-1).reshape(-1,3); N_,U_,C_=NN[a,b].reshape(-1,3),np.stack([BU[a,b],BV[a,b]],-1).reshape(-1,2),CR[a,b].reshape(-1,3); q_=[id_[:,0],id_[-1,:],id_[::-1,-1],id_[0,::-1]]
        g_=boden_schneiden(P,N_,U_,C_,I)   # Fahrbahn tiefer legen, siehe bordstein.py
        if g_: P,N_,U_,C_,I=g_; q_=()
        KOL[k].append(P[I]); I_=[I]; Ps=[P];Ns=[N_];Us=[U_];Cs=[C_]; o_=len(P)
        for p_,r_,d_ in boden_saum(P,I) if g_ else ():
            e_=np.array([p_,r_,r_,p_]); Ps.append(P[e_]+np.array([[0,0,0],[0,0,0],[*d_,-.02],[*d_,-.02]])); Ns.append(N_[e_]);Us.append(U_[e_]);Cs.append(C_[e_]); f_=np.array([0,1,2,0,2,3]); v_=Ps[-1]; I_.append(o_+(f_ if np.cross(v_[1]-v_[0],v_[2]-v_[0])[2]>0 else f_[::-1])); o_+=4
        for e_,(dx_,dy_) in zip(q_,((0,-.06),(.06,0),(0,.06),(-.06,0))): m_=len(e_); Ps.append(P[e_]+[dx_,dy_,-.02]); Ns.append(N_[e_]);Us.append(U_[e_]);Cs.append(C_[e_]); j_=np.arange(m_-1); I_.append(np.stack([o_+j_,o_+j_+1,e_[1:],o_+j_,e_[1:],e_[:-1]],-1).ravel()); o_+=m_
        S[k]['_boden']=tuple(np.concatenate(z_) for z_ in(Ps,Ns,Us,Cs,I_))
print('Bordsteine',bordsteine(),'Kante',round(KANTE.length),'m, Fahrbahn',round(FAHR.area),'m²',time.time()-t0); hz=hz_strasse   # ab hier steht alles auf der tieferen Fahrbahn
# ---------- Bäume, Laternen
nb=0
for t,g,i in W:
    if t.get('natural')=='tree':
        p=g[0]
        if BODEN.contains(Point(p)) and not MARKT.contains(Point(p)) and BAND.distance(Point(p))>0 and im_ausschnitt(*p) and not HOFU.intersects(Point(p)):
            rb=rng(f'baum{p[0]:.1f}{p[1]:.1f}'); s=rb.uniform(.75,1.3); a=rb.uniform(0,6.28); z=float(hz([p[0]],[p[1]])[0]); ins(kach(*p),'baum',(s*math.cos(a),s*math.sin(a),0),(-s*math.sin(a),s*math.cos(a),0),(0,0,s*rb.uniform(.9,1.2)),(*p,z-.1),np.full(3,rb.uniform(.8,1.1))); nb+=1; KOL[kach(*p)].append(np.array([[p[0]+.3*math.cos(q),p[1]+.3*math.sin(q),z+zz] for q0 in range(5) for q,zz in((q0*1.2566,-.5),((q0+1)*1.2566,-.5),((q0+1)*1.2566,3),(q0*1.2566,-.5),((q0+1)*1.2566,3),(q0*1.2566,3))])); stamm_deckel(p,.3,z+3)
for k_ in sorted(INS):   # Bäume an der Straße stehen in einer Baumscheibe: Erde mit Einfassung statt Stamm direkt im Pflaster
    for a in INS[k_]['baum']:
        p=np.array(a[9:12]); L_=FAHR.boundary; q=Point(p[:2])
        if FAHR.distance(q)>2.5: continue
        t=np.array(shapely.ops.nearest_points(L_,q)[0].coords[0])-p[:2]; t=t/np.hypot(*t) if np.hypot(*t)>.05 else np.array([1.,0]); x=np.array([*t,0]); y=np.array([-t[1],t[0],0]); u=.72
        z=lambda v:float(hz([v[0]],[v[1]])[0]); m=np.array([*p[:2],z(p)]); ins(k_,'stein',x*2*u,-UP*.10,y*2*u,m-UP*.04,lin((.36,.28,.21)))
        for e,f in((x,y),(y,x)):
            for s in(-1,1): o=p+e*s*u; ins(k_,'stein',f*(2*u+.16),-UP*.20,np.cross(f,-UP)*.16,(*o[:2],z(o)-.08),lin((.80,.77,.72)))
gut=[]
for p in LAT:
    if all(math.hypot(p[0]-q[0],p[1]-q[1])>17 for q in gut) and not MARKT.contains(Point(p)): gut.append(p); ins(kach(*p),'laterne',(1,0,0),(0,1,0),(0,0,1),(*p,float(hz([p[0]],[p[1]])[0])))
# Markt: Bogenlampe vor dem Rathaus (belegt auf Fotos von 1928 und 1930), Kandelaber am Rand des Platzes (Standorte geschätzt)
for x_,y_,typ_,w_ in((56.2,5.2,'bogenlampe',90),(77.6,10.5,'kandelaber',0),(77.6,-2.5,'kandelaber',0),(77.4,-17.,'kandelaber',0),(66.,-29.,'kandelaber',0),(52.4,-28.6,'kandelaber',0),(60.5,15.6,'kandelaber',0)):
    if FAHR.buffer(.3).contains(Point(x_,y_)): r_=np.array(shapely.ops.nearest_points(FAHR.boundary,Point(x_,y_))[0].coords[0])-(x_,y_); x_,y_=np.array((x_,y_))+r_*(1+.55/max(np.hypot(*r_),.05))   # nicht auf der Fahrbahn, sondern hinter den Bordstein
    a_=math.radians(w_); s_=1.12 if typ_=='kandelaber' else 1.; c_=np.array([math.cos(a_),math.sin(a_),0]); z_=float(hz([x_],[y_])[0]); ins(kach(x_,y_),typ_,c_*s_,np.array([-c_[1],c_[0],0])*s_,(0,0,s_),(x_,y_,z_))
    KOL[kach(x_,y_)].append(np.array([[x_+.22*math.cos(q*1.2566),y_+.22*math.sin(q*1.2566),z_+zz] for q0 in range(5) for q,zz in((q0,-.5),(q0+1,-.5),(q0+1,3),(q0,-.5),(q0+1,3),(q0,3))]))
# ---------- Straßenleben
exec(open('deko_streuen.py').read()); exec(open('walldeko.py').read()); exec(open('deckung.py').read())
# ---------- Schreiben
hz=hz_gelaende
exec(open('freiraum.py').read()); aufbauten_merken(); drauf_sieben(); freiraeumen(); exec(open('verzug.py').read()); innen_schreiben(); exec(open('grosstuer.py').read()); gross_schreiben(); baeume_raus(); exec(open('grossfenster.py').read()); grossfenster(); daecher_schreiben()
if os.environ.get('NUR_INNEN'): sys.exit()   # nur zum Testen: Häuser von innen, ohne Kacheln
C4=np.array([[1,0,0],[0,0,1],[0,-1,0]]); kl=[]; nt=0; NTM=collections.Counter(); ni=collections.Counter()
def netz_fertig(mat,P,N,U,C): C=hausart_ecken(C); _,f,inv=np.unique(np.round(np.c_[P,N,U,C],4),axis=0,return_index=True,return_inverse=True); return mat,mat,P[f],N[f],U[f],C[f],inv.ravel()
def teile_schreiben(n,D):
    """Bauteile einer Kachel als .bin schreiben. Rückgabe: [[Typ, Anzahl], ...] für stadt.json"""
    hd=[]; bl=b''
    for typ,a in D.items():
        if not len(a): continue
        Mx=a[:,:9].reshape(-1,3,3).transpose(0,2,1); Mg=C4@Mx@C4.T; o=a[:,9:12]@C4.T; b=np.zeros((len(a),16),np.float32); b[:,[0,1,2,4,5,6,8,9,10]]=Mg.reshape(-1,9); b[:,[3,7,11]]=o; b[:,12:15]=a[:,12:15]; b[:,15]=hausart_teile(typ,a[:,9:12],a[:,12:15]); hd.append([typ,len(a)]); bl+=b.tobytes(); ni[typ]+=len(a)
    open(f'{OUT}/kacheln/{n}.bin','wb').write(bl); return hd
for k in sorted(set(S)|set(INS)):
    if not im_ausschnitt((k[0]+.5)*K,(k[1]+.5)*K,0): continue
    ms=[]; netz={mat:v if mat=='_boden' else netz_verziehen(mat,*(np.concatenate([np.asarray(q[i]) for q in v]) for i in range(4))) for mat,v in S[k].items()}
    anlegen(k,netz); schilder_haengen(k,netz); tueren_freilegen(k); laib=fenster_laibungen(k)
    for mat,v in netz.items():
        if mat=='_boden': P,N,U,C,I=boden_schneiden(*v); ms.append(('boden','boden',P,N,U,C,I)); nt+=len(I)//3; continue
        P,N,U,C=huelle_abtrennen(mat,*fenster_schneiden(*tueren_schneiden(*v))) if len(v[0])%3==0 else v
        if mat=='putz' and laib: P,N,U,C=[np.concatenate([np.asarray(a).reshape(-1,b.shape[1]),b]) for a,b in zip((P,N,U,C),laib)]; laib=None
        if len(P): ms.append(netz_fertig(mat,P,N,U,C)); nt+=len(P)//3; NTM[mat]+=len(P)//3
    if laib: ms.append(netz_fertig('putz',*laib)); nt+=len(laib[0])//3; NTM['putz']+=len(laib[0])//3
    if KOL[k]: P=innen_schneiden(tueren_schneiden(np.concatenate([np.asarray(q).reshape(-1,3) for q in KOL[k]]))[0])[0]; _,f,inv=np.unique(np.round(P,3),axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); ms.append(('kollision-colonly',None,P[f],None,None,None,inv))
    n=f'k_{k[0]}_{k[1]}'; schreibe(f'{OUT}/kacheln/{n}.glb',ms); kl.append(dict(n=n,x=(k[0]+.5)*K,z=-(k[1]+.5)*K,m=teile_schreiben(n,{typ:fenster_merken(k,typ,huellteile_abtrennen(typ,a,n)) for typ,a in verzogen(k).items()})))
for h_ in sorted(HUELLNETZ):   # Außenhüllen der großen Gebäude, siehe grosstuer.py
    ms=[]; o_=GROSSORTE[h_]['o']
    for mat in sorted(HUELLNETZ[h_]): P,N,U,C=[np.concatenate(q) for q in zip(*HUELLNETZ[h_][mat])]; ms.append(netz_fertig(mat,P,N,U,C)); nt+=len(P)//3; NTM[mat]+=len(P)//3
    schreibe(f'{OUT}/kacheln/h_{h_}.glb',ms); kl.append(dict(n='h_'+h_,x=(math.floor(o_[0]/K)+.5)*K,z=(math.floor(o_[2]/K)+.5)*K,m=teile_schreiben('h_'+h_,{typ:np.concatenate(a) for typ,a in sorted(HUELLTEIL[h_].items())}),haus=h_))
innen_umnummern(); fenster_schreiben()
gs=collections.defaultdict(list); echt={t['name'] for t,l in STR if 'name' in t and t['highway'] in ECHT}; NAMSTR=[(t['name'],l) for t,l in STR if 'name' in t and (t['highway'] in ECHT or t['name'] not in echt)]; [gs[n].append([[round(p[0],1),round(-p[1],1)] for p in l.coords]) for n,l in NAMSTR if ALT.buffer(30).intersects(l)]
MODERN={'Robert-Gernhardt-Platz','Christian-Gottlob-Heyne-Ufer','Kornmarkt-Passage','Am Wochenmarkt','Reitstallstraße','Alte-Wollenweber-Weg','Berliner Straße','Godehardstraße','Platz der Göttinger Sieben','Bertha-von-Suttner-Platz','Hiroshimaplatz','Willi-Eichler-Straße'}; gs={k_:v for k_,v in gs.items() if k_ not in MODERN}
gs={{'Goethe-Allee':'Allee (heute Goethe-Allee)'}.get(q,q):v for q,v in gs.items()}
rand=[[round(x,1),round(-y,1)] for x,y in rand_weiten(GRENZE,[T['fp'] for T in TEILE if not T.get('hof')]).simplify(.6).exterior.coords]
json.dump(dict(kachel=K,kacheln=kl,strassen=gs,rand=rand,stat={**stat,'Teile':len(TEILE)}),open(OUT+'/stadt.json','w'),ensure_ascii=False)
print('Abstand:',{k:int(v) for k,v in sorted(ABST.items())}); print(dict(NTM)); print(len(kl),'Kacheln',nt,'Dreiecke',dict(ni),'Bäume',nb,time.time()-t0); print(round(sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(OUT) for f in fs)/2**20),'MB',OUT)
B={}
for F,w,he,ge in WFR:
    pass
bl={}
for T in TEILE:
    n_=T['st'].get('name')
    if n_: 
        for F,w,he,ge in WFR:
            m=F.o[:2]+F.d[:2]*w/2
            if T['fp'].distance(Point(m))<.3 and (n_ not in bl or w>bl[n_][4]):
                q=max((-1,1),key=lambda s:min([99]+[FP[j].distance(Point(m+F.n[:2]*5.5+F.d[:2]*s*7)) for j in TF.query(Point(m+F.n[:2]*5.5+F.d[:2]*s*7).buffer(9))])); c=m+F.n[:2]*5.5+F.d[:2]*q*7; bl[n_]=[round(float(v),1) for v in(c[0],-c[1],m[0],-m[1],w)]
ALLF=unary_union([f for f in FP if f.area>8])
for n_,z_,r_ in(('Johannis',(-51,16),45),('Jacobi',(89,234),40),('Reitstall',(8,402),22),('Synagoge',(-221,377),18),('Aula',(255,125),34),('Marien',(-308,-39),24),('Albani',(464,86),40),('Michael',(100,-208),20),('Auditorium',(16,580),40),('Theater',(405,385),36),('Hirte',lok(9.92725,51.53291),8),('Denkmal',(271,87),11),('Paulinerkirche',(-147,78),25)):
    k_=[]
    for l in QUER:
        for q_ in np.arange(0,l.length,3):
            p_=l.interpolate(q_); d_=p_.distance(Point(z_))
            if abs(d_-r_)<r_*.35 and ALLF.distance(p_)>1.2: k_.append((LineString([p_,z_]).intersection(ALLF).length+.15*abs(d_-r_),p_.x,p_.y))
    if k_: k_=min(k_); bl['@'+n_]=[round(k_[1],1),round(-k_[2],1),z_[0],-z_[1],r_]
for q_,(c_,n_) in bl0.items(): bl[q_]=[*[round(float(v),1) for v in(c_[0]+n_[0]*15,-c_[1]-n_[1]*15,c_[0],-c_[1])],6]
json.dump(bl,open('bekannt_blicke.json','w'),ensure_ascii=False); print(len(bl),'Blicke')
# ---------- Umland: einfache Häuser und Landschaft bis zum Horizont
if AUSSCHNITT is None or os.environ.get('UMLAND'): exec(open('umland.py').read())
