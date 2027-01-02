# ================= Wall, Gärten, Grenze des Spielfelds, Vorstadt (läuft in bauen.py nach deko_streuen.py) =================
# Wie in deko_streuen.py: keine stadtweiten Zufallsfolgen, jeder Platz hat eine eigene Folge rng(Schlüssel).
WD=collections.Counter(); VOLL=collections.defaultdict(list); HT_=STRtree([Point(h[:2]).buffer(h[2]) for h in HINDER]) if HINDER else None
for p in BAUMP: VOLL[(int(p[0]//6),int(p[1]//6))].append((p[0],p[1],.8))
for p in((-121.6,461.5),(-129.4,476.6),(81,547),(153,564),(217,566)): [VOLL[(int((p[0]+x)//6),int((p[1]+y)//6))].append((p[0]+x,p[1]+y,2.2)) for x,y in((0,0),(3,0),(-3,0),(0,3),(0,-3))]   # Durchlässe freihalten
for p in gut: VOLL[(int(p[0]//6),int(p[1]//6))].append((p[0],p[1],.6))
_stufen=unary_union([t['l'].buffer(1.9) for t in TREPPEN]); _mauer=unary_union([LineString(m['p']) for m in MAUERN]); shapely.prepare(_stufen); shapely.prepare(_mauer)
_kanal=(wasser>.25); KANAL=unary_union([LineString(g) for t,g,i in W if t.get('waterway')=='canal' and len(g)>1])
def m_(M,p): a,b=int(round(p[0]-org[0])),int(round(p[1]-org[1])); return M[a,b] if 0<=a<M.shape[0] and 0<=b<M.shape[1] else 0
def haus_ab(p,r): q=Point(p[0],p[1]); return min([r]+[FP[j].distance(q) for j in TF.query(q.buffer(r))])
def _grossraum():
    """Grundrisse der begehbaren großen Gebäude. Ihre Räume reichen stellenweise über den Umriss aus den Stadtdaten hinaus (Chor von St. Albani)."""
    w=os.environ.get('GROSSINNEN',''); aus=[]
    if not os.path.exists(f'{w}/orte.json'): return Polygon()
    for n_,o in json.load(open(f'{w}/orte.json',encoding='utf8')).items():
        if not os.path.exists(f'{w}/{n_}.json'): continue
        q0=np.array([o['o'][0],-o['o'][2]]); a1=np.array([o['e1'][0],-o['e1'][1]]); a2=np.array([-a1[1],a1[0]])
        aus+=[Polygon([q0+a*a1+b*a2 for a,b in u['ring']]).buffer(0) for u in json.load(open(f'{w}/{n_}.json',encoding='utf8'))['umrisse'] if u['z0']<2]
    return unary_union(aus)
GROSSRAUM=_grossraum(); shapely.prepare(GROSSRAUM)
def frei(p,r,haus=None,strasse=True,merken=True):
    """Ist rund um p Platz? Häuser, Straßen, Wasser, Treppen, Mauern und schon Gesetztes zählen."""
    p=(float(p[0]),float(p[1])); q=Point(p)
    if not im_ausschnitt(*p) or haus_ab(p,(haus or r)+.1)<(haus or r) or _stufen.distance(q)<r*.7 or _mauer.distance(q)<min(r,1.2): return False
    if not GROSSRAUM.is_empty and GROSSRAUM.distance(q)<.4: return False
    if strasse and any(m_(stm,(p[0]+r*x,p[1]+r*y))>0 for x,y in((0,0),(1,0),(-1,0),(0,1),(0,-1))): return False
    z_=hz(np.array([p[0],p[0]+.6,p[0]-.6,p[0],p[0]]),np.array([p[1],p[1],p[1],p[1]+.6,p[1]-.6]))
    if z_.max()-z_.min()>1.15: return False   # Kante, dort stünde alles schief
    if any(m_(_kanal,(p[0]+r*x,p[1]+r*y)) for x,y in((0,0),(1,0),(-1,0),(0,1),(0,-1))) or MARKT.contains(q): return False
    if weg_ab(p)<r*.75+.25: return False
    if HT_ is not None and len(HT_.query(q.buffer(r),predicate='intersects')): return False
    a,b=int(p[0]//6),int(p[1]//6)
    if any(math.hypot(p[0]-x,p[1]-y)<r+s_ for i in(-1,0,1) for j in(-1,0,1) for x,y,s_ in VOLL[(a+i,b+j)]): return False
    if merken: VOLL[(a,b)].append((*p,r))
    return True
def stelle(typ,p,w=0.,s=1.,c=None,hoch=None,z=None):
    """Bauteil auf den Boden stellen; w ist der Winkel der Längsachse in Grad, die Vorderseite liegt rechts davon"""
    a=math.radians(w); z=float(hz([p[0]],[p[1]])[0]) if z is None else z; ins(kach(p[0],p[1]),typ,(s*math.cos(a),s*math.sin(a),0),(-s*math.sin(a),s*math.cos(a),0),(0,0,s*(hoch or 1)),(p[0],p[1],z),np.ones(3) if c is None else c); WD[typ]+=1; return z
def stamm_kol(p,r=.3,h=3.):
    z=float(hz([p[0]],[p[1]])[0]); e=[np.array([p[0]+r*math.cos(q*1.2566),p[1]+r*math.sin(q*1.2566),0]) for q in range(5)]; KOL[kach(p[0],p[1])].append(np.concatenate([[a+UP*(z-.5),b+UP*(z-.5),b+UP*(z+h),a+UP*(z-.5),b+UP*(z+h),a+UP*(z+h)] for a,b in zip(e,e[1:]+e[:1])])); stamm_deckel(p,r,z+h)
def kasten_k(p,w,b,t,h):
    a=math.radians(w); d=np.array([math.cos(a),math.sin(a)]); n=np.array([-d[1],d[0]]); z=float(hz([p[0]],[p[1]])[0]); e=[np.array([*(np.asarray(p[:2])+d*x*b/2+n*y*t/2),0.]) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    KOL[kach(p[0],p[1])].append(np.concatenate([[a_+UP*(z-.3),b_+UP*(z-.3),b_+UP*(z+h),a_+UP*(z-.3),b_+UP*(z+h),a_+UP*(z+h)] for a_,b_ in zip(e,e[1:]+e[:1])]+[[e[0]+UP*(z+h),e[1]+UP*(z+h),e[2]+UP*(z+h),e[0]+UP*(z+h),e[2]+UP*(z+h),e[3]+UP*(z+h)]]))
def nach_oben(v):
    """Zwei Dreiecke aus vier Ecken, deren Vorderseite nach oben zeigt. Auf einer verdrehten Fläche sinkt die Figur ein und bleibt stecken."""
    v=[np.asarray(q,float) for q in v]; v=v if np.cross(v[1]-v[0],v[2]-v[0])[2]>0 else v[::-1]; return np.array([v[i] for i in(0,1,2,0,2,3)])
def quader(mat,m,d,l,b,z0,z1,col,kol=False,k=None):
    """Geschlossener Kasten: Mitte m, Richtung d, Länge l, Breite b, von z0 bis z1 (Zahlen oder je ein Wert für beide Enden)"""
    d=np.asarray(d,float)[:2]; d=d/np.linalg.norm(d); n=np.array([-d[1],d[0]]); m=np.asarray(m,float)[:2]; k=k or kach(*m); z0=np.broadcast_to(z0,2); z1=np.broadcast_to(z1,2)
    q=lambda x,y,o:np.array([*(m+d*(x-.5)*l+n*(y-.5)*b),(z1 if o else z0)[x]]); F_=[[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],[(1,1,0),(0,1,0),(0,1,1),(1,1,1)],[(1,0,0),(1,1,0),(1,1,1),(1,0,1)],[(0,1,0),(0,0,0),(0,0,1),(0,1,1)],[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],[(0,1,0),(1,1,0),(1,0,0),(0,0,0)]]
    for f in F_:
        P=np.array([q(*e) for e in f]); viereck(k,mat,P,col)
        if kol: KOL[k].append(P[[0,1,2,0,2,3]])
def zaun(typ,L,kol=1.2,ok=lambda p:True,s=1.,seite=1):
    """Zaun, Hecke oder Geländer aus 2 m langen Stücken entlang einer Linie, der Höhe nach geführt und ohne Lücken"""
    if L.length<1.2: return 0
    n=max(1,int(round(L.length/2.))); Q=np.array([L.interpolate(q,normalized=True).coords[0][:2] for q in np.linspace(0,1,n+1)]); z=hz(Q[:,0],Q[:,1]); nass=[bool(m_(_kanal,q)) for q in Q]; mz=hz((Q[1:,0]+Q[:-1,0])/2,(Q[1:,1]+Q[:-1,1])/2); eben=[abs(mz[i]-(z[i]+z[i+1])/2)<.42 and _mauer.distance(Point((Q[i]+Q[i+1])/2))>.9 for i in range(n)]; gut_=[bool(ok((Q[i]+Q[i+1])/2)) and im_ausschnitt(*Q[i]) and not nass[i] and not nass[i+1] and eben[i] for i in range(n)]; g=0
    for i in range(n):
        if not gut_[i] or kol and weg_ab((Q[i]+Q[i+1])/2)<1.1: continue
        a,b=np.array([*Q[i],z[i]]),np.array([*Q[i+1],z[i+1]]); X=(b-a)/2; h=np.linalg.norm(X[:2])
        if h<.2: continue
        if i==n-1 or not gut_[i+1]: X=-X   # letztes Stück umgedreht, damit am Ende ein Pfosten steht
        Y=np.array([-X[1],X[0],0])/h; m=(a+b)/2; m[2]-=.03; ins(kach(*m[:2]),typ,X*(1+.004*seite),Y*s,UP*s,m,np.ones(3)); WD[typ]+=1; g+=1
        if kol and GRENZE.buffer(1).contains(Point(m[:2])): KOL[kach(*m[:2])].append(np.array([a-UP*.3,b-UP*.3,b+UP*kol,a-UP*.3,b+UP*kol,a+UP*kol]))
    return g
# ---------- Stützmauern: Bruchstein mit Abdeckplatten, folgt dem Geländesprung
BS,DP=(.86,.80,.71),(.93,.88,.80)
for m in MAUERN:
    P=m['p']; n_=max(1,len(P)//3); j=np.unique(np.round(np.linspace(0,len(P)-1,n_+1)).astype(int)); q=P[j]; N=m['n'][j]; o=np.maximum(m['oben'][j]+.28,hz(*(q-N*1.3).T)+.22); u=np.minimum(m['unten'][j],hz(*(q+N*1.6).T))-.7; N3=np.c_[N,np.zeros(len(N))]; v=lambda i,s_,z:np.array([*(q[i]+N[i]*s_),z]); t=.36
    for i in range(len(j)-1):
        if not im_ausschnitt(*q[i]): continue
        k=kach(*((q[i]+q[i+1])/2)); w_=lambda a,b,c,e:(viereck(k,'bruchstein',[a,b,c,e],BS),KOL[k].append(np.array([a,b,c,a,c,e])))
        vorn=[v(i,t,u[i]),v(i+1,t,u[i+1]),v(i+1,t,o[i+1]),v(i,t,o[i])]; hint=[v(i+1,-t,u[i+1]),v(i,-t,u[i]),v(i,-t,o[i]),v(i+1,-t,o[i+1])]
        if np.cross(vorn[1]-vorn[0],vorn[2]-vorn[0])@N3[i]<0: vorn=[vorn[1],vorn[0],vorn[3],vorn[2]]; hint=[hint[1],hint[0],hint[3],hint[2]]
        w_(*vorn); w_(*hint); kp=[[v(a,s_*(t+.09),o[a]+h) for a,s_ in((i,1),(i+1,1),(i+1,-1),(i,-1))] for h in(-.02,.13)]
        for f in([kp[1][0],kp[1][1],kp[1][2],kp[1][3]],[kp[0][3],kp[0][2],kp[0][1],kp[0][0]],[kp[0][0],kp[0][1],kp[1][1],kp[1][0]],[kp[0][2],kp[0][3],kp[1][3],kp[1][2]]):
            f=np.array(f); mi=np.mean(kp,axis=(0,1)); nn=np.cross(f[1]-f[0],f[2]-f[0]); f=f if nn@(f.mean(0)-mi)>0 else f[::-1]; viereck(k,'stein',f,DP)
        KOL[k].append(nach_oben([kp[1][0],kp[1][1],kp[1][2],kp[1][3]]))
    for i in(0,len(j)-1):   # Pfeiler schließen die Enden
        if im_ausschnitt(*q[i]): d_=np.array([-N[i][1],N[i][0]]); quader('bruchstein',q[i],d_,.9,.98,u[i]-.2,o[i]+.22,BS,True); quader('stein',q[i],d_,1.06,1.14,o[i]+.20,o[i]+.38,DP)
# ---------- Treppen aus Sandsteinstufen
LAUF_=[t['l'] for t in TREPPEN]
for t in TREPPEN:   # Endet eine Treppe quer an der nächsten, hört sie an deren Rand auf. Sonst läge die nächste als Kante im Weg.
    if any(Point(l.coords[0]).distance(Point(t['l'].coords[-1]))<.5 for l in LAUF_) and t['l'].length>4: t['l']=shapely.ops.substring(t['l'],0,t['l'].length-1.25)
for nr,t in enumerate(TREPPEN):
    L=t['l']; dz=t['z1']-t['z0']; n=max(3,int(round(dz/.165))); b=1.9; mitte=L.interpolate(.5,normalized=True)
    if not im_ausschnitt(mitte.x,mitte.y) or not GRENZE.buffer(25).contains(mitte): continue
    u=np.linspace(0,L.length,n+1); Q=np.array([L.interpolate(q).coords[0] for q in u]); k=kach(mitte.x,mitte.y)
    for i in range(n):
        z=t['z0']+dz*(i+1)/n; d=Q[i+1]-Q[i]; quader('stein',(Q[i]+Q[i+1])/2,d,np.linalg.norm(d)+.05,b,z-.75,z,(.88-.03*(i%2),.83-.03*(i%2),.75),k=k)
    e=lambda i:(lambda d:np.array([-d[1],d[0]])/np.linalg.norm(d))(Q[min(i+1,n)]-Q[max(i-1,0)])
    # Kollision: glatte Rampe über den Stufen, samt Wangen, an beiden Enden ein Anlauf ins Gelände und seitlich bis in den Boden geschlossen
    r_=[]; b_=b/2+.26; zr=lambda i:t['z0']+dz*i/n+.09
    for i,vor in[(0,-.7)]+[(i,0) for i in range(n+1)]+[(n,.7)]:
        d=Q[1]-Q[0] if i==0 else Q[n]-Q[n-1]; m=Q[i]+d/np.linalg.norm(d)*vor; neben=any(l.distance(Point(Q[i]))<1.6 and l is not LAUF_[nr] for l in LAUF_); z=zr(i) if not vor or neben else min(float(hz([m[0]],[m[1]])[0]),zr(i))-.06; r_.append([np.array([*(m+e(i)*s_*b_),z]) for s_ in(1,-1)])
    for (l0,r0),(l1,r1) in zip(r_,r_[1:]):
        KOL[k].append(nach_oben([l0,r0,r1,l1]))
        for p0,p1 in((r0,r1),(l1,l0)): KOL[k].append(np.array([p0-UP*.8,p1-UP*.8,p1,p0-UP*.8,p1,p0]))
    for s_ in(-1,1):   # Wangen, die über dem Boden liegen
        for i in range(0,n,3):
            j=min(i+3,n); a,c=Q[i]+e(i)*s_*(b/2+.12),Q[j]+e(j)*s_*(b/2+.12)
            if len(TF.query(Point((a+c)/2),predicate='within')): continue   # steckt in einem Haus
            za,zc=t['z0']+dz*i/n,t['z0']+dz*j/n; quader('stein',(a+c)/2,c-a,np.linalg.norm(c-a)+.04,.28,(za-.7,zc-.7),(za+.24,zc+.24),(.82,.77,.69),k=k)
# ---------- Allee: zwei Reihen Linden, Bänke, Laternen
for si,s in enumerate(WALL):
    n=len(s.p); w=lambda i:math.degrees(math.atan2(s.d[i][1],s.d[i][0])); bruch=lambda i,r:s.auf_bruecke[max(0,i-r):i+r+1].any()
    for u in range(5,n-4,9):
        for sg in(1,-1):
            r=rng(f'linde{si}_{u}_{sg}'); o_=3.45+r.uniform(-.15,.15); fehlt=r.random()<.04
            for ver in(0,1,-1,2,-2,3,-3):   # steht etwas im Weg, rückt der Baum bis zu 3 m weiter
                i=min(n-1,max(0,u+ver)); p=s.p[i]+s.n[i]*sg*o_; h=haus_ab(p,7)
                if not bruch(i,3) and h>1.9 and not fehlt and frei(p,.8): break
            else: continue
            g=min(1.62,.32*h+.35)*r.uniform(.86,1.08); stelle('linde',p,r.uniform(0,360),g,np.full(3,r.uniform(.86,1.10)),r.uniform(.92,1.12),z=float(hz([p[0]],[p[1]])[0])-.10); stamm_kol(p,.34*g)
    for u in range(9,n-10,18):
        r=rng(f'bank{si}_{u}'); sg=1 if (u//18)%2 else -1; p=s.p[u]+s.n[u]*sg*2.55
        if bruch(u,4): continue
        if (u//18)%4==2:
            p=s.p[u]+s.n[u]*sg*2.75
            if frei(p,.5): stelle('laterne',p,w(u)); stamm_kol(p,.16)
        elif frei(p,1.05): a=w(u)+(0 if sg>0 else 180); stelle('bank',p,a); kasten_k(p,a,1.7,.55,.8)
    for u in range(3,n-3,5):   # Sträucher und einzelne Bäume auf den Böschungen
        for sg in(1,-1):
            r=rng(f'busch{si}_{u}_{sg}'); f=(s.fuss if sg>0 else s.fuss_innen)[u]; p=s.p[u]+s.n[u]*sg*r.uniform(6.2,max(6.6,f-.8)); q=r.random()
            if bruch(u,6) or q>.62: continue
            if q<.10:
                if frei(p,1.,2.9): g=r.uniform(.85,1.25); stelle('baum',p,r.uniform(0,360),g,np.full(3,r.uniform(.84,1.05))); stamm_kol(p)
            elif frei(p,.85): stelle(('strauch','strauch','strauch2','flieder')[int(r.integers(4))],p,r.uniform(0,360),r.uniform(.85,1.55),np.full(3,r.uniform(.85,1.1)),z=float(hz([p[0]],[p[1]])[0])-.12)
p=np.array([-225.,-302.])   # die älteste Linde, gepflanzt 1765
if frei(p,.6,1.5): stelle('linde',p,40,2.05,np.full(3,.92),1.02); stamm_kol(p,.7)
# ---------- Brücken und Durchlässe
EIS=(.24,.33,.29)
def bogen_(b,h,n=14):   # Umriss einer Rundbogenöffnung, Fuß bei 0
    r=b/2; s=max(h-r,.1); a=np.linspace(0,math.pi,n+1); return Polygon([(-r,-2.),(r,-2.)]+[(r*math.cos(q),s+min(r,h-s)*math.sin(q)) for q in a])
def portal(p,n,b,h,zs,B,H_,tor=None,tief=1.4):
    """Gemauerte Bogenöffnung am Wall; n zeigt aus der Mauer heraus, zs ist die Sohle"""
    p=np.array([p[0],p[1],zs],float); n=np.array([n[0],n[1],0.]); n/=np.linalg.norm(n); d=np.cross(UP,n); k=kach(p[0],p[1]); O=bogen_(b,h)
    if not im_ausschnitt(p[0],p[1]): return
    flaeche(k,p,d,n,box(-B/2,-1.6,B/2,H_).difference(O),'bruchstein',lin(BS)); ring_=O.buffer(.30,join_style=2).difference(O).intersection(box(-B/2,-1.5,B/2,H_)); flaeche(k,p,d,n,ring_,'stein',lin(DP),.05); v=lambda x,z,y:p+d*x+UP*z+n*y
    c=np.array(O.exterior.coords)[1:-1]
    for a,e in zip(c,c[1:]): viereck(k,'stein',[v(a[0],a[1],.05),v(a[0],a[1],-.55),v(e[0],e[1],-.55),v(e[0],e[1],.05)],(.62,.57,.50))
    viereck(k,'stein',[v(-b/2,-1.6,.05),v(-b/2,-1.6,-.55),v(-b/2,.1,-.55),v(-b/2,.1,.05)][::-1],(.62,.57,.50)); aus_=np.array(O.buffer(.30,join_style=2).exterior.coords)
    for a,e in zip(aus_,aus_[1:]): f=[v(a[0],a[1],0),v(e[0],e[1],0),v(e[0],e[1],.05),v(a[0],a[1],.05)]; viereck(k,'stein',f,DP); viereck(k,'stein',f[::-1],DP)
    flaeche(k,p,d,n,O.intersection(box(-9,-1.6,9,99)),'holz',lin((.045,.05,.05) if tor is None else tor),-.55)
    if tor is not None: [quader('metall',(v(0,0,-.50))[:2],d[:2],b,.05,zs+h*q,zs+h*q+.08,EIS,k=k) for q in(.22,.62)]
    for x in(-1,1): f=[v(x*B/2,-1.6,0),v(x*B/2,-1.6,-tief),v(x*B/2,H_,-tief),v(x*B/2,H_,0)]; viereck(k,'bruchstein',f if x>0 else f[::-1],BS); KOL[k].append(np.array([f[0],f[1],f[2],f[0],f[2],f[3]]))
    f=[v(B/2,-1.6,-tief),v(-B/2,-1.6,-tief),v(-B/2,H_,-tief),v(B/2,H_,-tief)]; viereck(k,'bruchstein',f,BS); viereck(k,'bruchstein',f[::-1],np.array(BS)*.4); KOL[k].append(np.array([f[0],f[1],f[2],f[0],f[2],f[3]]))   # Rückwand, wo der Wall niedriger ist als das Tor
    m=v(0,0,-tief/2+.06); quader('stein',m[:2],d[:2],B+.24,tief+.24,zs+H_-.02,zs+H_+.17,DP,True,k=k); q=[v(-B/2,-1.6,.05),v(B/2,-1.6,.05),v(B/2,H_,.05),v(-B/2,H_,.05)]; KOL[k].append(np.array([q[0],q[1],q[2],q[0],q[2],q[3]])); WD['portal_wall']+=1
def steg(s,a,b,breit,art):
    """Brücke im Zug des Wallwegs von Punkt a bis b"""
    a_,b_=max(a-3,0),min(b+3,len(s.p)-1); j=np.unique(np.r_[np.arange(a_,b_,2),b_]); mi=s.p[(a+b)//2]
    if not im_ausschnitt(*mi): return
    d0=s.d[(a+b)//2]; n0=s.n[(a+b)//2]; zm=s.z[(a+b)//2]; mat,farbe=('holz',(.55,.44,.34)) if art=='eisen' else ('stein',(.80,.75,.67))
    for i,e in zip(j,j[1:]):
        P=[np.array([*(s.p[q]+s.n[q]*o),s.z[q]+.04]) for q,o in((i,-breit/2),(e,-breit/2),(e,breit/2),(i,breit/2))]; m=(s.p[i]+s.p[e])/2; l=np.linalg.norm(s.p[e]-s.p[i])+.06; quader(mat,m,s.p[e]-s.p[i],l,breit,(s.z[i]-.16,s.z[e]-.16),(s.z[i]+.04,s.z[e]+.04),farbe); KOL[kach(*m)].append(np.array([P[0],P[1],P[2],P[0],P[2],P[3]]))
        for sg in(-1,1):
            r0,r1=s.p[i]+s.n[i]*sg*(breit/2-.10),s.p[e]+s.n[e]*sg*(breit/2-.10); X=np.array([*((r1-r0)/2),(s.z[e]-s.z[i])/2]); h=np.linalg.norm(X[:2]); Mi=np.array([*((r0+r1)/2),(s.z[i]+s.z[e])/2+.04]); KOL[kach(*m)].append(np.array([Mi-X,Mi+X,Mi+X+UP*1.15,Mi-X,Mi+X+UP*1.15,Mi-X+UP*1.15]))
            if art=='eisen': X_=-X if e==j[-1] else X; ins(kach(*m),'gelaender',X_,np.array([-X_[1],X_[0],0])/h,UP,Mi,np.ones(3)); quader('metall',(r0+r1)/2+s.n[i]*sg*.08,r1-r0,l,.12,(s.z[i]-.52,s.z[e]-.52),(s.z[i]+.06,s.z[e]+.06),EIS)
            else: quader('bruchstein',(r0+r1)/2,r1-r0,l,.34,(min(s.z[i],zm)-.2,min(s.z[e],zm)-.2),(s.z[i]+.92,s.z[e]+.92),BS); quader('stein',(r0+r1)/2,r1-r0,l,.46,(s.z[i]+.90,s.z[e]+.90),(s.z[i]+1.04,s.z[e]+1.04),DP)
    return mi,d0,n0,a_,b_
def saeule(p,r,z0,z1,col):
    k=kach(*p); e=[np.array([p[0]+math.cos(q*math.pi/5),p[1]+math.sin(q*math.pi/5)])-np.asarray(p) for q in range(11)]
    for (ra,za),(rb_,zb_) in zip([(r*1.7,z0),(r*1.7,z0+.7),(r*1.15,z0+.85),(r,z1-.5),(r*1.25,z1-.35),(r*1.9,z1-.12)],[(r*1.7,z0+.7),(r*1.15,z0+.85),(r,z1-.5),(r*1.25,z1-.35),(r*1.9,z1-.12),(r*1.9,z1)]):
        for a,b in zip(e,e[1:]): viereck(k,'metall',[[*(p+a*ra),za],[*(p+b*ra),za],[*(p+b*rb_),zb_],[*(p+a*rb_),zb_]],col)
    stamm_kol(p,r*1.7)
SW=WALL[2]
for a,b in SW.bruecken:
    if b-a>9:   # Gartenstraße: eiserner Fußgängersteg von 1890 auf runden Säulen
        q=steg(SW,a,b,3.3,'eisen')
        if q:
            mi,d0,n0,a_,b_=q; zs=float(hz([mi[0]],[mi[1]])[0]); zd=float(SW.z[(a+b)//2])
            for x in(-1,1):
                m=mi+d0*x*3.6; [saeule(m+n0*y*1.35,.13,float(hz([m[0]],[m[1]])[0])-.3,zd-.5,EIS) for y in(-1,1)]; quader('metall',m,n0,3.3,.22,zd-.56,zd-.30,EIS)
            for i,x in((a_+1,-1),(b_-1,1)): p=SW.p[i]; quader('bruchstein',p,SW.d[i],2.6,4.7,zs-.6,float(SW.z[i])-.02,BS,True); [quader('bruchstein',p+SW.n[i]*y*2.1,SW.d[i],.8,.8,zs-.6,float(SW.z[i])+1.2,BS,True) or quader('stein',p+SW.n[i]*y*2.1,SW.d[i],.96,.96,float(SW.z[i])+1.18,float(SW.z[i])+1.36,DP) for y in(-1,1)]
    else:       # Leinekanal im Süden: gemauerte Bogenbrücke
        q=steg(SW,a-1,b+1,5.2,'stein')
        if q:
            mi,d0,n0,a_,b_=q; zs=float(min(hz(*(mi[:,None]+n0[:,None]*np.linspace(-6,6,13))))); zd=float(SW.z[(a+b)//2])
            for sg in(-1,1): portal(mi+n0*sg*2.62,n0*sg,3.8,max(1.0,zd-zs-.45),zs,b_-a_+.6,zd-zs-.02,tief=1.6)
def kanalportal(punkt,richtung,b,H_auf):
    p=np.array(punkt,float); zs=float(hz([p[0]],[p[1]])[0]); portal(p,richtung,b,2.6,zs-.05,b+4.6,H_auf)
_k0,_k1=np.array([-121.6,461.5]),np.array([-129.4,476.6]); kanalportal(_k0,_k0-_k1,4.2,4.6); kanalportal(_k1,_k1-_k0,4.2,4.6)
# verschlossene Gewölbegänge durch den Wall zum Botanischen Garten
def gang(p,q):
    a=np.array(p,float); b=np.array(q,float); d=(b-a)/np.linalg.norm(b-a); s=np.linspace(-4,9,53); z=np.array([float(hz([a[0]+d[0]*x],[a[1]+d[1]*x])[0]) for x in s]); fuss=float(z[:12].min()); i=int(np.argmax(z>fuss+1.3)) if (z>fuss+1.3).any() else 16; m=a+d*s[i]; portal(m-d*.25,-d,2.1,2.35,fuss-.02,4.4,3.0,(.30,.24,.19))
for p,q in(((81,547),(79,558)),((153,564),(150,575)),((217,566),(221,595))): gang(p,q)
# Bismarckhäuschen am Kanal
if im_ausschnitt(*BISM_P): _q=np.concatenate([s.p for s in WALL]); r_=_q[np.hypot(*(_q-BISM_P).T).argmin()]-BISM_P; stelle('bismarckhaus',BISM_P,math.degrees(math.atan2(r_[1],r_[0]))-70,z=float(min(hz(BISM_P[0]+4.6*np.cos(np.arange(0,6.3,.5)),BISM_P[1]+4.6*np.sin(np.arange(0,6.3,.5)))))+.10); kasten_k(BISM_P,20,7.4,7.4,6); VOLL[(int(BISM_P[0]//6),int(BISM_P[1]//6))].append((*BISM_P,5.2))
print('Wall',dict(WD))
exec(open('gaerten.py').read())
