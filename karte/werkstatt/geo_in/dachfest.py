# ================= Feste Dächer: eine eigene, glatte Fläche über allen Dächern, auf der man laufen kann =================
# Die Ziegel selbst sind dafür zu fein (Stufen alle 33 cm, an denen man hängen bliebe). Deshalb merkt sich dach() in bauen.py die Dachfläche darunter, samt Verwindung.
# Dazu kommt alles andere, was oben flach genug ist (Turmhauben, Vordächer, über tri()), und einfache Körper für Gauben, Zwerchhäuser, Schornsteine und Erkerdächer.
# freiraum.py schneidet die Flächen aus den Zimmern begehbarer Häuser, aus_den_saelen() aus den großen Gebäuden. Dann wird alles wie das Sichtbare verzogen.
# Ergebnis: eine Datei daecher.bin für die ganze Stadt. Die Kacheln selbst ändern sich dadurch nicht. Gelesen wird sie in skripte/daecher.gd.
DKOL=collections.defaultdict(list); DRAUF=[]   # DKOL: Kachel -> [Ecken (3n,3)], DRAUF: Flächen aus tri(), erst beim Schreiben gesiebt
UEBER=.065   # so weit über der Dachfläche liegen die Ziegel im Mittel
IM_DACH=[False]; FEST_AN=[False]
def dach_merken(k,P,n): DKOL[k].append(np.asarray(P,float).reshape(-1,3)+np.asarray(n)*UEBER)
def drauf_merken(k,P,N):
    """Nach oben zeigende Flächen, die nicht zu einem Dach gehören. Ob sie breit genug sind, entscheidet drauf_sieben()"""
    D=np.asarray(P,float).reshape(-1,3,3); n=np.cross(D[:,1]-D[:,0],D[:,2]-D[:,0]); l=np.linalg.norm(n,axis=1); N=np.broadcast_to(N,(len(D)*3,3)).reshape(-1,3,3)[:,0]; um=(n*N).sum(1)<0; D=np.where(um[:,None,None],D[:,::-1],D); nz=np.where(um,-1,1)*n[:,2]/np.maximum(l,1e-9); D=D[(nz>.05)&(l>.01)]
    if len(D): DRAUF.append((k,D.reshape(-1,3)))
def stamm_deckel(p,r,z):
    """Baumstämme sind hohle Rohre: Wer vom Dach hineinfiele, käme nicht mehr heraus"""
    e=[(p[0]+r*math.cos(q*1.2566),p[1]+r*math.sin(q*1.2566),z) for q in range(5)]; DKOL[kach(p[0],p[1])].append(np.array([q for i in(1,2,3) for q in(e[0],e[i],e[i+1])],float))
def _viereck(*q): return [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
def _giebelhaus(w,h,dp,z0,to,ueber,vorn,tr,fi):
    """Gaube oder Zwerchhaus: Front, zwei Seiten und zwei Dachflächen, Maße wie in gen/module.py"""
    a,e=w/2,w/2+ueber; return _viereck((-a,0,z0),(a,0,z0),(a,0,h),(-a,0,h))+[[(-a,0,h),(a,0,h),(0,0,to)]]+_viereck((-a,dp,z0),(-a,0,z0),(-a,0,h),(-a,dp,h))+_viereck((a,0,z0),(a,dp,z0),(a,dp,h),(a,0,h))+_viereck((-e,-vorn,tr),(0,-vorn,fi),(0,dp,fi),(-e,dp,tr))[::1]+_viereck((e,-vorn,tr),(e,dp,tr),(0,dp,fi),(0,-vorn,fi))
def _kasten(a,z0,z1): return sum((_viereck((x0*a,y0*a,z0),(x1*a,y1*a,z0),(x1*a,y1*a,z1),(x0*a,y0*a,z1)) for (x0,y0),(x1,y1) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1)))),[])+_viereck((-a,-a,z1),(a,-a,z1),(a,a,z1),(-a,a,z1))
AUFBAU=dict(gaube=_giebelhaus(1.35,1.3,2.6,-.6,1.92,.22,.25,1.17+.05,1.98+.05),zwerch=_giebelhaus(3.2,2.3,4.2,-.9,4.25,.28,.3,2.13+.05,4.35+.05),schornstein=_kasten(.36,-1.1,1.59))
def aufbauten_merken():
    """Vor freiraeumen(): Gauben, Zwerchhäuser und Schornsteine an ihren Plätzen"""
    for k in INS:
        for typ,form in AUFBAU.items():
            for a in INS[k].get(typ,()):
                a=np.asarray(a,float); q=np.array(form,float); P=a[9:12]+q[...,:1]*a[0:3]+q[...,1:2]*a[3:6]+q[...,2:]*a[6:9]; DKOL[k].append((P if np.dot(np.cross(a[0:3],a[3:6]),a[6:9])>0 else P[:,::-1]).reshape(-1,3))
def drauf_sieben():
    """Alles unter 2,2 m über dem Gelände gehört nicht zu den Dächern: Brunnen, Treppen, Wege. Auch das trägt schon die Kollision der Kacheln.
    Vom Rest bleibt, was zusammen mindestens 60 cm breit ist. Turmhauben bestehen aus schmalen Dreiecken, die erst gemeinsam eine Fläche ergeben, Gesimse und Fensterbänke nicht"""
    n=0; je=collections.defaultdict(list)
    for k,P in DRAUF: je[k].append(P.reshape(-1,3,3))
    for k,D in je.items():
        D=np.concatenate(D); m=D.mean(1); D=D[m[:,2]-hz_gelaende(m[:,0],m[:,1])>2.2]
        if not len(D): continue
        fl=shapely.polygons(D[:,:,:2]); ok=shapely.area(fl)>1e-5; D,fl=D[ok],fl[ok]; z=D[:,:,2].mean(1); gut=np.zeros(len(D),bool)
        for lage in(0.,1.5):   # Scheiben von 3 m Höhe, zweimal versetzt, damit ein Sims nicht mit dem Dach darüber verschmilzt
            e=np.floor((z+lage)/3.)
            for h in np.unique(e):
                i=np.nonzero(e==h)[0]; kern=shapely.unary_union(shapely.buffer(fl[i],.02,quad_segs=1)).buffer(-.3)
                if not kern.is_empty: breit=kern.buffer(.34); shapely.prepare(breit); gut[i[shapely.intersects(breit,shapely.centroid(fl[i]))]]=True
        if gut.any(): DKOL[k].append(D[gut].reshape(-1,3)); n+=gut.sum()
    print('Dächer: dazu',n,'Dreiecke ohne eigenes Dach')
_SAELE=None
def saele():
    """Je großes Gebäude: Umrisse der Räume (wie innen_laden()) und ihre Kollision als Dreiecke in Kartenkoordinaten"""
    global _SAELE
    if _SAELE is None:
        _SAELE=[]
        for n_,o in GROSSORTE.items():
            p=f'{GROSSINNEN}/{n_}'
            if 'fremd' in GROSS[n_] or not os.path.exists(p+'.json'): continue
            q0=np.array([o['o'][0],-o['o'][2]]); a1=np.array([o['e1'][0],-o['e1'][1]]); a2=np.array([-a1[1],a1[0]]); zo=o['o'][1]
            D=np.concatenate([d for n,d in glb_dreiecke(p+'.glb') if n.startswith('kollision')]); W=np.concatenate([q0+D[...,:1]*a1+D[...,1:2]*a2,D[...,2:]+zo],-1)
            _SAELE+=[(shapely.Polygon(q0+np.array(u['ring'])[:,:1]*a1+np.array(u['ring'])[:,1:]*a2).buffer(0),zo+u['z0'],zo+u['z1'],W) for u in json.load(open(p+'.json',encoding='utf8'))['umrisse']]
    return _SAELE
def decke_darueber(Q,W):
    """Liegt über diesen Punkten noch etwas vom Raum? Dann sind sie im Saal und nicht auf seinem Dach"""
    ja=np.zeros(len(Q),bool)
    for t in W:
        a,b,c=t; f=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(f)<1e-6: continue
        u=((Q[:,0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Q[:,1]-a[1]))/f; v=((b[0]-a[0])*(Q[:,1]-a[1])-(Q[:,0]-a[0])*(b[1]-a[1]))/f
        ja|=(u>=0)&(v>=0)&(u+v<=1)&(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])>Q[:,2]+.05)
    return ja
def aus_den_saelen(P):
    """Dachflächen, die durch einen Saal laufen, in kleinen Stücken herausnehmen. Der Umriss allein reicht nicht: Er geht bis zum höchsten Punkt des Raums, niedrigere Dächer daneben liegen darunter"""
    for poly,z0,z1,W in saele():
        D=P.reshape(-1,3,3); x0,y0,x1,y1=poly.bounds; lo,hi=D.min(1),D.max(1); nah=(lo[:,0]<x1)&(hi[:,0]>x0)&(lo[:,1]<y1)&(hi[:,1]>y0)&(lo[:,2]<z1)&(hi[:,2]>z0)
        if not nah.any(): continue
        N=D[nah].reshape(-1,3); L=np.zeros((len(N),3)); N=teilen(N,L,L[:,:2],L,.8)[0].reshape(-1,3,3); m=N.mean(1); drin=(m[:,2]>z0)&(m[:,2]<z1)&shapely.contains_xy(poly,m[:,0],m[:,1]); drin[drin]=decke_darueber(m[drin],W); weg=drin.sum()
        if weg: P=np.concatenate([D[~nah],N[~drin]]).reshape(-1,3); print('Dächer: aus einem Saal entfernt',weg,'Stücke bei',np.round(poly.centroid.coords[0],0))
    return P
def daecher_schreiben():
    """daecher.bin: 'DACH', Zahl der Kacheln, je Kachel x, y, Zahl der Ecken und Dreiecke, danach die Ecken (Spielkoordinaten, float32) und Nummern (uint16) aller Kacheln"""
    kopf=[]; roh=[]; ne=nd=0
    for k in sorted(DKOL):
        if not im_ausschnitt((k[0]+.5)*K,(k[1]+.5)*K,0) or not DKOL[k]: continue
        P=np.concatenate(DKOL[k]); L=np.zeros((len(P),3)); P,_,_,_=teilen(P,L,L[:,:2],L,7.); P=aus_den_saelen(P+feld(P))
        D=P.reshape(-1,3,3); D=D[np.linalg.norm(np.cross(D[:,1]-D[:,0],D[:,2]-D[:,0]),axis=1)>1e-3]; P=D.reshape(-1,3)
        E,inv=np.unique(np.round(P,2),axis=0,return_inverse=True); I=inv.reshape(-1,3); I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
        if not len(I): continue
        assert len(E)<65536,(k,len(E)); kopf.append((k[0],k[1],len(E),len(I))); I=I[:,::-1]; b=np.stack([E[:,0],E[:,2],-E[:,1]],1).astype('<f4').tobytes()+I.astype('<u2').tobytes(); roh.append(b+b'\0'*(-len(b)%4)); ne+=len(E); nd+=len(I)
    open(f'{OUT}/daecher.bin','wb').write(b'DACH'+struct.pack('<i',len(kopf))+b''.join(struct.pack('<4i',*q) for q in kopf)+b''.join(roh)); print('Dächer fest:',len(kopf),'Kacheln',ne,'Ecken',nd,'Dreiecke',sum(map(len,roh))//1024,'KB')
