# ================= Freiraum: nichts Fremdes steht in den Zimmern begehbarer Häuser =================
# Die Umrisse der Altstadt überlappen sich: Nachbarwände, Traufen, Balken und Regenrinnen ragen ein Stück ins Haus nebenan. Solange die Häuser
# zu waren, sah man das nicht. In den Zimmern steht dann eine zweite Wand oder ein Dach. Hier wird alles aus den Zimmern geschnitten, was nicht
# zum Innenraum gehört: Wände und Dächer genau an der Zimmerwand, Balken, Steine und Rinnen in der Mauer, Fenster und Kleinkram ganz.
# Außen ändert sich nichts, denn geschnitten wird nur hinter der eigenen Hauswand und unter der eigenen Dachhaut. Läuft vor dem Verzug.
# Danach bekommen Fenster dicht vor einer fremden Wand Innenläden (_verdeckt). Prüfen: bash werkzeuge/waende.sh
IN_WAND=.07; UNTER_DACH=.10   # so weit wird in die 24 cm dicke Mauer hinein geschnitten, und so weit unter der Dachhaut hört es auf
LANG=('balken','stein','schnitz','rinne','first')   # werden gekürzt, alles andere fällt ganz weg
ECHT_BLEIBT=('scheibe','schauscheibe','rundscheibe','tuerblatt','fensterrahmen','steinrahmen','auslagerahmen','tuerrahmen','rundrahmen','kreuzrahmen')   # Nummern stehen schon in H.scheiben und H.tueren
def _modulmasse():
    b=open(os.environ.get('BAUTEILE','../gen/stadt_module.glb'),'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); aus={}
    for k in j['nodes']:
        for q in j['meshes'][k['mesh']]['primitives'] if 'mesh' in k else ():
            a=j['accessors'][q['attributes']['POSITION']]; t=k['name'].rsplit('_',1)[0]; m=aus.get(t); aus[t]=(np.array(a['min']),np.array(a['max'])) if m is None else (np.minimum(m[0],a['min']),np.maximum(m[1],a['max']))
    return aus
MASSE=_modulmasse()
class Freiraum:
    """Luftraum eines Hauses in Hauskoordinaten: je Geschoss ein Grundriss von z0 bis z1, im Dachboden begrenzt von der Dachfläche genau darüber"""
    def __init__(s,H):   # windschiefe Dächer: unter dem tiefsten Eckpunkt bleiben, sonst fehlt außen ein Stück Dach
        s.H=H; s.zonen=[]; s.dach=[(n,min(H.l(x)@n for x in r[0])-UNTER_DACH,Polygon([H.l(x)[:2] for x in r[0]]).buffer(0)) for q,n,r in H.dachfl if n[2]>.05]; oben=H.oben
        for i in range(oben+1):
            G=unary_union([R['Q'] for R in H.raeume if R['i']==i]).buffer(.15,join_style=2).buffer(IN_WAND-.15,join_style=2).intersection(H.innen.buffer(IN_WAND,join_style=2))
            z1=[R['z1'] for R in H.raeume if R['i']==i]; s.zonen.append((G,H.zf[i]-(.28 if i else .01),H.zf[i+1]-.28 if i<oben else 99. if z1[0] is None else max(z1)+.03,z1[0] is None))
        s.alles=unary_union([z[0] for z in s.zonen]); s.z0=s.zonen[0][1]; s.z1=s.zonen[-1][2]
    def lokal(s,P): P=np.asarray(P,float)-s.H.o; return np.c_[P@s.H.e1,P@s.H.e2,P[:,2]]
    def drin(s,p,g=0.):
        """Liegen die Punkte im Luftraum? g: um so viel größer, am Dach höchstens 6 cm"""
        p=np.asarray(p,float).reshape(-1,3); d=np.zeros(len(p),bool)
        for G,a,b,dach in s.zonen:
            q=(p[:,2]>a-g)&(p[:,2]<b+g)&shapely.contains_xy(G.buffer(g,join_style=2) if g else G,p[:,0],p[:,1])
            if dach and q.any():
                unter=np.zeros(len(p),bool)
                for n,e,Q in s.dach: h=shapely.contains_xy(Q,p[:,0],p[:,1]); u=p@n<e+min(g,.06); unter|=h&u; q&=~(h&~u)
                q&=unter
            d|=q
        return d
    def rest(s,D):
        """Was von einem Dreieck (3x3, Hauskoordinaten) übrig bleibt: None wenn es gar nicht hineinragt, sonst neue Dreiecke als Anteile der drei Ecken"""
        n=np.cross(D[1]-D[0],D[2]-D[0]); l=np.linalg.norm(n)
        if l<1e-7: return None
        n/=l; flach=abs(n[2])>.02
        if flach: u,v,o=np.array([1.,0,0]),np.array([0,1.,0]),np.zeros(3)   # Grundriss
        else: u=np.array([-n[1],n[0],0]); u/=np.linalg.norm(u); v=np.array([0,0,1.]); o=np.array([*D[0][:2],0])   # senkrechte Fläche: Länge und Höhe
        E=np.c_[(D-o)@u,(D-o)@v]; T=Polygon(E)
        if T.area<1e-6: return None
        weg=[]; m_=E.mean(0)
        def grund(G):
            """Grundriss in den Koordinaten der Fläche"""
            if flach: return G
            x0,x1=E[:,0].min()-.01,E[:,0].max()+.01; l_=G.intersection(LineString([(o+u*x0)[:2],(o+u*x1)[:2]])); st_=[sorted(((np.array([*c,0])-o)@u) for c in q.coords) for q in getattr(l_,'geoms',[l_]) if q.geom_type=='LineString' and not q.is_empty]
            return unary_union([box(q[0],-99,q[-1],999) for q in st_])
        def halb(Z,m,e):
            """Teil von Z, in dem p@m < e gilt"""
            if Z.is_empty: return Z
            if flach: k=np.array([m[0]-m[2]*n[0]/n[2],m[1]-m[2]*n[1]/n[2]]); c=e-m[2]*(D[0]@n)/n[2]   # z als Funktion von x und y auf der Ebene des Dreiecks
            else: k=np.array([m@u,m[2]]); c=e-m@o
            l2=np.hypot(*k)
            if l2<1e-9: return Z if c>0 else Polygon()
            k=k/l2; c=c/l2; f=m_-k*(k@m_-c); t=np.array([-k[1],k[0]]); R=150.+2*abs(k@m_-c); return Z.intersection(Polygon([f+t*R,f-t*R,f-t*R-k*R,f+t*R-k*R]))
        for G,a,b,dach in s.zonen:
            if D[:,2].max()<a or D[:,2].min()>b: continue
            Z=halb(halb(grund(G).intersection(T.buffer(.01)),np.array([0,0,-1.]),-a),np.array([0,0,1.]),b)
            if Z.is_empty: continue
            if dach:
                drunter,drueber=[],[]
                for m,e,Q in s.dach:
                    q=Z.intersection(grund(Q))
                    if not q.is_empty: drunter.append(halb(q,m,e)); drueber.append(halb(q,-m,-e))
                if not drunter: continue
                Z=unary_union(drunter).difference(unary_union(drueber))
            if not Z.is_empty: weg.append(Z)
        if not weg: return None
        W=unary_union(weg); w=T.intersection(W).area
        if w<2e-4: return None
        aus=[]; A=np.linalg.inv(np.c_[E,np.ones(3)])
        for q in teile(T.difference(W)):
            if q.area<4e-4: continue
            v_,ix=ear(q); B=np.c_[v_,np.ones(len(v_))]@A
            for t in ix:
                e=v_[t]; f_=(e[1,0]-e[0,0])*(e[2,1]-e[0,1])-(e[1,1]-e[0,1])*(e[2,0]-e[0,0]); g_=(E[1,0]-E[0,0])*(E[2,1]-E[0,1])-(E[1,1]-E[0,1])*(E[2,0]-E[0,0])
                if abs(f_)>1e-6: aus.append(B[t] if f_*g_>0 else B[t[::-1]])
        return aus,w
RAUS=collections.Counter(); ROHR=collections.Counter()
def _netze(F,ks):
    """Dreiecke der Stadt aus dem Luftraum schneiden, sichtbare und Kollision"""
    x0,y0,x1,y1=F.alles.bounds
    for k in ks:
        for mat in [m for m in S[k] if m!='_boden'] if k in S else []:
            L=S[k][mat]
            for i,(P,N,U,C) in enumerate(L):
                if len(P)%3: continue
                p=F.lokal(P)
                if p[:,0].max()<x0 or p[:,0].min()>x1 or p[:,1].max()<y0 or p[:,1].min()>y1 or p[:,2].max()<F.z0: continue
                neu=_schneiden_(F,p); 
                if neu is None: continue
                bleibt,stk,w=neu; RAUS[mat]+=w; L[i]=tuple(np.concatenate([np.asarray(A)[bleibt]]+[b@np.asarray(A)[3*j:3*j+3] for j,b in stk]) for A in(P,N,U,C))
            S[k][mat]=[q for q in L if len(q[0])]
        for KO,i,Q in [(D,i,Q) for D in(KOL,DKOL) for i,Q in enumerate(D.get(k,[]))]:   # DKOL: feste Dächer, siehe dachfest.py
            Q=np.asarray(Q,float).reshape(-1,3); p=F.lokal(Q)
            if p[:,0].max()<x0 or p[:,0].min()>x1 or p[:,1].max()<y0 or p[:,1].min()>y1 or p[:,2].max()<F.z0: continue
            neu=_schneiden_(F,p)
            if neu is None: continue
            bleibt,stk,w=neu; RAUS['kollision' if KO is KOL else 'Dachkollision']+=w; KO[k][i]=np.concatenate([Q[bleibt]]+[b@Q[3*j:3*j+3] for j,b in stk])
        for KO in(KOL,DKOL):
            if k in KO: KO[k]=[q for q in KO[k] if len(q)]
def _schneiden_(F,p):
    D=p.reshape(-1,3,3); a,b=D.min(1),D.max(1); x0,y0,x1,y1=F.alles.bounds; c=np.flatnonzero((a[:,0]<x1)&(b[:,0]>x0)&(a[:,1]<y1)&(b[:,1]>y0)&(b[:,2]>F.z0)&(a[:,2]<F.z1)); bleibt=np.ones(len(p),bool); stk=[]; w=0.
    for j in c:
        r=F.rest(D[j])
        if r is not None: bleibt[3*j:3*j+3]=False; stk+=[(j,q) for q in r[0]]; w+=r[1]
    return (bleibt,stk,w) if w else None
def _ecken(typ,a,anteile):
    """Punkte im Quader des Bauteils: anteile je 0..1 in Breite, Höhe, Tiefe"""
    lo,hi=MASSE[typ]; q=lo+(hi-lo)*np.asarray(anteile,float); return a[9:12]+q[:,:1]*a[0:3]+q[:,1:2]*a[6:9]-q[:,2:]*a[3:6]
ACHT=[(x,y,z) for x in(0,1) for y in(0,1) for z in(0,1)]
def _stueck(F,typ,a):
    """Balken, Stein oder Rinne entlang der längsten Seite teilen. Rückgabe: None wenn nichts zu tun ist, sonst die Reste"""
    lo,hi=MASSE[typ]; lang=np.array([np.linalg.norm(a[0:3]),np.linalg.norm(a[6:9]),np.linalg.norm(a[3:6])])*(hi-lo); ax=int(lang.argmax()); L=lang[ax]; n=max(2,int(math.ceil(L/.03))+1)
    t=np.linspace(0,1,n); d=np.zeros(n,bool); quer=[i for i in range(3) if i!=ax]
    q=np.full((n,3),.5); q[:,ax]=t; nah=F.drin(F.lokal(_ecken(typ,a,q)),.10) if typ=='balken' else d   # Achse noch in der inneren Mauerhälfte: kein eigenes Fachwerk, das sitzt außen
    for x in(-.1,.5,1.1):   # etwas breiter als das Bauteil, der Verzug macht Balken dicker
        for y in(-.1,.5,1.1): q=np.zeros((n,3)); q[:,ax]=t; q[:,quer[0]]=x; q[:,quer[1]]=y; p=F.lokal(_ecken(typ,a,q)); d|=F.drin(p,.01); d|=nah&F.drin(p,.05) if nah.any() else False
    if not d.any(): return None
    aus=[]; i=0
    while i<n:
        if d[i]: i+=1; continue
        j=i
        while j+1<n and not d[j+1]: j+=1
        u,v=t[i],t[j]
        if (v-u)*L>.10:
            b=a.copy(); s_=[slice(0,3),slice(6,9),slice(3,6)][ax]; e=a[s_]; lo_,hi_=lo[ax],hi[ax]; f=v-u   # neuer Ursprung, sodass der Quader genau von u bis v reicht
            b[s_]=e*f; b[9:12]=a[9:12]+e*(lo_+(hi_-lo_)*u-lo_*f)*(-1 if ax==2 else 1); aus.append(b)
        i=j+1
    return aus
def _dachteile(F,ks):
    """Zwerchhaus, Gaube und Schornstein, die ohne Dachboden durch die Zimmerdecke hängen oder zu einem Nachbarn gehören, der erst nach innen() gebaut wurde: Auch die schneidet innen.gd unter der Dachhaut ab"""
    H=F.H
    for k in ks:
        for typ in('gaube','zwerch','schornstein'):
            for a in INS[k].get(typ,()) if k in INS else ():
                p=H.l(a[9:12])
                if any(np.abs(a[9:12]-d[1]).max()<.01 for d in H.dach) or not H.fp.buffer(.6).contains(Point(p[:2])) or not F.drin(F.lokal(_ecken(typ,a,[(x,y,z) for x in(0,.25,.5,.75,1) for y in(0,.1,.25,.5) for z in(0,.25,.5,.75,1)]))).any(): continue
                k_=[((p-q)@n,n) for q,n,r in H.dachfl if n[2]>.05 and Polygon([H.l(x)[:2] for x in r[0]]).buffer(.7).contains(Point(p[:2]))]
                if k_: s_,n=min(k_,key=lambda q:q[0]); H.dach.append((typ,a[9:12].copy(),H.v(n)[0],s_)); ROHR['gekürzt '+typ]+=1
def _bauteile(F,ks):
    for k in ks:
        for typ in list(INS[k]) if k in INS else ():
            if typ in ECHT_BLEIBT or typ not in MASSE or not len(INS[k][typ]): continue
            A=np.array(INS[k][typ]); r=np.linalg.norm(A[:,0:3],axis=1)*5+np.linalg.norm(A[:,3:6],axis=1)*5+np.linalg.norm(A[:,6:9],axis=1)*5; p=F.lokal(A[:,9:12]); x0,y0,x1,y1=F.alles.bounds; r=np.minimum(r,12.); c=(p[:,0]>x0-r)&(p[:,0]<x1+r)&(p[:,1]>y0-r)&(p[:,1]<y1+r)&(p[:,2]>F.z0-r)
            if not c.any(): continue
            neu=[]; was=False
            for i,a in enumerate(INS[k][typ]):
                if not c[i]: neu.append(a); continue
                if typ in LANG:
                    q=_stueck(F,typ,np.asarray(a,float)); neu+=[a] if q is None else q
                    if q is not None: was=True; ROHR[typ]+=1
                    continue
                e=F.lokal(_ecken(typ,a,ACHT)); dach=typ in('gaube','zwerch','schornstein')
                if F.drin(e,.15).all() or not dach and F.drin(e.mean(0))[0]:
                    was=True; ROHR[typ]+=1
                    if dach: F.H.dach=[d for d in F.H.dach if np.abs(d[1]-a[9:12]).max()>.01]
                    continue
                neu.append(a)
            if was: INS[k][typ][:]=neu
def _verdeckt(F,ks):
    """Fenster, vor denen auf weniger als einem Meter die Wand oder das Dach eines Nachbarn steht, bekommen geschlossene Innenläden und gehen nicht kaputt.
    Gemessen an 25 Blicken durch die Scheibe auf die fertigen Flächen, 13 müssen treffen, genau wie in tests/waende.gd."""
    H=F.H; x0,y0,x1,y1=H.fp.bounds; nah=[]
    for k in ks:
        for P in [np.asarray(q[0],float) for m,L in (S[k].items() if k in S else ()) if m not in KEINE_WAND for q in L if len(q[0])%3==0]+[(c[:,None,None,9:12]+np.einsum('nd,mc->nmcd',c[:,0:3],_quader(*MASSE[t])[:,:,0])+np.einsum('nd,mc->nmcd',c[:,6:9],_quader(*MASSE[t])[:,:,1])-np.einsum('nd,mc->nmcd',c[:,3:6],_quader(*MASSE[t])[:,:,2])).reshape(-1,3) for t in('gaube','zwerch') if k in INS and INS[k].get(t) for c in[np.array(INS[k][t],float)[:,:12]]]:
            D=P.reshape(-1,3,3); p=F.lokal(P).reshape(-1,3,3); a,b=p.min(1),p.max(1); w=(a[:,0]<x1+1.5)&(b[:,0]>x0-1.5)&(a[:,1]<y1+1.5)&(b[:,1]>y0-1.5); nah.append(D[w])
    D=np.concatenate(nah); a,b=D.min(1),D.max(1); bleibt=[]; klar=[]
    for (k,t,i),(o,K,R,q) in zip(H.scheiben,H.klar):
        c=np.asarray(INS[k][t][i],float); r=-c[3:6]/np.linalg.norm(c[3:6]); m=c[9:12]+c[6:9]/2; w=np.all((a<m+2.5)&(b>m-2.5),axis=1); T=D[w]; zu=np.zeros(25,bool)
        if len(T):
            p=np.array([c[9:12]+c[0:3]*u*.9+c[6:9]*(.5+v*.92) for u in(-.44,-.22,0,.22,.44) for v in(-.44,-.22,0,.22,.44)])+r*.04; e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; n=np.cross(e1,e2); h=np.cross(r,e2); det=np.einsum('ij,ij->i',e1,h); gut=(np.abs(det)>1e-9)&(n@r<0)
            for j in range(25):
                s_=p[j]-T[:,0]; u=np.einsum('ij,ij->i',s_,h)/np.where(gut,det,1); q_=np.cross(s_,e1); v=q_@r/np.where(gut,det,1); w_=np.einsum('ij,ij->i',e2,q_)/np.where(gut,det,1); zu[j]=(gut&(u>=0)&(v>=0)&(u+v<=1)&(w_>0)&(w_<1.)).any()
        if zu.sum()>=13: innenlaeden(H,o,K,q,R['nr']); R['blick']=[x for x in R['blick'] if x[1] is not o]; ROHR['Fenster mit Innenläden']+=1; print('Innenläden',H.T['nr'],np.round(m,1).tolist(),int(zu.sum()))
        else: bleibt.append((k,t,i)); klar.append((o,K,R,q))
    H.scheiben,H.klar=bleibt,klar
GEMALT=('fenster','fensterstein','rundfenster','gotik','auslage','tuer','portal')   # geschlossene Öffnungen: gemalte Scheibe mit Rahmen
def _doppelfenster(H,ks):
    """Manche Fronten haben zwei Schichten mit je einem Fenster. Hinter oder auf einer klaren Scheibe stört das gemalte: Man sieht von innen seine Rückseite, von außen nichts davon"""
    for k,t,i in H.scheiben:
        a=np.asarray(INS[k][t][i],float); b,h=np.linalg.norm(a[0:3]),np.linalg.norm(a[6:9]); d=a[0:3]/b; aus=-a[3:6]/np.linalg.norm(a[3:6])
        for k2 in ks:
            for t2 in GEMALT:
                if k2 not in INS or not INS[k2].get(t2): continue
                lo,hi=MASSE[t2]; C=np.array(INS[k2][t2],float)[:,:12]; e=C[:,9:12]-a[9:12]; l=np.linalg.norm(C[:,0:3],axis=1); z=np.linalg.norm(C[:,6:9],axis=1); q=e@d; vor=e@aus
                ue=np.minimum(q+hi[0]*l,b/2)-np.maximum(q+lo[0]*l,-b/2); ho=np.minimum(e[:,2]+hi[1]*z,h)-np.maximum(e[:,2],0); weg=(vor>-.75)&(vor<.03)&(-(C[:,3:6]@aus)/np.linalg.norm(C[:,3:6],axis=1)>.9)&(ue>.1)&(ho>.15)
                if weg.any(): INS[k2][t2][:]=[x for x,w in zip(INS[k2][t2],weg) if not w]; ROHR['doppelt '+t2]+=int(weg.sum())
def freiraeumen():
    t_=time.time(); alle=[]
    for H in INNENRAUM:
        F=Freiraum(H); k0=kach(*H.T['fp'].centroid.coords[0]); ks=[(k0[0]+i,k0[1]+j) for i in(-1,0,1) for j in(-1,0,1)]
        _dachteile(F,ks)
        v=dict(RAUS),dict(ROHR); _netze(F,ks); _bauteile(F,ks); _doppelfenster(H,ks); alle.append((F,ks)); d=[f'{m} {w-v[0].get(m,0):.1f} m²' for m,w in RAUS.items() if w-v[0].get(m,0)>.05]+[f'{w-v[1].get(t,0)} {t}' for t,w in ROHR.items() if w>v[1].get(t,0)]
        if d: print('Freiraum',H.T['nr'],', '.join(d))
    for F,ks in alle: _verdeckt(F,ks)   # erst wenn alle Häuser frei sind
    print('Freiraum gesamt',{m:round(w,1) for m,w in RAUS.items()},dict(ROHR),round(time.time()-t_,1),'s')
