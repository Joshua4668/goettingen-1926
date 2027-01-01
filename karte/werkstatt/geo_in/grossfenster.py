# ================= Große begehbare Gebäude: echte Fenster in der Fassade =================
# Wird von bauen.py nach grosstuer.py ausgeführt. Maßgebend sind die Scheiben des fertigen Innenraums (karte/innen/gross/<name>.glb, Stoff "scheibe"):
# Sitzt außen ein gemaltes Fenster davor, wird es gegen Rahmen und klare Scheibe getauscht und die Wand dahinter ausgeschnitten.
# Kirchen bleiben, wie sie sind (Joshua, 25.12.2026). Ihre bunten Gläser heißen glas_a bis glas_d und werden hier gar nicht erst gelesen.
# Die Kollision bleibt in der Öffnung stehen wie bei den kleinen Häusern: Kugeln und Sprünge gehen über skripte/scheiben.gd hindurch.
import struct
# gemaltes Bauteil: (Rahmen, Scheibe, halbe Glasbreite, Glas unten, Glas oben, Bogenansatz) in Einheiten des Bauteils, wie in gen/innenmod.py
FTAUSCH=dict(fenster=('fensterrahmen','scheibe',.455,.04,.96,None),fensterstein=('steinrahmen','scheibe',.455,.04,.96,None),rundfenster=('rundrahmen','rundscheibe',.47,.02,.985,.776),kreuz=('kreuzrahmen','scheibe',.455,.04,.96,None))
GFHAEUSER=('aula','auditorium','rathaus','mensa','theater','reitstall')   # Kirchen, Paulinerkirche und Synagoge behalten ihre Fenster
GFTEILE={t for q in FTAUSCH.values() for t in q[:2]}; GF=[]; GFORT=collections.defaultdict(list); GFENSTER={}
def scheiben_lesen(pfad,stoff='scheibe'):
    """Scheiben eines Innenraums in Hausmaßen: [dict(m Mitte unten (a,b,z), b Breite, h Höhe, r Richtung in der Wand (a,b), g Raumgruppe)]"""
    r=open(pfad,'rb').read(); n=struct.unpack('<I',r[12:16])[0]; j=json.loads(r[20:20+n]); B=r[28+n:]; aus=[]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]); k={'SCALAR':1,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],k),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',t.itemsize*k),t.itemsize))
    for d in j['nodes']:
        if 'mesh' not in d: continue
        for p in j['meshes'][d['mesh']]['primitives']:
            if 'material' not in p or j['materials'][p['material']]['name']!=stoff: continue
            T=acc(p['attributes']['POSITION'])[acc(p['indices']).ravel()].astype(float); T=np.stack([T[:,0],-T[:,2],T[:,1]],-1).reshape(-1,3,3)
            # Dreiecke mit gemeinsamen Ecken gehören zu einer Scheibe
            ecke={}; gr=list(range(len(T)))
            def wurzel(x):
                while gr[x]!=x: gr[x]=gr[gr[x]]; x=gr[x]
                return x
            for i,t in enumerate(T):
                for v in t:
                    q=tuple(np.round(v*200).astype(int))
                    if q in ecke: gr[wurzel(i)]=wurzel(ecke[q])
                    else: ecke[q]=i
            teile=collections.defaultdict(list); [teile[wurzel(i)].append(i) for i in range(len(T))]
            for l in teile.values():
                P=T[l].reshape(-1,3); c=(P.min(0)+P.max(0))/2; w=P[:,:2]-c[:2]; e=w[np.argmax((w**2).sum(1))]; e=e/max(np.hypot(*e),1e-9); u=w@e
                if np.abs(w@np.array([-e[1],e[0]])).max()>.06: continue   # liegt nicht senkrecht in einer Wand
                b,h=float(np.ptp(u)),float(np.ptp(P[:,2]))
                if b>.4 and h>.6: aus.append(dict(m=np.array([c[0],c[1],P[:,2].min()]),b=b,h=h,r=e,g=d['name'].split('__')[0]))
    return aus
def fenster_kasten(q,typ,tief,vor=.12):
    """Öffnung eines Fensters als Ebenen [(Richtung, Grenze)]: innen liegt, was vor keiner Ebene steht. q: Zeile aus INS"""
    q=np.asarray(q,float); ex,ey,ez,o=q[:3],q[3:6],q[6:9],q[9:12]; b,h=np.linalg.norm(ex),np.linalg.norm(ez); x=ex/b; z=ez/h; y=ey/np.linalg.norm(ey); _,_,hb,zu,zo,bogen=FTAUSCH[typ]; hb*=b
    E=[(y,y@o+tief),(-y,-(y@o)+vor),(-z,-(z@o)-zu*h)]
    if bogen is None: return E+[(x,x@o+hb),(-x,-(x@o)+hb),(z,z@o+zo*h)]
    m=o+z*bogen*h; hz_=(zo-bogen)*h   # Bogen als Vieleck innerhalb der Ellipse, damit außen nichts über den Rahmen hinausgeschnitten wird
    w=np.linspace(0,np.pi,11); P=[(hb*math.cos(a),hz_*math.sin(a)) for a in w]; E+=[(x,x@o+hb),(-x,-(x@o)+hb)]
    for (a0,b0),(a1,b1) in zip(P,P[1:]): n=x*(b1-b0)-z*(a1-a0); n=n/np.linalg.norm(n); p=m+x*a0+z*b0; n=n if n@(m-p)<0 else -n; E.append((n,n@p))
    return E
def kasten_schneiden(V,E):
    """Dreiecke (n,3,k), Ort in den ersten drei Werten, ohne die Teile im Kasten"""
    X=V[...,:3]; nah=np.ones(len(V),bool)
    for n,g in E: nah&=(X@n<g-1e-9).any(1)
    if not nah.any(): return V,0
    neu=[]; zahl=0
    for t in V[nah]:
        rest=[list(t)]; aus=[]
        for n,g in E:
            innen=[]
            for e in rest:
                d=[v[:3]@n-g for v in e]; au,in_=[],[]
                for i in range(len(e)):
                    j=(i+1)%len(e); (au if d[i]>=0 else in_).append(e[i])
                    if (d[i]>=0)!=(d[j]>=0): w=e[i]+(e[j]-e[i])*(d[i]/(d[i]-d[j])); au.append(w); in_.append(w)
                if len(au)>2: aus.append(au)
                if len(in_)>2: innen.append(in_)
            rest=innen
        if not rest: neu.append(t); continue
        zahl+=1; neu+=[np.stack([a[0],a[i],a[i+1]]) for a in aus for i in range(1,len(a)-1)]
    V=np.concatenate([V[~nah]]+([np.array(neu)] if neu else [])); return V[np.linalg.norm(np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]),axis=1)>1e-5],zahl
def fenster_schneiden(P,*rest):
    """Wie tueren_schneiden(), nur für die Fenster und nur für sichtbare Netze"""
    P=np.asarray(P,float).reshape(-1,3,3); br=[np.asarray(r).reshape(len(P)*3,-1).shape[1] for r in rest]; V=np.concatenate([P,*[np.asarray(r,float).reshape(len(P),3,-1) for r in rest]],2); lo,hi=(P.min((0,1)),P.max((0,1))) if len(P) else (np.zeros(3),np.zeros(3))
    for o,E in GF:
        if (o<lo-4).any() or (o>hi+4).any() or not len(V): continue
        V,z=kasten_schneiden(V,E); stat['Großfenster geschnitten']+=z
    R=[V[...,:3].reshape(-1,3)]; j=3
    for b in br: R.append(V[...,j:j+b].reshape(-1,b)); j+=b
    return R
def partner(m,b,h,r,zeilen):
    """Das gemalte Fenster, das vor dieser Innenscheibe sitzt: (Nummer, Abstand der Ebenen) oder None. zeilen: [(typ, Zeile)]"""
    beste=None
    for i,(typ,q) in enumerate(zeilen):
        d=m-q[9:12]; x=q[:3]/np.linalg.norm(q[:3]); y=q[3:6]/np.linalg.norm(q[3:6]); hf=np.linalg.norm(q[6:9])
        if abs(x@r)<.97: continue
        quer,tief=abs(d@x),float(d@y); hoch=min(d[2]+h,hf)-max(d[2],0)
        if quer>.45 or not -.1<tief<1.1 or hoch<.55*min(h,hf): continue
        if beste is None or quer+.3*abs(tief)<beste[2]: beste=(i,tief,quer+.3*abs(tief))
    return beste and beste[:2]
NEU=('mensa',)   # Hier passen außen und innen nicht zusammen: außen neue Fenster vor die Innenscheiben, was sie verdecken, fällt weg
GFLAI=collections.defaultdict(list)
def waende_um(m,weit=3.):
    """Sichtbare Wanddreiecke rund um einen Punkt, schon verzogen"""
    L=[]
    for k in S:
        if abs((k[0]+.5)*K-m[0])>K/2+weit or abs((k[1]+.5)*K-m[1])>K/2+weit: continue
        for mat,v in S[k].items():
            if mat in KEINE_WAND: continue
            X=np.concatenate([np.asarray(q[0],float) for q in v])
            if len(X)%3==0 and len(X): X=X.reshape(-1,3,3); X=X[((X.min(1)<m+weit)&(X.max(1)>m-weit)).all(1)]; len(X) and L.append(netz_verziehen(mat,X.reshape(-1,3),*(np.zeros((len(X)*3,c)) for c in(3,2,3)))[0].reshape(-1,3,3))
    return np.concatenate(L) if L else np.zeros((0,3,3))
def wand_vor(m,n,T):
    """Abstand der nächsten Wand von m in Richtung n, bis 1,1 m, sonst None"""
    if not len(T): return None
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; h=np.cross(n,e2); q=(e1*h).sum(1); ok=np.abs(q)>1e-9; q=np.where(ok,q,1); s=m-T[:,0]; u=(s*h).sum(1)/q; r=np.cross(s,e1); v=(r@n)/q; t=(e2*r).sum(1)/q
    t=t[ok&(u>=0)&(v>=0)&(u+v<=1)&(t>-.02)&(t<1.1)]; return float(t.max()) if len(t) else None
def laibung(k,q,typ,tief,farbe=(.86,.82,.74)):
    """Verkleidet den Spalt zwischen Fassade und Fensternische innen, sonst sieht man schräg ins Leere"""
    ex,ey,ez,o=q[:3],q[3:6],q[6:9],q[9:12]; y=ey/np.linalg.norm(ey); _,_,hb,zu,zo,bg=FTAUSCH[typ]
    R=[(-hb,zu),(hb,zu)]+([(hb,zo),(-hb,zo)] if bg is None else [(hb*math.cos(a),bg+(zo-bg)*math.sin(a)) for a in np.linspace(0,np.pi,11)])
    P=[o+ex*u+ez*z for u,z in R]; mi=np.mean(P,0); lauf=0.
    for a,b in zip(P,P[1:]+P[:1]):
        l=np.linalg.norm(b-a)
        if l<1e-3: continue
        E=[a-y*.004,b-y*.004,b+y*(tief+.05),a+y*(tief+.05)]; n=np.cross(b-a,y); n/=np.linalg.norm(n); n=n if n@(mi-a)>0 else -n; uv=[(lauf,0),(lauf+l,0),(lauf+l,tief),(lauf,tief)]; lauf+=l
        ix=(0,1,2,0,2,3) if np.cross(E[1]-E[0],E[2]-E[0])@n>0 else (0,2,1,0,3,2); GFLAI[k].append((np.array([E[i] for i in ix]),np.tile(n,(6,1)),np.array([uv[i] for i in ix],float),np.tile(farbe,(6,1))))
def fenster_laibungen(k):
    """Die Laibungen einer Kachel als ein Netz (P,N,U,C) oder None. Nach fenster_schneiden() anhängen, sonst schneidet es sie wieder weg"""
    return tuple(np.concatenate(x) for x in zip(*GFLAI[k])) if GFLAI.get(k) else None
def platz_machen(m,r,n,hb,h):
    """Gesimse und Balken, die quer über ein neues Fenster liefen, enden an seinem Rahmen. Schaufenster, Regenrohre und Kleinkram davor fallen weg"""
    for v in INS.values():
        for typ in('auslage','rohr','putzloch','laden','blumen','kellerfenster'):
            if typ in v: v[typ]=[q for q in(np.asarray(w,float) for w in v[typ]) if not(abs((q[9:12]-m)@n)<.8 and abs((q[9:12]-m)@r)<hb+np.linalg.norm(q[:3])/2 and q[11]-m[2]<h and q[11]+np.linalg.norm(q[6:9])>m[2])]
        for typ in('stein','balken'):
            if typ not in v: continue
            neu=[]
            for q in v[typ]:
                q=np.asarray(q,float); d=q[9:12]-m; x,z=q[:3],q[6:9]; lx,lz=np.linalg.norm(x),np.linalg.norm(z); quer=abs(x@r)>.98*lx and abs(z@UP)>.98*lz; hoch=abs(x@UP)>.98*lx and abs(z@r)>.98*lz
                la,lh=(lx,lz) if quer else (lz,lx); ca,cz=d@r,d[2]; a0,a1,z0,z1=ca-la/2,ca+la/2,cz-lh/2,cz+lh/2; u,o=-.1*h/2,1.06*h
                if not(quer or hoch) or abs(d@n)>.8 or a0>hb-.03 or a1<-hb+.03 or z0>o-.03 or z1<u+.03: neu.append(q); continue
                for p0,p1,y0,y1 in((a0,-hb,z0,z1),(hb,a1,z0,z1),(max(a0,-hb),min(a1,hb),o,z1),(max(a0,-hb),min(a1,hb),z0,u)):
                    if p1-p0<.04 or y1-y0<.04: continue
                    e=q.copy(); e[:3]*=(p1-p0 if quer else y1-y0)/lx; e[6:9]*=(y1-y0 if quer else p1-p0)/lz; e[9:12]=q[9:12]+r*((p0+p1)/2-ca)+UP*((y0+y1)/2-cz); neu.append(e)
            v[typ]=neu
def grossfenster():
    for n_,o in GROSSORTE.items():
        p=f'{GROSSINNEN}/{n_}.glb'
        if n_ not in GFHAEUSER or not os.path.exists(p): continue
        S_=scheiben_lesen(p)
        if not S_: continue
        q0=np.array([o['o'][0],-o['o'][2],o['o'][1]]); a1=np.array([o['e1'][0],-o['e1'][1],0]); a2=np.array([-a1[1],a1[0],0]); ohne=[]; zu_=[]; zahl=neu=0
        # Zuordnen und Schneiden nach dem Verzug, in INS stehen die Zeilen davor
        nah=[(k,t,i,np.asarray(q,float),ins_verziehen(t,np.array([q]))[0]) for k,v in INS.items() if abs((k[0]+.5)*K-q0[0])<2*K and abs((k[1]+.5)*K-q0[1])<2*K for t in FTAUSCH for i,q in enumerate(v.get(t,()))]; weg=collections.defaultdict(set); dazu=[]
        def setzen(k,t,q,v,tief,s):
            ra,sc=FTAUSCH[t][:2]; dazu.append((k,ra,q)); dazu.append((k,sc,q)); GFORT[k,sc].append((v[9:12],n_,s['g'],[round(float(w),3) for w in s['m']],round(s['b'],3),round(s['h'],3)))
            if n_!='rathaus': GF.append((v[9:12],fenster_kasten(v,t,max(tief,.12)+.06))); laibung(k,v,t,max(tief,.02))
        for s in S_:
            m=q0+a1*s['m'][0]+a2*s['m'][1]+UP*s['m'][2]; r=a1*s['r'][0]+a2*s['r'][1]; f=partner(m,s['b'],s['h'],r,[(t,v) for _,t,_,_,v in nah])
            if f is not None and hof_flug(m,-nah[f[0]][4][3:6],m[2]): zu_.append([round(float(v),1) for v in s['m']]); continue   # davor liegt ein gefüllter Hof oder gleich der Stadtrand (hoefe.py): bleibt gemalt
            flach=f is not None and f[1]<.03 or f is None and (n_=='theater' or n_=='aula' and s['m'][1]>44.9)   # Hier ragt der Innenraum bis vor die Fassade: Das Fenster rückt davor
            if n_=='rathaus' or n_ in NEU or flach:
                if n_=='rathaus': n,d,t=(-a2 if abs(s['r'][0])>.7 else a1),-.16,'kreuz'   # Fassade aus gen/stadt.py: Die Wand ist dort schon offen, der Rahmen sitzt hinter dem Steinkreuz
                elif flach:
                    if f is not None: t=nah[f[0]][1]; n=-nah[f[0]][4][3:6]; n=n/np.linalg.norm(n)
                    else: t='rundfenster' if n_=='theater' else 'fenster'; n=-a2 if n_=='theater' else a2
                    d=max(0.,(wand_vor(m+UP*s['h']/2-n*.5,n,waende_um(m)) or .5)-.5)+.02
                else:
                    c=m+UP*s['h']/2; W=waende_um(c); l=[(d,n) for n in(np.cross(r,UP),-np.cross(r,UP)) for d in[wand_vor(c,n,W)] if d is not None]
                    if not l: ohne.append([round(float(v),1) for v in s['m']]); continue
                    d,n=min(l,key=lambda x:x[0]); t='rundfenster' if s['h']>3 else 'fensterstein'
                _,_,hb,zu,zo,_=FTAUSCH[t]; b,h=s['b']/(2*hb),s['h']/(zo-zu); x=r if np.cross(r,-n)@UP*DREH(nah)>0 else -r
                v=np.r_[x*b,-n,UP*h,m+n*d-UP*zu*h,((.45,.33,.26) if n_=='rathaus' else (1,1,1))]; k=(int(v[9]//K),int(v[10]//K)); q=v.copy()
                for _ in range(3): q[9:12]+=v[9:12]-ins_verziehen(t,q[None])[0][9:12]   # Zeile vor dem Verzug, die nach ihm hier landet
                for k2,t2,i,_,w in nah:
                    e=w[9:12]-m; hw=np.linalg.norm(w[6:9])
                    if abs(e@n-d)<.6 and abs(e@r)<(s['b']+np.linalg.norm(w[:3]))/2+.12 and -hw-.15<e[2]<s['h']+.15: weg[k2,t2].add(i)
                if n_ in NEU or flach:
                    if t!='rundfenster' or flach: q[12:15]=min(nah,key=lambda w:np.linalg.norm(w[4][9:12]-m)+9*(w[1]!=t))[3][12:15]   # Farbe der Nachbarn
                    if n_ in NEU or f is None and n_=='aula': platz_machen(m+n*d,r,n,s['b']/(2*hb)*.6,s['h'])
                setzen(k,t,q,ins_verziehen(t,q[None])[0],d,s); neu+=1; continue
            if f is None: ohne.append([round(float(v),1) for v in s['m']]); continue
            k,t,i,q,v=nah[f[0]]
            if i in weg[k,t]: continue   # zwei Innenscheiben hinter einem Fenster
            weg[k,t].add(i); setzen(k,t,q,v,f[1],s); zahl+=1
        for (k,t),l in weg.items(): INS[k][t]=[q for i,q in enumerate(INS[k][t]) if i not in l]
        for k,t,q in dazu: INS[k][t].append(q)
        VERZ.clear(); print('Großfenster',n_,zahl,'getauscht',neu,'neu von',len(S_),'ohne Fenster außen:',ohne,'bleibt zu:',zu_)
def DREH(nah):
    """Drehsinn der Fensterzeilen (Breite, nach innen), bei allen gleich"""
    q=nah[0][3]; return 1 if np.cross(q[:3],q[3:6])@UP>0 else -1
def fenster_merken(k,typ,a):
    """Beim Schreiben der Kachel: die endgültige Nummer jeder Scheibe. a: Zeilen, wie sie in die .bin kommen (anlegen() rückt manche noch etwas vor)"""
    for ort,n_,g,innen,b,h in GFORT.get((k,typ),()):
        if not len(a): print('GROSSFENSTER fehlt in der Kachel',n_,k,typ,innen); continue
        d=np.linalg.norm(a[:,9:12]-ort,axis=1); i=int(d.argmin())
        if d[i]>.35: print('GROSSFENSTER fehlt in der Kachel',n_,k,typ,innen); continue
        GFENSTER.setdefault(n_,[]).append(dict(kachel=f'k_{k[0]}_{k[1]}',art=typ,i=i,gruppe=g,innen=innen,b=b,h=h))
    return a
def fenster_schreiben(): json.dump(GFENSTER,open(OUT+'/gross/fenster.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
