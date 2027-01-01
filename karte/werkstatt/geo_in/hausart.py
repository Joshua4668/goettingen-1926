# Was jedes Haus trägt: ein Byte je Haus, Holz * 64 + Wand * 8 + Dach (siehe karte/shader/wand.gdshader), 255 = kein Haus. Nachbarn gleichen sich möglichst nicht.
# Es steht als Deckkraft der Eckenfarbe in den Kacheln und als vierter Farbwert bei den Bauteilen. Bis zum Schreiben trägt die rote Eckenfarbe die Hausnummer: rot + 10 * Nummer.
HA_DACH={'alt':{2:.27,0:.20,3:.20,4:.20,1:.13},'neu':{1:.45,2:.25,0:.15,4:.10,3:.05}}
HA_WAND={'fach':{1:.32,5:.20,6:.28,7:.20},'verputzt':{2:.27,5:.20,0:.20,1:.20,3:.24},'klein':{2:.30,3:.22,5:.24,0:.24},'edel':{4:.38,1:.40,5:.12,0:.10},'stein':{1:.28,0:.22,2:.22,4:.20,3:.07}}
HA_HOLZ={'alt':{0:.45,1:.40,2:.10,3:.05},'neu':{0:.10,1:.12,2:.40,3:.38}}
HA_TEILE=('balken','first','gaube','zwerch','erker','fenster','fensterstein','rundfenster','scheibe','rundscheibe','schnitz')
def hausarten():
    """Legt HA_NR (Haus -> Nummer), HA_BYTE (Nummer -> Byte) und die Tabellen für die Bauteile an"""
    global HA_BYTE,HA_FP,HA_BAUM,HA_HOF,HA_TON,HA_TB,HA_VOR
    haus={}
    HOF_=[T for T in TEILE if T.get('hof')]; ALLE=[T for T in TEILE if not T.get('hof')]+UNTER+HOF_   # UNTER: Abschnitte geteilter Fassaden, siehe abschnitte() in fas2.py
    for T in ALLE:
        if T['id'] in HA_NR: haus.setdefault(T['id'],[]).append(T)
    HA_FP=[T['fp'] for T in ALLE]; k_=len(ALLE)-len(HOF_); HA_BAUM=shapely.STRtree(HA_FP[:k_]); HA_HOF=(shapely.STRtree(HA_FP[k_:]),k_); byte={}   # Hinterhäuser (hoefe.py) im eigenen Baum: Liegen zwei Häuser gleich nah, entscheidet dessen Reihenfolge, und die soll bleiben
    def wahl(r,tab,schon):   # wie die Nachbarn nur im Notfall
        k=list(tab); w=np.array([tab[x]*(.06 if x in schon else 1) for x in k]); return k[int(r.choice(len(k),p=w/w.sum()))]
    for i,l in haus.items():
        T=max(l,key=lambda q:q['fp'].area); r=np.random.default_rng(zlib.crc32(('h'+i).encode())); st=T['st']; typ=st.get('typ'); name=st.get('name')
        n={ALLE[j]['id'] for q in l for j in(*HA_BAUM.query(q['fp'].buffer(1.5),predicate='intersects'),*(HA_HOF[0].query(q['fp'].buffer(1.5),predicate='intersects')+HA_HOF[1]))}-{i}; n=[byte[q] for q in n if q in byte]
        if T['kirche'] or st.get('plan') or i in('REITSTALL','SYNAGOGE'): byte[i]=8; continue
        fach=st.get('art')=='fach'; art='fach' if fach else 'stein' if st.get('mat') or typ=='backstein' else 'edel' if typ in('klassik','stuck') else 'klein' if st.get('klein') else 'verputzt'; tab=dict(HA_WAND[art])
        if name or T['fp'].area>330: tab.pop(3,0)   # bekannte und große Häuser sind gepflegt: kein Schlämmputz, keine abgefallenen Stellen
        d=wahl(r,HA_DACH['neu' if typ in('klassik','stuck','backstein') else 'alt'],{q&7 for q in n}); w=wahl(r,tab,{q>>3&7 for q in n}); h=wahl(r,HA_HOLZ['alt' if fach and typ!='heimat' else 'neu'],{q>>6 for q in n}); byte[i]=d+8*w+64*h
    HA_BYTE=np.full(len(HA_NR)+1,255.)
    for i,b in byte.items(): HA_BYTE[HA_NR[i]]=b
    farbe=lambda c:np.clip(np.asarray(c,float),0,1)**2.2
    HA_TON=np.array([farbe(T['st'].get('holz'))/max(farbe(T['st'].get('holz')).sum(),1e-3) for T in ALLE]); HA_TB=np.array([byte.get(T['id'],255) for T in ALLE],float); HA_VOR=np.r_[np.zeros(len(TEILE)-len(HOF_)),np.full(len(UNTER),.02),np.full(len(HOF_),-.3)]; print('Hausarten',len(byte))
def hausart_ecken(C):
    """Rot mit Hausnummer -> vier Farbspalten, die letzte ist die Hausart"""
    C=np.array(C,float); q=np.floor(C[:,0]/10+1e-6); C[:,0]-=10*q; return np.c_[C,HA_BYTE[q.astype(int)]/255]
def hausart_teile(typ,o,c):
    """Hausart je Bauteil (Ort o, Farbe c): das nächste Haus, bei Balken auch nach dem Holzton"""
    b=np.full(len(o),255.)
    if typ not in HA_TEILE: return b/255
    pt=shapely.points(np.asarray(o)[:,:2]); c=np.asarray(c)/np.maximum(np.asarray(c).sum(1,keepdims=True),1e-3); a,j=np.c_[HA_HOF[0].query(pt,predicate='dwithin',distance=1.3)+[[0],[HA_HOF[1]]],HA_BAUM.query(pt,predicate='dwithin',distance=1.3)]
    w=shapely.distance(pt[a],np.array(HA_FP,object)[j])+(2.5*np.abs(HA_TON[j]-c[a]).sum(1) if typ=='balken' else 0)+np.where(HA_TB[j]==255,5,0)-HA_VOR[j]; r=np.argsort(-w,kind='stable'); b[a[r]]=HA_TB[j[r]]; return b/255
