# ================= Begehbare Häuser: Öffnungen, Räume, Treppen, Möbel =================
# Wird von bauen.py ausgeführt. fas2.py sammelt bei begehbaren Häusern Wände und Öffnungen nur ein (SPAET, OFFEN),
# haus_innen() legt danach die Räume fest, schneidet Türen und Fenster in die Wände und richtet ein.
# Hauskoordinaten: a läuft an der Türfront entlang, b in das Haus hinein, z zählt ab dem Boden vor der Haustür.
# Welche Häuser begehbar sind, steht in begehbar.json. Besteht ein Gebäude aus mehreren Teilen, hängt die Nummer des Teils am Namen (T['nr']).
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
BEGEHBAR=set(json.load(open('begehbar.json')))
_z=collections.Counter(T['id'] for T in TEILE); _n=collections.Counter()
for T in TEILE: i_,z_=T.get('teil') or (_n[T['id']],_z[T['id']]); T['nr']=T['id'] if z_==1 else f"{T['id']}_{i_}"; _n[T['id']]+=1   # Zählung mit den weggelassenen Splittern, sonst verrutschen die Nummern in begehbar.json
for T in TEILE:
    if T['nr'] in BEGEHBAR: T['st']={**T['st'],'begehbar':True}
IMASS=json.load(open('../gen/innen_mass.json')); IMASS['doppel']=[2.04,2.06,1.15]; INNENRAUM=[]
DICKE=.24; HALB=.06; TB=.43; TH=2.0; TRITT=.265; STUFEN=9; LAUF=TRITT*(STUFEN-1)+1.0   # Außenwand, halbe Innenwand, halbe Türbreite, Türhöhe, Stufen je Lauf, Tiefe der Treppe
TAPETE={'streifen':1,'muster':2,'paneel':3,'weiss':4,'sockel':0}
# Öffnung: halbe Breite, Unterkante und Oberkante als Anteil von Breite und Höhe, Rahmen, Scheibe
OEFF=dict(tuer=(.54,0,2.46,'tuerrahmen',None),fenster=(.46,.045,.955,'fensterrahmen','scheibe'),fensterstein=(.455,.035,.965,'steinrahmen','scheibe'),auslage=(.47,.035,.965,'auslagerahmen','schauscheibe'))
RE=lambda a0,b0,a1,b1:box(min(a0,a1),min(b0,b1),max(a0,a1),max(b0,b1))
class Ungeeignet(Exception): pass

def um_tueren(F,u0,z0,u1,z1,b):
    """Waagerechte Balken und der Steinsockel enden links und rechts der Haustür. None: nichts zu tun"""
    if abs(z1-z0)>.01 or z0-b/2>2.5: return None
    t=[(r[2]-.70*r[4],r[2]+.70*r[4]) for r in OFFEN if r[0] is F and r[1]=='tuer' and r[2]-.70*r[4]<max(u0,u1) and r[2]+.70*r[4]>min(u0,u1)]
    if not t: return None
    g=LineString([(min(u0,u1),0),(max(u0,u1),0)]).difference(unary_union([box(p,-1,q,1) for p,q in t])); return [(l.bounds[0],l.bounds[2]) for l in getattr(g,'geoms',[g]) if l.length>.1]

class Haus:
    def __init__(s,T,F,anlauf=0):
        s.T,s.F,s.anlauf=T,F,anlauf; s.o,s.e1,s.e2=F.o.copy(),F.d.copy(),-F.n.copy(); s.netz=collections.defaultdict(list); s.kol=[]; s.teile=collections.defaultdict(list); s.r=rng(T['nr']+'innen'+(str(anlauf) if anlauf else '')); s.raeume=[]; s.lampen=[]; s.tueren=[]; s.scheiben=[]; s.g=-1   # g: Nummer des Raums, zu dem neue Bauteile gehören, -1 Treppe
    def w(s,p):
        p=np.asarray(p,float).reshape(-1,3); return s.o+p[:,:1]*s.e1+p[:,1:2]*s.e2+p[:,2:]*UP
    def v(s,p): p=np.asarray(p,float).reshape(-1,3); return p[:,:1]*s.e1+p[:,1:2]*s.e2+p[:,2:]*UP
    def l(s,p): p=np.asarray(p,float)-s.o; return np.array([p@s.e1,p@s.e2,p[2]])
    def flaeche(s,mat,P,n,uv,col,kol=True):
        """Dreiecke (k,3 Punkte, Hauskoordinaten), Vorderseite in Richtung n"""
        P=np.asarray(P,float).reshape(-1,3,3); uv=np.asarray(uv,float).reshape(-1,3,2); n=np.asarray(n,float); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])@n<0; P=np.where(f[:,None,None],P[:,::-1],P); uv=np.where(f[:,None,None],uv[:,::-1],uv)
        if mat: s.netz[mat].append((s.w(P),np.broadcast_to(s.v(n),(len(P)*3,3)),uv.reshape(-1,2),np.broadcast_to(lin(col),(len(P)*3,3))))
        if kol: s.kol.append(s.w(P))
    def vieleck(s,mat,Q,punkt,n,uv,col,kol=True):
        for q in teile(Q): v,ix=ear(q); X=v[ix].reshape(-1,2); s.flaeche(mat,[punkt(*x) for x in X],n,[uv(*x) for x in X],col,kol)
    def viereck(s,mat,p,n,col,stil=4,kol=True):
        p=np.asarray(p,float); u=p[1]-p[0]; L=np.linalg.norm(u); q=p[3]-p[0]; M=np.linalg.norm(q); uv=np.array([(0,0),(L,0),(L,M),(0,M)])+[64*stil,0]; ix=[0,1,2,0,2,3]; s.flaeche(mat,p[ix],n,uv[ix],col,kol)
    def teil(s,typ,ex,ey,ez,o,c=(1,1,1)): s.teile[(s.g,typ)].append(np.r_[s.v(ex)[0],s.v(ey)[0],s.v(ez)[0],s.w(o)[0],lin(c)])
    def brett(s,p,q,b,h,c,hoch=(0,0,1),typ='brett'):
        """Brett von p nach q, b breit, h dick"""
        p,q,z=np.asarray(p,float),np.asarray(q,float),np.asarray(hoch,float); x=q-p; e=x/np.linalg.norm(x); z=z-e*(z@e); z/=np.linalg.norm(z); y=np.cross(z,e)
        if typ=='balken': s.teil(typ,x,z*h,np.cross(e,z)*b,(p+q)/2+z*h/2,c)   # Rückseite nach oben, dort hat der Balken keine Fläche
        else: s.teil(typ,x,y*b,z*h,(p+q)/2,c)
    def klotz(s,g,z0,z1):
        """Kollision für ein Möbel: Grundfläche g, Höhe z0 bis z1"""
        c=np.array(g.exterior.coords)[:-1]
        for a,b in zip(c,np.roll(c,-1,0)): s.kol.append(s.w([(*a,z0),(*b,z0),(*b,z1),(*a,z0),(*b,z1),(*a,z1)]).reshape(-1,3,3))
        s.kol.append(s.w([(*c[i],z1) for i in(0,1,2,0,2,3)]).reshape(-1,3,3))

# ---------- Grundriss
def luecke(ziel,lo,hi,sperren,halb=.12,sonst=True):
    """Stelle für eine Innenwand, möglichst nah am Ziel, aber nicht vor einem Fenster. Ist keine frei: das Ziel selbst oder None"""
    x=np.arange(lo,max(lo,hi)+.001,.02); gut=[q for q in x if not any(a-halb<q<b+halb for a,b in sperren)]; return min(gut,key=lambda q:abs(q-ziel)) if gut else min(max(ziel,lo),max(lo,hi)) if sonst else None
def teilung(lo,hi,sperren,gross,sonst=True):
    """Innenwände, die einen Streifen in Räume von höchstens gross Metern teilen"""
    n=max(1,math.ceil((hi-lo)/gross-.05)); q=[luecke(lo+(hi-lo)*i/n,lo+(hi-lo)*i/n-.8,lo+(hi-lo)*i/n+.8,sperren,sonst=sonst) for i in range(1,n)]; return [x for x in q if x is not None]
class Plan:
    """Räume eines Hauses. vorn: Türen und Fenster in Front und Rückwand (a von, a bis, in der Front?), seite: links und rechts (b von, b bis, rechts?)"""
    def __init__(s,W,D,I,oeff,zf,dachhoehe,r):
        s.W,s.D,s.I,s.zf,s.dh,s.r=W,D,I,zf,dachhoehe,r; s.vorn=[(o['a']-o['hb'],o['a']+o['hb'],o['b']<D/2,o['typ']) for o in oeff if abs(o['n'][1])>.9]; s.seite=[(o['b']-o['hb'],o['b']+o['hb'],o['a']>W/2) for o in oeff if abs(o['n'][0])>.9]
        s.ad=next(o['a'] for o in oeff if o['typ']=='tuer' and o['haupt']); s.laden=any(o['typ']=='auslage' for o in oeff); s.A0=DICKE-HALB   # A0: die Flurwand fällt mit der Außenwand zusammen
        quer=lambda i,p,q:(lambda b:(b[i],b[i+2]) if len(b) and b[2]>b[0]-1 else (9e9,-9e9))(I.intersection(LineString([p,q])).bounds)   # schiefe Außenwände: wie weit reicht das Haus innen in dieser Tiefe und an dieser Stelle?
        s.ya=np.arange(DICKE+.02,D-DICKE,.1); s.xr=np.nan_to_num(np.array([quer(0,(-1,b),(W+1,b)) for b in s.ya]),nan=0); s.xa=np.arange(DICKE+.02,W-DICKE,.1); s.yr=np.nan_to_num(np.array([quer(1,(a,-1),(a,D+1)) for a in s.xa]),nan=0)
        s.platz=sum(dachhoehe(a,b)-zf[-1]>1.95 for a in np.arange(.6,W-.5,.4) for b in np.arange(.6,D-.5,.4))*.16>7   # lohnt sich der Dachboden?
    def kopffrei(s,x0,x1,bs):
        """Reicht die Höhe unterm Dach für den letzten Treppenlauf? Gibt die Seite des Austritts zurück (False rechts, True links) oder None"""
        z0,z1=s.zf[-2],s.zf[-1]; wf=(x1-x0-2*HALB-.10)/2; m=(z0+z1)/2; bp=bs+TRITT*(STUFEN-1)
        if not s.platz: return None
        for sp in(False,True):
            re_=x0+HALB+wf/2 if sp else x1-HALB-wf/2
            if all(s.dh(re_+e,b)-z>1.93 for e in(-.3,.3) for b,z in((bs-.75,z1),(bs-.3,z1),(bs,z1),((bs+bp)/2,(m+z1)/2),(bp+.4,m))): return sp
    def links(s,b0,b1): return float(s.xr[(s.ya>b0-.1)&(s.ya<b1+.1),0].max(initial=DICKE))-HALB
    def rechts(s,b0,b1): return float(s.xr[(s.ya>b0-.1)&(s.ya<b1+.1),1].min(initial=s.W-DICKE))+HALB
    def hinten(s,x0,x1): return float(s.yr[(s.xa>x0-.1)&(s.xa<x1+.1),1].min(initial=s.D-DICKE))+DICKE
    def lauf(s,lo,x0,x1,ziel):
        """Tiefe, in der die Treppe beginnt: hinter ihr bleibt entweder ein Raumstreifen oder sie steht an der Rückwand"""
        D=s.hinten(x0,x1); ende=D-DICKE-LAUF
        if ende<lo-.001: return None
        k=[b for b in np.arange(lo,ende,.05) if D-DICKE-(b+LAUF)>=1.45]+[ende]; g=[(abs(b-ziel)+(0 if q is not None else 9),b,q) for b in k for q in[s.kopffrei(x0,x1,b)]]; _,b,q=min(g,key=lambda x:x[0]); return b,q
    def stelle(s,links,rechts,x0,x1,y0,lo,ziel):
        """Treppe an diese Stelle legen. links, rechts: liegen dort Zimmer? Sonst steht sie an der Außenwand, auch an einer schiefen"""
        b1=min(ziel+LAUF,s.D-DICKE)
        for _ in range(2):
            if not links: x0=s.links(y0,b1); x1=max(x1,x0+2.42) if rechts else x1
            if not rechts: x1=s.rechts(y0,b1); x0=min(x0,x1-2.42) if links else x0
            l=s.lauf(lo,x0,x1,ziel) if x1-x0>=2.36 else None
            if l is None or b1>=l[0]+LAUF-.05: break
            b1=l[0]+LAUF
        return l and dict(x0=x0,x1=x1,bs=l[0],sp=l[1],be=l[0]+LAUF,streif=s.hinten(x0,x1)-DICKE-l[0]-LAUF>1.3,da=[q for q,z in(('L',links),('R',rechts)) if z])
    def seiten(s,x0,x1,y0,be,da,streif):
        """Räume links und rechts der Treppe ab der Tiefe y0"""
        W,D,h=s.W,s.D,HALB; Z={}; Tn=[]; innen_={}; l_,r_x=(x0+h if 'L' in da else 0),(x1-h if 'R' in da else W)
        if len(da)==2 and s.r.random()<.5: da=da[::-1]
        for i,q in enumerate(da):
            fen=[(a,b) for a,b,g in s.seite if g==(q=='R')]; lo,hi=(DICKE,x0-h) if q=='L' else (x1+h,W-DICKE); sp=teilung(lo,hi,[v[:2] for v in s.vorn],6.4); kan=[lo]+sp+[hi]; kan=kan[::-1] if q=='L' else kan
            if y0==0:
                ziel=be+.12 if i==0 and streif else min(be-.35,D*.5); y1=luecke(ziel,2.6,min(be+1.2 if i==0 and streif else D-2.4,D-2.4),fen) if D-DICKE>5.2 else None; yg=[] if y1 is None else [y1]+teilung(y1,D-DICKE,fen,6.6)
            else: yg=teilung(y0,D-DICKE,fen,6.6)
            ro=[y0]+yg+[D+h]; reihe=[(a+(h if j else 0),b-h) for j,(a,b) in enumerate(zip(ro,ro[1:]))]; innen_[q]=reihe
            for r_,(b0,b1) in enumerate(reihe):
                for c_,(a,e) in enumerate(zip(kan,kan[1:])):
                    p,u=min(a,e),max(a,e); p=0 if p<=DICKE+.01 else p if p in(lo,hi) else p+h; u=W if u>=W-DICKE-.01 else u if u in(lo,hi) else u-h; g=RE(p,b0,u,b1)
                    if i==0 and c_==0 and streif and b1-max(b0,be+2*h)>1.0: x_=x0 if q=='L' else x1; g=unary_union([g,RE(l_,max(b0,be+2*h),r_x,b1),RE(x_-h-.01,max(b0,be+2*h),x_+h+.01,b1)])
                    Z[f'{q}{c_}{r_}']=g
                    if c_: Tn.append((f'{q}{c_-1}{r_}',f'{q}{c_}{r_}',(a,b1-1.0 if r_==0 and y0==0 and len(reihe)>1 else b0+1.0 if b0>0 else (b0+b1)/2),0))
                if r_: Tn.append((f'{q}0{r_-1}',f'{q}0{r_}',((x0-h-.82) if q=='L' else (x1+h+.82),b0-h),1))
        if len(da)==2 and streif:   # Rundgang hinter der Treppe
            x_=x1 if da[0]=='L' else x0; k=[(min(b,d,D-DICKE)-max(a,c,be+2*h),max(a,c,be+2*h),min(b,d,D-DICKE),i,j) for i,(a,b) in enumerate(innen_[da[0]]) for j,(c,d) in enumerate(innen_[da[1]]) if b-max(a,be+2*h)>1.0]; m=max(k,default=(0,))
            if m[0]>1.3: Tn.append((f'{da[0]}0{m[3]}',f'{da[1]}0{m[4]}',(x_,(m[1]+m[2])/2+.05),0))
        return Z,Tn
    def flur_vorn(s):
        """Die Haustür führt in einen Flur mit Treppe, Zimmer links und rechts, vorn und hinten"""
        W,D,h,A0,ad=s.W,s.D,HALB,s.A0,s.ad; k=[]
        for x0 in[A0]+list(np.arange(max(ad-2.6,A0+1.96),ad-.60,.05)):
            for x1 in list(np.arange(ad+.62,min(ad+2.6,W-A0-1.96),.05))+[W-A0]:
                if not 2.36<=x1-x0<=3.3 or x0>ad-.6 or x1<ad+.6: continue
                k.append((abs((x0+x1)/2-ad)*.4+2*abs(x1-x0-2.42)+sum(1.5*(.6+e-p) for q in(x0,x1) if q not in(A0,W-A0) for p,e,*_ in s.vorn if p-.10<q<e+.10),x0,x1))
        aus=None
        for c,x0,x1 in sorted(k)[:12]:
            t=s.stelle(x0>A0+.01,x1<W-A0-.01,x0,x1,0,1.9,D/2-LAUF/2-.15)
            if t and t['x0']<ad-.55 and t['x1']>ad+.55 and (aus is None or c+(t['sp'] is None)*3<aus[0]): aus=(c+(t['sp'] is None)*3,t)
        if aus is None: return None
        def bauen():
            t=aus[1]; x0,x1,bs,be,da=(t[q] for q in('x0','x1','bs','be','da')); Z,Tn=s.seiten(x0,x1,0,be,da,t['streif']); bt=min(1.3,bs-.6); Z['flur']=RE(x0+h,0,x1-h,be); Tn=[('flur',q+'00',(x0 if q=='L' else x1,bt),0) for q in'LR' if q+'00' in Z]+Tn; return dict(x0=x0+h,x1=x1-h,bs=bs,be=be,sp=bool(t['sp']),dach=t['sp'] is not None),[(Z,Tn)]*(len(s.zf)-1)
        return aus[0],bauen
    def laden_vorn(s):
        """Vorn Räume über die ganze Breite (unten der Laden), dahinter Treppe und Zimmer"""
        W,D,h,A0=s.W,s.D,HALB,s.A0; hi=D-DICKE-LAUF-1.12-h
        if hi<2.2: return None
        yv=luecke(min(max(2.8,D*.42),5.6),2.2,hi,[q[:2] for q in s.seite]); b=2.5; k=[(0,A0,A0+b),(0,W-A0-b,W-A0)]+[(.5,x,x+b) for x in np.arange(A0+1.96,W-A0-1.96-b,.2)]; aus=None
        for c,x0,x1 in k:
            rest=max(x0-A0,W-A0-x1)
            if rest<1.96: continue
            t=s.stelle(x0>A0+.01,x1<W-A0-.01,x0,x1,yv+h,yv+h+1.12,yv+h+1.12); c+=s.r.random()*.5+.3*sum(1 for a,e,g in s.seite if (x0==A0 and not g or x1==W-A0 and g) and e>yv)
            if t and (aus is None or c+(t['sp'] is None)*3<aus[0]): aus=(c+(t['sp'] is None)*3,t)
        if aus is None: return None
        def bauen():
            t_=aus[1]; x0,x1,bs,be,da,sp=(t_[q] for q in('x0','x1','bs','be','da','sp')); Z0,T0=s.seiten(x0,x1,yv+h,be,da,t_['streif']); T0=[('flur',next(k for k in(q+'00',) if k in Z0),(x0 if q=='L' else x1,yv+h+.58),0) for q in'LR' if q+'00' in Z0]+T0; ge=[]
            for i in range(len(s.zf)-1):
                Z,Tn=dict(Z0),list(T0); Z['flur']=RE(x0+h,yv+h,x1-h,be); v=teilung(DICKE,W-DICKE,[q[:2] for q in s.vorn if q[2]],10. if i==0 and s.laden else 6.4,sonst=i>0); kan=[0]+v+[W]
                for j,(a,e) in enumerate(zip(kan,kan[1:])):
                    Z[f'V{j}']=RE(a+(h if j else 0),0,e-(h if j<len(v) else 0),yv-h)
                    if j: Tn.append((f'V{j-1}',f'V{j}',(a,yv-1.05),0))
                t=[(abs((max(a+.62,x0+h+.5)+min(e-.62,x1-h-.5))/2-(x0+x1)/2),j,(max(a+.62,x0+h+.5)+min(e-.62,x1-h-.5))/2) for j,(a,e) in enumerate(zip(kan,kan[1:])) if max(a+.62,x0+h+.5)<=min(e-.62,x1-h-.5)]
                if not t: raise Ungeeignet('keine Tür zum Vorderzimmer')
                _,j,x=min(t); Tn.insert(0,('flur',f'V{j}',(x,yv),1)); ge.append((Z,Tn))
            return dict(x0=x0+h,x1=x1-h,bs=bs,be=be,sp=bool(sp),dach=sp is not None),ge
        return aus[0]+(-2 if s.laden else .4),bauen
    def bauen(s,anlauf):
        k=[q for q in(s.flur_vorn(),s.laden_vorn()) if q]
        if not k: raise Ungeeignet('kein Platz für Flur und Treppe')
        return sorted(k,key=lambda q:q[0])[anlauf%len(k)][1]()

def rollen(rs,i,r):
    """Wozu die Räume eines Geschosses dienen: vorn Laden oder Stube, hinten die Küche, der Rest Schlafzimmer und Kammern"""
    vorn=sorted([R for R in rs if R['vorn']],key=lambda R:-R['Q'].area); hint=sorted([R for R in rs if not R['vorn']],key=lambda R:-R['Q'].area); art={}
    if not hint: hint=[vorn.pop()] if len(vorn)>1 else []
    if i==0: erst=['laden' if vorn and vorn[0]['schau'] else 'stube','studierstube','schlafkammer','stube']; dann=['kueche','lager','schlafkammer','lager']
    else: erst=[['wohnzimmer','stube','wohnzimmer'][i%3],['schlafzimmer','studierstube'][int(r.integers(2))],'kinderzimmer','studierstube']; dann=[['kueche','schlafzimmer','schlafkammer','kinderzimmer'],['schlafzimmer','kueche','kinderzimmer','lager'],['schlafzimmer','kinderzimmer','schlafkammer','studierstube']][int(r.integers(2 if i==1 else 3))]
    for l,q in((vorn,erst),(hint,dann)):
        for j,R in enumerate(l): R['art']='laden' if i==0 and R['schau'] and R['vorn'] else q[min(j,3)]

def haus_innen(T,offen,spaet):
    """Bis zu acht Anläufe mit anderem Grundriss, bis jede Tür passt und jeder Raum erreichbar ist. Sonst bleibt das Haus zu."""
    laengen=lambda D:{k:{t:len(l) for t,l in v.items()} for k,v in D.items()}; ks,ki,kk,ko,st=laengen(S),laengen(INS),laengen({0:KOL})[0],len(INNENRAUM),dict(stat); pl={k:list(v['putzloch']) for k,v in INS.items() if 'putzloch' in v}
    for anlauf in range(8):
        try:
            _innen(T,offen,spaet,anlauf); f=INNENRAUM[-1].fehlt
            if not f: return
            grund=f'Raum nicht erreichbar {f[:3]}'
        except Ungeeignet as e: grund=str(e)
        for k,v in pl.items(): INS[k]['putzloch'][:]=v
        for D,alt in((S,ks),(INS,ki)):
            for k in list(D):
                if k not in alt: del D[k]; continue
                for t in list(D[k]):
                    if t not in alt[k]: del D[k][t]
                    else: del D[k][t][alt[k][t]:]
        for k in list(KOL):
            if k not in kk: del KOL[k]
            else: del KOL[k][kk[k]:]
        del INNENRAUM[ko:]; stat.clear(); stat.update(st)
        if anlauf==0 and not grund.startswith(('Tür','Raum','Haustür')): break
    print('UNGEEIGNET',T['nr'],grund)
    for F,typ,u,z,b,h,c,y,t in offen: ins(F.k,typ,F.d*b,-F.n,UP*h,F.p(u,z,y,z+.05),lin(c))
    for art,*a in spaet:
        if art=='flaeche': flaeche(*a[:5],*a[5])
        else: kollision(*a)

def dach_schliessen(H,fp,dachfl):
    """Wo zwei Hausteile zusammenstoßen, fehlt manchen Dächern eine Ecke, dort liegt das Dach des Nachbarn. Im Dachboden sähe man den Himmel.
    Die Dachflächen daneben laufen über dem Loch weiter, nur von innen. Rückgabe wie dachfl"""
    fl=[(q,n) for q,n,_ in dachfl if n[2]>.05]; aus=[]
    if not fl: return aus
    loch=fp.difference(unary_union([Polygon([H.l(x)[:2] for x in r[0]]).buffer(.02) for q,n,r in dachfl if n[2]>.05])).buffer(-.03,join_style=2).buffer(.06,join_style=2)
    for i,(q,n) in enumerate(fl):
        g=loch
        for j,(q2,n2) in enumerate(fl):   # nur dort, wo diese Fläche die niedrigste ist
            k=np.array([n2[0]/n2[2]-n[0]/n[2],n2[1]/n2[2]-n[1]/n[2]]); c=q2@n2/n2[2]-q@n/n[2]; l=np.hypot(*k)
            if i==j or g.is_empty: continue
            if l<1e-6:
                if c<-1e-6 or abs(c)<=1e-6 and j<i: g=Polygon()
                continue
            k,c=k/l,c/l; f=k*c; t=np.array([-k[1],k[0]]); R=300.; g=g.intersection(Polygon([f+t*R,f-t*R,f-t*R-k*R,f+t*R-k*R]))
        for z in teile(g):
            if z.area>.05: e=np.array(shapely.geometry.polygon.orient(z,1).exterior.coords)[:-1]; aus.append((np.array([*e[0],(q@n-e[0]@n[:2])/n[2]]),n,[H.w(np.c_[e,(q@n-e@n[:2])/n[2]])])); stat['Dachboden: Loch im Dach geschlossen']+=1
    return aus
def innenlaeden(H,o,K,q,nr):
    """Geschlossene Innenläden in der Fensteröffnung: zwei Flügel mit je drei Querleisten. q: Mitte der Unterkante auf der Zimmerwand"""
    H.g=nr; t,m=np.array([*K['t'],0]),np.array([*K['m'],0]); h=o['z1']-o['z0']; b=o['hb']; c=(.60,.47,.33)
    for s in(-1,1):
        e=q+t*s*b/2-m*.05; H.brett(e+[0,0,.005],e+[0,0,h-.005],b-.012,.03,c,m)
        for z in(.12,.5,.88): f=e+m*.02+[0,0,h*z]; H.brett(f-t*(b/2-.05),f+t*(b/2-.05),.07,.02,tuple(.9*x for x in c),m)
def _innen(T,offen,spaet,anlauf):
    global DH
    tuer=[r for r in offen if r[1]=='tuer']
    if not tuer: raise Ungeeignet('keine einfache Haustür')
    laenge=lambda F:max((a[5].bounds[2] for a in spaet if a[0]=='flaeche' and a[2] is F.o),default=0)
    F0=max((r[0] for r in tuer),key=lambda F:laenge(F)-(20 if F.strd>12 else 0)); H=Haus(T,F0,anlauf); grund=lambda:max(teile(Polygon([H.l((*p,0))[:2] for p in T['fp'].exterior.coords]).buffer(0).simplify(.05)),key=lambda q:q.area); fp=grund(); H.o=H.w((*fp.bounds[:2],0))[0]; fp=grund(); _,_,W,D=fp.bounds; H.innen=I=fp.buffer(-DICKE,join_style=2)
    if I.geom_type!='Polygon' or min(W,D)<6.3: raise Ungeeignet('zu schmal')
    # ---------- Höhen: Fußboden je Geschoss, Decke darunter 26 cm tiefer
    g=np.concatenate([shapely.get_coordinates(shapely.line_interpolate_point(fp.exterior,np.linspace(0,1,60),normalized=True)),np.array(fp.buffer(-1).exterior.coords)]); m=H.w(np.c_[g,np.zeros(len(g))]); zf=[max(.15,float((hz(m[:,0],m[:,1])-H.o[2]).max())+.03)]+[z+.06 for z in F0.Z]
    if zf[0]>.62: raise Ungeeignet(f'zu steil am Hang')
    dachfl=[(H.l(r[0][0]),(lambda n_:np.array([n_@H.e1,n_@H.e2,n_[2]])*(1 if n_[2]>0 else -1))(newell(r[0])),r) for r in T['roof']]; DT=.22
    dachhoehe=lambda a,b:min((p[2]-((a-p[0])*n[0]+(b-p[1])*n[1])/n[2]-DT/n[2] for p,n,_ in dachfl if n[2]>.05)); DH=H.dh=dachhoehe
    dachfl+=dach_schliessen(H,fp,dachfl)
    while len(zf)>2 and min(dachhoehe(*p) for p in I.exterior.coords)<zf[-1]-.30: zf.pop()   # das Dach reicht in die obersten Zimmer: sie werden zum Dachboden
    if len(zf)<2 or min(np.diff(zf))<2.30: raise Ungeeignet('Geschoss zu niedrig')
    if max(np.diff(zf[:-1] if len(zf)>2 else zf))>3.95: raise Ungeeignet('Geschoss zu hoch für die Treppe')
    kern=Polygon(H.w([(*p,0) for p in I.buffer(-.15).exterior.coords])[:,:2]); u_,o_=H.o[2]+zf[0]+.3,H.o[2]+zf[-1]-.35
    for T2 in TEILE:   # Wände und Dächer von Nachbarteilen, die mitten in den Zimmern stünden
        if T2 is T or T2['fp'].distance(kern)>12: continue
        for fl,art in[(w[0],0) for w in T2['wall']]+[(w[0],1) for w in T2['roof']]:
            X_=np.asarray(fl); g=shapely.convex_hull(shapely.MultiPoint(X_[:,:2]))
            if X_[:,2].min()<o_ and X_[:,2].max()>u_ and shapely.intersects(g,kern) and (g.intersection(kern).length>.25 if not art else g.intersection(kern).area>.25): raise Ungeeignet('Nachbarteil ragt ins Haus')
    # ---------- Öffnungen in Hauskoordinaten
    oeff=[]
    for i,(F,typ,u,z,b,h,c,y,t) in enumerate(offen):
        p=H.l(F.o+F.d*u+UP*z); n=np.array([F.n@H.e1,F.n@H.e2]); hb,z0,z1,rahm,schei=OEFF[typ]; z0,z1=z0*h,z1*h; oeff.append(dict(i=i,F=F,typ=typ,u=u,z=z,breite=b,h_=h,c=c,y=y,a=p[0],b=p[1],n=n,hb=hb*b,z0=p[2]+z0,z1=p[2]+z1,fz0=z+z0,fz1=z+z1,haupt=typ=='tuer' and F is F0,rahm=rahm,schei=schei,auf=False))
    nah=[np.asarray(w[0]) for T2 in TEILE if T2 is not T and T2['fp'].distance(T['fp'])<1 for w in T2['wall']]
    for o in oeff:   # Türen und Fenster, vor oder hinter denen die Wand eines Nachbarteils steht, bleiben zu, schräge Nebentüren an Ecken auch
        F=o['F']; p=F.o+F.d*o['u']+UP*(o['z']+o['h_']/2); o['zu']=o['typ']=='tuer' and not o['haupt'] and .2<abs(o['n'][0])<.97
        for X_ in nah:
            q=X_-p
            if np.abs(q@F.n).max()<.6 and Polygon(np.c_[q@F.d,q[:,2]]).buffer(0).intersection(box(-.3,-.4,.3,.4)).area>.03: o['zu']=True; break
        o['hof']=hof_fenster(F,o['u'],o['z'])   # zum gefüllten Hof geht nichts mehr auf (hoefe.py). Die Möbel stehen trotzdem wie mit Fenster, deshalb zählt es bis zum Einrichten mit
    erste=min((o for o in oeff if o['haupt'] and not o['zu'] and not o['hof']),key=lambda o:abs(o['a']-W/2),default=None)
    if erste is None: raise Ungeeignet('Haustür von einem Nachbarteil verdeckt')
    for o in oeff: o['haupt']=o is erste
    tr,plan=Plan(W,D,I,oeff,zf,dachhoehe,H.r).bauen(anlauf); H.treppe=tr; loch=RE(tr['x0'],tr['bs'],tr['x1'],tr['be']); oben=len(zf)-1 if tr['dach'] else len(zf)-2; ng=len(zf)-2; H.oben=oben
    if not I.buffer(.03).contains(RE(tr['x0'],tr['bs']-.8,tr['x1'],tr['be'])): raise Ungeeignet('Raum für die Treppe fehlt, Wand zu schief')
    H.oben=oben   # oben: oberstes Geschoss, zu dem die Treppe führt
    if oben<1: raise Ungeeignet('nur Erdgeschoss')
    zd=[z-.26 for z in zf[1:]]; H.dach=[]; H.zug=[]; H.klar=[]   # Gauben, Zwerchhaus und Schornstein: innen.gd schneidet ab, was unter die Dachhaut reicht. Der Schornstein geht innen als Mauer weiter
    k0=kach(*T['fp'].centroid.coords[0])
    for k,v in INS.items() if tr['dach'] else ():
        if max(abs(k[0]-k0[0]),abs(k[1]-k0[1]))>1: continue
        for typ in('gaube','zwerch','schornstein'):
            for a in v.get(typ,()):
                p=H.l(a[9:12])
                if not fp.buffer(.6).contains(Point(p[:2])): continue
                k_=[((p-q)@n,n,q) for q,n,r in dachfl if n[2]>.05 and Polygon([H.l(x)[:2] for x in r[0]]).buffer(.7).contains(Point(p[:2]))]
                if k_: s_,n,q=min(k_,key=lambda q:q[0]); H.dach.append((typ,a[9:12],H.v(n)[0],s_)); H.zug+=[p] if typ=='schornstein' else []
    H.tuerplan=[]
    for i,(zonen,itueren) in enumerate(plan):
        rs=[]
        for k_,g in zonen.items():
            q=max(teile(g.intersection(I)),key=lambda q:q.area,default=None)
            if q is None or q.area<(3 if k_!='flur' else 2): raise Ungeeignet('Raum zu klein '+k_)
            rs.append(dict(name=k_,art='flur',i=i,Q=q,z0=zf[i],z1=zd[i],vorn=q.bounds[1]<.6,schau=any(o['typ']=='auslage' and o['b']<.6 and q.buffer(.5).contains(Point(o['a'],o['b'])) for o in oeff)))
        rollen([R for R in rs if R['name']!='flur'],i,H.r); H.raeume+=rs; H.tuerplan.append(itueren)
    if oben>ng: H.raeume.append(dict(name='boden',art='boden',i=oben,Q=I,z0=zf[-1],z1=None)); H.tuerplan.append([])
    for j,R in enumerate(H.raeume): R['nr']=j; R['blick']=[]
    # ---------- Wände, Böden, Decken
    farben=dict(flur=('paneel',[(.80,.74,.60),(.70,.76,.66),(.78,.70,.62)]),laden=('paneel',[(.88,.80,.62),(.74,.80,.70),(.84,.74,.66)]),stube=('streifen',[(.62,.70,.56),(.80,.68,.52),(.60,.66,.72)]),wohnzimmer=('muster',[(.60,.24,.20),(.28,.42,.38),(.30,.36,.50),(.62,.50,.28)]),schlafzimmer=('muster',[(.78,.70,.72),(.70,.76,.78),(.74,.78,.66)]),kinderzimmer=('streifen',[(.86,.80,.62),(.74,.82,.84)]),
      studierstube=('streifen',[(.52,.58,.46),(.60,.48,.40)]),schlafkammer=('streifen',[(.80,.74,.70),(.72,.76,.70)]),kueche=('sockel',[(.90,.87,.76),(.82,.88,.84),(.90,.82,.74)]),lager=('sockel',[(.84,.80,.72)]),boden=('sockel',[(.80,.75,.66)]))
    for R in H.raeume:
        stil,f=farben[R['art']]; col=f[int(H.r.integers(len(f)))]; ds=TAPETE[stil]*64; Q=shapely.geometry.polygon.orient(R['Q'],1); c=np.array(Q.exterior.coords); R['kanten']=[]; z0=R['z0']; dg=R['z1'] is None; hoch=None if dg else R['z1']+.02; H.g=R['nr']
        for p,q in zip(c,c[1:]):
            L=float(np.hypot(*(q-p))); t=(q-p)/max(L,1e-9); m=np.array([-t[1],t[0]])
            if L<.02: continue
            K=dict(p=p,t=t,m=m,L=L,loecher=[],blind=[],fenster=[],tueren=[]); R['kanten'].append(K)
            if dg:
                x=np.linspace(0,L,max(2,int(L/.25)+1)); z=np.array([max(dachhoehe(*(p+t*s_)),z0-.2)+.12 for s_ in x]); w_=Polygon([(0,z0-.05),(L,z0-.05)]+list(zip(x[::-1],z[::-1]))).buffer(0)
            else:
                w_=box(0,z0-.02,L,hoch)
                if R['name']=='flur' and R['i']<oben:   # nur am Treppenloch bis zum nächsten Fußboden, sonst sticht die Kante oben durch die Dielen
                    l_=LineString([p,q]).intersection(loch.buffer(.02)); u_=[float((np.array(x)-p)@t) for x in getattr(l_,'coords',())]
                    if len(u_)>1 and max(u_)-min(u_)>.1: w_=w_.union(box(min(u_),z0-.02,max(u_),zf[R['i']+1]))
            for o in oeff:
                if o['auf'] or o['zu'] or o['n']@m>-.95: continue
                e=np.array([o['a'],o['b']])-p; s_=e@t; ab_=-(e@m); tu=o['typ']=='tuer'
                if not .02<ab_<.8 or s_-o['hb']<.05 or s_+o['hb']>L-.05 or not(-.35<z0-o['z0']<.62 if tu else o['z0']>z0-.2) or o['z1']>(hoch if not dg else dachhoehe(*(p+t*s_))-.05): continue
                if tu and (R['i']>0 or o['z1']-z0<1.80): continue
                if R['name']=='flur' and not RE(tr['x0'],0,tr['x1'],tr['bs']-(.4 if tu else 0)).buffer(.05).contains(Point(p+t*s_)): continue   # am Treppenlauf bleibt das Fenster zu
                if any(b_.intersects(box(s_-o['hb'],o['z0'],s_+o['hb'],o['z1'])) for b_ in K['loecher']+K['blind']): continue
                o['auf']=True; o['raum']=R; o['kante']=K; o['s']=s_; K['blind' if o['hof'] else 'loecher'].append(box(s_-o['hb'],max(o['z0'],z0-.05) if tu else o['z0'],s_+o['hb'],o['z1'])); (K['tueren'] if tu else K['fenster']).append((s_-o['hb'],s_+o['hb'],o['z0']-z0,o))
                if not o['hof']: R['blick'].append((o['F'],o))
            for a_,b_,(x,y),ax in H.tuerplan[R['i']]:
                if R['name'] not in(a_,b_): continue
                e=np.array([x,y])-p; s_=e@t
                if abs(e@m)<.09 and abs(t[ax==0 and 1 or 0])>.9 and TB<s_<L-TB: K['loecher'].append(box(s_-TB-.02,z0-.05,s_+TB+.02,z0+TH+.035)); K['tueren'].append((s_-TB,s_+TB,0,None))   # größer als der starre Rahmen: Der Verzug biegt die Wand, sonst schaut Tapete unter dem Sturz heraus
            if K['loecher']: w_=w_.difference(unary_union(K['loecher']))
            kw=box(0,z0-.02,L,(hoch or z0+2.4)); H.vieleck('innenwand',w_,lambda s_,z:(*(p+t*s_),z),(*m,0),lambda s_,z:(s_+ds,z-z0),col,False); H.vieleck(None,kw.difference(unary_union([box(a_,z0-.1,e_,z0+(max(2.0,o_['z1']-z0) if o_ else TH)) for a_,e_,_,o_ in K['tueren'] if not(o_ and o_['hof'])])),lambda s_,z:(*(p+t*s_),z),(*m,0),lambda s_,z:(0,0),col)
        # Boden und Decke. Flur: ab dem ersten Stock nur vor der Treppe, darüber das Treppenloch
        bo=Q.difference(loch) if R['i']>0 else Q; de=Q.difference(loch) if R['i']<oben else Q; fl='kueche' in R['art']; holzf=(.86,.70,.50) if not dg else (.72,.58,.44)
        H.vieleck('dielen',bo,lambda a,b:(a,b,z0),(0,0,1),(lambda a,b:(a+64*fl,b)) if fl or R['i']%2 else (lambda a,b:(b,a)),(.86,.80,.70) if fl else holzf,False)
        if not dg: H.vieleck('innenwand',de,lambda a,b:(a,b,R['z1']),(0,0,-1),lambda a,b:(a+64*4,b),(.93,.90,.83))
    for i in range(oben+1):   # Kollision: ein durchgehender Boden je Geschoss, an einzelnen Bodenkanten in den Türen bliebe man hängen
        bo=unary_union([R['Q'] for R in H.raeume if R['i']==i]).buffer(HALB+.02,join_style=2).buffer(-HALB-.02,join_style=2); H.vieleck(None,bo.difference(loch) if i else bo,lambda a,b:(a,b,zf[i]),(0,0,1),lambda a,b:(0,0),(1,1,1))
    if erste['auf'] is False: raise Ungeeignet(f"Haustür geht nicht auf, Boden {zf[0]:.2f}")
    lo_=tr['x0'],tr['x1'],tr['bs'],tr['be']; H.g=-1
    for i in range(1,oben+1): H.viereck('innenwand',[(lo_[0],lo_[2],zd[i-1]),(lo_[1],lo_[2],zd[i-1]),(lo_[1],lo_[2],zf[i]),(lo_[0],lo_[2],zf[i])],(0,1,0),(.60,.44,.30),4,False)
    # ---------- Haustüren und Fenster: Laibung nach außen, Rahmen in die Fassade
    for o in oeff:
        if o['hof']: o['auf']=False
        F=o['F']; k=F.k; M=lambda typ,u,b,h:INS[k][typ].append(np.r_[F.d*b,-F.n,UP*h,F.p(u,o['z'],o['y'],o['z']+.05),lin(o['c'])])
        if o['hof']=='weg': stat['Öffnung hinter Hinterhaus']+=1; continue
        if not o['auf']: ins(k,o['typ'],F.d*o['breite'],-F.n,UP*o['h_'],F.p(o['u'],o['z'],o['y'],o['z']+.05),lin(o['c'])); stat['Öffnung bleibt zu']+=1; continue
        if 'putzloch' in INS[k]: INS[k]['putzloch'][:]=[a for a in INS[k]['putzloch'] if not(abs((a[9:12]-F.o)@F.n)<.3 and abs((a[9:12]-F.o)@F.d-o['u'])<o['hb']+np.linalg.norm(a[:3])/2 and o['fz0']-np.linalg.norm(a[6:9])<a[11]-F.o[2]<o['fz1']+np.linalg.norm(a[6:9]))]   # sonst schwebt der Putzfleck in der Öffnung
        K,R=o['kante'],o['raum']; tu=o['typ']=='tuer'; H.g=R['nr']; m3=np.array([*K['m'],0]); z0=max(o['z0'],R['z0']) if tu else o['z0']; ec=[]
        for du,z in((-1,z0),(1,z0),(1,o['z1']),(-1,o['z1'])):
            a=H.l(F.p(o['u']+du*o['hb'],0,0,o['fz0']+.05)); a[2]=z; i_=a+m3*((np.array([*K['p'],0])-a)@m3); ec.append((a,i_))
        mi=np.mean([(a+i_)/2 for a,i_ in ec],0)
        for j in range(4):
            (a,i_),(c_,d_)=ec[j],ec[(j+1)%4]; n=np.cross(c_-a,i_-a); n/=np.linalg.norm(n); n=n if n@(mi-(a+d_)/2)>0 else -n; H.viereck('dielen' if j==0 and tu else 'innenwand',[a,c_,d_,i_],n,(.80,.64,.46) if j==0 and tu else (.95,.92,.85),0 if j==0 and tu else 4,not(tu and j==2))
        q=(ec[0][1]+ec[1][1])/2
        if tu:
            M('tuerrahmen',o['u'],o['breite'],o['h_']); INS[k]['tuerblatt'].append(np.r_[F.d*o['breite'],-F.n,UP*o['h_'],F.p(o['u']-.54*o['breite'],o['z'],.0,.05),lin(o['c'])])
            a,c_=ec[0][0],ec[1][0]; tief=z0-o['z0']; H.viereck('innenwand',[a-[0,0,.2+tief],c_-[0,0,.2+tief],c_,a],-m3,(.72,.70,.66),4,False); aus=-(m3*1.35+[0,0,1])*(tief+.45); H.viereck(None,[a,c_,c_+aus,a+aus],(0,0,1),(1,1,1))
            for j in range(st_:=max(0,math.ceil((tief-.20)/.17))): zo=o['z']+tief-.03-.17*j; F.balken(o['u']-.72,zo-.2,o['u']+.72,zo-.2,.4,.34+.28*j,(.86,.82,.76),'stein')   # Stufen vor der Tür, wenn der Boden drinnen höher liegt
            H.tueren.append(dict(pos=H.w((a+c_)/2)[0],n=F.n,k=k,i=len(INS[k]['tuerblatt'])-1)); H.teil('zarge',np.array([*K['t'],0])*1.25*o['breite'],m3,(0,0,(o['z1']-z0)/2.03),(*q[:2],z0),(.62,.46,.32)); H.haupt=(q[:2],K['m'],z0) if o is erste else getattr(H,'haupt',None)
        else:
            M(o['rahm'],o['u'],o['breite'],o['h_']); M(o['schei'],o['u'],o['breite'],o['h_']); H.scheiben.append((k,o['schei'],len(INS[k][o['schei']])-1)); H.klar.append((o,K,R,q)); o['innen']=q
            if o['typ']=='auslage': H.teil('brett',np.array([*K['t'],0])*(2*o['hb']+.1),m3*.2,(0,0,.04),q+m3*.06-[0,0,.02],(.93,.91,.85))
            else: H.teil('fensterbrett',-np.array([*K['t'],0])*2*o['hb'],-m3,(0,0,o['z1']-o['z0']),q,(.93,.91,.85))
    def ausschnitt(o_,d,kol):
        """Offene Türen und Fenster in dieser Wand und in allem, was gleich davor oder dahinter parallel liegt (manche Fronten haben zwei Schichten)"""
        l_=[]
        for o in oeff:
            F=o['F']; e=o_-F.o
            if not o['auf'] or kol and o['typ']!='tuer' or F.o is not o_ and (abs(d@F.d)<.985 or abs(e@F.n)>1.0): continue
            m_=F.o+F.d*o['u']; u=(m_-o_)@d; dz=F.o[2]-o_[2]
            if F.o is not o_ and abs((m_-o_-d*u)@F.n)>.5: continue
            l_.append(box(u-o['hb'],o['fz0']+dz if not kol else dz-.25,u+o['hb'],dz+(max(o['fz1'],o['fz0']+o['raum']['z0']-o['z0']+2.0) if kol else o['fz1'])))   # über der Haustür mindestens 2 m frei, sonst stößt man auf der Schwelle mit dem Kopf an
        return unary_union(l_) if l_ else None
    for art_,*a in spaet:
        if art_=='flaeche': k,o_,d,n,Q,rest_=a
        else: k,o_,d,Q=a
        l_=ausschnitt(o_,d,art_!='flaeche'); Q=Q.difference(l_) if l_ is not None else Q
        if Q.is_empty: continue
        if art_=='flaeche': flaeche(k,o_,d,n,Q,*rest_)
        else: kollision(k,o_,d,Q)
    # ---------- Dach von innen
    HO=(.44,.32,.23); H.g=len(H.raeume)-1
    for p,n,r in dachfl if tr['dach'] else ():   # windschiefes Dach: die Schalung liegt unter dem tiefsten Eckpunkt
        if n[2]<.05: continue
        ri=np.array([H.l(x) for x in r[0]]); ab=p@n-(ri@n).min(); P=ri-n*(ab+.10 if .2<ab<.6 else DT); h_=np.cross((0,0,1),n); h_=h_/max(np.linalg.norm(h_),1e-9) if n[2]<.99 else np.array([1.,0,0]); v_=np.cross(n,h_); q=Polygon(np.c_[(P-P[0])@h_,(P-P[0])@v_]).buffer(0)
        if q.is_empty: continue
        H.vieleck('dielen',q,lambda x,y:tuple(P[0]+h_*x+v_*y),-n,lambda x,y:(x,y),(.62,.48,.35)); q=max(teile(q),key=lambda g:g.area); x0,y0,x1,y1=q.bounds; m_=max(2,int((x1-x0)/1.0))
        for i in range(m_):
            l_=q.buffer(-.02).intersection(LineString([(x0+(x1-x0)*(i+.5)/m_,-99),(x0+(x1-x0)*(i+.5)/m_,99)]))
            for l_ in getattr(l_,'geoms',[l_]):
                if l_.is_empty or l_.length<.3: continue
                (a,b),(c_,d)=l_.coords[0],l_.coords[-1]; f=lambda x,y:P[0]+h_*x+v_*y-n*.06; H.brett(f(a,b),f(c_,d),.13,.13,HO,n,'balken')
    treppen(H,zf,oben); innentueren(H,zf); einrichten(H,zf); wege(H,loch,zf,oben)
    H.fp=fp; H.zf=zf; H.dachfl=dachfl; INNENRAUM.append(H); stat['begehbar']+=1; print('begehbar',T['nr'],'Räume',len(H.raeume),'Öffnungen auf',sum(o['auf'] for o in oeff),'von',len(oeff),'Dachboden' if tr['dach'] else 'ohne Dachboden','Boden',round(zf[0],2))
    H.info=dict(raeume=len(H.raeume),auf=sum(o['auf'] for o in oeff),alle=len(oeff),dach=tr['dach'],zf0=zf[0],W=W,D=D,stock=oben,fehlt=H.fehlt)

def treppen(H,zf,oben):
    H.g=-1; t=H.treppe; x0,x1,bs,be=t['x0'],t['x1'],t['bs'],t['be']; wf=(x1-x0-.10)/2; bp=bs+TRITT*(STUFEN-1); LI,RI=(x0,x0+wf),(x1-wf,x1); mi=(x0+x1)/2; SO=(.66,.48,.32); WA=(.50,.35,.24); GE=(.58,.40,.27); li=LI[1]-.02; re_=RI[0]+.02
    if t['sp']: LI,RI=RI,LI; li,re_=re_,li   # Austritt links
    for i in range(oben):
        z0,z1=zf[i],zf[i+1]; r=(z1-z0)/(2*STUFEN); zp=z0+r*STUFEN
        for (u0,u1),b0,s_,za in((LI,bs,1,z0),(RI,bp,-1,zp)):
            m=(u0+u1)/2
            for k_ in range(1,STUFEN+1):
                z=za+k_*r; b1=b0+s_*(k_-1)*TRITT
                if k_<STUFEN: H.teil('brett',(wf-.04,0,0),(0,TRITT+.035,0),(0,0,.045),(m,b1+s_*(TRITT/2-.017),z-.022),SO)
                H.teil('brett',(wf-.04,0,0),(0,.022,0),(0,0,r),(m,b1+s_*.011,z-r/2-.02),(.80,.68,.52))
            e=b0+s_*(STUFEN-1)*TRITT; ze=za+STUFEN*r
            for u in(u0+.02,u1-.02): H.brett((u,b0-s_*.06,za+r*.35),(u,e+s_*.02,ze-r*.55),.045,.32,WA)
            un=[(u0,b0+s_*.30,za-.02),(u1,b0+s_*.30,za-.02),(u1,e,ze-r-.24),(u0,e,ze-r-.24)]; H.viereck('innenwand',un,np.array([0,s_*(ze-za),-abs(e-b0)])/math.hypot(ze-za,e-b0),(.90,.86,.78))
            H.viereck(None,[(u0,b0-s_*TRITT,za),(u1,b0-s_*TRITT,za),(u1,e,ze),(u0,e,ze)],(0,0,1),(1,1,1))   # Rampe über die Stufenkanten, endet genau am Absatz
        H.vieleck('dielen',RE(x0,bp,x1,be),lambda a,b:(a,b,zp),(0,0,1),lambda a,b:(a,b),(.80,.62,.43)); H.vieleck('innenwand',RE(x0,bp,x1,be),lambda a,b:(a,b,zp-.2),(0,0,-1),lambda a,b:(a+256,b),(.90,.86,.78)); H.viereck('innenwand',[(x0,bp,zp-.2),(x1,bp,zp-.2),(x1,bp,zp),(x0,bp,zp)],(0,-1,0),(.60,.44,.30),4,False)   # ohne Kollision, sonst bleibt man an der Kante hängen
        # Geländer zwischen den Läufen und unsichtbare Sperre
        for u,b0,b1,za,ze in((li,bs,bp,z0+r,zp),(re_,bp,bs,zp+r,z1)):
            H.brett((u,b0,za+.88),(u,b1,ze+.88),.06,.05,GE); n=10
            for j in range(n): f=(j+.5)/n; H.teil('baluster',(1,0,0),(0,1,0),(0,0,.90),(u,b0+(b1-b0)*f,za+(ze-za)*f-.03),GE)
        for u,b,z in((li,bs-.03,z0),(mi,bp+.03,zp),(re_,bs-.03,z1)): H.teil('pfosten',(1,0,0),(0,1,0),(0,0,1),(u,b,z),GE)
        H.viereck(None,[(mi,bs-.05,z0-.05),(mi,bp+.05,z0-.05),(mi,bp+.05,zp+1.0),(mi,bs-.05,z1+1.0)],(1,0,0),(1,1,1))
    # Geländer oben: quer über dem ersten Lauf, unterm Dach rund um das Treppenloch, der Austritt bleibt frei
    z=zf[oben]; quer=((x0-.03,bs-.03),(li,bs-.03)) if not t['sp'] else ((li,bs-.03),(x1+.03,bs-.03))
    for a,b in(quer,)+((((x0-.03,bs),(x0-.03,be+.03)),((x0-.03,be+.03),(x1+.03,be+.03)),((x1+.03,be+.03),(x1+.03,bs))) if t['dach'] else ()):
        a,b=np.array(a),np.array(b); L=np.hypot(*(b-a)); n=max(2,int(L/.21)); H.brett((*a,z+.92),(*b,z+.92),.06,.05,GE); H.viereck(None,[(*a,z-.1),(*b,z-.1),(*b,z+1.05),(*a,z+1.05)],(*(np.array([-(b-a)[1],(b-a)[0]])/L),0),(1,1,1))
        for j in range(n): H.teil('baluster',(1,0,0),(0,1,0),(0,0,.92),(*(a+(b-a)*(j+.5)/n),z),GE)
        for q in(a,b): H.teil('pfosten',(1,0,0),(0,1,0),(0,0,1),(*q,z),GE)

def innentueren(H,zf):
    """Rahmen und offen stehende Türblätter, die Blätter halten die Wand dahinter frei"""
    H.sperr=collections.defaultdict(list); H.durch={i:[(x,y,ax) for _,_,(x,y),ax in tp] for i,tp in enumerate(H.tuerplan)}
    for i,tp in enumerate(H.tuerplan):
        for a_,b_,(x,y),ax in tp:
            e=np.array([1.,0]) if ax else np.array([0,1.]); n=np.array([-e[1],e[0]]); f=(.90,.87,.79) if i>0 else (.60,.44,.30); rs=[R for R in H.raeume if R['i']==i and R['name'] in(a_,b_)]
            if len(rs)<2 or any(not any(p<s_<q and o is None for K in R['kanten'] if abs((np.array([x,y])-K['p'])@K['m'])<.09 for s_ in[(np.array([x,y])-K['p'])@K['t']] for p,q,_,o in K['tueren']) for R in rs): raise Ungeeignet(f'Tür {a_}-{b_} passt nicht')
            H.g=next(R['nr'] for R in rs if R['name']==(b_ if a_=='flur' else a_)); H.teil('zarge',(*e,0),(*n,0),(0,0,1),(x,y,zf[i]),f)
            ec=lambda z,h=.005:[(x+e[0]*u*TB+n[0]*v*(HALB+h),y+e[1]*u*TB+n[1]*v*(HALB+h),zf[i]+z) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]; H.viereck('dielen',ec(-.002),(0,0,1),(.70,.54,.38),0,False); H.viereck('dielen',ec(1.95,.028),(0,0,-1),f,0,False); [H.viereck('dielen',[ec(z,.028)[i_] for z,i_ in q_],(*(n*v_),0),f,0,False) for v_,q_ in((-1,((1.95,0),(1.95,1),(2.06,1),(2.06,0))),(1,((1.95,3),(1.95,2),(2.06,2),(2.06,3))))]   # Schwelle und Türsturz, ohne Kollision, sonst bleibt man an der Kante hängen. Der Sturz ist ein Kasten, der Rahmen dahinter ist starr und stünde sonst über einem Spalt
            for R in rs:
                if R['name']!=(b_ if a_=='flur' else a_): continue
                m=n if R['Q'].contains(Point(np.array([x,y])+n*.4)) else -n
                for s_ in((-1,1) if H.r.random()<.5 else (1,-1)):
                    fuss=np.array([x,y])+e*s_*TB; g=Polygon([fuss+m*.05,fuss+e*s_*.92+m*.05,fuss+e*s_*.92+m*.34,fuss+m*.34])
                    K=next((K for K in R['kanten'] if K['m']@m>.9 and abs((np.array([x,y])-K['p'])@K['m'])<.1),None)
                    if K is None or not R['Q'].buffer(.03).contains(g): continue
                    u0,u1=sorted(((fuss-K['p'])@K['t'],(fuss+e*s_*.9-K['p'])@K['t']))
                    if any(p<u1-.02 and q>u0+.02 for p,q,*_ in K['fenster']+K['tueren']): continue
                    w_=math.radians(14); d=e*s_*math.cos(w_)+m*math.sin(w_); q=np.cross((0,0,1),(*d,0)); H.g=R['nr']; H.teil('innentuer',(*d,0),q,(0,0,1),(*(fuss+m*.10),zf[i]),f); H.sperr[id(R)].append(g); break

def einrichten(H,zf):
    """Wenige, klare Möbel je Raum, viel freier Boden (Joshua: weniger ist mehr)"""
    r=H.r; HK=(1,1,1); BUNT_=[(1,1,1),(1.0,.80,.76),(.80,.90,1.0),(.86,.96,.82),(1.0,.90,.70)]; stoff=BUNT_[int(r.integers(5))]; sofaf=[(1,1,1),(2.0,.75,.62),(1.0,.95,1.9),(1.9,1.35,.75)][int(r.integers(4))]; holz=[(1,1,1),(.82,.74,.70),(1.18,1.12,1.0)][int(r.integers(3))]
    for R in H.raeume:
        H.g=R['nr']; Q,z0=R['Q'],R['z0']; belegt=list(H.sperr[id(R)]); fest=[]; hohe=[]; stand=[]
        for K in R['kanten']:
            for a,b,_,o in K['tueren']:
                c=K['p']+K['t']*(a+b)/2; belegt.append(Polygon([K['p']+K['t']*(a-.04),K['p']+K['t']*(b+.04),K['p']+K['t']*(b+.04)+K['m']*1.0,K['p']+K['t']*(a-.04)+K['m']*1.0])); stand.append(c+K['m']*.5)
        t=H.treppe
        if R['name']=='flur': belegt.append(RE(t['x0'],t['bs']-.75,t['x1'],t['be']))
        for p in H.zug if R['z1'] is None else ():
            g=RE(p[0]-.3,p[1]-.3,p[0]+.3,p[1]+.3)
            if Q.contains(g) and not g.intersects(RE(t['x0']-.9,t['bs']-1.2,t['x1']+.9,t['be']+.5)) and not any(g.intersects(x) for x in belegt):
                c=np.array(shapely.geometry.polygon.orient(g,1).exterior.coords); belegt.append(g); fest.append(g); H.klotz(g,z0,z0+3)
                for a_,b_ in zip(c,c[1:]): H.viereck('innenwand',[(*a_,z0),(*b_,z0),(*b_,DH(*b_)+.1),(*a_,DH(*a_)+.1)],(b_[1]-a_[1],a_[0]-b_[0],0),(.84,.79,.70),4,False)
        if R['name']=='boden': belegt.append(RE(t['x0']-.95,t['bs']-1.1,t['x1']+.95,t['be']+.6)); stand.append(np.array([(t['x0']+.5) if t['sp'] else (t['x1']-.5),t['bs']-.5]))
        R['stand']=stand; dg=R['z1'] is None
        def frei(g,neu=None):
            if not Q.buffer(.015).contains(g) or any(g.intersection(x).area>1e-3 for x in belegt): return False
            if neu is not None or len(stand)<1: return True
            f=Q.buffer(-.36).difference(unary_union([x.buffer(.37) for x in fest+[g]])); t_=teile(f); k_=[next((i for i,q in enumerate(t_) if q.distance(Point(p))<.12),-1) for p in stand]; return k_[0]>=0 and len(set(k_))==1 and t_[k_[0]].area>.9*f.area
        def ab(K,s,b,t,y=.03): p=K['p']+K['t']*s; return Polygon([p-K['t']*b/2+K['m']*y,p+K['t']*b/2+K['m']*y,p+K['t']*b/2+K['m']*(t+y),p-K['t']*b/2+K['m']*(t+y)])
        def wand(typ,gern='',c=HK,kol=True):
            b,t,h=IMASS[typ]; k_=[]
            for K in R['kanten']:
                for s in np.arange(b/2+.03,K['L']-b/2-.02,.12):
                    if any(h>zs-.04 and p-.12<s+b/2 and q+.12>s-b/2 for p,q,zs,_ in K['fenster']) or any(p-.14<s+b/2 and q+.14>s-b/2 for p,q,*_ in K['tueren']): continue
                    if dg and any(DH(*(K['p']+K['t']*(s+e*b/2)+K['m']*.05))-z0<h+.05 for e in(-1,1)): continue
                    w=r.random()*.5; ec=min(s-b/2,K['L']-s-b/2); fe=min([abs((p+q)/2-s) for p,q,*_ in K['fenster']],default=9)
                    if gern=='ecke': w+=2.2*min(ec,1.5)
                    if gern=='fenster': w+=min(fe,4)
                    if gern=='mitte': w+=abs(s-K['L']/2)-.3*min(K['L'],6)
                    k_.append((w,s,K))
            for w,s,K in sorted(k_,key=lambda q:q[0])[:40]:
                g=ab(K,s,b,t)
                if not frei(g,None if kol else 1): continue
                p=K['p']+K['t']*s+K['m']*.03; e1,e2=-np.array([*K['t'],0]),-np.array([*K['m'],0])
                for x in(-.51,.51) if typ=='doppel' else (0,): H.teil('bett' if typ=='doppel' else typ,e1,e2,(0,0,1),(*(p+K['t']*x),z0),c)
                belegt.append(g)
                if kol: fest.append(g); H.klotz(g,z0,z0+min(h,2.1))
                if h>1.05: hohe.append((K,s-b/2,s+b/2))
                return K,s,p
        def mitte(typ,c=HK,stuehle=4,rand=.6):
            b,t,h=IMASS[typ]; x0,y0,x1,y1=Q.bounds; k_=[]; cx,cy=Q.centroid.coords[0]
            for d in(0,1):
                for x in np.arange(x0+.4,x1-.3,.2):
                    for y in np.arange(y0+.4,y1-.3,.2):
                        g=RE(x-b/2,y-t/2,x+b/2,y+t/2) if not d else RE(x-t/2,y-b/2,x+t/2,y+b/2)
                        if Q.contains(g.buffer(rand,join_style=2)): k_.append((math.hypot(x-cx,y-cy)+r.random()*.3,x,y,d,g))
            for _,x,y,d,g in sorted(k_,key=lambda q:q[0])[:40]:
                if not frei(g): continue
                e1,e2=((1,0,0),(0,1,0)) if not d else ((0,1,0),(-1,0,0)); e1,e2=np.array(e1,float),np.array(e2,float); o=np.array([x,y,z0]); H.teil(typ,e1,e2,(0,0,1),o+e2*t/2,c); belegt.append(g); fest.append(g); H.klotz(g,z0,z0+h)
                for sx,sy in((0,-1),(0,1),(-1,0),(1,0))[:stuehle]:
                    v=e1*sx*(b/2+.02)+e2*sy*(t/2+.02); n=v/np.linalg.norm(v); p=o+v+n*.26; f=RE(p[0]-.24,p[1]-.24,p[0]+.24,p[1]+.24)
                    if not Q.contains(f) or any(f.intersection(x_).area>.01 for x_ in belegt): continue
                    w_=r.uniform(-.2,.2); c_,s_=math.cos(w_),math.sin(w_); n_=np.array([n[0]*c_-n[1]*s_,n[0]*s_+n[1]*c_,0]); H.teil('zimmerstuhl',np.cross(n_,(0,0,1)),n_,(0,0,1),p+n_*.22,c); belegt.append(f)
                return o
        def haengen(typ,z,b=.35):
            k_=[]
            for K in R['kanten']:
                for s in np.arange(.55,K['L']-.5,.15):
                    if any(p-b-.12<s<q+b+.12 for p,q,*_ in K['fenster']+K['tueren']) or any(K is k2 and p-b<s<q+b for k2,p,q in hohe): continue
                    if dg and DH(*(K['p']+K['t']*s+K['m']*.05))-z0<z+.4: continue
                    if R['name']=='flur' and (K['p']+K['t']*s)[1]>t['bs']-.1: continue
                    k_.append((r.random()+.15*abs(s-K['L']/2),s,K))
            if k_: _,s,K=min(k_,key=lambda q:q[0]); hohe.append((K,s-.25,s+.25)); H.teil(typ,-np.array([*K['t'],0]),-np.array([*K['m'],0]),(0,0,1),(*(K['p']+K['t']*s+K['m']*.005),z0+z))
        a,A_=R['art'],Q.area; bild=lambda:haengen(f'bild{1+int(r.integers(3))}',1.62)
        if a=='flur':
            if R['i'] and r.random()<.5: bild()
        elif a=='laden': wand('schrank','mitte',holz); (wand('schrank','mitte',holz) if A_>14 else None); mitte('zimmertisch',holz,1); (mitte('zimmertisch',holz,0) if A_>32 else None); haengen('wanduhr',1.75,.25)
        elif a=='stube': mitte('zimmertisch',holz,4 if A_>13 else 2); wand(['kommode','schrank'][int(r.integers(2))],'mitte',holz); (haengen('wanduhr',1.75,.25) if r.random()<.5 else None); bild()
        elif a=='wohnzimmer': wand('sofa','mitte',sofaf); mitte('zimmertisch',holz,2); (wand('kommode','ecke',holz) if A_>15 else None); (haengen('wanduhr',1.75,.25) if r.random()<.4 else None); bild(); (bild() if A_>18 else None)
        elif a=='schlafzimmer': (A_>10.5 and wand('doppel','mitte',stoff)) or wand('bett','ecke',stoff); wand('schrank','ecke',holz); bild()
        elif a in('kinderzimmer','schlafkammer'): wand('bett','ecke',stoff); (wand('bett','ecke',stoff) if a=='kinderzimmer' and A_>13 else None); wand('kommode','',holz); (bild() if a=='kinderzimmer' else None)
        elif a=='studierstube':
            q=wand('zimmertisch','fenster',holz)
            if q: K,s,p=q; n=np.array([*K['m'],0]); H.teil('zimmerstuhl',np.array([*K['t'],0]),n,(0,0,1),np.array([*p,z0])+n*1.30,holz); belegt.append(ab(K,s,.6,.5,.83))
            wand('schrank','ecke',holz); bild()
        elif a=='kueche': wand('herd','ecke'); mitte('zimmertisch',holz,2,.5); (wand('schrank','mitte',holz) if A_>11 else None)
        elif a=='lager': wand('schrank','ecke',holz)
        elif a=='boden' and r.random()<.5: wand('kommode','mitte',holz)
        # Vorhänge in den Wohn- und Schlafräumen
        vor=[(.93,.90,.82),(.74,.36,.30),(.52,.62,.50),(.86,.74,.50)][int(r.integers(4))]
        for K in R['kanten']:
            for p,q,zs,o in K['fenster']:
                if o['hof']: continue
                if a in('stube','wohnzimmer','schlafzimmer','studierstube','kinderzimmer') and o['typ']!='auslage' and p>.32 and q<K['L']-.32: H.teil('gardine',-np.array([*K['t'],0])*(q-p),-np.array([*K['m'],0]),(0,0,o['z1']-o['z0']),o['innen'],vor)
        # Licht: eine Deckenlampe je Raum, im Dach am First
        g=max(teile(Q.difference(RE(t['x0']-.1,t['bs'],t['x1']+.1,t['be']))),key=lambda q:q.area) if R['name'] in('flur','boden') else Q; c=g.centroid if g.contains(g.centroid) else g.representative_point(); zl=R['z1'] if not dg else min(DH(c.x,c.y),z0+3.0)
        H.teil('pendel',(1,0,0),(0,1,0),(0,0,1),(c.x,c.y,zl)); H.lampen.append((*H.w((c.x,c.y,zl-.70))[0],R['nr'],Q.area)); R['fest']=fest
        if a in('laden','kueche'):   # Balkendecke
            x0,y0,x1,y1=g.bounds; quer=(x1-x0)<(y1-y0); n=max(1,int(((y1-y0) if quer else (x1-x0))/1.1))
            for i in range(n):
                s=(y0 if quer else x0)+((y1-y0) if quer else (x1-x0))*(i+.5)/n; l_=g.intersection(LineString([(x0-1,s),(x1+1,s)] if quer else [(s,y0-1),(s,y1+1)]))
                for l_ in getattr(l_,'geoms',[l_]):
                    if l_.length>.4: H.brett((*l_.coords[0],R['z1']-.07),(*l_.coords[-1],R['z1']-.07),.15,.15,(.42,.30,.21),typ='balken')

def wege(H,loch,zf,oben):
    """Laufweg für tests/innen.gd: von der Straße durch jeden Raum bis nach oben, an den Möbeln vorbei"""
    t=H.treppe; wf=(t['x1']-t['x0']-.10)/2; li,re_=t['x0']+wf/2,t['x1']-wf/2; bp=t['bs']+TRITT*(STUFEN-1); H.weg=[]; H.fehlt=[]; L0,L1=t['x0'],t['x0']+wf
    if t['sp']: li,re_=re_,li; L0,L1=t['x1']-wf,t['x1']
    X0,Y0,X1,Y1=H.innen.bounds; q=.08 if H.innen.area<140 else .1; nx,ny=int((X1-X0)/q)+1,int((Y1-Y0)/q)+1; xx,yy=np.meshgrid(X0+np.arange(nx)*q,Y0+np.arange(ny)*q,indexing='ij'); id_=np.arange(nx*ny).reshape(nx,ny)
    (hx,hy),hm,hz0=H.haupt; hp=np.array([hx,hy]); ort=hp+hm*.45; H.weg+=[(*(hp-hm*1.75),0.),(*(hp-hm*.35),zf[0]),(*ort,zf[0])]
    for i in range(oben+1):
        rs=[R for R in H.raeume if R['i']==i]; fl=unary_union([R['Q'] for R in rs]+[RE(x-(.12 if not ax else TB),y-(.12 if ax else TB),x+(.12 if not ax else TB),y+(.12 if ax else TB)) for x,y,ax in H.durch[i]]); f=fl.buffer(-.37).difference(unary_union([x.buffer(.365) for R in rs for x in R['fest']]+([loch.buffer(.3)] if i>0 else [RE(t['x0'],t['bs']-.1,t['x1'],t['be'])])+([RE(L0-.4,t['bs']-.4,L1+.1,t['bs'])] if i==oben else [])))
        M=shapely.contains_xy(f,xx,yy)
        if rs[0]['z1'] is None: M&=np.vectorize(lambda a,b:DH(a,b)-zf[i]>2.12)(xx,yy)   # Kapsel 1,8 m hoch, an der Schräge stößt schon die Schulter an
        if not M.any(): H.fehlt.append((i,'alles')); return
        va,na,ge=[],[],[]
        for dx,dy in((1,0),(0,1),(1,1),(1,-1)):
            a=(slice(0,nx-dx),slice(max(0,-dy),ny-max(0,dy))); b=(slice(dx,nx),slice(max(0,dy),ny-max(0,-dy))); k_=M[a]&M[b]; va.append(id_[a][k_]); na.append(id_[b][k_]); ge.append(np.full(k_.sum(),math.hypot(dx,dy)))
        va,na,ge=map(np.concatenate,(va,na,ge)); G_=coo_matrix((ge,(va,na)),shape=(nx*ny,nx*ny)).tocsr(); P_=np.c_[xx.ravel(),yy.ravel()]; mi=np.where(M.ravel())[0]; nah=lambda p:mi[np.hypot(*(P_[mi]-p).T).argmin()]
        start=nah(ort); d=dijkstra(G_,directed=False,indices=start); reihe=[]   # Reihenfolge der Räume: erst die nahen, am Ende zur Treppe
        for R in rs:
            if R['name']=='flur': continue
            k_=mi[np.isfinite(d[mi])]; k_=k_[shapely.contains_xy(R['Q'],*P_[k_].T)]
            if not len(k_) or len(k_)*q*q<.25*f.intersection(R['Q']).area and R['z1'] is not None or len(k_)*q*q<.6: H.fehlt.append((i,R['name'],R['art'])); continue
            z=k_[np.min([np.hypot(*(P_[k_]-w_).T) for w_ in R['stand']] or [np.zeros(len(k_))],axis=0).argmax()]; reihe.append((d[z],z))
        ziele=[z for _,z in sorted(reihe)]
        if i<oben: ziele.append(nah((li,t['bs']-.45)))
        for z in ziele:
            d,v=dijkstra(G_,directed=False,indices=start,return_predecessors=True)
            if not np.isfinite(d[z]): H.fehlt.append((i,'Treppe')); continue
            w=[z]
            while w[-1]!=start: w.append(v[w[-1]])
            l_=LineString([P_[c] for c in w[::-1]]+([P_[z]+[0,.001]] if len(w)<2 else [])).simplify(.02); H.weg+=[(x,y,zf[i]) for x,y in l_.coords]; start=z
        if i<oben: zp=(zf[i]+zf[i+1])/2; H.weg+=[(li,t['bs']-.45,zf[i]),(li,bp+.45,zp),(re_,bp+.45,zp),(re_,t['bs']-.45,zf[i+1])]; ort=np.array([re_,t['bs']-.45])

def dachschnitt(typ,p,n,s):
    """Ebene, an der innen.gd Gaube, Zwerchhaus oder Schornstein abschneidet: 3 cm über der Schalung im Dachboden, und zwar dort, wo sie nach dem Verzug liegt.
    Der Verzug hebt und senkt das Dach um bis zu 12 cm, mit der geraden Ebene blieben schwarze Ränder zwischen den Sparren stehen. s: Abstand wie in innen.gd, das 12 cm dazurechnet"""
    b,t0,t1=dict(gaube=(.9,0,2.4),zwerch=(2.,0,4.),schornstein=(.5,-.5,.5))[typ]; n=np.asarray(n,float); p=np.asarray(p,float); q=p+feld(p[None])[0]
    h=np.cross((0,0,1.),n); h=h/np.linalg.norm(h) if np.linalg.norm(h)>1e-6 else np.array([1.,0,0]); v=np.cross(n,h); G=np.array([p-n*(s+.19)+h*x+v*y for x in np.linspace(-b,b,7) for y in np.linspace(t0,t1,9)]); G=G+feld(G)
    m=np.linalg.svd(G-G.mean(0))[2][2]; m=m*np.sign(m@n); return typ,q,m,float(q@m-(G@m).max()-.12)

def innen_schreiben():
    """Je Haus eine .glb (Wände, Böden, Kollision) und eine .bin (Möbel nach Räumen), dazu haeuser.json. Alles bekommt denselben Verzug wie die Fassaden."""
    os.makedirs(OUT+'/innen',exist_ok=True); C4_=np.array([[1,0,0],[0,0,1],[0,-1,0]]); aus={}; z=lambda p:[round(float(p[0]),3),round(float(p[2]),3),round(float(-p[1]),3)]; kn=lambda k:f'k_{k[0]}_{k[1]}'
    for H in sorted(INNENRAUM,key=lambda H:H.T['nr']):
        ms=[]; n_=H.T['nr']
        for mat,v in H.netz.items():
            P,N,U,C=(np.concatenate([np.asarray(q[i]) for q in v]) for i in range(4)); P,N,U,C=teilen(P,N,U,C,2.0); P=P+feld(P); a=np.round(np.c_[P,N,U,C],4); _,f,inv=np.unique(a,axis=0,return_index=True,return_inverse=True); ms.append((mat,mat,P[f],N[f],U[f],C[f],inv.ravel()))
        # Splitterdreiecke unter 6 mm Breite haben Zufallsnormalen, an ihnen schleudert die Physik den Spieler durch die Wand
        P=np.concatenate([np.asarray(q).reshape(-1,3) for q in H.kol]); P=teilen(P,P,P[:,:2],P,2.0)[0]; P=P+feld(P); P=np.round(P,3).reshape(-1,3,3); k_=[P[:,j]-P[:,j-1] for j in range(3)]; P=P[np.linalg.norm(np.cross(k_[0],k_[1]),axis=1)>.006*np.max([np.linalg.norm(k,axis=1) for k in k_],axis=0)].reshape(-1,3); _,f,inv=np.unique(np.round(P,3),axis=0,return_index=True,return_inverse=True); ms.append(('kollision-colonly',None,P[f],None,None,None,inv.ravel())); schreibe(f'{OUT}/innen/{n_}.glb',ms); hd=[]; bl=b''
        for (gr,typ),v in sorted(H.teile.items()):
            a=ins_verziehen(typ,np.array(v)); M=C4_@a[:,:9].reshape(-1,3,3).transpose(0,2,1)@C4_.T; b=np.zeros((len(a),16),np.float32); b[:,[0,1,2,4,5,6,8,9,10]]=M.reshape(-1,9); b[:,[3,7,11]]=a[:,9:12]@C4_.T; b[:,12:15]=a[:,12:15]; b[:,15]=1; hd.append([typ,len(a),gr]); bl+=b.tobytes()
        open(f'{OUT}/innen/{n_}.bin','wb').write(bl); s_=collections.defaultdict(lambda:collections.defaultdict(list)); [s_[kn(k)][t].append(i) for k,t,i in H.scheiben]; q=H.w([(*p,0) for p in H.fp.exterior.coords[:-1]]); lp=np.array([l[:3] for l in H.lampen]); lp=lp+feld(lp); wg=[H.weg[0]]; [wg.append(tuple(np.array(a)+(np.array(b)-a)*(j+1)/m_)) for a,b in zip(H.weg,H.weg[1:]) for m_ in[max(1,math.ceil(math.hypot(b[0]-a[0],b[1]-a[1])/1.2))] for j in range(m_)]; wg=H.w(wg); wg=wg+feld(wg)
        # raeume: Geschoss und die klaren Fenster (Mitte, Richtung nach außen), durch die man hineinsehen kann. Gruppe -1 in m: Treppe
        aus[n_]=dict(umriss=[[round(float(x),2),round(float(-y),2)] for x,y,_ in q],unten=round(float(H.o[2]+H.zf[0]),2),oben=round(float(H.T['ztop']+6),2),boden=[round(float(H.o[2]+x),2) for x in H.zf[:H.oben+1]],raeume=[[R['i'],int(R['name']=='flur'),[[*z(F.p(o['u'],o['z']+o['h_']*(1.2 if o['typ']=='tuer' else .5),0,o['z']+.05)),round(float(F.n[0]),2),round(float(-F.n[1]),2),int(o['typ']=='tuer')] for F,o in R['blick']]] for R in H.raeume],
          scheiben=s_,tueren=[dict(ort=z(t['pos']),aus=[round(float(t['n'][0]),3),round(float(-t['n'][1]),3)],kachel=kn(t['k']),i=t['i']) for t in H.tueren],dach=[dict(typ=t,ort=z(p),n=[round(float(v),4) for v in(n[0],n[2],-n[1])],s=round(float(s),3)) for t,p,n,s in(dachschnitt(*d) for d in H.dach)],lampen=[[*z(p),int(l[3]),round(float(l[4]),1)] for p,l in zip(lp,H.lampen)],m=hd,weg=[z(p) for p in wg])
    print('innen',len(aus),'Häuser'); json.dump(aus,open(OUT+'/innen/haeuser.json','w'),ensure_ascii=False,separators=(',',':'))
