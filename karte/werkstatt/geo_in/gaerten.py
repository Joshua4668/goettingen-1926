# ================= Gärten am Wallfuß, Höfe am Altstadtrand, Grenze des Spielfelds, Vorgärten und Straßen der Vorstadt =================
RAND_IN=ALT.difference(ALT.buffer(-135)); shapely.prepare(RAND_IN); shapely.prepare(ALT); KRONE_=unary_union([s.linie for s in WALL]); shapely.prepare(KRONE_); GBUF=GRENZE.buffer(.6); shapely.prepare(GBUF)
gruen=lambda p:m_(garten,p)>.55 and m_(stm,p)==0
# ---------- Zaunlinie am inneren Wallfuß, dahinter die Gärten der Altstadthäuser
for si,s in enumerate(WALL):
    F_=s.p-s.n*(s.fuss_innen+.6)[:,None]; n=len(F_); u=0
    while u<n-6:
        r=rng(f'garten{si}_{u}'); b=int(r.integers(13,21)); e=min(n-1,u+b); typ=('staketen','bretterzaun','staketen_weiss','staketen','hecke','staketen_gruen')[int(r.integers(6))]; L=LineString(F_[u:e+1]).simplify(.3)
        # die Tür zum Garten bleibt offen: ein Stück am Anfang fehlt
        ok=lambda p,L=L,r_=float(r.uniform(.2,.8)):gruen(p) and haus_ab(p,.7)>=.6 and _stufen.distance(Point(p))>.8 and _mauer.distance(Point(p))>.8 and abs(L.project(Point(p),normalized=True)-r_)*L.length>1.1
        if L.is_valid and L.length>4 and KRONE_.distance(L)>6: zaun(typ,L,ok=ok)
        q=F_[u]; t=LineString([q,q-s.n[u]*17])   # Seitenzaun bis zum nächsten Haus oder zur nächsten Straße
        l=next((x for x in np.arange(.5,17,.5) if not gruen(q-s.n[u]*x) or haus_ab(q-s.n[u]*x,.5)<.45),17.)
        if l>3.2: zaun('staketen' if typ=='hecke' else typ,LineString([q,q-s.n[u]*(l-.3)]),ok=lambda p:_stufen.distance(Point(p))>.8 and KRONE_.distance(Point(p))>7)
        u=e
# ---------- Was in den Gärten steht: Felder von 5 m, Ausrichtung nach dem nächsten Haus
def richtung(p):
    q=Point(p); j=min(TF.query(q.buffer(22)),key=lambda j:FP[j].distance(q),default=None)
    if j is None: return 0.
    c=np.array(FP[j].exterior.coords); d=c[1:]-c[:-1]; l=np.hypot(*d.T); i=int(l.argmax()); return math.degrees(math.atan2(d[i][1],d[i][0]))
def garten_teil(p,r,aussen=False):
    q=r.random(); w=richtung(p)+90*int(r.integers(0,4)); c=np.full(3,r.uniform(.88,1.08))
    if q<.24 and frei(p,1.75): stelle('beet',p,w,1,c,z=float(hz([p[0]],[p[1]])[0])-.03); a=math.radians(w); p2=np.array(p)+np.array([-math.sin(a),math.cos(a)])*1.75; (frei(p2,.7,merken=False) and stelle('beet',p2,w,1,c,z=float(hz([p2[0]],[p2[1]])[0])-.03)); return
    if q<.46 and frei(p,1.,2.4): stelle('obstbaum',p,r.uniform(0,360),r.uniform(.9,1.3),c); stamm_kol(p,.16,2.); return
    if q<.55 and frei(p,1.9): stelle('laube' if r.random()<.6 else 'laube2',p,w); kasten_k(p,w,2.7,2.3,2.2); return
    if q<.64 and frei(p,2.6):
        a=math.radians(w); d=np.array([math.cos(a),math.sin(a)]); e=[np.array(p)+d*x*2.3 for x in(-1,1)]; [stelle('waeschepfahl',x,w) for x in e]; z=[float(hz([x[0]],[x[1]])[0])+2.02 for x in e]
        for y in(-.38,.38):
            m=[np.array([*(x+np.array([-d[1],d[0]])*y),z_]) for x,z_ in zip(e,z)]; quader('stoff',(m[0]+m[1])[:2]/2,d,4.6,.018,(z[0]-.02,z[1]-.02),(z[0],z[1]),(.86,.83,.74))
            for x in np.arange(-1.8,1.6,.75):
                if r.random()<.72: b,h=r.uniform(.42,.66),r.uniform(.55,1.05); mm=np.array(p)+d*(x+b/2)+np.array([-d[1],d[0]])*y; zz=(z[0]+z[1])/2+(z[1]-z[0])*(x+b/2)/4.6; quader('stoff',mm,d,b,.03,zz-h,zz-.012,[(.95,.94,.90),(.95,.94,.90),(.62,.72,.82),(.84,.62,.55),(.90,.84,.66)][int(r.integers(5))])
        WD['leine_garten']+=1; return
    if q<.69 and frei(p,1.1): stelle('kompost',p,w); kasten_k(p,w,1.2,1.1,.8); return
    if q<.74 and frei(p,1.2): stelle('huehnerstall',p,w); kasten_k(p,w,1.3,.9,1.2); (stelle('huehner',(p[0]+1.6,p[1]+.6),w) if frei((p[0]+1.6,p[1]+.6),.4,merken=False) else 0); return
    if q<.79 and frei(p,.9): stelle(('holzstapel','regentonne','hackklotz')[int(r.integers(3))],p,w); return
    if q<.97 and frei(p,.85): stelle(('strauch','strauch2','flieder')[int(r.integers(3))],p,r.uniform(0,360),r.uniform(.8,1.3),c,z=float(hz([p[0]],[p[1]])[0])-.08)
gx0,gy0,gx1,gy1=RAND_IN.bounds
for a in np.arange(math.floor(gx0/5)*5,gx1,5.):
    for b in np.arange(math.floor(gy0/5)*5,gy1,5.):
        if not im_ausschnitt(a,b): continue
        r=rng(f'hof{a:.0f}_{b:.0f}'); p=(a+r.uniform(0,5),b+r.uniform(0,5))
        if not RAND_IN.contains(Point(p)) or not gruen(p) or KRONE_.distance(Point(p))<8 or r.random()<.22: continue
        if next((0 for s in WALL if (lambda i:((np.array(p)-s.p[i])@-s.n[i])<s.fuss_innen[i]+1.2 and np.hypot(*(np.array(p)-s.p[i]))<24)(int(np.hypot(*(s.p-np.array(p)).T).argmin()))),1)==0: continue
        garten_teil(p,r)
# ---------- Grenze: Hecken, Gitter und Zäune am äußeren Wallfuß, Baustellen auf den Straßen
GL_=GRENZE.simplify(.6).buffer(.30,join_style=2).exterior; L_=GL_.length; auf_str=lambda p:m_(_fahr,p)>0
i=0; N_=int(L_//2); Q_=np.array([GL_.interpolate(q*L_/N_).coords[0] for q in range(N_+1)]); st_=np.array([auf_str(q) or auf_str((q+e)/2) for q,e in zip(Q_,np.roll(Q_,-1,0))])
haus_=np.array([haus_ab(q,.4)<.25 for q in Q_])
def abschnitt(i,j):
    r=rng(f'grenze{Q_[i][0]:.0f}_{Q_[i][1]:.0f}'); z=['hecke','eisenzaun','staketen_gruen','hecke','bretterzaun','hecke'][int(r.integers(6))]; zaun(z,LineString(Q_[i:j+1]),kol=0,ok=lambda p:haus_ab(p,.2)>.1 and not m_(_kanal,p),s=1.12 if z!='hecke' else 1.25)
j=0; SPERREN=[]
while j<N_:
    a=j
    if st_[j]:
        while j<N_ and st_[j]: j+=1
        SPERREN.append((a,min(j+1,N_)))
    else:
        while j<N_ and not st_[j] and j-a<17: j+=1
        abschnitt(a,min(j,N_))
for a,b in SPERREN:
    P=Q_[a:b+1]; L=LineString(P); n=max(1,int(round(L.length/2.2))); m=L.interpolate(.5,normalized=True)
    if not im_ausschnitt(m.x,m.y): continue
    r=rng(f'sperre{m.x:.0f}_{m.y:.0f}')
    for q in range(n):
        x,y=[np.array(L.interpolate(t,normalized=True).coords[0]) for t in((q+.5)/n-.01,(q+.5)/n+.01)]; d=(y-x)/np.linalg.norm(y-x); p=(x+y)/2; ho=np.array([-d[1],d[0]]); ho=ho if GRENZE.contains(Point(p+ho*1.5)) else -ho; w=math.degrees(math.atan2(d[1],d[0])); w=w if np.array([d[1],-d[0]])@ho>0 else w+180   # Vorderseite nach innen
        if haus_ab(p,.5)<.4: continue
        stelle('schranke',p-ho*.15,w,1.05)
        t=np.array(p)-ho*float(r.uniform(2.2,3.6)); art=('steinhaufen','sandhaufen','steinhaufen','')[int(r.integers(4))]
        if art and haus_ab(t,1.3)>1.2: stelle(art,t,r.uniform(0,360),r.uniform(.85,1.25))
        if q==n//2: stelle('sperrschild',p-ho*1.1,w,1.15)
# ---------- Vorstadt: Vorgärten mit Zäunen entlang der Straßen
VZONE=ALT.buffer(VORSTADT+8).difference(GRENZE.buffer(1.5)); shapely.prepare(VZONE)
for si,(t,l) in enumerate([q for q in STR if q[0]['highway']=='aussen']):
    for sg in(1,-1):
        o=l.parallel_offset(BR['aussen']/2+2.9,'left' if sg>0 else 'right',join_style=2)
        for g in getattr(o,'geoms',[o]):
            if g.length<4: continue
            n=int(g.length//2)
            for i0 in range(0,n,6):
                a=np.array(g.interpolate(i0*2.).coords[0]); m=np.array(g.interpolate(min(i0*2.+6,g.length)).coords[0]); j=min(TF.query(Point(m).buffer(20)),key=lambda j:FP[j].distance(Point(m)),default=None)
                if j is None or not VZONE.contains(Point(m)): continue
                r=rng(f'vorgarten{FP[j].centroid.x:.0f}_{FP[j].centroid.y:.0f}'); typ=('eisenzaun','eisenzaun','staketen','staketen_weiss','hecke','staketen_gruen')[int(r.integers(6))]; e=min(i0*2.+12,g.length)
                Lq=shapely.ops.substring(g,i0*2.,e)
                if Lq.geom_type=='LineString' and Lq.length>1.5: zaun(typ,Lq,kol=0,ok=lambda p:haus_ab(p,1.2)>1.1 and m_(stm,p)==0 and VZONE.contains(Point(p)) and all(m_(stm,(p[0]+x,p[1]+y))==0 for x,y in((1,1),(-1,1),(1,-1),(-1,-1))))
# Gärten, Bäume und Sträucher draußen, Straßenbäume an breiten Straßen
FRIED=Polygon([(535,-105),(590,-100),(600,-165),(540,-172)])   # ehemaliger Albanifriedhof mit dem Grab von Carl Friedrich Gauß
vx0,vy0,vx1,vy1=VZONE.bounds
for a in np.arange(math.floor(vx0/6)*6,vx1,6.):
    for b in np.arange(math.floor(vy0/6)*6,vy1,6.):
        if not im_ausschnitt(a,b): continue
        r=rng(f'draussen{a:.0f}_{b:.0f}'); p=(a+r.uniform(0,6),b+r.uniform(0,6)); P_=Point(p)
        if not VZONE.contains(P_) or m_(stm,p)>0: continue
        if FRIED.contains(P_):
            if r.random()<.55 and frei(p,.8): stelle(('grab_stele','grab_kreuz','grab_platte','grab_saeule','grab_stele')[int(r.integers(5))],p,float(r.normal(8,5)),r.uniform(.9,1.15),np.full(3,r.uniform(.8,1.05)))
            elif r.random()<.4 and frei(p,1.): stelle('baum',p,r.uniform(0,360),r.uniform(.9,1.3),np.full(3,r.uniform(.8,1.)))
            continue
        if not gruen(p): continue
        h=haus_ab(p,20)
        if h<16 and r.random()<.62: garten_teil(p,r,True)
        elif r.random()<.42 and frei(p,1.,3.6): stelle('baum' if r.random()<.7 else 'linde',p,r.uniform(0,360),r.uniform(.8,1.35),np.full(3,r.uniform(.82,1.08)))
        elif r.random()<.3 and frei(p,.9): stelle(('strauch','strauch2','flieder')[int(r.integers(3))],p,r.uniform(0,360),r.uniform(.9,1.5))
print('Gärten und Grenze',dict(WD),'Sperren',len(SPERREN))
# ---------- Leere Plätze am Altstadtrand: Bauminseln mit Bänken, Pumpen, abgestellte Wagen, Marktstände
PLATZ_IN=ALT.buffer(-9).difference(ALT.buffer(-170)); shapely.prepare(PLATZ_IN); _nl=[l for t,l in STR if t.get('name') and t['highway'] in ECHT]; NLT=STRtree(_nl)
def verkehr(p): q=Point(p); return min([9.]+[_nl[j].distance(q) for j in NLT.query(q.buffer(9))])
def szene(p,r,w):
    a=math.radians(w); d=np.array([math.cos(a),math.sin(a)]); n=np.array([-d[1],d[0]]); s=lambda typ,x,y,rot=0,g=1.,z=0: stelle(typ,np.array(p)+d*x+n*y,w+rot,g,z=None if not z else float(hz([p[0]],[p[1]])[0])+z); q=int(r.integers(7))
    if q in(0,1):   # Bauminsel mit zwei Bänken
        stelle('linde',p,r.uniform(0,360),r.uniform(1.0,1.3)); stamm_kol(p,.36); [(s('bank',0,-1.35*y,0 if y>0 else 180),kasten_k(np.array(p)-n*1.35*y,w,1.7,.5,.8)) for y in(1,-1)]
    elif q==2: s('pumpe',0,0); kasten_k(p,w,.9,1.4,1.4); s('eimer',.75,-.5,20); s('milchkannen',-1.0,-.2,10)
    elif q==3: s('pritschenwagen',0,0); kasten_k(p,w,3.0,1.7,1.2); s('saecke',-.2,0,5,1.,.94); s('kisten',.7,.1,-8,1.,.94); s('besen',1.9,.9)
    elif q==4: s('leiterwagen',0,0); kasten_k(p,w,2.6,1.4,1.4); s('korb',0,-1.5,15); s('korb',.6,-1.6,-30); s('hackklotz',-1.9,-1.0)
    elif q==5: s('stand' if r.random()<.5 else 'stand2',0,0); kasten_k(p,w,2.4,1.4,1.2); s('kistenstapel',2.1,.1,12); s('obst_kohl',-1.9,-.5,-6)
    else: s('fahrradstaender',0,0); [s('rad',x,.0,90) for x in(-.75,.25,.75) if r.random()<.75]; kasten_k(p,w,2.4,1.6,1.); s('laterne',1.9,0)
    WD['platzszene']+=1
gx0,gy0,gx1,gy1=PLATZ_IN.bounds
for a in np.arange(math.floor(gx0/12)*12,gx1,12.):
    for b in np.arange(math.floor(gy0/12)*12,gy1,12.):
        if not im_ausschnitt(a,b): continue
        r=rng(f'platz{a:.0f}_{b:.0f}')
        for ver in range(5):   # ein paar Stellen im Feld versuchen
            p=(a+r.uniform(0,12),b+r.uniform(0,12))
            if PLATZ_IN.contains(Point(p)) and m_(garten,p)<.3 and verkehr(p)>5.2 and haus_ab(p,7)>5.6 and frei(p,2.6,strasse=False): szene(p,r,richtung(p)); break
print('Plätze',WD['platzszene'])
