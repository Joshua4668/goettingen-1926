# ================= Bürgersteige: Fahrbahn tiefer, Bordsteine, erhöhte Mitte auf großen Plätzen (läuft in bauen.py vor dem Boden) =================
# Gehwege, Häuser, Türen und alles an den Wänden behalten ihre Höhe. Nur die Fahrbahn liegt TIEF tiefer, das Bodennetz wird genau an der Kante geschnitten.
# Enge Gassen (Häuser näher als ENG) bleiben flach. Wo eine Gasse einmündet, läuft die Kante sanft aus.
from scipy.spatial import cKDTree
TIEF=.11; GEH=1.75; ENG=7.4; RINNE=.34; BORD_B=.17      # Meter: Stufe, Gehweg ab Hauswand, Mindestabstand der Häuser, Gosse, Breite der Bordsteine
ZONE=ALT.buffer(-16)                                   # am Wall gibt es keine Bordsteine
HALB=dict(residential=5.5,pedestrian=7.5,living_street=5.5,tertiary=7,secondary=8,primary=9,unclassified=5)
# Plätze: (ganze Fläche, erhöhte Mitte). Alles dazwischen ist Fahrbahn. Weitere freie Plätze findet bord_mitten() selbst.
RING=6.4; MITTE_R=5.; MITTE_AB=260.                    # Fahrbahn rund um die Mitte, Eckenradius, kleinste Fläche in m²
rund=lambda g,r:g.buffer(-r,quad_segs=10).buffer(r,quad_segs=10)
def bord_plaetze(): return [(box(17,-40,85,28),rund(box(29.6,-29.4,71.8,16.2),MITTE_R))]   # Markt: Rathaus, Gänseliesel und Stände
def bord_streifen(st,zu,weg=14.,schritt=1.):
    """Fahrbahnstreifen je Straße: links und rechts bis zur Hauszeile. Lücken zwischen Häusern unter weg m Länge werden überbrückt, dort läuft die Kante gerade weiter."""
    from scipy.ndimage import grey_opening
    shapely.prepare(zu); aus=[]; t_=np.arange(.5,9.6,.25)
    for t,l in st:
        if l.length<2: continue
        s=np.linspace(0,l.length,max(int(l.length/schritt),2)+1); P=shapely.get_coordinates(shapely.line_interpolate_point(l,s)); d=np.gradient(P,axis=0); d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]; w=HALB[t['highway']]; S_=[]
        for v in(1,-1):
            n=np.c_[-d[:,1],d[:,0]]*v; Q=P[:,None]+n[:,None]*t_[None,:,None]; h=shapely.contains_xy(zu,Q[...,0].ravel(),Q[...,1].ravel()).reshape(len(P),-1); e=np.where(h.any(1),t_[h.argmax(1)],99.)
            e=grey_opening(e,size=max(int(weg/schritt),3),mode='nearest'); S_.append(P+n*np.clip(e-GEH+.35,.05,w)[:,None])
        aus+=[g for i in range(len(P)-1) for g in(Polygon([S_[0][i],S_[0][i+1],P[i+1],P[i]]),Polygon([P[i],P[i+1],S_[1][i+1],S_[1][i]])) if g.is_valid and g.area>1e-3]+[LineString(P).buffer(.6)]
    return unary_union(aus)
def bord_treppen(tief=1.35,hoch=.9):
    """Grundrisse breiter Freitreppen (Aula, Kirchen): Steinblöcke am Boden, die weiter als tief m vor die Wand reichen. Der Gehweg führt außen herum."""
    aus=[]
    for v in INS.values():
        if not v.get('stein'): continue
        q=np.array(v['stein']); q=q[np.hypot(q[:,3],q[:,4])>tief]
        for x,y,z,o in zip(q[:,:3],q[:,3:6],q[:,6:9],q[:,9:12]):
            E=np.array([o+x*a-y*b+z*c for a in(-.5,.5) for b in(0,1) for c in(-.5,.5)])
            if E[:,2].min()-float(hz(E[:1,0],E[:1,1])[0])<hoch: aus.append(shapely.MultiPoint(E[:,:2]).convex_hull)
    print('Freitreppen',len(teile(unary_union(aus))),[(round(g.centroid.x),round(g.centroid.y)) for g in teile(unary_union(aus))]); return unary_union(aus)
def bord_flaechen(plaetze):
    """Fahrbahn (tiefer), Straßenlinien, die in die Fahrbahn münden"""
    haus=unary_union([f for f in FP if ZONE.intersects(f)]); r=ENG/2
    zu=haus.buffer(r,quad_segs=6).buffer(-r,quad_segs=6).union(haus)   # Hauszeilen ohne Lücken, enge Gassen gelten als bebaut
    st=[(t,l) for t,l in STR if t['highway'] in HALB and t.get('name') not in stadtwall.NAMEN and ZONE.intersects(l)]
    f=unary_union([bord_streifen(st,zu)]+[l.interpolate(e,normalized=True).buffer(4.) for _,l in st for e in(0,1)]+[p for p,_ in plaetze])
    tr=bord_treppen().buffer(.55,quad_segs=6); f=f.intersection(ZONE).difference(zu.buffer(GEH,quad_segs=6)).difference(tr)
    f=f.buffer(-1.9,quad_segs=6).buffer(4.4,quad_segs=6).buffer(-2.5,quad_segs=6).difference(zu.buffer(GEH-.05,quad_segs=6)).difference(tr.buffer(-.05))   # schmale Zipfel weg, Ecken rund
    f=f.difference(unary_union([i for _,i in plaetze])).simplify(.04); hb=STRtree(FP)
    leer=lambda i:i.area<=25 or(i.area<400 and not any(FP[j].intersects(i) for j in hb.query(i)))   # Löcher ohne Haus zu, sonst stünde mitten auf der Kreuzung eine Insel
    ml=unary_union([i for _,i in plaetze]); f=unary_union([Polygon(q.exterior,[i for i in q.interiors if not leer(Polygon(i)) or Polygon(i).intersects(ml)]) for q in teile(f) if q.area>90])
    return f,unary_union([l for _,l in st])
def bord_mitten(f):
    """Wo ringsum mindestens RING m Fahrbahn frei bleiben, bekommt der Platz eine erhöhte Mitte"""
    return [q for g in teile(f.buffer(-RING,quad_segs=8)) for q in teile(rund(g.simplify(1.6),MITTE_R)) if q.area>MITTE_AB]   # simplify: gerade Seiten, auch wenn gegenüber ein Haus vorspringt
PLAETZE=bord_plaetze(); FAHR,_mitte=bord_flaechen(PLAETZE); _neu=bord_mitten(FAHR); FAHR=FAHR.difference(unary_union(_neu)).simplify(.03) if _neu else FAHR; INSEL=unary_union([i for _,i in PLAETZE]+_neu)
GEHW=FAHR.buffer(GEH+.9,quad_segs=4).difference(FAHR); FAHRINNEN=FAHR.buffer(-RINNE,quad_segs=4); KANTE=FAHR.boundary; print('Erhöhte Mitte',[(round(q.centroid.x),round(q.centroid.y),round(q.area)) for q in teile(INSEL)])
for g_ in(FAHR,GEHW,FAHRINNEN,INSEL): shapely.prepare(g_)
_muend=shapely.get_coordinates(KANTE.intersection(_mitte.difference(INSEL.buffer(1.)))); _muend=cKDTree(_muend if len(_muend) else [[1e6,1e6]]); _zrand=ZONE.boundary; shapely.prepare(_zrand)
_sanft=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def stufe(x,y):
    """So viel liegt die Fahrbahn hier tiefer: an Einmündungen und am Altstadtrand läuft die Stufe aus. Gilt nur innerhalb von FAHR."""
    x=np.asarray(x,float); q=np.c_[x.ravel(),np.asarray(y,float).ravel()]; return (TIEF*_sanft((_muend.query(q)[0]-1.7)/2.6)*_sanft((shapely.distance(_zrand,shapely.points(q))-.5)/6)).reshape(x.shape)
hz_gelaende=hz
def hz_strasse(x,y):
    """Bodenhöhe samt tiefer Fahrbahn, für alles, was nach dem Boden auf die Straße kommt"""
    h=np.array(hz_gelaende(x,y),float); x=np.asarray(x,float); y=np.asarray(y,float); d=shapely.contains_xy(FAHR,x,y);
    if d.any(): h[d]-=stufe(x[d],y[d])
    return h
def netz_z(x,y):
    """Höhe des Bodennetzes ohne Stufe: 2-m-Raster wie in bauen.py, gleiche Diagonale"""
    u=(np.asarray(x)-X[0])/2; v=(np.asarray(y)-Y[0])/2; i=np.clip(np.floor(u).astype(int),0,len(X)-2); j=np.clip(np.floor(v).astype(int),0,len(Y)-2); u=u-i; v=v-j; a,b,c,d=ZZ[i,j],ZZ[i+1,j],ZZ[i+1,j+1],ZZ[i,j+1]; return np.where(u>=v,a+u*(b-a)+v*(c-b),a+v*(d-a)+u*(c-d))
def boden_schneiden(P,N_,U_,C_,I):
    """Zerlegt das Bodennetz einer Kachel an den Kanten. Liefert Punkte, Normalen, UV, Farben und Dreiecke oder None, wenn hier keine Fahrbahn liegt."""
    D=I.reshape(-1,3); T_=P[D]; pol=shapely.polygons(T_[:,:,:2]); nah_=box(*T_[:,:,:2].reshape(-1,2).min(0),*T_[:,:,:2].reshape(-1,2).max(0))
    if not FAHR.intersects(nah_) and not GEHW.intersects(nah_): return None
    A_=np.concatenate([P,N_,U_,C_],1)[D]                               # je Dreieck drei Ecken mit allen Merkmalen
    fahr=FAHRINNEN.intersection(nah_.buffer(1)); rin=FAHR.difference(FAHRINNEN).intersection(nah_.buffer(1)); geh=GEHW.intersection(nah_.buffer(1)); ins_=INSEL.intersection(nah_.buffer(1)); alles_=unary_union([FAHR,GEHW]).intersection(nah_.buffer(1))
    aus=[]
    def merkmale(E,art):
        """E: Ecken (n,11). Setzt Höhe und Farbkanäle je nach Lage"""
        if art in('fahr','rinne'): E[:,2]-=stufe(E[:,0],E[:,1]); E[:,8]=0; E[:,9]=.395 if art=='rinne' else 0
        if art=='geh': E[:,8]=0; E[:,9]=1; E[:,6]=np.maximum(E[:,6],0)   # kein Kies auf dem Gehweg
        return E
    offen=np.ones(len(D),bool); schnitt=[]
    for art,g in(('fahr',fahr),('rinne',rin),('geh',geh)):
        if g.is_empty: continue
        shapely.prepare(g); ganz=offen&shapely.covers(g,pol); offen&=~ganz
        if ganz.any(): aus.append(merkmale(A_[ganz].reshape(-1,11).copy(),art))
        schnitt.append((art,g))
    beruehrt=offen&(shapely.intersects(alles_,pol) if not alles_.is_empty else False); rest=offen&~beruehrt; aus.append(A_[rest].reshape(-1,11).copy())
    for k_ in np.where(beruehrt)[0]:
        a=A_[k_]; M=np.linalg.inv(np.c_[a[:,:2],np.ones(3)]); q=pol[k_]
        for art,g in schnitt+[('rest',alles_)]:
            for s_ in teile(q.difference(g) if art=='rest' else q.intersection(g)):
                if s_.area<2e-5: continue
                v,ix=ear(s_); E=(np.c_[v,np.ones(len(v))]@M)@a; E[:,:2]=v; E=merkmale(E,art)[ix]; f=(E[:,1,0]-E[:,0,0])*(E[:,2,1]-E[:,0,1])-(E[:,1,1]-E[:,0,1])*(E[:,2,0]-E[:,0,0]); E[f<0]=E[f<0][:,::-1]; aus.append(E[abs(f)>1e-7].reshape(-1,11))
    E=np.concatenate(aus); _,f,inv=np.unique(np.round(E,4),axis=0,return_index=True,return_inverse=True); E=E[f]; return E[:,:3],E[:,3:6],E[:,6:8],E[:,8:11],inv.ravel()
def boden_saum(P,I):
    """Randkanten des Netzes an der Kachelgrenze: 6 cm breiter Streifen nach außen, deckt haarfeine Ritzen zur Nachbarkachel"""
    (x0,y0),(x1,y1)=P[:,:2].min(0),P[:,:2].max(0); D=I.reshape(-1,3); e=np.concatenate([D[:,[0,1]],D[:,[1,2]],D[:,[2,0]]]); a,b=P[e[:,0]],P[e[:,1]]; aus=[]
    for ax,w,d in((1,y0,(0,-.06)),(0,x1,(.06,0)),(1,y1,(0,.06)),(0,x0,(-.06,0))): aus+=[(p,q,d) for p,q in e[(abs(a[:,ax]-w)<1e-4)&(abs(b[:,ax]-w)<1e-4)]]
    return aus
def bordsteine():
    """Bordsteine von 0,7 bis 1,2 m entlang jeder Kante, dazu eine unsichtbare Schräge, damit niemand an der Stufe hängen bleibt"""
    n=0
    for k_ in sorted({kach(*c) for c in shapely.get_coordinates(KANTE.segmentize(20.))}):
        feld=box(k_[0]*K,k_[1]*K,(k_[0]+1)*K,(k_[1]+1)*K); q=shapely.line_merge(KANTE.intersection(feld))
        for l in sorted((g for g in getattr(q,'geoms',[q]) if g.geom_type=='LineString' and g.length>.05),key=lambda g:tuple(np.round(g.bounds,2))):
            r_=rng('bord%.0f,%.0f'%l.coords[0]); s=[0.]
            while s[-1]<l.length-1e-6:                             # Länge der Steine: in Kurven kürzer, damit sie der Kante folgen
                w=float(r_.uniform(.72,1.2)); ort=lambda q:np.array(l.interpolate(min(q,l.length)).coords[0]); p_=ort(s[-1])
                while w>.3 and l.distance(Point((p_+ort(s[-1]+w))/2))>.02: w*=.7
                s.append(l.length if l.length-s[-1]-w<.3 else s[-1]+w)
            Q=np.array([l.interpolate(x).coords[0] for x in s]); z=netz_z(Q[:,0],Q[:,1]); d=Q[1:]-Q[:-1]; L=np.hypot(*d.T); ok=L>.04; m=(Q[1:]+Q[:-1])/2; nn=np.c_[d[:,1],-d[:,0]]/np.maximum(L,1e-6)[:,None]
            nn[~shapely.contains_xy(FAHR,*(m+nn*.06).T)]*=-1      # zeigt zur Fahrbahn
            t=stufe(Q[:,0],Q[:,1])
            for i in np.where(ok)[0]:
                e=np.array([*(d[i]/L[i]),(z[i+1]-z[i])/L[i]]); nr=np.array([*nn[i],0.]); hell=float(r_.uniform(.86,1.10)); heb=float(r_.uniform(.004,.018)); vor_=float(r_.uniform(-.012,.012)); x=e*(L[i]-.012)*(1 if np.cross(-nr,e)[2]<0 else -1)
                ins(k_,'stein',x,-nr*BORD_B,UP*.34,np.array([*(m[i]-nn[i]*(BORD_B-vor_)),(z[i]+z[i+1])/2+heb-.17]),np.array([.86,.84,.83])*hell); n+=1
                a,b=np.array([*Q[i],z[i]]),np.array([*Q[i+1],z[i+1]]); a2,b2=a+nr*.26-UP*t[i],b+nr*.26-UP*t[i+1]; f=np.array([a,b,b2,a,b2,a2]); KOL[k_].append(f if np.cross(b-a,b2-a)[2]>0 else f[::-1])
    return n
