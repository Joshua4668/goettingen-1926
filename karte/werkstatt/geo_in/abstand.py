# ================= Abstand: Fenster liegen an der Wand an, Schilder hängen vor allem, was hinter ihnen ist =================
# Der Verzug (verzug.py) biegt Wände, Balken und Fenster einzeln, und Balken werden dabei zufällig dicker. Feste Abstände passen danach
# nicht mehr. Deshalb wird erst nach dem Verzug nachgemessen und jedes Teil an das angelegt, was wirklich hinter ihm ist.
#   Fenster, Türen, Schaufenster: kippen mit der Wand und rücken so weit vor, dass sie nirgends durch die Scheibe schaut (LUFT).
#     Die Rahmen reichen in gen/module.py etwas in die Wand hinein, so bleibt außen kein Spalt.
#   Schilder: Fas.bild() merkt sie nur vor. schilder_haengen() misst Wand, Balken und Bauteile dahinter, weicht Balkenköpfen, Gesimsen,
#     Fenstern und Regenrohren aus und setzt das Schild knapp vor das vorderste Teil (VOR_BRETT, VOR_TAFEL). Das Brett reicht bis an die Wand.
#   Wandschrift ist gemalt: Sie folgt der Wand genau.
#   Haustüren: Steinsockel und untere Balken laufen im Bau über die ganze Hausbreite. tueren_freilegen() schneidet sie am Türrahmen ab.
# Nachmessen in der fertigen Karte: python karte/werkstatt/abstaende.py
import struct
from scipy.ndimage import maximum_filter,uniform_filter
from scipy.spatial import cKDTree
LUFT=.002; VOR_BRETT=.010; VOR_TAFEL=.006   # Meter; die Scheibe selbst sitzt im Bauteil noch 12 mm weiter vorn
FREMD=.15     # Steht die Wand weiter vor dem Fenster als das, ist es ein anderes Haus und kein Verzug
VORBAU=.40   # So weit wird nach vorn und hinten gemessen
# Teile, die an der Wand anliegen: Fläche in den Einheiten des Bauteils (Breite von/bis, Höhe von/bis)
ANLIEGEN=dict(fenster=(-.5,.5,0,1),fensterstein=(-.6,.6,-.05,1.05),auslage=(-.5,.5,0,1),tuer=(-.72,.72,.05,2.6),portal=(-1.3,1.3,.05,3.5),rundfenster=(-.6,.6,0,1),gotik=(-.6,.6,0,1),
    bogentuer=(-1.1,1.1,.05,3.6),hoftor=(-1.6,1.6,.05,4.4),reittor=(-2.,2.,.05,5.9),kellerfenster=(-.39,.39,-.04,.4))
MIT_FENSTER=('laden','blumen')
KEINE_WAND=('_boden','boden','bodensaum','schilder2','strschild')
# Was hinter einem Schild sein kann, und was von der Wand weit absteht und nicht hindurchstechen darf
HART=('balken','stein','schnitz','fenster','fensterstein','auslage','tuer','portal','rundfenster','gotik','bogentuer','hoftor','reittor','fensterrahmen','steinrahmen','auslagerahmen','tuerrahmen','tuerblatt','scheibe','schauscheibe','rundrahmen','rundscheibe','kreuzrahmen',
    'laden','blumen','erker','erkerfuss','rosette','putzloch','rohr','kellerfenster','figur_nische','koenigswappen','palmette','aushang','efeu','statue_baldachin')
OFFENBAR=('fenster','fensterstein','auslage','tuer','portal','rundfenster','gotik','bogentuer','hoftor','reittor','scheibe','schauscheibe','tuerblatt','fensterrahmen','steinrahmen','auslagerahmen','rundrahmen','rundscheibe','kreuzrahmen','erker')   # soll ein Schild nicht zudecken
DURCH=('ausleger','zunftarm','wandlampe'); DACH=('markise',)   # Arme, die an der Wand anfangen, und Dächer, hinter denen man das Schild nicht sähe
# Je Schildart: Reihenfolge, Größen, wie weit es nach unten/oben und zur Seite rücken darf, Rand des Bretts (None: dünne Tafel ohne Brett)
ARTEN=dict(fest=(0,(1,),(0,0),0,.05),laden=(1,(1,.92,.84,.76,.68,.6),(-.6,.45),.4,.05),strasse=(2,(1,.9),(-1.1,.5),1.0,None),wappen=(3,(1,.9,.8),(-.6,.6),.8,.04),ins=(4,(1,.9,.8,.7,.6),(-.2,.75),.5,.04),
    tafel=(5,(1,.9,.8),(-.6,.6),.7,.03),ema=(6,(1,.9,.8,.7),(-.4,.4),.12,None),amt=(7,(1,.9),(-.5,.5),.8,None),wand=(8,(1,.9,.8,.7,.6,.5),(-1.2,.35),1.2,None))
TUER=dict(tuer=.70,portal=1.12)   # halbe Breite, auf der vor dem Türblatt nichts liegen darf; die Schnittkanten verschwinden am Rahmen
GROB=.025; WEIT_VORN=.9; DAVOR=1.3   # Raster; Teile bis 90 cm vor der Wand kommen hinter das Schild, unter Balkonen (bis 1,3 m) hängt keins
BILDER=collections.defaultdict(list); ABST=collections.Counter(); PROT=None   # Liste einsetzen: schreibt je Schild mit, warum es wo hängt (nur zum Testen)

# ---------- Hüllen der Bauteile: je zusammenhängendem Stück ein Quader, x nach rechts, y nach oben, z von der Wand weg
_QUADER=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])
def _quader(a,b): return np.array([(x,y,z) for x in(a[0],b[0]) for y in(a[1],b[1]) for z in(a[2],b[2])],float)[_QUADER]
def _huellen():
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    roh=collections.defaultdict(list); aus={}
    for p in(os.environ.get('BAUTEILE','../gen/stadt_module.glb'),'../gen/innen_module.glb'):
        b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bl=b[28+n:]
        def feld_(i,br): a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; return np.frombuffer(bl,{5126:'<f4',5125:'<u4',5123:'<u2',5121:'<u1'}[a['componentType']],a['count']*br,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,br)
        for k in j['nodes']:
            if 'mesh' in k: [roh[k['name'].rsplit('_',1)[0]].append(feld_(q['attributes']['POSITION'],3).astype(float)[feld_(q['indices'],1).ravel()].reshape(-1,3,3)) for q in j['meshes'][k['mesh']]['primitives']]
    for t in HART+DURCH+DACH:
        if t in('balken','stein','schnitz'): aus[t]=_quader((-.5,-.5,0),(.5,.5,1)); continue
        if t not in roh: continue
        D=np.concatenate(roh[t])
        if t in('markise','tuerblatt'): aus[t]=D; continue
        e=np.unique(np.round(D.reshape(-1,3)*2000).astype(int),axis=0,return_inverse=True)[1].ravel().reshape(-1,3); m=e.max()+1; g=connected_components(coo_matrix((np.ones(e.size),(e.ravel(),np.roll(e,1,1).ravel())),(m,m)),False)[1][e[:,0]]; u=np.unique(g)
        aus[t]=np.concatenate([_quader(D[g==i].min((0,1)),D[g==i].max((0,1))) for i in u]) if len(u)<=80 else _quader(D.min((0,1)),D.max((0,1)))
    return aus
HUELLE=_huellen(); VERZ={}
def verzogen(k):
    """Alle Bauteile einer Kachel nach dem Verzug, je Art ein Feld"""
    if k not in VERZ: VERZ[k]={t:ins_verziehen(t,np.array(v)) for t,v in INS[k].items() if len(v)} if k in INS else {}
    return VERZ[k]
def _dreiecke(typ,a):
    """Hülle der Bauteile a (n,12+) als Dreiecke im Raum"""
    H=HUELLE[typ]; a=np.asarray(a); return (np.einsum('nd,mc->nmcd',a[:,0:3],H[:,:,0])+np.einsum('nd,mc->nmcd',a[:,6:9],H[:,:,1])-np.einsum('nd,mc->nmcd',a[:,3:6],H[:,:,2])+a[:,None,None,9:12]).reshape(-1,3,3)

# ---------- Fenster und Türen
def _wandbaum(W):
    lo,hi=W.min(1),W.max(1); n=np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]); return W,lo,hi,n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None],STRtree(shapely.box(lo[:,0],lo[:,1],hi[:,0],hi[:,1]))
def _wandtiefe(baum,a,x0,x1,y0,y1,nx=9,ny=11):
    """Tiefe der Wand vor (+) oder hinter (-) den Bauteilen a an nx mal ny Punkten: Punkte x, y und Feld (n, Punkte), nan ohne Wand"""
    W,wl,wh,nw,tr_=baum; X,Y=(q.ravel() for q in np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny))); ex,ey,ez,o=a[:,0:3],a[:,3:6],a[:,6:9],a[:,9:12]; n=-ey/np.linalg.norm(ey,axis=1)[:,None]; Ri=np.linalg.inv(np.stack([ex,ez,n],2)); T_=np.full((len(a),len(X)),-np.inf)
    E=np.stack([o+ex*x+ez*y+n*z for x in(x0,x1) for y in(y0,y1) for z in(-VORBAU,VORBAU)],1); lo,hi=E.min(1),E.max(1); i,j=tr_.query(shapely.box(lo[:,0],lo[:,1],hi[:,0],hi[:,1])); g=(wl[j,2]<hi[i,2])&(wh[j,2]>lo[i,2]); i,j=i[g],j[g]; g=np.abs((nw[j]*n[i]).sum(1))>.3; i,j=i[g],j[g]
    for s in range(0,len(i),20000):
        p,q=i[s:s+20000],j[s:s+20000]; L=np.einsum('pij,pkj->pki',Ri[p],W[q]-o[p,None]); g=(L[:,:,0].min(1)<x1)&(L[:,:,0].max(1)>x0)&(L[:,:,1].min(1)<y1)&(L[:,:,1].max(1)>y0)&(np.abs(L[:,:,2]).min(1)<VORBAU+.2); L,p=L[g],p[g]; A_,B_,C_=L[:,0],L[:,1],L[:,2]; f=(B_[:,0]-A_[:,0])*(C_[:,1]-A_[:,1])-(B_[:,1]-A_[:,1])*(C_[:,0]-A_[:,0]); f=np.where(np.abs(f)<1e-9,np.nan,f)[:,None]
        px,py=X-A_[:,:1],Y-A_[:,1:2]; u=(px*(C_[:,1:2]-A_[:,1:2])-py*(C_[:,:1]-A_[:,:1]))/f; v=(py*(B_[:,:1]-A_[:,:1])-px*(B_[:,1:2]-A_[:,1:2]))/f; z=A_[:,2:]+u*(B_[:,2:]-A_[:,2:])+v*(C_[:,2:]-A_[:,2:]); np.maximum.at(T_,p,np.where((u>-1e-5)&(v>-1e-5)&(u+v<1+1e-5)&(np.abs(z)<VORBAU),z,-np.inf))
    return X,Y,np.where(np.isinf(T_),np.nan,T_)
def anlegen(k,netz):
    """Fenster, Türen und Schaufenster der Kachel an die verzogene Wand legen"""
    A=verzogen(k); W=[netz[m][0] for m in netz if m not in KEINE_WAND and len(netz[m][0])]; alt=[]
    if not W: return
    W=np.concatenate(W).reshape(-1,3,3); baum=_wandbaum(W); stein=_wandbaum(_dreiecke('stein',A['stein'])) if 'stein' in A else None
    for typ,fl in ANLIEGEN.items():
        if typ not in A: continue
        a=A[typ]; X,Y,T_=_wandtiefe(baum,a,*fl); st=_wandtiefe(stein,a,*fl)[2] if stein else T_*np.nan
        if typ=='kellerfenster': T_=np.fmax(T_,st); st=st*np.nan   # sitzt auf dem Steinsockel
        da=~np.isnan(T_); t=np.where(da,T_,0); G_=np.stack([np.ones_like(X),X,Y],1); mitte=np.nanmedian(np.c_[T_,np.full(len(a),-9.)],1); zu=da&(np.abs(T_-mitte[:,None])<.07)   # zu: Punkte auf der Wand des Fensters. Was an einer Stelle weit hervorspringt, gehört zum Nachbarhaus
        def ebene(m): return np.linalg.solve(np.einsum('np,pi,pj->nij',m.astype(float),G_,G_)+np.diag([1e-6,.05,.05]),np.einsum('np,pi->ni',t*m,G_)[:,:,None])[:,:,0]
        for _ in range(2): neu=da&(np.abs(T_-ebene(zu)@G_.T)<.03); zu=np.where((neu.sum(1)>.45*da.sum(1))[:,None],neu,zu)
        # Steht es ganz hinter einem anderen Haus oder mit Absicht auf einer Steinplatte, bleibt es, wo es ist
        c=ebene(zu); ok=(da.mean(1)>.3)&(mitte<FREMD)&~((np.isfinite(st)&(st>T_+.02)&(st<.03)).mean(1)>.5); r=np.where(zu,T_-c@G_.T,-np.inf).max(1); c[:,0]+=np.where(np.isfinite(r),r,0)+LUFT; c[~ok]=0; n=-a[:,3:6]/np.linalg.norm(a[:,3:6],axis=1)[:,None]
        if typ in('fenster','fensterstein'): alt.append((a.copy(),c,n))
        ABST['angelegt '+typ]+=int(ok.sum()); a[:,0:3]+=n*c[:,1:2]; a[:,6:9]+=n*c[:,2:3]; a[:,9:12]+=n*c[:,:1]
    if not alt: return
    f,c,n=(np.concatenate([q[i] for q in alt]) for i in range(3)); tr_=cKDTree(f[:,9:12])
    for typ in MIT_FENSTER:   # Läden und Blumenkästen gehen mit ihrem Fenster mit
        if typ not in A: continue
        a=A[typ]; d,i=tr_.query(a[:,9:12],distance_upper_bound=.15); g=np.isfinite(d); i=i[g]; v=lambda s:np.linalg.norm(a[g,s:s+3],axis=1)/np.linalg.norm(f[i,s:s+3],axis=1)
        a[g,0:3]+=n[i]*(c[i,1]*v(0))[:,None]; a[g,6:9]+=n[i]*(c[i,2]*v(6))[:,None]; a[g,9:12]+=n[i]*c[i,:1]

# ---------- Haustüren
def tueren_freilegen(k):
    """Sockel und Balken, die quer vor einer Haustür liegen, enden links und rechts an ihrem Rahmen. Unter der Schwelle bleibt der Sockel"""
    V=verzogen(k); D=[(A,TUER[t]) for t in TUER if t in V for A in V[t]]
    for typ in('stein','balken','schnitz') if D else ():
        if typ not in V: continue
        a=V[typ]
        for A,halb in D:
            nah=np.flatnonzero(np.abs(a[:,9:12]-A[9:12]).max(1)<np.abs(a[:,0:3]).sum(1)/2+3); M=A[:9].reshape(3,3); R=np.linalg.inv(M); lx,ly,lz=np.linalg.norm(M,axis=1); b=a[nah]
            # c, x, y, z: Mitte und Achsen der Balken aus Sicht der Tür, erst in deren Breiten, Tiefen und Höhen, dann in Metern
            c,x,y,z=((q@R)*(lx,-ly,lz) for q in(b[:,9:12]-A[9:12],b[:,0:3],b[:,3:6],b[:,6:9])); quer=np.abs(x[:,0])>2.5*np.maximum(np.abs(x[:,1]),np.abs(x[:,2])); dx=np.where(quer,x[:,0],1.)
            s=np.sort(np.clip(np.stack([(-halb*lx-c[:,0])/dx,(halb*lx-c[:,0])/dx],1),-.5,.5),1); m=c[:,2]+x[:,2]*s.mean(1); h=np.abs(z[:,2])/2; hinten,vorn=c[:,1],c[:,1]-y[:,1]
            # Stufen (flach über der Schwelle), Sturz, Vorbauten und alles, was frei vor dem Haus steht, bleiben ganz
            for i in np.flatnonzero(quer&((s[:,1]-s[:,0])*np.abs(dx)>.03)&(m+h>.12)&(m<1.9*lz)&(vorn>.04)&(vorn<.6)&(hinten>-.3)&(hinten<.25)):
                e=b[i]; ABST['Tür frei '+typ]+=1
                for p,q in((-.5,s[i,0]),(s[i,1],.5)):
                    if (q-p)*abs(dx[i])>.08: n=e.copy(); n[0:3]*=q-p; n[9:12]+=e[0:3]*(p+q)/2; a=np.r_[a,n[None]]
                if typ=='stein' and m[i]-h[i]<-.06: f=min(1,(h[i]-m[i])/(2*h[i])); n=e.copy(); n[0:3]*=s[i,1]-s[i,0]; n[6:9]*=f; n[9:12]+=e[0:3]*s[i].mean()+e[6:9]*np.sign(z[i,2])*(f-1)/2; a=np.r_[a,n[None]]
                a[nah[i],9]=np.nan
            a=a[~np.isnan(a[:,9])]
        V[typ]=a

# ---------- Schilder
def _karte(D,a0,b0,na,nb,tief):
    """Höhenkarte: größte Tiefe der Dreiecke D (n,3 Ecken, a b t) je Rasterpunkt, -inf wo nichts ist. Was weiter vorn als tief liegt, zählt nicht"""
    H=np.full(na*nb,-np.inf)
    if not len(D): return H.reshape(na,nb)
    q=(D[:,:,:2]-(a0,b0))/GROB; lo=np.maximum(np.ceil(q.min(1)-1e-6),0).astype(int); hi=np.minimum(np.floor(q.max(1)+1e-6),(na-1,nb-1)).astype(int); m=np.maximum(hi-lo+1,0); f=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]); z=m.prod(1); g=(z>0)&(np.abs(f)>1e-3); q,lo,m,f,z,t=q[g],lo[g],m[g],f[g],z[g],D[g][:,:,2]
    if not len(z): return H.reshape(na,nb)
    r=np.repeat(np.arange(len(z)),z); s=np.arange(z.sum())-np.repeat(np.cumsum(z)-z,z); x=lo[r,0]+s//m[r,1]; y=lo[r,1]+s%m[r,1]; px,py=x-q[r,0,0],y-q[r,0,1]
    u=(px*(q[r,2,1]-q[r,0,1])-py*(q[r,2,0]-q[r,0,0]))/f[r]; v=(py*(q[r,1,0]-q[r,0,0])-px*(q[r,1,1]-q[r,0,1]))/f[r]; d=t[r,0]+u*(t[r,1]-t[r,0])+v*(t[r,2]-t[r,0]); g=(u>-1e-6)&(v>-1e-6)&(u+v<1+1e-6)&(d<tief)&(d>-.6); np.maximum.at(H,(x*nb+y)[g],d[g]); return H.reshape(na,nb)
def _anstoss(D,a0,b0,na,nb,hoehen):
    """Rasterpunkte, an denen eine quer stehende Wand D aus der Fassade herauskommt: Dort endet die Fläche für ein Schild"""
    M=np.zeros((na,nb),bool)
    for h in hoehen:
        z=D[:,:,2]-h; k=((0,1),(1,2),(2,0)); w=[(z[:,p]*z[:,q]<0) for p,q in k]; s=[D[:,p]+(D[:,q]-D[:,p])*(z[:,p]/np.where(w[m],z[:,p]-z[:,q],1))[:,None] for m,(p,q) in enumerate(k)]
        for m,o in((0,1),(1,2),(2,0)):
            g=w[m]&w[o]
            if not g.any(): continue
            A_,B_=s[m][g][:,:2],s[o][g][:,:2]; f=np.linspace(0,1,1+int(np.ceil(np.linalg.norm(B_-A_,axis=1).max()/GROB*1.5)))[None,:,None]; q=np.round(((A_[:,None]+(B_-A_)[:,None]*f).reshape(-1,2)-(a0,b0))/GROB).astype(int); q=q[((q>=0)&(q<(na,nb))).all(1)]; M[q[:,0],q[:,1]]=True
    return M
def schild_vormerken(k,**s): BILDER[k].append(s)
def schilder_haengen(k,netz):
    if not BILDER.get(k): return
    W=[netz[m][0] for m in netz if m not in KEINE_WAND and len(netz[m][0])]; W=np.concatenate(W).reshape(-1,3,3); wl,wh=W.min(1),W.max(1); neu=collections.defaultdict(list); schon=[]
    nb_=[verzogen((k[0]+i,k[1]+j)) for i in(-1,0,1) for j in(-1,0,1)]; TT={t:np.concatenate([a[t][:,:12] for a in nb_ if t in a]) for t in HART+DURCH+DACH if t in HUELLE and any(t in a for a in nb_)}
    for s in sorted(BILDER[k],key=lambda s:ARTEN[s['art']][0]):
        _,gr,(zu,zo),dx,rand=ARTEN[s['art']]; b,h,o,d,n=s['b'],s['h'],s['o'],s['d'],s['n']; brett=s['brett']; rd=rand if brett is not None and rand is not None else 0.
        p=o-n*s['y']; V=lambda q:feld(q[None])[0]; L_=max(b,1.); c0=p+V(p); e=d+(V(p+d*L_/2)-V(p-d*L_/2))/L_; hoch=UP+V(p+UP*.5)-V(p-UP*.5); Ri=np.linalg.inv(np.stack([e,hoch,n],1)); loc=lambda D:(D-c0)@Ri.T
        A0=b/2+rd+dx+.1; B0,B1=-(h/2+rd-zu+.1),h/2+rd+zo+.1; na=2*int(math.ceil(A0/GROB))+1; nb=int(math.ceil((B1-B0)/GROB))+1; a0=-(na-1)/2*GROB; R_=math.hypot(A0,max(-B0,B1))+.3
        D=W[((wl<c0+R_)&(wh>c0-R_)).all(1)]; fl=np.cross(D[:,1]-D[:,0],D[:,2]-D[:,0]); fl=fl@n/np.maximum(np.linalg.norm(fl,axis=1),1e-12); WD=loc(D[fl>0]); GD=loc(D[fl>.93]); quer=_anstoss(loc(D[np.abs(fl)<.8]),a0,B0,na,nb,(.04,.15)); wand=_karte(WD,a0,B0,na,nb,WEIT_VORN); hart=wand.copy(); glas=np.zeros((na,nb),bool); arm=np.full((na,nb),np.inf); vor_=_karte(WD,a0,B0,na,nb,DAVOR)
        for t,a in TT.items():
            w_=np.linalg.norm(a[:,0:3],axis=1)*np.abs(HUELLE[t][:,:,0]).max()+np.linalg.norm(a[:,6:9],axis=1)*np.abs(HUELLE[t][:,:,1]).max(); a=a[(np.abs(a[:,9:12]-c0)<(w_+R_)[:,None]).all(1)]
            if not len(a): continue
            D=loc(_dreiecke(t,a))
            if t in DURCH: arm=np.minimum(arm,-_karte(D*(1,1,-1),a0,B0,na,nb,.6)); continue
            m=_karte(D,a0,B0,na,nb,9. if t in DACH else DAVOR); vor_=np.maximum(vor_,m)
            if t in HART: hart=np.maximum(hart,np.where(m<WEIT_VORN,m,-np.inf)); glas|=np.isfinite(m) if t in OFFENBAR else False
        vor_=np.where((vor_>=WEIT_VORN)|(vor_>hart),vor_,-np.inf); x_=a0+np.arange(na)*GROB; y_=B0+np.arange(nb)*GROB; belegt=np.zeros((na,nb),bool); XY=c0+x_[:,None,None]*e+y_[None,:,None]*hoch
        for c_,Rj,bb,hh in schon:
            q=(XY-c_)@Rj.T; belegt|=(np.abs(q[:,:,0])<bb)&(np.abs(q[:,:,1])<hh)&(np.abs(q[:,:,2])<1.2)
        best=(np.inf,); frei_=(np.abs(x_)<=dx+1e-6)[:,None]&((y_>=zu-GROB*.6)&(y_<=zo+GROB*.6)); null=(na//2,int(round(-B0/GROB))); da=np.isfinite(wand); H_=np.where(np.isfinite(hart),hart,-.3); gemalt=s['art']=='wand'
        for q in gr:
            sz=tuple(2*int(math.ceil((v*q/2+rd)/GROB))+1 for v in(b,h)); mx=lambda M_:maximum_filter(M_,sz,mode='nearest'); mi=lambda M_:uniform_filter(M_.astype(float),sz,mode='nearest'); vorn=mx(hart); ko=(2. if s['art']=='laden' else 1.3)*(1-q)+.35*np.abs(y_)[None,:]+.25*np.abs(x_)[:,None]+8*(1-mi(da))+20*mi(belegt)+4*mx(quer)+(6 if s['art']!='laden' else 1.8)*mi(glas)
            if gemalt: ko=ko+30*mi(hart>wand+.03)+30*mi(vor_>wand+.03)+30*mi(arm<9)
            else:
                ko=ko+4*(mx(vor_)>vorn)+4*(-mx(-arm)<vorn+.1)+6*np.maximum(vorn-np.where(da,wand,0).mean()-.27,0)+(1.5 if rd==0 else .4)*(vorn-mi(H_)); ko=np.where(np.isfinite(vorn),ko,99)
            if s['art']=='laden': ko=ko+4*np.maximum(2.42-(s['z']+y_[None,:]-h*q/2-rd),0)
            if s['art']=='strasse': ko=ko+2*np.maximum(2.3-(s['z']+y_[None,:]),0)
            ko=np.where(frei_,ko,np.inf); i,j=null if s['art']=='fest' else np.unravel_index(ko.argmin(),ko.shape)
            if ko[i,j]<best[0]: best=(ko[i,j],q,i,j,float(vorn[i,j]),sz)
            if PROT is not None: PROT.append((s['art'],*np.round(o,1).tolist(),q,*(round(float(v),2) for v in(ko[i,j],x_[i],y_[j],vorn[i,j],mi(da)[i,j],mi(belegt)[i,j],mi(glas)[i,j],mx(vor_)[i,j],-mx(-arm)[i,j]))))
        if not np.isfinite(best[0]) or best[0]>(3.2 if s['art']=='laden' else .9 if gemalt else 2.) and s['art']!='fest': ABST['kein Platz '+s['art']]+=1; PROT is not None and PROT.append((s['art'],*np.round(o,1).tolist(),'-')); continue
        ko,q,i,j,vorn,sz=best; bb,hh=b*q/2,h*q/2; am,bm=x_[i],y_[j]; aus=(slice(max(i-sz[0]//2,0),i+sz[0]//2+1),slice(max(j-sz[1]//2,0),j+sz[1]//2+1)); schon.append((c0+am*e+bm*hoch,Ri,bb+rd+.02,hh+rd+.02)); ABST['Schild '+s['art']]+=1; ABST['Schild kleiner']+=q<1; ABST['Schild gerückt']+=abs(am)+abs(bm)>.03
        ua,va,ub,vb=s['uv']; eps=.0004; ua,va,ub,vb=ua+eps,va+eps,ub-eps,vb-eps; pt=lambda x,y,t:c0+np.asarray(x)[...,None]*e+np.asarray(y)[...,None]*hoch+np.asarray(t)[...,None]*n
        if gemalt:
            re=box(am-bb,bm-hh,am+bb,bm+hh)
            for T3 in GD:
                g=Polygon(T3[:,:2])
                if g.area<1e-6 or not g.intersects(re): continue
                g=g.intersection(re)
                if g.geom_type!='Polygon' or g.area<1e-6: continue
                P2=np.array(g.exterior.coords)[:-1]; M_=np.linalg.solve(np.c_[T3[:,:2],np.ones(3)],T3[:,2]); t=P2@M_[:2]+M_[2]; ci=np.clip(np.round((P2.mean(0)-(a0,B0))/GROB).astype(int),0,(na-1,nb-1))
                if t.mean()<wand[ci[0],ci[1]]-.03: continue
                ix=np.array([(0,x,x+1) for x in range(1,len(P2)-1)]); p1,p2=P2[ix[:,1]]-P2[ix[:,0]],P2[ix[:,2]]-P2[ix[:,0]]; f=p1[:,0]*p2[:,1]-p1[:,1]*p2[:,0]<0; ix[f]=ix[f][:,::-1]; ix=ix.ravel(); uv=np.c_[ua+(P2[:,0]-am+bb)/(2*bb)*(ub-ua),vb+(P2[:,1]-bm+hh)/(2*hh)*(va-vb)]
                neu[s['mat']].append((pt(P2[ix,0],P2[ix,1],t[ix]+.012),n,uv[ix],(1,1,1)))
            continue
        hi=hart[aus]; hi=hi[np.isfinite(hi)]; tief=float(hi.min()); br=rd>0; vt=vorn+(VOR_BRETT if br else .012); ht=max(float(np.where(da[aus],wand[aus],vorn).min())-.03,vt-1.) if br else tief-.02 if vorn-tief<.08 else vt-.022; st=vt+(VOR_TAFEL if br else 0); ix=[0,1,2,0,2,3]
        neu[s['mat']].append((pt(*np.array([(am-bb,bm-hh,st),(am+bb,bm-hh,st),(am+bb,bm+hh,st),(am-bb,bm+hh,st)]).T)[ix],n,np.array([(ua,vb),(ub,vb),(ub,va),(ua,va)])[ix],(1,1,1)))
        cb=lin(brett if br else (.62,.62,.60)); x0,x1,y0,y1=am-bb-rd,am+bb+rd,bm-hh-rd,bm+hh+rd; st_=vt if br else st-.001
        for ec,nn,he_ in(([(x0,y0,vt),(x1,y0,vt),(x1,y1,vt),(x0,y1,vt)],n,1.),([(x0,y0,ht),(x1,y0,ht),(x1,y0,st_),(x0,y0,st_)],-UP,.8),([(x0,y1,st_),(x1,y1,st_),(x1,y1,ht),(x0,y1,ht)],UP,1.06),([(x0,y0,ht),(x0,y0,st_),(x0,y1,st_),(x0,y1,ht)],-e,.92),([(x1,y0,st_),(x1,y0,ht),(x1,y1,ht),(x1,y1,st_)],e,.92)):
            if nn is n and not br: continue
            E_=np.array(ec); P_=pt(*E_.T); u_=np.r_[0,np.linalg.norm(P_[1]-P_[0])]; v_=np.linalg.norm(P_[3]-P_[0]); uv=np.array([(u_[0],0),(u_[1],0),(u_[1],v_),(u_[0],v_)])/1.6+(s['o'][:2]@d[:2]%1.,.3)
            if abs(nn@UP)<.5 and nn is not n: uv=uv[:,::-1]
            neu['holz'].append((P_[ix],nn,uv[ix],cb*he_))
    for mat,v in neu.items():
        w_=[(P,np.broadcast_to(N,(len(P),3)),U,np.broadcast_to(np.asarray(C,float),(len(P),3))) for P,N,U,C in v]; q=[np.concatenate([x[i] for x in w_]) for i in range(4)]; netz[mat]=tuple(np.concatenate([np.asarray(netz[mat][i],float),q[i]]) for i in range(4)) if mat in netz else tuple(q)
