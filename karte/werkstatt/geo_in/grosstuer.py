# ================= Große begehbare Gebäude: Türöffnungen in der Fassade und Lagedaten für karte/werkstatt/gross =================
# Wird von bauen.py nach verzug.py ausgeführt. gross.json: je Gebäude die Haupttür (ort, n = Richtung nach außen) und weitere Türen.
# Schneidet je Tür einen Kasten aus Wänden und Kollision. Die gemalte Tür davor bleibt stehen, das Spiel tauscht sie gegen die echte (skripte/grossbau.gd).
GROSS=json.load(open('gross.json',encoding='utf8')); GT=[]; GROSSORTE={}
TMOD=('tuer','bogentuer','portal','reittor','torblatt_rund','torblatt_spitz','torblatt_eckig')
def _z3(p): return [round(float(p[0]),3),round(float(p[2]),3),round(float(-p[1]),3)]
TBLATT=dict(tuer=(1.1,2.13),bogentuer=(1.6,2.42),reittor=(3,3.9),torblatt_spitz=(.8,.5),torblatt_rund=(.8,.56),torblatt_eckig=(.8,.91))   # Flügelmaße der Bauteile, bei Bögen bis zum Bogenansatz: das Bogenfeld darüber bleibt gemalt
def tuer_suchen(p,r=1.):
    """Nächstes gemaltes Türblatt am Punkt: Zeile aus INS mit Typ"""
    l=[(np.hypot(*(np.asarray(q[9:11])-p[:2])),t,np.asarray(q,float)) for k,v in INS.items() if abs((k[0]+.5)*K-p[0])<K and abs((k[1]+.5)*K-p[1])<K for t in TBLATT for q in v.get(t,())]
    l=min(l,key=lambda x:x[0],default=None)
    if l is None or l[0]>r: raise SystemExit(f'Große Gebäude: kein Türblatt bei {p}')
    return l[1],l[2]
def tuer_malen(typ,m,e1,n,b,h,farbe=(.40,.28,.20),stein=(.50,.42,.36)):
    """Gemalte Tür an einer Wand ohne Tür (Kirchen, deren Eingang im Modell fehlt): torblatt_spitz mit Bogen oder tuer. Kirchenfenster darüber rücken hoch oder fallen weg"""
    k=(int(m[0]//K),int(m[1]//K)); B_,H_=TBLATT[typ]; z=lambda q,y,c: np.array([*(e1*b/B_*q),*(-n),0,0,h/H_*q,*(m+n*y),*c],float); oben=h/H_*(1.12 if typ=='torblatt_spitz' else 1.25*H_)+.35
    for v in INS.values():
        neu=[]
        for q in v.get('gotik',()):
            q=np.array(q,float); d=q[9:12]-m
            if abs(d@e1)<b*.75 and abs(d@n)<1.2 and -1<d[2]<oben:   # Bauteil gotik ist 1 hoch, q[8] sein Maßstab
                zo=d[2]+q[8]
                if zo-oben<2: continue
                q[8]=zo-oben; q[11]=m[2]+oben
            neu.append(q)
        if 'gotik' in v: v['gotik']=neu
    INS[k][typ].append(z(1,.02,farbe))
    if typ=='torblatt_spitz': [INS[k]['torbogen_spitz'].append(z(q,y,stein)) for q,y in((1.,.02),(1.1,.10))]
def quader_teilen(m,a1,a2,hb,h):
    """Zierquader und Balken, die quer vor der Türöffnung liegen, in die Stücke daneben und darüber teilen (Kasten: x ±.5, z ±.5)"""
    for v in INS.values():
        for typ in('stein','balken'):
            neu=[]
            for q in v.get(typ,()):
                q=np.asarray(q,float); d=q[9:12]-m
                if abs(d@a2)<1.2 and np.hypot(*d[:2])<16:
                    x,z=q[:3],q[6:9]; lx,lz=np.linalg.norm(x),np.linalg.norm(z); quer=abs(x@a1)>.98*lx and abs(z@UP)>.98*lz; hoch=abs(x@UP)>.98*lx and abs(z@a1)>.98*lz
                    if quer or hoch:
                        la,lh=(lx,lz) if quer else (lz,lx); ca,cz=d@a1,d[2]; a0_,a1_,z0_,z1_=ca-la/2,ca+la/2,cz-lh/2,cz+lh/2
                        if a0_<hb-.05 and a1_>-hb+.05 and z0_<h-.05 and z1_>.05:
                            st=[(a0_,-hb,z0_,z1_),(hb,a1_,z0_,z1_),(max(a0_,-hb),min(a1_,hb),h,z1_)]; stat['Zierquader an Großtür geteilt']+=1
                            for p0,p1,y0,y1 in st:
                                if p1-p0<.04 or y1-y0<.04: continue
                                r=q.copy(); r[:3]*=(p1-p0 if quer else y1-y0)/lx; r[6:9]*=(y1-y0 if quer else p1-p0)/lz; r[9:12]=q[9:12]+a1*((p0+p1)/2-ca)+UP*((y0+y1)/2-cz); neu.append(r)
                            continue
                neu.append(q)
            if typ in v: v[typ]=neu
for n_,g_ in GROSS.items():
    p0=np.array(g_['ort'],float); fremd='fremd' in g_
    if not fremd and not g_.get('gemalt'): t0_,q0=tuer_suchen(p0); p0=q0[9:11]; n2=-q0[3:5]
    else: n2=np.array(g_['n'],float)
    n2=n2/np.hypot(*n2); e2=np.array([-n2[0],-n2[1],0]); e1=np.cross(e2,UP); o_=np.r_[p0,g_['fremd'] if fremd else float(hz_strasse(p0[0]+n2[0]*.6,p0[1]+n2[1]*.6))]
    tl=[]; tueren=[dict(a=0,b=0,**{k:g_[k] for k in('breite','hoehe','z','zabs','tief','vor') if k in g_})]+g_.get('weitere',[])
    for t_ in tueren:
        if g_.get('gemalt'): tuer_malen(g_['gemalt'],o_+e1*t_['a']+e2*t_.get('b',0)+UP*t_['z'],e1,-e2,t_['breite']+.06,t_['hoehe']+.04)
        elif not fremd:
            typ,q=tuer_suchen((o_+e1*t_['a']+e2*t_.get('b',0))[:2]); d_=q[9:12]-o_; t_.update(a=float(d_@e1),b=float(d_@e2),z=float(d_[2]),breite=float(np.hypot(*q[:2]))*TBLATT[typ][0]-.06,hoehe=float(q[8])*TBLATT[typ][1]-.04)
        else: t_['z']=t_['zabs']-o_[2]
    if not fremd: ver=feld(np.r_[p0,o_[2]+2.][None])[0]; ver[2]=0; o_=o_+ver   # die Fassade ist leicht verzogen, das Innere rückt als Ganzes mit
    for t_ in tueren:
        r_=t_.get('dreh',0)*math.pi/180; a1=e1*math.cos(r_)+e2*math.sin(r_); a2=-e1*math.sin(r_)+e2*math.cos(r_); m_=o_+e1*t_['a']+e2*t_.get('b',0)+UP*t_['z']; mod=[]
        if not fremd:
            for k,v in INS.items():
                if abs((k[0]+.5)*K-m_[0])>K or abs((k[1]+.5)*K-m_[1])>K: continue
                for typ in TMOD:
                    for q in v.get(typ,()):
                        d_=np.asarray(q[9:12])-m_
                        if abs(d_@a1)<t_['breite']*.4 and abs(d_@a2)<1. and abs(d_[2])<1.: mod.append([f'k_{k[0]}_{k[1]}',typ,_z3(ins_verziehen(typ,np.array([q]))[0][9:12])])
            GT.append((m_,a1,a2,t_['breite']/2,t_['hoehe'],t_.get('vor',.9),t_.get('tief',.7)))
            quader_teilen(m_,a1,a2,t_['breite']/2,t_['hoehe'])
            if not mod: print('GROSS: keine gemalte Tür gefunden',n_,t_)
        tl.append({k:(round(v,3) if isinstance(v,float) else v) for k,v in dict(a=t_['a'],b=t_.get('b',0),z=t_['z'],breite=t_['breite'],hoehe=t_['hoehe'],module=mod,**({'dreh':t_['dreh']} if t_.get('dreh') else {})).items()})
    so=np.array([-.70,.36,-.72]); GROSSORTE[n_]=dict(name=g_['name'],o=_z3(o_),e1=[round(float(e1[0]),5),round(float(-e1[1]),5)],sonne=[round(float(so@e1),3),round(float(so@e2),3),-.72],tueren=tl)
def tueren_schneiden(P,*rest):
    """Dreiecke (3n,...) ohne die Teile, die in einem Türkasten liegen. rest: Werte je Ecke, werden mitgeteilt"""
    P=np.asarray(P,float).reshape(-1,3,3); R=[np.asarray(r,float).reshape(len(P),3,-1) for r in rest]
    for m_,a1,a2,hb,h_,vor,tief in GT:
        q=P-m_; x=np.stack([q@a1,q@a2,q[...,2]],-1); nah=(x[...,0].min(1)<hb)&(x[...,0].max(1)>-hb)&(x[...,1].min(1)<tief)&(x[...,1].max(1)>-vor)&(x[...,2].min(1)<h_)&(x[...,2].max(1)>-.4)
        if not nah.any(): continue
        neu=[]; V=np.concatenate([P,*R],2)
        for t in V[nah]:
            kn=np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]); unten=.06 if abs(kn[2])>.7*np.linalg.norm(kn) else -.4   # Boden bleibt liegen, von der Wand auch keine Stolperkante
            rest_=[list(t)]
            for a_,g,s in((a1,hb,1),(a1,-hb,-1),(a2,tief,1),(a2,-vor,-1),(UP,h_,1),(UP,unten,-1)):   # draußen vor jeder Ebene behalten, innen weiter teilen
                innen=[]
                for e in rest_:
                    d=[s*((v[:3]-m_)@a_-g) for v in e]; au,in_=[],[]
                    for i in range(len(e)):
                        j=(i+1)%len(e)
                        (au if d[i]>=0 else in_).append(e[i])
                        if (d[i]>=0)!=(d[j]>=0): w=e[i]+(e[j]-e[i])*(d[i]/(d[i]-d[j])); au.append(w); in_.append(w)
                    if len(au)>2: neu+=[np.stack([au[0],au[i],au[i+1]]) for i in range(1,len(au)-1)]
                    if len(in_)>2: innen.append(in_)
                rest_=innen
        V=np.concatenate([V[~nah]]+([np.array(neu)] if neu else [])); fl=np.linalg.norm(np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]),axis=1)>1e-4; V=V[fl]; P=V[...,:3]; j=3; R2=[]
        for r in R: R2.append(V[...,j:j+r.shape[2]]); j+=r.shape[2]
        R=R2; stat['Großtür geschnitten']+=int(nah.sum())
    return [P.reshape(-1,3)]+[r.reshape(-1,r.shape[2]) for r in R]
def innen_laden():
    """Umrisse der fertigen Innenräume (karte/innen/gross/<name>.json) als Prismen aus Dreiecken: [(Punkte 3x2, unten, oben, Art)] in Kartenkoordinaten.
    Art 1: gilt nicht für Fassadenflächen, Art 2: 60 cm schmaler, nur für Fassadenflächen, Art 0: Durchgang an der Tür, gilt für alles. Dazu die Kanten [(Anfang, Richtung, Länge, nach außen)]"""
    from shapely.geometry import Polygon
    L=[]; KA=[]
    for n_,o in GROSSORTE.items():
        p=f'{GROSSINNEN}/{n_}.json'
        if 'fremd' in GROSS[n_] or not os.path.exists(p): continue
        q0=np.array([o['o'][0],-o['o'][2]]); a1=np.array([o['e1'][0],-o['e1'][1]]); a2=np.array([-a1[1],a1[0]]); zo=o['o'][1]
        ein=[dict(ring=[(t['a']+s*(t['breite']/2+.03),b) for s,b in ((-1,0),(1,0),(1,1.8),(-1,1.8))],z0=t['z']-.1,z1=t['z']+t['hoehe']+.2) for t in o['tueren'][:1]]   # Durchgang hinter der Haustür
        welt=lambda w:q0+w[:,:1]*a1+w[:,1:]*a2
        def prismen(poly,z0,z1,art):
            for g_ in getattr(poly,'geoms',[poly]):
                if g_.is_empty: continue
                for d in shapely.constrained_delaunay_triangles(g_).geoms: w=welt(np.array(d.exterior.coords)[:3]); w=w if (w[1]-w[0])[0]*(w[2]-w[0])[1]-(w[1]-w[0])[1]*(w[2]-w[0])[0]>0 else w[::-1]; L.append((w,zo+z0,zo+z1,art))
        for u in ein: prismen(Polygon(u['ring']),u['z0'],u['z1'],0)
        US=json.load(open(p,encoding='utf8'))['umrisse']
        for u in US:
            alle=shapely.unary_union([Polygon(v['ring']).buffer(.15,join_style='mitre') for v in US if v['z0']<u['z1']-.5 and v['z1']>u['z0']+.5]).buffer(-.75,join_style='mitre')   # mehrere Umrisse zusammen, damit Durchgänge dazwischen frei werden
            q=shapely.geometry.polygon.orient(Polygon(u['ring']).buffer(0)); prismen(q,u['z0'],u['z1'],1); prismen(alle.intersection(q),u['z0'],u['z1'],2); w=welt(np.array(q.exterior.coords))
            for a,b in zip(w[:-1],w[1:]): l_=float(np.hypot(*(b-a))); r_=(b-a)/max(l_,1e-9); KA.append((a,r_,l_,np.array([r_[1],-r_[0]])))
    print('Großbau: Prismen',len(L)); return L,KA
def innen_schneiden(P,*rest):
    """Kollision der Stadt (alte Zwischenwände, Böden) aus dem Inneren der großen Gebäude entfernen. Nicht für Sichtbares: die Umrisse reichen stellenweise bis in die Fassade"""
    global GROSSPRISMEN
    if GROSSPRISMEN is None: GROSSPRISMEN=innen_laden()
    P=np.asarray(P,float).reshape(-1,3,3); V=np.concatenate([P,*[np.asarray(r,float).reshape(len(P),3,-1) for r in rest]],2); br=[np.asarray(r).reshape(len(P)*3,-1).shape[1] for r in rest]
    def fassade(X):
        """Senkrechte Flächen, die dicht an einer Kante des Umrisses nach außen schauen: ohne sie liefe man von draußen in die Wand"""
        n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; ja=np.zeros(len(X),bool)
        for a,r_,l_,aus_ in GROSSPRISMEN[1]: t=(X[...,:2]-a)@r_; ja|=(np.abs(n[:,2])<.3)&(n[:,:2]@aus_>.7)&(np.abs((X[...,:2]-a)@aus_).max(1)<.62)&(t.min(1)<l_)&(t.max(1)>0)
        return ja
    for w,z0,z1,art in GROSSPRISMEN[0]:
        X=V[...,:3]; lo,hi=X.min(1),X.max(1); nah=(lo[:,0]<w[:,0].max())&(hi[:,0]>w[:,0].min())&(lo[:,1]<w[:,1].max())&(hi[:,1]>w[:,1].min())&(lo[:,2]<z1)&(hi[:,2]>z0)
        if art and nah.any(): nah[nah]=fassade(X[nah])==(art==2)
        if not nah.any(): continue
        eb=[(np.array([w[(i+1)%3][1]-w[i][1],w[i][0]-w[(i+1)%3][0],0.])/np.hypot(*(w[(i+1)%3]-w[i])),w[i]) for i in range(3)]; eb=[(n,float(n[:2]@q)) for n,q in eb]+[(np.array([0,0,1.]),z1),(np.array([0,0,-1.]),-z0)]; neu=[]
        for t in V[nah]:
            rest_=[list(t)]; aus=[]
            for n,g in eb:
                innen=[]
                for e in rest_:
                    d=[v[:3]@n-g for v in e]; au,in_=[],[]
                    for i in range(len(e)):
                        j=(i+1)%len(e); (au if d[i]>=0 else in_).append(e[i])
                        if (d[i]>=0)!=(d[j]>=0): v=e[i]+(e[j]-e[i])*(d[i]/(d[i]-d[j])); au.append(v); in_.append(v)
                    if len(au)>2: aus.append(au)
                    if len(in_)>2: innen.append(in_)
                rest_=innen
            if not rest_: neu.append(t); continue   # berührt das Innere nicht, ganz lassen
            neu+=[np.stack([au[0],au[i],au[i+1]]) for au in aus for i in range(1,len(au)-1)]; stat['Im Großbau entfernt']+=1
        V=np.concatenate([V[~nah]]+([np.array(neu)] if neu else [])); V=V[np.linalg.norm(np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]),axis=1)>1e-4]
    R=[V[...,:3].reshape(-1,3)]; j=3
    for b in br: R.append(V[...,j:j+b].reshape(-1,b)); j+=b
    return R
GROSSPRISMEN=None; GROSSINNEN=os.environ.get('GROSSINNEN',OUT+'/../innen/gross')
def gross_schreiben(): os.makedirs(OUT+'/gross',exist_ok=True); json.dump(GROSSORTE,open(OUT+'/gross/orte.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print('gross',len(GROSSORTE))
def rand_weiten(grenze,flaechen):
    """Begehbare große Gebäude, die der unsichtbare Kartenrand schneidet (Auditorium, Theater), ganz in den Rand hineinnehmen. flaechen: Grundrisse aller Häuserteile"""
    from shapely.geometry import Polygon
    B=shapely.STRtree(flaechen); neu=[grenze]
    for n_,o in GROSSORTE.items():
        p=shapely.Point(o['o'][0],-o['o'][2]); da={i for i in B.query(p.buffer(6)) if flaechen[i].distance(p)<6 and flaechen[i].area>15}; offen=set(da)
        while offen and len(da)<40:
            q=flaechen[offen.pop()].buffer(.4); mehr={i for i in B.query(q) if flaechen[i].intersects(q)}-da; da|=mehr; offen|=mehr
        h=shapely.union_all([flaechen[i].buffer(.5) for i in da]) if da else None
        if h is not None and not h.within(grenze) and h.intersects(grenze): neu.append(h.buffer(.6)); print('GROSS: Kartenrand um',n_,'gelegt',round(h.area),'m2')
    g=shapely.union_all(neu); g=max(g.geoms,key=lambda x:x.area) if g.geom_type!='Polygon' else g; return Polygon(g.exterior)
