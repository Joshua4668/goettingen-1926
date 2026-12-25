# ================= Große begehbare Gebäude: echte Fenster in der Fassade =================
# Wird von bauen.py nach grosstuer.py ausgeführt. Maßgebend sind die Scheiben des fertigen Innenraums (karte/innen/gross/<name>.glb, Stoff "scheibe"):
# Sitzt außen ein gemaltes Fenster davor, wird es gegen Rahmen und klare Scheibe getauscht und die Wand dahinter ausgeschnitten.
# Kirchen bleiben, wie sie sind (Joshua, 25.12.2026). Ihre bunten Gläser heißen glas_a bis glas_d und werden hier gar nicht erst gelesen.
# Die Kollision bleibt in der Öffnung stehen wie bei den kleinen Häusern: Kugeln und Sprünge gehen über skripte/scheiben.gd hindurch.
import struct
# gemaltes Bauteil: (Rahmen, Scheibe, halbe Glasbreite, Glas unten, Glas oben, Bogenansatz) in Einheiten des Bauteils, wie in gen/innenmod.py
FTAUSCH=dict(fenster=('fensterrahmen','scheibe',.455,.04,.96,None),fensterstein=('steinrahmen','scheibe',.455,.04,.96,None),rundfenster=('rundrahmen','rundscheibe',.47,.02,.985,.776))
GF=[]; GFORT=collections.defaultdict(list); GFENSTER={}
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
def grossfenster():
    for n_,o in GROSSORTE.items():
        p=f'{GROSSINNEN}/{n_}.glb'
        if 'fremd' in GROSS[n_] or not os.path.exists(p): continue
        S_=scheiben_lesen(p)
        if not S_: continue
        q0=np.array([o['o'][0],-o['o'][2],o['o'][1]]); a1=np.array([o['e1'][0],-o['e1'][1],0]); a2=np.array([-a1[1],a1[0],0]); ohne=[]; zahl=0
        nah=[(k,t,i,np.asarray(q,float)) for k,v in INS.items() if abs((k[0]+.5)*K-q0[0])<2*K and abs((k[1]+.5)*K-q0[1])<2*K for t in FTAUSCH for i,q in enumerate(v.get(t,()))]; weg=collections.defaultdict(set)
        for s in S_:
            m=q0+a1*s['m'][0]+a2*s['m'][1]+UP*s['m'][2]; r=a1*s['r'][0]+a2*s['r'][1]; f=partner(m,s['b'],s['h'],r,[(t,q) for _,t,_,q in nah])
            if f is None: ohne.append([round(float(v),1) for v in s['m']]); continue
            k,t,i,q=nah[f[0]]
            if i in weg[k,t]: continue   # zwei Innenscheiben hinter einem Fenster
            weg[k,t].add(i); ra,sc=FTAUSCH[t][:2]; INS[k][ra].append(q); INS[k][sc].append(q); GF.append((q[9:12],fenster_kasten(q,t,f[1]+.06))); zahl+=1
            GFORT[k,sc].append((ins_verziehen(sc,np.array([q]))[0][9:12],n_,s['g'],[round(float(v),3) for v in s['m']],round(s['b'],3),round(s['h'],3)))
        for (k,t),l in weg.items(): INS[k][t]=[q for i,q in enumerate(INS[k][t]) if i not in l]
        print('Großfenster',n_,zahl,'von',len(S_),'ohne Fenster außen:',ohne)
def fenster_merken(k,typ,a):
    """Beim Schreiben der Kachel: die endgültige Nummer jeder Scheibe. a: Zeilen, wie sie in die .bin kommen"""
    for ort,n_,g,innen,b,h in GFORT.get((k,typ),()):
        d=np.linalg.norm(a[:,9:12]-ort,axis=1); i=int(d.argmin())
        if d[i]>.02: print('GROSSFENSTER fehlt in der Kachel',n_,k,typ,innen); continue
        GFENSTER.setdefault(n_,[]).append(dict(kachel=f'k_{k[0]}_{k[1]}',art=typ,i=i,gruppe=g,innen=innen,b=b,h=h))
def fenster_schreiben(): json.dump(GFENSTER,open(OUT+'/gross/fenster.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
