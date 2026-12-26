# ================= Bekannte Häuser achsgenau nach recherche/pruefung_kirchen_haeuser.json =================
_pk=json.load(open(RE+'pruefung_kirchen_haeuser.json')); HIM=dict(Nord=(0,1),Ost=(1,0),Süd=(0,-1),West=(-1,0),Nordost=(.7,.7),Südost=(.7,-.7),Nordwest=(-.7,.7),Südwest=(-.7,-.7)); SOLL={}
def _lade():
    for h in _pk['haeuser']:
        i=h['laserscan'].get('gebaeude'); f=h['farben']; v=h.get('vorkragung_m') or {}; S=[]
        for s in h['seiten']:
            if 'achsen' not in s: continue
            r=s['strasse'][s['strasse'].rfind('(')+1:-1]; S.append(dict(s,n=np.array(HIM[r],float),b=s.get('breite_m')))
        d=dict(name=h['name'],farben=f,vor={1:v.get('1OG',0) or 0,2:v.get('2OG',v.get('nord_2OG',0)) or 0},traufe=v.get('traufe',0),seiten=S,ng=h['geschosse']-1); SOLL[h['name']]=dict(d,id=i)
_lade(); S_=SOLL
def erg(n,**k): S_[n].update(k)
# Junkernschänke: Abschnitte von Hand
J=S_['Junkernschänke']; J['seiten']=[
 dict(n=np.array([0,-1.]),b=10.4,achsen=8,EG=list('FFF0PFP0'),**{'1OG':list('0FF0F0F0'),'2OG':list('F0F0F0F0')},streben_2OG='Lambda',erker=dict(achsen=[4,8],vor_m=.6)),
 dict(n=np.array([0,-1.]),b=3.6,achsen=2,EG=['T','T'],**{'1OG':['F','F'],'2OG':['f','f']},streben_2OG='V'),
 dict(n=np.array([1.,0]),b=23.9,achsen=16,xs=[1.333]*9+[1.7]*7,EG=list('PFPFPtFF0')+list('FFFFFtF'),**{'1OG':list('0F0F0FFF0')+['F']*7,'2OG':list('0F0F0F0F0')+['F']*7},streben_2OG='Lambda',erker=dict(achsen=[1,6],vor_m=.6))]
erg('Junkernschänke',tor='spitz',torf=(.52,.60,.66),schn=(.60,.17,.14),erkerschmuck=True,vor={1:0,2:.12},inschrift='Das',wappen=True,holz=(.62,.20,.17),laden=(.5,.2,.16))
erg('Bornemannsches Haus',tor='rund',torf=(.36,.30,.28),schn=(.30,.24,.22),inschrift='Godes',goldknagge=True,laden=(.30,.25,.24),holz=(.32,.28,.27))
erg('Ratsapotheke',schild='Apotheke',fuell=[(.52,.27,.20),(.38,.45,.48)],wappen=True,laden=(.40,.30,.27),holz=(.40,.30,.27))
erg('Schrödersches Haus',tor='spitz',torf=(.46,.40,.34),schn=(.40,.47,.31),erkerschmuck=True,inschrift='To minen',laden=(.40,.34,.32),holz=(.45,.38,.36),torh=3.75)
erg('Buchhandlung Deuerlich',putz=(.88,.85,.77),eg='bogen',schild='Universitäts-Buchhandlung',rahm=(.66,.60,.52))
erg('Rote Straße 14, östliches Haus',tor='rund',torf=(.40,.32,.27),schn=(.24,.21,.24),laden=(.22,.36,.28),holz=(.40,.37,.36))
erg('Rote Straße 14, westliches Haus',laden=(.24,.36,.46),holz=(.24,.36,.44),goldknagge=True)
S_['Rote Straße 14, westliches Haus']['seiten'][0].update({'1OG':list('FFF'),'2OG':list('FFF')})
erg('Johannisstraße 27',tor='rund',torf=(.72,.55,.42),laden=(.58,.22,.19),holz=(.62,.21,.19))
erg('Gasthaus Schwarzer Bär',tor='rund',torf=(.40,.32,.28),fuell=[(.66,.26,.22),(.34,.44,.30)],holz=(.34,.27,.26),ausl=True,zwerch=(.60,1.0),laden=(.34,.27,.26))
erg('Lichtenberghaus',putz=(.86,.88,.85),eg='flach',gurt=(.74,.72,.78),rahm=(.78,.76,.84),dachgesims=(.80,.86,.83),laden=(.62,.66,.66))
erg('Weender Straße 47',fuell=[(.56,.24,.23),(.50,.48,.36)],laden=(.40,.28,.28),holz=(.38,.28,.29)); S_['Weender Straße 47']['id']='W47'
erg('Weender Straße 49',ziegel=(1,.92,.88),pfeiler=(.78,.71,.62),fenart={1:('rundfenster',1.15,2.6,.7),2:('fensterstein',1.15,2.0,.85)},laden=(.30,.30,.32))
erg('Weender Straße 27',ziegel=(1,.90,.86),pfeiler=(.93,.85,.70),fenart={1:('rundfenster',1.2,2.6,.7),2:('fensterstein',1.15,2.1,.8),3:('fensterstein',1.1,1.8,.8)},steinunten=2,laden=(.34,.30,.27),prunk=True)
erg('Barfüßerstraße 6',laden=(.66,.28,.24),holz=(.68,.29,.26),markise=(.78,.24,.16),zwerch=(.5,.62))
erg('Barfüßerstraße 16/17',putz=(.93,.78,.62),rahm=(1,1,1),lisenen=(.96,.90,.82),laden=(.62,.58,.52),steinunten=1); S_['Barfüßerstraße 16/17']['id']='ECK1617'
erg('Barfüßerstraße 18',laden=(.52,.54,.48),holz=(.52,.55,.49))
# ---------- Häuser am Markt nach Fotos von 1913 bis 1932, Quellen und Erfundenes in recherche/markt_1926.md
def markt(name,id_,ng,seiten,**k): S_[name]=dict(name=name,id=id_,farben={},vor={},traufe=0,ng=ng,seiten=[dict(n=np.array(HIM[r],float),b=b,achsen=len(eg),EG=list(eg),**{f'{i}OG':list(c) for i,c in o.items()}) for r,b,eg,o in seiten],**k)
markt('Markt 1','BG5',3,[('Süd',10.2,'LLtLLL',{}),('Ost',6.8,'LtL',{2:'FBF'})],putz=(.93,.89,.79),rahm=(1,1,1),gurt=(.98,.95,.88),laden=(.26,.38,.33),schild='Conditorei',markise=(.78,.24,.16),zwerch=(.5,.8))
markt('Markt 28','zQm',3,[('West',12.5,'LLLtLLL',{})],putz=(.93,.80,.56),rahm=(1,1,1),gurt=(.98,.93,.82),laden=(.44,.28,.18),schild='Manufacturwaren',markise=(.80,.58,.22),zwerch=(.5,1.))
markt('Markt 26','BHS',3,[('West',6.8,'LtLL',{})],putz=(.95,.94,.90),rahm=(1,1,1),gurt=(.86,.87,.88),laden=(.22,.34,.46),schild='Papier',markise=(.24,.40,.52))
markt('Markt 24','An9',4,[('West',9.9,'LLtLL',{})],putz=(.82,.85,.74),rahm=(1,1,1),gurt=(.95,.94,.86),laden=(.36,.26,.20),schild='Uhren',markise=(.20,.42,.32))
markt('Weender Straße 22','AcS',3,[('West',8.1,'LLtLL',{1:'FFDDF'})],putz=(.72,.65,.54),rahm=(.92,.87,.78),gurt=(.62,.55,.45),pfeiler=(.68,.61,.50),dachgesims=(.62,.55,.45),fenart={1:('rundfenster',1.05,2.4,.7),2:('fensterstein',1.05,2.1,.75),3:('rundfenster',.95,1.9,.7)},steinunten=2,laden=(.30,.24,.21),schild='Musikalien',prunk=True)
markt('Weender Straße 20','Bpt',3,[('West',5.6,'LtL',{})],putz=(.95,.89,.76),rahm=(1,1,1),gurt=(.89,.76,.57),laden=(.52,.22,.18),schild='Cigarren',markise=(.78,.24,.16),giebel=(4.4,1.9,2.3))
markt('Markt 18','ChA',3,[('West',13.,'LLLtLLL',{}),('Süd',30.8,'LLLLtFFFFFtFFFF',{}),('Südwest',4.2,'LL',{})],ziegel=(.98,.82,.76),pfeiler=(.86,.76,.62),rahm=(.96,.92,.84),fenart={1:('rundfenster',1.15,2.5,.75),2:('rundfenster',1.1,2.3,.75),3:('fensterstein',1.05,1.9,.8)},laden=(.24,.28,.26),schild='Putzgesch',markise=(.20,.42,.32))
markt('Markt 8','A4f',3,[('Nord',17.8,'LLLtLLL',{}),('Süd',18.,'FFFtFFF',{})],putz=(.90,.86,.76),rahm=(1,1,1),gurt=(.80,.74,.64),lisenen=(.95,.92,.84),laden=(.30,.34,.30),schild='Buchbinderei',markise=(.24,.40,.52),giebel=(6.4,1.4,2.9))
markt('Kornmarkt 9','Bqy',3,[('Nord',16.8,'LLLtLLLLL',{}),('Ost',10.3,'LLtLL',{}),('Nordost',3.,'t',{2:'B'}),('Nord',5.2,'LtL',{}),('Nord',4.6,'LL',{}),('Ost',7.,'LtLL',{})],putz=(.92,.76,.50),rahm=(1,1,1),gurt=(.97,.90,.76),laden=(.32,.24,.20),schild='Schuhwaren',markise=(.80,.58,.22))
MARKTSTIL=[('A5r',dict(typ='raster',inf=(.92,.87,.76),holz=(.42,.27,.20),rahmen=(1,1,1),schild='Friseur',markise=(.24,.40,.52),name='Markt 2')),('zp9',dict(typ='klassik',art='putz',inf=(.86,.77,.62),stein=(.95,.90,.80),gv=2.65,schild='Spielwaren',markise=(.78,.24,.16),name='Markt 3')),('zVJ',dict(inf=(.92,.86,.74),holz=(.40,.24,.19),schild='Seifen',markise=(.20,.42,.32))),
 ('CoF',dict(typ='klassik',art='putz',inf=(.70,.66,.56),stein=(.93,.89,.80),schild='Eisenwaren',markise=(.80,.58,.22)))]
def soll_zuordnen():
    n=0; w47=min((T for T in TEILE if T['innen'] and T['fp'].area>50),key=lambda T:T['fp'].distance(Point(42,241)))['id']; S_['Weender Straße 47']['id']=w47
    for nm,d in SOLL.items():
        TT=[T for T in TEILE if d['id'] and T['id'].endswith(d['id'])]
        for T in TT:
            f=d['farben']; fach='putz' not in d and 'ziegel' not in d; st=T['st']
            st.update(soll=d,name=nm,art='fach' if fach else 'putz',typ='raster' if fach else 'klassik' if 'putz' in d else 'stuck',mat='backstein' if 'ziegel' in d else None,ziegelf=d.get('ziegel',(1,1,1)),holz=d.get('holz',tuple(f.get('holz',(.4,.3,.25)))),inf=tuple(np.clip(np.array(d.get('putz',f.get('gefach',(.9,.88,.84)))),0,1)),rahmen=tuple(np.clip(np.array(d.get('rahm',f.get('rahmen',(1,1,1))))*1.12,0,1)),vor=0,behang=False,erker=False,zwerch=bool(d.get('zwerch')),zwu=d.get('zwerch'),tor=False,balkon=False,schild='-',inschrift=None,wappen=False,lp=0.,blumen=0.,schiefer=nm in('Weender Straße 49','Weender Straße 27'),dach=(1,.92,.86) if nm not in('Weender Straße 49','Weender Straße 27') else (.92,.96,1),stein=d.get('pfeiler',(.95,.90,.82)),schmuck=0,schnitz=False)
        n+=bool(TT); 
        if not TT: print('nicht gefunden:',nm,d['id'])
    for e,d in MARKTSTIL:
        for T in TEILE:
            if T['id'].endswith(e): T['st'].update(klein=False,erker=False,balkon=False,behang=False,**d)
    print('achsgenaue Häuser',n)
def soll_seite(st,F,w):
    b=None
    for s in st['soll']['seiten']:
        c=float(F.n[:2]@s['n'])/np.linalg.norm(s['n']); e=abs(w-(s['b'] or w))
        if c>.75 and e<max(1.6,.16*w) and (b is None or e-c<b[0]): b=(e-c,s)
    return b and b[1]
def kastenerker(F,x0,x1,z0,z1,v,inf,holz,schn):
    p=lambda u,z,y:F.p(u,z,y,z0+.05); k=F.k; yb=F.off(z0-.05)-F.off(z0+.05)
    viereck(k,'putz',[p(x0,z0,v),p(x1,z0,v),p(x1,z1,v),p(x0,z1,v)],inf); viereck(k,'putz',[p(x0,z0,0),p(x0,z0,v),p(x0,z1,v),p(x0,z1,0)],np.array(inf)*.9); viereck(k,'putz',[p(x1,z0,v),p(x1,z0,0),p(x1,z1,0),p(x1,z1,v)],np.array(inf)*.9); viereck(k,'holz',[p(x0,z1,0),p(x0,z1,v),p(x1,z1,v),p(x1,z1,0)][::-1],np.array(holz)*.8); viereck(k,'holz',[p(x0,z0-.62,yb+.02),p(x1,z0-.62,yb+.02),p(x1,z0,v),p(x0,z0,v)],np.array(schn)*.9)
    for e in(x0,x1): q=[p(e,z0-.62,yb+.02),p(e,z0,v),p(e,z0,0)]; m=F.d*(1 if e==x1 else -1); q=np.array(q if e==x0 else q[::-1]); tri(k,'holz',q,m,np.zeros((3,2)),lin(np.array(holz)*.7))
def plan_haus(F,Q,st,S,w,he,H_):
    d=st['soll']; u0,zq,u1,_=Q.bounds; n=S['achsen']; ob,he,ge,ng,hg,Z=geschosse(Q,st); hz_=st['holz']; inf=st['inf']; ra=st['rahmen']; fach=st['art']=='fach'; schn=d.get('schn',tuple(np.array(hz_)*.8)); LB=d.get('laden',(.4,.3,.25)); prep=Q.buffer(-.04)
    B=(u1-u0)/n; xs=[u0+B*i for i in range(n+1)]
    if S.get('xs'): c=np.r_[0,np.cumsum(S['xs'])]; xs=list(u0+c/c[-1]*(u1-u0))
    er=S.get('erker'); ea,eb=(er['achsen'] if er else (99,-1)); ev=er.get('vor_m',.5) if er else 0
    if er and ng and fach: kastenerker(F,xs[ea-1],xs[eb],Z[0]+.02,Z[1] if ng>1 else he-.1,ev,inf,hz_,schn)
    yo=lambda s,i:ev if s==1 and ea-1<=i<eb and fach else 0
    knoten=lambda i,s:max(yo(s,i-1) if i else 0,yo(s,i) if i<n else 0)
    # --- Erdgeschoss
    E=S['EG']; i=0; F.balken(u0,.16,u1,.16,.55 if fach else .8,.12,(.84,.76,.68) if fach else tuple(np.array(st['stein'])*.92),'stein'); ladenl=[]
    while i<n:
        c=E[i]; j=i
        while c in 'TL' and j+1<n and E[j+1]==c and (c=='T' or j-i<(1 if B<1.7 else 0)): j+=1
        a,b=xs[i],xs[j+1]; m=(a+b)/2; br=b-a
        if c=='T': br=min(br,4.2); th=min(d.get('torh',3.2),ge-.12); q=d.get('tor','rund'); F.modul('torblatt_'+q,m,0,(br-.12)*3/2.92,th/3.36*3.4,d.get('torf',hz_)); F.modul('torbogen_'+q,m,0,(br-.12)*3/2.92,th/3.36*3.4,hz_ if q=='rund' or d['name'][0]=='S' else (.56,.62,.68))
        elif c=='L' and d.get('eg')=='bogen': fen(F,'rundfenster',m,.95,min(1.9,br*.74),ge-1.25,(.92,.88,.80))
        elif c=='L': F.modul('auslage',m,.5,br-.22,ge-1.12,LB); ladenl.append((a,b))
        elif c=='t': F.modul('tuer',m,.02,min(1.0,(br-.12)/1.3),min(1,(ge-.45)/2.68),LB if fach else (.42,.40,.36))
        elif c in 'Ff': fen(F,'fenster' if fach or d.get('eg')!='flach' else 'fensterstein',m,1.0 if c=='F' else 1.5,min(br*.76,1.05),1.45 if c=='F' else .8,ra)
        i=j+1
    if ladenl:
        z_=ge-.42; runs=[list(ladenl[0])]
        for a,b in ladenl[1:]:
            if abs(a-runs[-1][1])<.05: runs[-1][1]=b
            else: runs.append([a,b])
        for a,b in runs: F.balken(a+.03,z_,b-.03,z_,.42,.17,LB); F.balken(a,z_+.26,b,z_+.26,.09,.28,tuple(np.array(LB)*1.1))
        a,b=max(runs,key=lambda r:r[1]-r[0]); key=next((k for k in LADK if d.get('schild') and TAF[k]['text'].startswith(d['schild'])),None)
        if key: bb=min(3.7,b-a-.3); F.bild('schilder2',TAF[key]['u'],(a+b)/2,z_,bb,bb/6.4,.20,LB,'laden')
        if d.get('markise'): F.modul('markise',(u0+u1)/2,ge-.60,(u1-u0)*.96,1,d['markise'],y=.1)
    elif d.get('schild'):
        key=next((k for k in LADK if TAF[k]['text'].startswith(d['schild'])),None)
        if key: F.bild('schilder2',TAF[key]['u'],(u0+u1)/2,ge-.02,4.2,4.2/6.4,.10,(.3,.24,.2),'laden')
    if fach:
        for i in range(n+1):
            l,r=E[i-1] if i else '#',E[i] if i<n else '#'
            if l==r=='T' : continue
            eck=i in(0,n); x=min(max(xs[i],u0+.15),u1-.15); F.balken(x,.42,x,ge-.05,.30 if eck else .19,.13 if eck else .09,hz_)
            if d.get('goldknagge') or any(d['vor'].values()): pass
        F.balken(u0,ge-.10,u1,ge-.10,.22,.10,hz_)
        for i in range(n):
            if E[i] in 'FP0f': F.balken(xs[i]+.1,.55,xs[i+1]-.1,.55,.22,.09,hz_); E[i] in 'Ff' and F.balken(xs[i]+.1,.92,xs[i+1]-.1,.92,.13,.08,hz_); E[i] in 'P0' and F.balken(xs[i]+.1,1.6,xs[i+1]-.1,1.6,.14,.08,hz_)
    else:
        g_=d.get('gurt',st['stein']); F.balken(u0,ge,u1,ge,.30,.20,g_,'stein')
    # --- Obergeschosse
    for s in range(1,ng+1):
        z0=Z[s-1]; zt=z0+hg; C=S.get(f'{s}OG') or ['F']*n; C=[c if c in 'FfK0BD' else 'F' for c in C]; BR=S.get(f'bruestung_{s}OG'); sr=str(S.get(f'streben_{s}OG',S.get('streben','keine'))); fh=min(1.62,hg-1.12)
        if fach:
            abs_=[(0,n,0)] if not(er and s==1) else [q for q in((0,ea-1,0),(ea-1,eb,ev),(eb,n,0)) if q[1]>q[0]]; v=d['vor'].get(s,0)
            for a_,b_,y in abs_:
                sm=(s in(1,2) and 'schn' in d and (y>0 or d['name'].startswith('Rote') or d['name'][:4] in('Born','Schr') and s==2)); F.balken(xs[a_],z0+.15,xs[b_],z0+.15,.32,.15,schn if sm else hz_,'schnitz' if sm else 'balken',y); F.balken(xs[a_],zt-.12,xs[b_],zt-.12,.21,.09,hz_,y=y); F.balken(xs[a_],z0+.92,xs[b_],z0+.92,.14,.07,hz_,y=y)
            for i in range(n+1):
                y=knoten(i,s); eck=i in(0,n); x=min(max(xs[i],u0+.15),u1-.15) if eck else xs[i]
                F.balken(x,z0+.28,x,zt-.04,.29 if eck else .18,.13 if eck else .085,hz_,y=y)
                if er and s==1 and i in(ea-1,eb) and 0<i<n and y: F.balken(x,z0+.28,x,zt-.04,.18,.085,hz_)
                if v>.08 or (s==1 and y): vv=(v if not y else ev); kh=.78 if vv>.2 else .4; F.balken(x,z0-kh,x,z0-.05,.17,vv*.62,hz_,y=0); F.balken(x,z0-.30,x,z0-.05,.21,vv*.98,tuple(np.array(hz_)*.92)); d.get('goldknagge') and F.modul('rosette',x,z0-kh-.02,.24,.5,(1,.9,.5),y=vv*.62)
                if er and s==1 and y and d.get('erkerschmuck'): F.balken(x,z0+1.05,x,zt-.3,.20,.10,(.86,.62,.42),'schnitz',y=y+.03)
            for i in range(n):
                y=yo(s,i); a,b=xs[i],xs[i+1]; m=(a+b)/2; br=b-a; c=C[i]; e=(BR[i] if BR and i<len(BR) else 'keine')
                if v>.08 and d.get('fuell'): F.balken(a+.11,z0-.20,b-.11,z0-.20,.34,v*.70,d['fuell'][i%2],'schnitz')
                elif v>.2: F.balken(a+.1,z0-.16,b-.1,z0-.16,.24,v*.55,tuple(np.array(hz_)*1.12))
                if c in 'FfB':
                    h=fh if c!='f' else fh*.62; fen(F,'fenster',m,z0+1.0+(fh-h),min(br-.24,1.12),h,ra,None,y); F.balken(a+.1,z0+1.06+fh,b-.1,z0+1.06+fh,.10,.07,hz_,y=y)
                elif c=='K': s_=1 if i<n/2 else -1; F.balken(m-s_*(br/2-.13),z0+.32,m+s_*(br/2-.13),zt-.25,.16,.07,hz_,y=y)
                else: F.balken(a+.1,z0+1.75,b-.1,z0+1.75,.13,.07,hz_,y=y)
                if e=='keine' and sr in('V','Lambda') and c!='K': e=sr if (i%2==0 or sr=='V') else 'keine'
                x0,x1,za,zb=m-br/2+.12,m+br/2-.12,z0+.33,z0+.84; D=lambda p,q,b_=.11:F.balken(*p,*q,b_,.07,hz_,y=y)
                if e=='X': D((x0,za),(x1,zb)); D((x1,za),(x0,zb))
                elif e=='Schraeg': D((x0,za),(x1,zb)) if i<n/2 else D((x1,za),(x0,zb))
                elif e=='Lambda': D((x0,za),(m,zb)); D((x1,za),(m,zb))
                elif e=='V': D((m,za),(x0,zb)); D((m,za),(x1,zb))
                elif e=='Raute': zm=(za+zb)/2; hell=tuple(np.clip(np.array(inf)*.98,0,1)); F.balken(x0,zm,x1,zm,.50,.05,tuple(np.array(hz_)*.85),y=y); [F.balken(p,zm,p+.001+.17,zm,.17,.075,hell,y=y) for p in np.arange(x0+.06,x1-.18,.27)]
                elif e=='Schnitzfeld': F.balken(x0,(za+zb)/2,x1,(za+zb)/2,.50,.075,d.get('schn',hz_),'schnitz',y=y)
        else:
            fa=d.get('fenart',{}).get(s,('fensterstein',min(1.12,B*.55),min(1.95,hg-1.05),.72)); st_=st['stein']
            if s<ng: F.balken(u0,zt,u1,zt,.24,.16,d.get('gurt',st_),'stein')
            for i in range(n):
                m=(xs[i]+xs[i+1])/2; c=C[i]; typ,fb,h,dz=fa; cc=ra if typ!='rundfenster' else st_
                if d.get('lisenen'):   # helles Feld als Rahmen um das Fenster, dahinter liegt bei begehbaren Häusern eine echte Öffnung
                    wf={'D':2*fb+.34,'B':1.15}.get(c,fb); zu,zo=(z0+.12,z0+.12+min(2.45,hg-.35)) if c=='B' else (z0+dz,z0+dz+h); [F.balken(m+q*(wf/2+.18),z0+.15,m+q*(wf/2+.18),zt-.12,.38,.05,d['lisenen'],'stein') for q in(-1,1)]
                    [F.balken(m,v,m,w_,wf,.05,d['lisenen'],'stein') for v,w_ in((z0+.15,zu),(zo,zt-.12)) if w_-v>.05]
                if c=='D': [fen(F,typ,m+q*(fb*.5+.17),z0+dz,fb,h,cc) for q in(-1,1)]; F.balken(m,z0+dz,m,z0+dz+h*.78,.22,.18,st_,'stein')
                elif c=='B': fen(F,'rundfenster' if s==ng else 'fensterstein',m,z0+.12,1.15,min(2.45,hg-.35),(.95,.94,.92)); balkon(F,m,z0,min(1.55,(u1-u0)/2-.05))
                else: fen(F,typ,m,z0+dz,fb,h,cc)
                if d.get('prunk') and s==2: [F.balken(m+q*.78,z0+dz+h+.32,m,z0+dz+h+.62,.12,.24,st_,'stein') for q in(-1,1)]
            if d.get('pfeiler'): [F.balken(x,ge+.1,x,he-.35,.62 if 0<k<n else .5,.16,st_,'stein') for k,x in enumerate([u0+.25,*xs[1:-1],u1-.25]) if n<=3 or k in(0,n)]
    if not fach and d.get('steinunten'): [F.balken(u0,q,u1,q,.05,.05,tuple(np.array(st['stein'])*.8),'stein') for q in np.arange(.9,Z[d['steinunten']-1]-.2,.55)]
    if d.get('prunk') and n==5:   # Steinerker mit Loggia
        a,b=xs[2]-.1,xs[4]+.1; m=(a+b)/2; c=st['stein']; F.balken(a,Z[0]+.1,b,Z[0]+.1,.5,1.15,c,'stein'); [F.balken(m+q*(b-a)*.36,ge-.75,m+q*(b-a)*.36,ge-.05,.42,.85,c,'stein') for q in(-1,1)]; F.balken(a,Z[0]+hg*.5+.2,b,Z[0]+hg*.5+.2,hg-.3,1.0,c,'stein'); [fen(F,'rundfenster',m+q*(b-a)*.25,Z[0]+.75,1.2,2.4,(1,.96,.88),None,1.0) for q in(-1,1)]
        F.balken(a-.1,Z[1]+.05,b+.1,Z[1]+.05,.28,1.2,c,'stein'); [F.modul('saeule_kor',m+q*(b-a)*.44,Z[1]+.2,.62,hg-.45,c,y=.85) for q in(-1,0,1)]; F.balken(a-.1,Z[2]+.02,b+.1,Z[2]+.02,.34,1.2,c,'stein'); F.balken(a,Z[2]+.65,b,Z[2]+.65,.18,1.12,c,'stein'); [F.balken(a+.12+q*(b-a-.24)/9,Z[2]+.2,a+.12+q*(b-a-.24)/9,Z[2]+.6,.12,1.08,c,'stein') for q in range(10)]; aufsatz(F,m,3.6,he,he+2.6,1.9,2.2,(.93,.85,.70),c,(0,),1.6)
    if not fach: g_=d.get('dachgesims',st['stein']); F.balken(u0,he-.32,u1,he-.32,.62,.42,g_,'stein'); F.balken(u0,he-.05,u1,he-.05,.16,.55,g_,'stein'); zahn(F,u0+.1,u1-.1,he-.62,.18,.26,g_,.45); H_>he+1.2 and giebelfenster(F,Q,he,he,'fenster',ra,g_)
    else:
        if d['traufe'] and H_-he<.8:
            for i in range(n+1): x=min(max(xs[i],u0+.1),u1-.1); F.balken(x,he-.72,x,he-.05,.16,.30,hz_)
            for i in range(n): F.balken(xs[i]+.1,he-.24,xs[i+1]-.1,he-.24,.30,.22,d['fuell'][(i+1)%2] if d.get('fuell') else tuple(np.array(hz_)*1.1),'schnitz' if d.get('fuell') else 'balken')
        if H_>he+1.2:   # Giebel zur Straße
            z=he
            while z<H_-1.0:
                q=Q.intersection(LineString([(u0,z+.12),(u1,z+.12)]))
                if q.is_empty: break
                a,b=q.bounds[0],q.bounds[2]; F.balken(a,z+.12,b,z+.12,.24,.10,hz_); q=Q.intersection(LineString([(u0,z+1.35),(u1,z+1.35)])); (not q.is_empty) and F.balken(q.bounds[0],z+1.35,q.bounds[2],z+1.35,.14,.07,hz_)
                for x in xs: t=min(ob(x)-.1,z+2.55); t>z+.4 and F.balken(x,z+.2,x,t,.17,.08,hz_)
                b-a>3 and [fen(F,'fenster',(u0+u1)/2+q_*.55,z+.8,.85,1.2,ra) for q_ in(-1,1)]; z+=2.55
            co=list(Q.exterior.coords); [F.balken(a,b-.12,c,e-.12,.24,.14,hz_) for (a,b),(c,e) in zip(co,co[1:]) if abs(c-a)>.3 and abs(e-b)>.3 and min(b,e)>he-1.2]
    nm=d['name']
    if d.get('giebel') and FERTIG[('gie',nm)]<1:   # Giebel in Straßenflucht, breite, Höhe bis zur Traufe, Giebelhöhe
        FERTIG[('gie',nm)]+=1; gb_,g1,g2=d['giebel']; aufsatz(F,(u0+u1)/2,gb_,he,he+g1,g2,min(4.5,gb_*.8),inf,d.get('gurt',st['stein']),(-gb_*.2,gb_*.2) if gb_>5 else (0,),min(1.5,g1+.1))
    if d.get('inschrift') and FERTIG[('ins',nm)]<1:
        k=next((k for k in INSK if TAF[k]['text'].startswith(d['inschrift'])),None)
        if k: FERTIG[('ins',nm)]+=1; b=min((u1-u0)*.72,7.2); F.bild('schilder2',TAF[k]['u'],(u0+u1)/2+(0 if not er else (1 if ea>n/2 else 1)*0),ge-.12,b,b/24.4,.20,hz_,'ins')
    if d.get('wappen') and FERTIG[('wap',nm)]<1: FERTIG[('wap',nm)]+=1; F.bild('schilder2',TAF['wappen']['u'],xs[-2]+B*.2 if nm=='Ratsapotheke' else (u0+u1)/2,ge-.05 if nm!='Ratsapotheke' else ge-.45,.8,.8,.22,(.25,.18,.14),'wappen')
    if d.get('ausl') and FERTIG[('aus',nm)]<1: FERTIG[('aus',nm)]+=1; F.modul('ausleger',xs[min(5,n-1)],ge-.2,1.2,1.2,(.24,.22,.22),y=.1)
    FERTIG['soll:'+nm]+=1; F.platz=[]; F.laden=bool(ladenl); F.typ='soll'; F.kn=nm; F.st_=st; F.sn=''; WFR.append((F,w,he,ge))
def balkon(F,x,z,b,t=1.0,c=(.24,.23,.27)):
    F.balken(x-b,z+.02,x+b,z+.02,.16,t,(.86,.82,.74),'stein'); [F.balken(x+s*b*.72,z-.42,x+s*b*.72,z-.06,.2,t*.55,(.86,.82,.74),'stein') for s in(-1,1)]; [F.balken(x-b+.04,z+q,x+b-.04,z+q,.05,.04,c,y=t-.08) for q in(.2,1.05)]; m=max(6,int(b*7)); [F.balken(x-b+.05+q*(2*b-.1)/m,z+.2,x-b+.05+q*(2*b-.1)/m,z+1.05,.03,.03,c,y=t-.08) for q in range(m+1)]
    [F.balken(x+s*(b-.03),z+q,x+s*(b-.03)+.02,z+q,.05,t-.1,c) for s in(-1,1) for q in(.2,1.05)]; F.modul('blumen',x,z+1.0,1.2,1,y=t)
