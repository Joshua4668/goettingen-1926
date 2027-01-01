# ================= Stile, Fassaden, bekannte Häuser =================
SJ=json.load(open('../gen/schilder.json')); TAF=SJ['tafeln']; STRS={k:v for k,v in SJ['strassen'].items() if k not in('Robert-Gernhardt-Platz','Christian-Gottlob-Heyne-Ufer','Kornmarkt-Passage','Am Wochenmarkt','Reitstallstraße','Alte-Wollenweber-Weg')}; RE='../recherche/'
from pyproj import Transformer
_T=Transformer.from_crs(4326,25832,always_xy=True); lok=lambda lon,lat:tuple(np.array(_T.transform(lon,lat))-[E0,N0])
PAAR=[p for p in json.load(open(RE+'hausdetails.json'))['farbpaare'] if p['id']!='P8']; PW=np.array([{'gut':5.,'möglich':2.2}.get(p['eignung_1926'],.7) for p in PAAR]); PW/=PW.sum()
PUTZ0=[(.80,.745,.645),(.60,.56,.55),(.91,.81,.57),(.56,.63,.49),(.87,.76,.74),(.93,.90,.84),(.93,.90,.84),(.74,.36,.29),(.72,.62,.46),(.86,.80,.70),(.74,.78,.76)]
PUTZ=[tuple(np.array(c)*.68+np.array((.90,.86,.78))*.32) for c in PUTZ0]
TYPEN=dict(spaet=.09,renais=.08,kreuz=.12,raster=.15,verputzt=.19,klassik=.13,klein=.09,backstein=.07,stuck=.06,heimat=.02)
DACHF=[(1,1,1),(.92,.84,.82),(1,.90,.82),(.95,.86,.84),(.80,.73,.70),(.74,.64,.56),(.86,.80,.70)]
def stil(T,nachb,schl=None):
    r=rng(schl or T['id']); a=T['fp'].area; oeff=T['fn'].startswith('31001_3') and T['fn']!='31001_3041'; art='kirche' if T['kirche'] else 'fach'
    tp=dict(TYPEN_AUSSEN if T.get('aussen') else TYPEN)
    if a<70: tp.update(klein=.35,backstein=.02,stuck=.01)
    if oeff and a>120: tp=dict(klassik=.7,stuck=.2,backstein=.1)
    elif a>420: tp=dict(klassik=.35,stuck=.25,backstein=.2,verputzt=.2)
    for q in nachb: tp[q['typ']]=tp.get(q['typ'],0)*.12
    k=list(tp); w=np.array([tp[x] for x in k])+1e-6; typ=k[int(r.choice(len(k),p=w/w.sum()))]
    for _ in range(8):
        p=PAAR[int(r.choice(len(PAAR),p=PW))]; holz=np.array(p['holz'])/255*r.uniform(.9,1.12)+r.uniform(-.015,.015,3); inf=np.array(p['gefach'])/255*r.uniform(.94,1.03)+r.uniform(-.02,.02,3)
        if typ in('verputzt','klassik','stuck'): inf=np.array(PUTZ[int(r.integers(len(PUTZ)))])*r.uniform(.92,1.05)+r.uniform(-.02,.02,3)
        if all(np.abs(inf-q['inf']).sum()+np.abs(holz-q['holz']).sum()*(typ not in('verputzt','klassik','stuck'))>.16 for q in nachb): break
    hell=r.uniform(1.18,1.42) if r.random()<.68 else 1.0; holz=np.maximum(np.clip(holz*hell,0,.86),np.array([.30,.235,.205]))
    lum=inf.mean(); inf=np.clip(lum+(inf-lum)*1.28,0,1)
    dach=DACHF[int(r.integers(len(DACHF)))]
    for _ in range(5):
        if any(q['dach']==dach for q in nachb): dach=DACHF[int(r.integers(len(DACHF)))]
    vor=dict(spaet=.15,renais=.12,kreuz=.07,verputzt=.05).get(typ,0)*r.uniform(.85,1.15)
    def zahm(c,m): c=np.clip(np.asarray(c,float),0,1); g_=c.max(); s=(g_-c.min())/max(g_,.01); return c if s<=m else g_-(g_-c)*(m/s)
    inf=zahm(inf,.30); holz=zahm(holz,.44)
    if inf[0]>inf[1]+.03 and inf[2]>inf[1]-.09: inf[1]+=.01; inf[2]=inf[1]-.10   # Rosa wird im blauen Schatten zu Flieder, deshalb Richtung Lachs und Ocker
    if art=='fach' and typ not in('klassik','stuck','backstein','verputzt'):   # Holz und Gefach müssen sich klar absetzen, sonst wird das Haus ein dunkler Klotz
        lu=lambda c:float(np.dot(c,(.3,.59,.11)))
        if lu(holz)>.55: holz=holz*(.36/lu(holz))
        if lu(inf)<lu(holz)+.36: inf=np.clip(inf*((lu(holz)+.40)/lu(inf)),0,.95)
    return dict(art='putz' if art=='fach' and typ in('klassik','stuck','backstein','verputzt') else art,typ=typ,klein=T.get('klein',False),innen=T['innen'],brett=r.random()<.6,inf=tuple(inf),holz=tuple(np.clip(holz,.1,.9)),laden=[*LAD,(.86,.84,.76)][int(r.integers(6))],eck=[*ECK,(.70,.66,.56),(.16,.18,.20)][int(r.integers(8))],lp=float(r.choice([0,0,.35,.9],p=[.4,.2,.15,.25])),
        stein=[(.97,.93,.86),(1,.97,.92),(.95,.88,.82),(.80,.56,.46)][int(r.integers(4))],dach=dach,schiefer=r.random()<(.30 if typ in('stuck','backstein') else .04),vor=vor,rahmen=(1,1,1) if r.random()<.72 else [(.62,.72,.60),(.62,.46,.34),(.60,.68,.74),(.78,.50,.44)][int(r.integers(4))],
        blumen=float(r.choice([0,.15,.6],p=[.5,.3,.2])),schnitz=typ=='renais' or typ=='spaet' and r.random()<.4,schnc=[(.62,.22,.17),(.25,.34,.46),(.28,.42,.32),(.48,.32,.22),(.50,.24,.18)][int(r.integers(5))],zwerch=r.random()<(.30 if typ in('renais','stuck') else .15),behang=r.random()<.2,erker=typ in('renais','stuck') and r.random()<.22,tor=r.random()<.13,balkon=typ=='stuck' and r.random()<.25,schild=None,inschrift=None,
        mat='klinker' if typ=='backstein' and r.random()<.36 else None,fb=dict(raster=.90,klein=.82,spaet=.80,heimat=.95).get(typ,.86)*r.uniform(.94,1.05),bay=dict(spaet=1.32,renais=1.14,kreuz=1.12,raster=1.2,klein=1.36,heimat=1.3).get(typ,1.18)*r.uniform(.94,1.07),schmuck=0,wappen=False)
def bekannt():
    B={}; q0=[(T,T['fp']) for T in TEILE if T['fp'].area>35 and T['innen'] and not T['kirche']]
    for h in json.load(open(RE+'haeuser.json')):
        p=Point(lok(h['lon'],h['lat'])); T=min(q0,key=lambda q:(round(q[1].distance(p),1),-q[1].area))[0]; m=h['merkmale']; a=h['adresse']; s=T['st']
        if T['id'] in B and B[T['id']]['w']>=h['wichtigkeit']: continue
        fach=h['bauart']=='fachwerk'; typ='renais' if fach and 'schnitzband' in m else 'kreuz' if 'andreaskreuze' in m else 'spaet' if fach and 'vorkragung_stark' in m else 'raster' if fach else 'backstein' if h['bauart']=='backstein' else 'stuck' if h['bauart']=='stein' or 'balkon' in m else 'klassik'
        d=dict(w=h['wichtigkeit'],typ=typ,art='fach' if fach else 'putz',inf=tuple(h['gefachfarbe']),holz=tuple(h['holzfarbe']),vor=.16 if 'vorkragung_stark' in m else .05 if fach else 0,schnitz='schnitzband' in m,erker=any(x.startswith('erker') for x in m),zwerch='zwerchhaus' in m,balkon='balkon' in m,wappen='wappen' in m,klein=False,tor=False,schiefer='mansarddach' in m and h['bauart']=='backstein',behang=False,name=a,lp=0.,rahmen=(1,1,1),stein=(.97,.93,.86) if h['bauart']!='backstein' else tuple(np.clip(np.array(h['holzfarbe'])*1.45,0,1)),blumen=0.)
        if a.startswith('Barfüßerstraße 5'): d.update(tor=True,inschrift='Das',schnc=(.60,.17,.14),schild='-',schmuck=1,dach=(.92,.84,.82))
        elif a=='Barfüßerstraße 12': d.update(tor=True,inschrift='Godes',schild='-',rahmen=(.62,.30,.30),schmuck=1,schnc=(.30,.24,.22))
        elif a.startswith('Weender Straße 30'): d.update(schild='Apotheke',eck=(.24,.16,.13),wappen=True)
        elif a.startswith('Weender Straße 62'): d.update(tor=True,inschrift='To minen',schild='-',schmuck=1,schnc=(.42,.24,.30))
        elif a.startswith('Weender Straße 33'): d.update(schild='Universitäts-Buchhandlung',typ='klassik',dach=(1,.9,.82),eck=(.34,.24,.18))
        elif a.startswith('Johannisstraße 27'): d.update(tor=True,schild='-')
        elif a.startswith('Kurze Straße 12'): d.update(tor=True,schild='-',ausl=True)
        elif a.startswith('Gotmarstraße 1'): d.update(schild='-',eck=(.4,.44,.42),balkon=True)
        elif a.startswith('Rote Straße 14, ö'): d.update(schild='-',schmuck=1,schnc=(.30,.26,.24))
        elif a.startswith('Weender Straße 13'): d.update(tor=True)
        if 'ausleger_schild' in m: d['ausl']=True
        B[T['id']]=d
    for T in TEILE:
        if T['id'] in B: T['st']={**T['st'],**{k:v for k,v in B[T['id']].items() if k!='klein' or T['fp'].area>25}}
    print('bekannte Häuser',len(B)); return B
FERTIG=collections.Counter(); WFR=[]; WFP=[]; SCHILDLETZT=collections.defaultdict(list)
OFFEN=SPAET=None   # nur bei begehbaren Häusern Listen, siehe innen.py: Türen und Fenster, Wände und Kollision
ARME=[]   # Enden aller Schilderarme, damit nie zwei Schilder ineinander hängen
class Fas:
    def __init__(s,k,o,d,n): s.k,s.o,s.d,s.n=k,o,d,n; s.st=[]; s.bel=[]; s.tueren=[]; s.schau=[]; s.fen=[]; s.ofen=[]; s.wand=None
    def off(s,z): return sum(a for q,a in s.st if z>q)
    def p(s,u,z,y=0,zr=None): return s.o+s.d*u+UP*z+s.n*(y+s.off(z if zr is None else zr))
    def balken(s,u0,z0,u1,z1,b,t,c,typ='balken',y=0):
        v=s.d*(u1-u0)+UP*(z1-z0); L=np.linalg.norm(v)
        if L<.08: return
        if s.wand is not None and y<.3 and not s.wand.covers(l:=LineString([(u0,z0),(u1,z1)])) and l.intersection(s.wand).length<.6*L: stat['Balken neben der Wand weg']+=1; return   # Kreuze neben der Giebelschräge hingen in der Luft
        if OFFEN and (q:=um_tueren(s,u0,z0,u1,z1,b)) is not None: [s.balken(p,z0,e,z1,b,t,c,typ,y) for p,e in q]; return
        x=v/L; q=np.cross(x,-s.n); ins(s.k,typ,v,-s.n*t,q*b,s.p((u0+u1)/2,(z0+z1)/2,y),lin(c))
    def modul(s,typ,u,z,b=1,h=1,c=(1,1,1),y=0,t=1):
        if typ=='markise': s.__dict__.setdefault('dach_',[]).append((u-b/2-.12,u+b/2+.12,z))
        if typ=='ausleger':
            z=s.ueber_markise(u,z,.28)
            if s.arm_nah(u,z): return
            ARME.append(s.p(u,z,.6,z))
        if z<2.2 and typ in('tuer','portal','bogentuer','hoftor','reittor','torblatt_rund','torblatt_spitz'): s.tueren.append((u,1.1*b if typ=='tuer' else 2.9*b))
        elif typ=='auslage': s.schau.append((u,b))
        elif typ in('fenster','fensterstein'): (s.fen.append(u) if z<1.4 else s.ofen.append((u,z)))
        if OFFEN is not None and typ in('tuer','fenster','fensterstein','auslage'): OFFEN.append((s,typ,u,z,b,h,c,y,t)); return
        ins(s.k,typ,s.d*b,-s.n*t,UP*h,s.p(u,z,y,z+.05),lin(c))
    def ueber_markise(s,u,z,lang):
        """Höhe, in der ein Zeichen hängen muss, damit es nicht in einer Markise steckt. lang: wie weit es unter z reicht"""
        return max([z]+[m-.08+lang for u0,u1,m in getattr(s,'dach_',[]) if u0<u<u1])
    def arm_nah(s,u,z): p=s.p(u,z,.6,z); return any(math.dist(p,q)<1.5 for q in ARME)
    def versperrt(s,u,tief,z):
        """Steht bis tief Meter vor dieser Stelle der Wand ein anderes Haus, das bis zur Höhe z reicht?"""
        a=s.o[:2]+s.d[:2]*u; l=LineString([a+s.n[:2]*.15,a+s.n[:2]*tief]); return any(TEILE[j]['ztop']>s.o[2]+z-.3 for j in TF.query(l,predicate='intersects'))
    def bild(s,mat,uv,u,z,b,h,y=.06,brett=None,art='fest'):
        if mat=='schilder2' and sum(s.versperrt(u+q*b,1.5,z) for q in(-.4,0,.4))>1: return   # hinter dem Nachbarhaus sieht es niemand
        schild_vormerken(s.k,mat=mat,uv=uv,o=s.p(u,z,y,z),d=s.d,n=s.n,z=z,b=b,h=h,y=y,brett=brett,art=art)   # aufgehängt wird erst nach dem Verzug, siehe abstand.py
    def frei(s,u0,z0,u1,z1): return not any(u0<b[2] and u1>b[0] and z0<b[3] and z1>b[1] for b in s.bel)
def laden_neu(i,p,ab=170):
    """Ladenschild ab Nummer i, das im Umkreis noch nicht hängt. Sonst steht zweimal Gasthaus zum Lamm in einem Blick"""
    reihe=LADK[i:]+LADK[:i]; k=next((q for q in reihe if all(math.hypot(p[0]-x[0],p[1]-x[1])>ab for x in SCHILDLETZT[q])),reihe[0]); SCHILDLETZT[k].append(p[:2]); return k
LADK=[k for k,v in TAF.items() if k.startswith('laden')]; EMA=[k for k in TAF if k.startswith('emaille')]; INSK=[k for k in TAF if k.startswith('inschrift')]; WSCH=[k for k in LADK if TAF[k]['art']=='wandschrift']; BUNT=[(.62,.18,.14),(.18,.34,.26),(.16,.24,.42),(.80,.66,.34),(.22,.20,.19)]
def geschosse(Q,st):
    u0,zq,u1,H_=Q.bounds; ob=lambda u:max([z for z in (lambda g:[] if g.is_empty else [g.bounds[3]])(Q.intersection(LineString([(u,-9),(u,60)])))] or [0])
    he=max(min(ob(u0+.15),ob(u1-.15)),2.4); gh=st.get('gh',st.get('gv',2.75)); ge=3.25+(gh-2.75)*.8 if he>5 else min(3.0,he); ng=max(0,round((he-ge)/gh)); hg=(he-ge)/ng if ng else 0; 
    if st.get('soll') and he>7.5:   # niedrige Flügel eines bekannten Hauses: lieber ein Geschoss weniger als Zimmer unter 2,4 m
        ng=st['soll']['ng']; eg=lambda n:min(4.4,he*(.355 if n<=2 else .27))
        while ng>1 and (he-eg(ng))/ng<2.4: ng-=1
        ge=eg(ng); hg=(he-ge)/ng
    if st.get('begehbar') and ng and hg<2.32: ge=max(2.62,he-ng*2.34); hg=(he-ge)/ng   # Zimmer brauchen 2,30 m, dafür ein niedrigeres Erdgeschoss
    return ob,he,ge,ng,hg,[ge+i*hg for i in range(ng+1)]
GESCHAEFT={'Markt','Weender Straße','Kornmarkt','Groner Straße','Kurze-Geismar-Straße','Theaterstraße'}   # auf Fotos der zwanziger Jahre hat hier fast jeder Laden eine Markise
def fassade(F,Q,st,front,strasse,r,sn=''):
    u0,zq,u1,H_=Q.bounds; w=u1-u0; prep=Q.buffer(-.10); shapely.prepare(prep); ob,he,ge,ng,hg,Z=geschosse(Q,st); typ=st['typ']
    for p_,n_,fn in SPEZ:
        uc=(p_-F.o[:2])@F.d[:2]
        if w>4.4 and -1<uc<w+1 and abs((p_-F.o[:2])@F.n[:2])<2.2 and F.n[:2]@n_>.93:
            F.wand=None   # Aula, Theater und die anderen Fronten reichen über mehrere Wandstücke
            if not FERTIG[fn.__name__]: fn(F,uc,w,he,Q)
            FERTIG[fn.__name__]+=1; return
    if front and st.get('id') in SPF and w>SPF[st['id']][0] and FERTIG[('spf',st['id'])]<1: FERTIG[('spf',st['id'])]+=1; F.wand=None; SPF[st['id']][1](F,w/2,w,he,Q); return
    if st.get('plan'): plan(F,Q,st,w,he,H_); return
    if getattr(F,'soll',None): plan_haus(F,Q,st,F.soll,w,he,H_); F.platz=[]; F.laden=bool(F.schau); F.typ=typ; F.kn=st.get('name'); F.st_=st; F.sn=sn; WFP.append((F,w,he,ge)); return
    hz_,inf=st['holz'],st['inf']; passt=lambda u,z,b,h:prep.contains(box(u-b/2,z,u+b/2,z+h)) and F.frei(u-b/2,z,u+b/2,z+h)
    if st.get('pauliner') and w>14:
        n=max(1,round(w/5.6)); B=w/n
        for i in range(n):
            x=u0+B*(i+.5)
            if passt(x,he*.1,2.2,2.6): F.modul('fensterstein',x,he*.1,1.9,2.5); F.modul('gotik',x,he*.42,1.9,he*.42,(.80,.62,.55))
        for i in range(n+1): x=min(max(u0+B*i,u0+.5),u1-.5); F.balken(x,-.5,x,he*.48,.95,1.25,(.80,.64,.56),'stein'); F.balken(x,he*.48,x,he*.90,.8,.75,(.80,.64,.56),'stein')
        F.balken(u0,he-.2,u1,he-.2,.4,.35,(.80,.64,.56),'stein'); return
    if st.get('kn')=='St. Michael' and F.n[0]>.5: return
    if st['art']=='kirche':
        pf=st.get('pf',(.9,.84,.8)); n=max(int(w//5.7),1 if w>3.4 else 0); hh=min(he*.62,9)
        if hh>2.5: [F.modul('gotik',u0+w*(i+.5)/n,he*.2,1.0+.09*hh,hh,pf) for i in range(n) if passt(u0+w*(i+.5)/n,he*.2,1.6,hh)]
        for i in range(n+1):
            x=u0+w*i/max(n,1)
            if w>9 and he>6 and 0<i<n: F.balken(x,-.5,x,he*.62,.62,.55,pf,'stein'); F.balken(x,he*.62,x,he*.86,.5,.30,pf,'stein')
        for e in(u0+.35,u1-.35): F.balken(e,-.6,e,ob(e)-.1,.7,.22,pf,'stein')
        F.balken(u0,.5,u1,.5,.35,.18,pf,'stein'); F.balken(u0,he-.2,u1,he-.2,.4,.2,pf,'stein'); return
    if st.get('saal'):
        n=max(1,round(w/3.4)); B=w/n; hh=min(3.6,he-3.0)
        for i in range(n):
            x=u0+B*(i+.5)
            if passt(x,2.0,1.6,hh): F.modul('fensterstein',x,2.0,1.35,hh)
        for e in(u0+.3,u1-.3): F.balken(e,0,e,he,.6,.14,st['stein'],'stein')
        F.balken(u0,.4,u1,.4,.8,.12,st['stein'],'stein'); F.balken(u0,he-.2,u1,he-.2,.42,.3,st['stein'],'stein'); return
    if st['klein']:
        if w>2.4 and he>1.9 and st['innen']:
            for e in(u0+.08,u1-.08): F.balken(e,-.3,e,ob(e),.15,.05,hz_)
            hk=min(he,ob(u0+.15),ob(u1-.15))   # am Hang schaut oft weniger als 2,40 m Wand heraus
            if hk>.5: F.balken(u0,hk-.08,u1,hk-.08,.15,.05,hz_)
            if passt(u0+w/2,.0,1.0,1.95): F.modul('tuer',u0+w/2,0,.85,.82,st['eck'])
            if r.random()<.10 and w>3: F.modul('fass' if r.random()<.5 else 'kisten',u0+.6,0,y=.5)
        return
    z=he+2.55
    while z<H_-1.0: Z.append(z); z+=2.55
    ec=st['eck']; kn=st.get('name'); platz=[]
    # Erker und Balkon zuerst, damit Fenster ausweichen
    if front and st['erker'] and w>5.4 and ng>=1 and FERTIG[('erker',st['id'])]<1:
        FERTIG[('erker',st['id'])]+=1; x=u0+(w*.5 if w<7.5 else w*float(r.choice([.27,.73]))); et=1 if ng<2 or not kn and r.random()<.5 else 2; zt=ge+et*hg; y=F.off(ge+.2); c=tuple(np.array(inf)*.6+.4*np.array(hz_)) if typ=='renais' else inf
        F.modul('erkerfuss',x,ge+.02,1,1,tuple(np.clip(np.array(hz_)*1.35,0,.8)),y=0); [F.modul('erker',x,ge+j*hg,1,hg,inf) for j in range(et)]; F.modul('erkerdach',x,min(zt,he-.3)-.02,1,.9 if zt<he-.5 else .35); F.bel.append((x-1.3,ge-.75,x+1.3,zt+1.0))
        if st['schnitz']: F.balken(x-.85,ge+.52,x+.85,ge+.52,.52,.80,st.get('schnc',(1,1,1)),'schnitz')
    if front and st['balkon'] and ng>=1 and w>4.5 and FERTIG[('balkon',st['id'])]<2:
        FERTIG[('balkon',st['id'])]+=1; x=u0+w/2; b=1.15; F.balken(x-b,ge+.05,x+b,ge+.05,.18,1.05,st['stein'],'stein'); [F.balken(x-b+.05,ge+zz,x+b-.05,ge+zz,.05,.04,(.14,.15,.15),y=.98) for zz in(.22,1.05)]; [F.balken(x-b+.05+q*(2*b-.1)/10,ge+.2,x-b+.05+q*(2*b-.1)/10,ge+1.05,.028,.028,(.14,.15,.15),y=.98) for q in range(11)]
        [F.balken(x+s*.8,ge-.45,x+s*.8,ge-.04,.18,.6,st['stein'],'stein') for s in(-1,1)]
    # Erdgeschoss
    laden=False
    tor=front and st['tor'] and w>5.6 and FERTIG[('tor',st['id'])]<1
    if front:
        if tor:
            FERTIG[('tor',st['id'])]+=1; tx=u0+1.75 if r.random()<.5 else u1-1.75; s_=min(1,(ge-.12)/3.66); F.modul('portal',tx,0,s_*1.05,s_,st['eck'] if not kn else (.42,.30,.22)); F.bel.append((tx-1.5,-1,tx+1.5,ge)); a_,b_=(tx+1.5,u1) if tx<u0+w/2 else (u0,tx-1.5)
        else: a_,b_=u0,u1
        wl=b_-a_; laden=wl>4.6 and (st['schild'] not in(None,'-') or st['schild']!='-' and r.random()<(.74 if strasse else .16))
        if laden:
            m=2 if wl>12.5 else 1; B=wl/m; art_=int(r.integers(3))
            for i in range(m):
                c=a_+B*(i+.5); sb=min(3.6,(B-1.9)/2-.15); seitl=art_==1 and B<8; tx=c if not seitl else a_+B*i+1.0
                if passt(tx,.0,1.1,2.4): F.modul('tuer',tx,0,1.05,1.0,ec)
                xs=[(c+s_*(.75+sb/2),sb) for s_ in(-1,1)] if not seitl else [(a_+B*i+1.75+(B-2.1)*(j+.5)/2,(B-2.1)/2-.16) for j in range(2)]
                for x,q in xs:
                    if o:=next(((x+v*q,f*q) for f,v in((1,0),(.72,-.14),(.72,.14),(.5,-.25),(.5,.25)) if passt(x+v*q,.6,f*q,2.0)),None): F.modul('auslage',o[0],.55,o[1],2.05,ec)   # neben Vorsprüngen schmaler, sonst bleibt unter dem Ladenschild eine leere Wand
                    elif passt(x,1.0,.75,1.0): F.bild('schilder2',TAF[EMA[int(abs(x*7+F.o[0]))%len(EMA)]]['u'],x,1.55,.62,.82,.06,None,'ema'); stat['Emailleschild statt Schaufenster']+=1   # kein Platz für eine Auslage
                F.balken(c-B/2+.25,2.92,c+B/2-.25,2.92,.46,.16,ec); [F.balken(c+s_*(B/2-.32),0,c+s_*(B/2-.32),2.75,.24,.12,ec) for s_ in(-1,1)]
                if art_==2: F.balken(c-B/2+.15,3.17,c+B/2-.15,3.17,.10,.30,ec)
                key=next((k for k in LADK if TAF[k]['text'].startswith(st['schild'])),None) if st['schild'] else laden_neu(int(r.integers(len(LADK))),F.p(c,0))
                if key and TAF[key]['art']!='wandschrift' or st['schild']: b=min(3.7,B-.8); F.bild('schilder2',TAF[key]['u'],c,2.92,b,b/6.4,.20,ec,'laden')
                elif key: b=min(3.7,B-.8); F.bild('schilder2',TAF[key]['u'],c,2.92,b,b/6.4,.20,ec,'laden')
                if r.random()<(.72 if sn in GESCHAEFT else .38) and (not kn or st.get('markise')):
                    c_=st.get('markise') or MAR[int(r.integers(4))]
                    if not any(F.versperrt(c+q*(B/2-.35),1.3,2.6) for q in(-1,1)): F.modul('markise',c,2.62,B-.7,1,c_,y=.1)
                for s_ in(-1,1):
                    if r.random()<.24: e=EMA[int(r.integers(len(EMA)))]; F.bild('schilder2',TAF[e]['u'],c+s_*(B/2-.34),1.55+r.uniform(-.1,.2),.40,.53,.14,None,'ema')
                platz+=[(c+s_*(B/2-.8),'laden') for s_ in(-1,1)]
        else:
            n=max(1,round(wl/1.95)); di=int(r.integers(n)) if not tor else -1; B=wl/n
            for i in range(n):
                x=a_+B*(i+.5)
                if i==di and passt(x,0,1.15,2.4): F.modul('tuer',x,0,1,1,ec); lx=x+.95
                elif passt(x,.95,.95,1.45):
                    F.modul('fenster' if typ not in('klassik','stuck','backstein') else 'fensterstein',x,.95,.95,1.45,st['rahmen']); platz.append((x,'haus')); 
                    if r.random()<st['lp'] and typ not in('klassik','stuck','backstein'): F.modul('laden',x,.95,.95,1.45,st['laden'])
            if st['art']=='fach' and typ in('raster','klein','kreuz','heimat','spaet') and r.random()<(.62 if not kn else 0) and ng:
                for i in range(n+1): x=min(max(a_+B*i,a_+.16),b_-.16); eck=i in(0,n); F.balken(x,.42,x,ge-.05,.31 if eck else .18,.10 if eck else .075,hz_)
                F.balken(a_,.52,b_,.52,.24,.11,hz_); F.balken(a_,ge-.14,b_,ge-.14,.22,.09,hz_)
                for i in range(n):
                    if i!=di: F.balken(a_+B*i+.1,2.52,a_+B*(i+1)-.1,2.52,.13,.065,hz_)
            if di>=0 and r.random()<.16:
                u=next((q for q in(a_+B*(di+.5)+.95,a_+B*(di+.5)-.95) if u0+.15<q<u1-.15),None)   # rechts neben der Tür, am Hausende links
                if u is not None: F.modul('wandlampe',u,2.25)
        if r.random()<(.16 if laden else .03) or st.get('ausl'):
            uu=[u0+.35,u1-.35] if r.random()<.5 else [u1-.35,u0+.35]; c_=BUNT[int(r.integers(5))]; uu=[u for u in uu if not F.versperrt(u,1.4,ge)]
            if uu: F.modul('ausleger',uu[0],ge-.55 if ng else 2.6,1,1,c_,y=.05)
        if platz and F.strd>3.6:
            for x,t in platz:
                if False:
                    q=['kisten','fass','kuebel','karren','tisch'] if t=='laden' else ['bank','kuebel','kuebel','rad','fass']; F.modul(q[int(r.integers(5))],x,0,y=.62 if t!='haus' else .5)
        if r.random()<.05 and not laden and w>4 and not kn: F.modul('efeu',u0+w*.5,0,min(w*.8,4),min(he,6.5),y=.02)
        if sn in STRS:
            pt=F.p(u0+.75,3); 
            if all(math.hypot(pt[0]-q[0],pt[1]-q[1])>48 for q in SCHILDLETZT[sn]) and w>3: SCHILDLETZT[sn].append(pt[:2]); F.bild('strschild',STRS[sn],u0+.62,min(3.42,he-.3),.92,.18,.16,None,'strasse')
        WFR.append((F,w,he,ge)); F.platz=platz; F.laden=laden; F.typ=typ; F.kn=kn; F.st_=st; F.sn=sn
        if he>5 and H_-he<.7: yy=F.off(he)+.13; ins(F.k,'rohr',F.d,-F.n,UP*(he-.05),F.o+F.d*(u0+.10)+F.n*yy,lin((.62,.64,.64) if r.random()<.6 else (.36,.42,.38)))
    else:
        n=max(1,round(w/2.6)); B=w/n
        for i in range(n):
            x=u0+B*(i+.5)
            if r.random()<.62 and passt(x,.95,.85,1.3): F.modul('fenster',x,.95,.85,1.3,st['rahmen'])
        if zq<1 and w>3.5:
            q=r.random()
            if q<.07: F.modul('efeu',u0+w*r.uniform(.3,.7),0,min(w*.8,4.5),min(he,7),y=.02)
            elif q<.13: F.modul('fass' if r.random()<.5 else 'kisten',u0+w*.2,0,y=.5)
            elif q<.18: e=EMA[int(r.integers(len(EMA)))]; F.sicht and F.bild('schilder2',TAF[e]['u'],u0+w*.5,1.7,.7,.93,.04,None,'ema')
            elif q<.20: e=f'amt{int(r.integers(4))}'; F.sicht and F.bild('schilder2',TAF[e]['u'],u0+w*.5,1.9,.60,.28,.04,None,'amt')
        if F.sicht and w>5.5 and he>6 and zq<4 and r.random()<.22 and typ in('verputzt','klassik','backstein','klein'):
            e=WSCH[int(r.integers(len(WSCH)))]; b=min(w-1.2,6.5); zz=he-1.1
            F.bild('schilder2',TAF[e]['u'],(u0+u1)/2,zz,b,b/6.4,.02,None,'wand'); F.bel.append((u0,zz-.7,u1,zz+.7))
    if zq<1 and not kn and typ in('verputzt','klassik','klein','raster','kreuz','spaet') and w>3 and st['art']!='kirche':
        for _ in range(3 if w>7 else 2):
            if r.random()<(.30 if front else .42):
                b=r.uniform(.45,1.15); h=b*r.uniform(.55,.95); x=u0+r.uniform(.5,w-.5); z=r.choice([.35,.35,he*.5,he-1.0])*r.uniform(.9,1.1)
                if passt(x,z,b,h) and (z<1.2 or st['art']=='putz'): F.modul('putzloch',x,z,b,h,inf,y=.004)
    if zq<1: F.balken(u0,.12,u1,.12,.7,.10,(.95,.91,.86) if typ!='backstein' else (.78,.69,.62),'stein')
    sm=st['schmuck']
    if st['art']=='putz':
        stei=st['stein']; edel=typ in('klassik','stuck','backstein'); fm='fensterstein' if edel else 'fenster'
        if typ in('stuck','backstein') and front:
            for e in(u0+.20,u1-.20):
                for q in np.arange(max(0,zq)+.3,he-.3,.62): F.balken(e-.2,q,e+.2,q,.44,.09,stei,'stein')
        elif edel or front and r.random()<.3:
            for e in(u0+.18,u1-.18): F.balken(e,max(0,zq),e,ob(e),.34,.08,stei,'stein')
        n=max(1,round(w/((1.75 if edel else 1.5) if front else 2.6))); B=w/n
        for li,zi in enumerate(Z):
            seg=Q.intersection(LineString([(u0,zi),(u1,zi)]))
            if not seg.is_empty and seg.length>1 and (edel or front and st['vor']>.02):
                if edel: F.balken(seg.bounds[0],zi,seg.bounds[2],zi,.22,.12,stei,'stein')
                else: F.balken(seg.bounds[0],zi+.06,seg.bounds[2],zi+.06,.16,.07,tuple(np.clip(np.array(inf)*.8,0,1)))
            fz=min(1.75 if typ!='klassik' else 1.62,(hg if zi<he-.5 else 2.60)-1.17) if 'gh' not in st else (2.5 if zi<he-.5 else 1.3)
            for i in range(n):
                x=u0+B*(i+.5)
                if fz>.6 and passt(x,zi+.75,1.0,fz+.3) and (front or r.random()<.7):
                    if edel: F.modul('fensterstein',x,zi+.75,1.0,fz,st['rahmen'])
                    else: F.modul('fenster',x,zi+.80,st['fb']*1.06,min(fz,1.42),st['rahmen'])
                    if front and not edel and r.random()<st['lp']: F.modul('laden',x,zi+.80,st['fb']*1.06,min(fz,1.42),st['laden'])
                    if front and typ=='stuck' and zi<he-.5: F.balken(x-.70,zi+.99+fz,x,zi+1.24+fz,.10,.20,stei,'stein') if li==0 else None; F.balken(x,zi+1.24+fz,x+.70,zi+.99+fz,.10,.20,stei,'stein') if li==0 else None
                    if front and r.random()<st['blumen'] and zi<he-1: F.modul('blumen',x,zi+(.75 if edel else .80),.86,1,y=.05)
        F.balken(u0,he-.12,u1,he-.12,.26,.26,stei,'stein')
        if H_>he+1.2: giebelfenster(F,Q,he+2.6,he,'fenster',st['rahmen'],stei)
        if typ=='stuck' and front: [F.balken(q-.08,he-.42,q+.08,he-.42,.26,.20,stei,'stein') for q in np.arange(u0+.4,u1-.3,.75)]
        if typ=='backstein' and front: [F.balken(u0+.42,zi-.42,u1-.42,zi-.42,.12,.04,(.93,.86,.70),'stein') for zi in Z[1:ng+1]]
    else:
        bay=st['bay'] if front else 1.75; n=max(1,round(w/bay)); B=w/n; dt=.075; ph=int(r.integers(2)); dunkel=tuple(q*.85 for q in hz_)
        for li,zi in enumerate(Z):
            zo=Z[li+1] if li+1<len(Z) else H_+1; seg=Q.intersection(LineString([(u0,zi+.1),(u1,zi+.1)]))
            if seg.is_empty or zi>H_-.6: continue
            if st['behang'] and not front and zi>he-.3: break
            a,_,b,_=seg.bounds; unter=front and zi<he-.5; brh=.88; schn=st['schnitz'] and unter
            if schn: F.balken(a,zi+.14,b,zi+.14,.33,dt+.07,st['schnc'],'schnitz')
            else: F.balken(a,zi+.13,b,zi+.13,.30,dt+.07,hz_)
            if zo<=he+.1: F.balken(a,zo-.12,b,zo-.12,.21,dt+.01,hz_)
            seg=Q.intersection(LineString([(u0,zi+.9),(u1,zi+.9)]))
            if not seg.is_empty and seg.length>.4: F.balken(seg.bounds[0],zi+brh,seg.bounds[2],zi+brh,.14,dt-.01,hz_)
            if typ in('raster','heimat') and zo<=he+.1:
                seg=Q.intersection(LineString([(u0,zi+1.75),(u1,zi+1.75)])); (not seg.is_empty) and front is False and F.balken(seg.bounds[0],zi+1.75,seg.bounds[2],zi+1.75,.12,dt-.012,hz_)
            for i in range(n+1):
                eck=i in(0,n) and w>2.2; hb=.15 if eck else .1; x=min(max(u0+B*i,u0+hb),u1-hb); t=min(ob(x)-.05,zo)
                if t>zi+.35 and F.frei(x-.05,zi+.3,x+.05,zi+1): F.balken(x,zi+.24,x,t-(.03 if eck else 0),.31 if eck else .17,dt+(.045 if eck else 0),hz_)
                if unter and t>zi+1 and typ!='raster' and F.frei(x-.1,zi-.3,x+.1,zi):
                    F.balken(x,zi-.24,x,zi-.02,.19,.14+st['vor'],dunkel)
                    if typ in('spaet','renais') and st['vor']>.08: F.balken(x,zi-.62,x,zi-.24,.15,.06+st['vor']*.7,hz_)   # Knagge
                if typ=='spaet' and unter and 0<i<n and F.frei(x-.4,zi+.3,x+.4,zi+.8): [F.balken(x+s_*.40,zi+.24,x+s_*.06,zi+.78,.13,dt-.012,hz_) for s_ in(-1,1)]
            for i in range(n):
                x=u0+B*(i+.5); fh=min(1.42 if typ in('raster','heimat') else 1.36,(zo-zi)-1.28) if zo<H_ else 1.05; rand=n>3 and i in(0,n-1)
                fe=(not rand) and (dict(raster=True,kreuz=True,heimat=(i%3)!=0,klein=(i+ph)%2==0).get(typ,(i+ph)%3!=0) if front else (i+ph)%2==0)
                if typ=='raster' and front: fe=(i+ph)%2==0 or n<=4
                if n<=3: fe=i==n//2 or front
                gef=F.frei(x-B/2+.05,zi+.25,x+B/2-.05,zi+.8)
                if fe and fh>.7 and passt(x,zi+.95,.8,fh+.1):
                    fb=min(st['fb'],B-.24); F.modul('fenster',x,zi+.96,fb,fh,st['rahmen'])
                    if front and r.random()<st['lp'] and zi<he-1 and typ not in('kreuz','renais'): F.modul('laden',x,zi+.96,fb,fh,st['laden'])
                    if front and r.random()<st['blumen'] and zi<he-1: F.modul('blumen',x,zi+.96,fb,1)
                    F.balken(x-B/2+.1,zi+1.0+fh,x+B/2-.1,zi+1.0+fh,.11,dt-.01,hz_)
                elif (rand and typ!='spaet' or r.random()<.22) and zo<=he+.1 and gef and F.frei(x-.4,zi+1,x+.4,zo-.3):
                    s_=1 if i<n/2 else -1; F.balken(x-s_*(B/2-.14),zi+.24,x+s_*(B/2-.14),zo-.2,.16,dt-.012,hz_); continue
                if not gef or zi>=he-.5 and typ!='kreuz' or not front: continue
                if typ=='kreuz': [F.balken(x-s_*(B/2-.12),zi+.24,x+s_*(B/2-.12),zi+.80,.12,dt-.015,hz_) for s_ in(-1,1)]
                elif typ=='renais':
                    if sm and li<2 and i%2==ph: F.balken(x-B/2+.11,zi+.54,x+B/2-.11,zi+.54,.50,dt-.01,st['schnc'],'schnitz')
                    else: F.modul('rosette',x,zi+.27,min(B-.2,.98),1.0,(1,1,1) if li%2 else (.9,.95,1))
                elif typ=='klein' and r.random()<.35: s_=1 if r.random()<.5 else -1; F.balken(x-s_*(B/2-.12),zi+.24,x+s_*(B/2-.12),zi+.80,.12,dt-.015,hz_)
        co=list(Q.exterior.coords)
        if H_>he+1.2:
            for (a,b),(c,d) in zip(co,co[1:]):
                if abs(c-a)>.3 and abs(d-b)>.3 and min(b,d)>he-1.2: F.balken(a,b-.12,c,d-.12,.22,.16,hz_)
        if front and ng>=1 and w>4.5:
            key=next((k for k in INSK if TAF[k]['text'].startswith(st['inschrift'])),None) if st['inschrift'] else INSK[int(r.integers(4,len(INSK)))] if not kn and typ in('spaet','renais') and r.random()<.3 else None
            if key and FERTIG[('ins',st['id'])]<1: FERTIG[('ins',st['id'])]+=1; b=min(w-.5,7.6); F.bild('schilder2',TAF[key]['u'],(u0+u1)/2,ge-.33,b,b/24.4,.19,hz_,'ins')
    if front and st['wappen'] and FERTIG[('wap',st['id'])]<1 and ng: FERTIG[('wap',st['id'])]+=1; F.bild('schilder2',TAF['wappen']['u'],(u0+u1)/2,ge+hg-.42 if hg else 3,.72,.72,.17,(.25,.18,.14),'wappen')
    FAS[typ+('' if front else ' hinten')]+=1
def durchgang(a,b,fp):
    g=LineString([a,b])
    for j in TQ.query(g):
        l=QUER[j]
        if shapely.intersects(l,g) and not any(fp.buffer(.3).contains(Point(l.coords[i])) for i in(0,-1)) and l.intersection(fp).length>2.5: return True
    return False
def flaeche(k,o,d,n,Q,mat,col,y=0,oben=None):
    if SPAET is not None: SPAET.append(('flaeche',k,o,d,n,Q,(mat,col,y,oben))); return
    if oben is not None:
        b=Q.bounds
        if len(b) and b[3]>oben-.62 and b[1]<oben-.7: flaeche(k,o,d,n,Q.intersection(box(-99,-99,999,oben-.6)),mat,col,y,None); flaeche(k,o,d,n,Q.intersection(box(-99,oben-.6,999,999)),mat,col,y,-oben); return
    for q in teile(Q):
        v,ix=ear(q); P=o+n*y+v[:,:1]*d+v[:,1:2]*UP; f=np.clip(.76+v[:,1]*.24,.72,1); f=f*(1-.26*np.clip((v[:,1]+oben+.6)/.6,0,1)) if oben is not None and oben<0 and v[:,1].max()<=-oben+.05 else f; X=P[ix]
        for j in range(len(ix)):
            if np.cross(X[j,1]-X[j,0],X[j,2]-X[j,0])@n<0: ix[j]=ix[j][::-1]
        ix=ix.ravel(); uv=np.c_[v[:,0]+o[0]*.37+o[1]*.61,-v[:,1]]/TILE[mat]; uv=uv[:,::-1] if mat=='holz' else uv; tri(k,mat,P[ix],n,uv[ix],(col*f[:,None])[ix])
def viereck(k,mat,P,col):
    P=np.asarray(P,float); n=np.cross(P[1]-P[0],P[2]-P[0]); n/=max(np.linalg.norm(n),1e-9); u=P[1]-P[0]; L=np.linalg.norm(u); u=u/max(L,1e-9); v=np.cross(n,u); uv=np.c_[(P-P[0])@u,-(P-P[0])@v]/TILE.get(mat,1.5); ix=[0,1,2,0,2,3]; tri(k,mat,P[ix],n,uv[ix],lin(col))
def st_boden(T,o,d,n,x0,x1):
    m=max(1,int(math.ceil((x1-x0)/2.))); u=np.linspace(x0,x1,m+1); p0=o[:2]+d[:2]*u[:,None]-n[:2]*.05; p1=o[:2]+d[:2]*u[:,None]+n[:2]*1.05; z0=hz(p0[:,0],p0[:,1])+.02; z1=hz(p1[:,0],p1[:,1])+.02
    for i in range(m):
        P=np.array([[*p0[i],z0[i]],[*p0[i+1],z0[i+1]],[*p1[i+1],z1[i+1]],[*p1[i],z1[i]]]); C=np.array([1,1,0,0])[:,None]*np.ones(3); ix=[0,1,2,0,2,3]; k=kach(*P[:,:2].mean(0)); S[k]['bodensaum'].append((P[ix],np.broadcast_to(UP,(6,3)),np.zeros((6,2)),C[ix]))
def verdeckt(T,o,d,n,w,zb):
    """Der Teil einer Wand, vor dem wirklich ein Nachbarhaus steht, in Wandkoordinaten (u, Höhe über zb).
    Gemessen 2 cm vor der Wand unter dem Dach des Nachbarn, mit 30 cm Zugabe."""
    a=o[:2]+n[:2]*.02; l=LineString([a,a+d[:2]*w]); aus=[]
    for j in TF.query(l,predicate='intersects'):
        if FP[j] is T['fp']: continue
        for r in TEILE[j]['roof']:
            q=r[0]; m=newell(q)
            if abs(m[2])<.05: continue
            g=Polygon(q[:,:2],[x[:,:2] for x in r[1:]]).buffer(0).intersection(l)
            for e in getattr(g,'geoms',[g]):
                if e.geom_type!='LineString' or e.length<.01: continue
                (u0,z0),(u1,z1)=(((p-a)@d[:2],q[0,2]-(p-q[0,:2])@m[:2]/m[2]-zb-.3) for p in(np.array(e.coords[0]),np.array(e.coords[-1])))
                aus.append(Polygon([(u0-.005,-99),(u1+.005,-99),(u1+.005,z1),(u0-.005,z0)] if u0<u1 else [(u1-.005,-99),(u0+.005,-99),(u0+.005,z0),(u1-.005,z1)]))
    return unary_union(aus) if aus else Polygon()
def fehlende(T):
    """Hauskanten, für die es in den Daten keine Wand gibt: Wand vom Boden bis unters Dach ergänzen. Was der Nachbar verdeckt, lässt wand() weg."""
    if not T['wall'] or T['kirche'] or T['st']['art']=='kirche': return []
    da=unary_union([LineString(w[0][:,:2]).buffer(.5) for w in T['wall'] if np.ptp(w[0][:,:2],axis=0).max()>.01]); c=np.array(T['fp'].simplify(.05).exterior.coords); aus=[]; zu=T['zb']-1.5
    for a,b in zip(c,c[1:]):
        l=LineString([a,b]); q=l.difference(da)
        if q.length<.4: continue
        q=l.intersection(q.buffer(.52)); d=(b-a)/l.length; i=T['fp'].representative_point(); v=np.array([-d[1],d[0]]); v=v if T['fp'].contains(Point((a+b)/2+v*.05)) else -v
        for e in getattr(q,'geoms',[q]):
            for r in T['roof']:
                r=r[0]; m=newell(r)
                if abs(m[2])<.05: continue
                h=Polygon(r[:,:2]).buffer(.03).intersection(LineString(np.array(e.coords)+v*.02)); z=lambda p:r[0,2]-(p-r[0,:2])@m[:2]/m[2]
                for g in getattr(h,'geoms',[h]):
                    if g.geom_type!='LineString' or g.length<.1: continue
                    p,s=np.array(g.coords[0])-v*.02,np.array(g.coords[-1])-v*.02; aus.append([np.array([[*p,zu],[*s,zu],[*s,z(s)],[*p,z(p)]])]); stat['Wand ergänzt']+=1
    return aus
def fuss(T): return min(w[0][:,2].min() for w in T['wall'])
def zusammen(W):
    """Der Laserscan teilt ebene Giebelwände oft am First. Benachbarte Stücke in einer Ebene wieder zu einer Wand verbinden,
    sonst ist jede Hälfte zu schmal für eine Straßenfront und hat eigene Eckpfeiler"""
    G=[]; aus=[]
    for w in W:
        r=np.asarray(w[0],float); n=newell(r)
        if len(w)>1 or not n.any() or abs(n[2])>.03: aus.append(w); continue
        n=np.array([n[0],n[1],0])/np.hypot(n[0],n[1])
        for g in G:
            if g['n']@n<.9995 or np.abs((r-g['o'])@g['n']).max()>.03: continue
            q=Polygon(np.c_[(r-g['o'])@g['d'],r[:,2]]).buffer(0)
            if q.is_empty or q.buffer(.02).intersection(g['q'].buffer(.02)).area<.04: continue   # mindestens 1 m gemeinsame Kante
            v=unary_union([q.buffer(.004,join_style='mitre'),g['q'].buffer(.004,join_style='mitre')]).buffer(-.004,join_style='mitre')
            if v.geom_type=='Polygon' and not v.interiors and v.area>.98*(q.area+g['q'].area): g.update(q=v.simplify(.01),neu=True); stat['Wandhälften verbunden']+=1; break
        else: G.append(dict(n=n,d=np.cross(UP,n),o=r[0]*[1,1,0],q=Polygon(np.c_[(r-r[0])@np.cross(UP,n),r[:,2]]).buffer(0),w=w,neu=False))
    for g in G:
        if not g['neu']: aus.append(g['w']); continue
        c=np.array(shapely.geometry.polygon.orient(g['q']).exterior.coords)[:-1]; aus.append([g['o']+c[:,:1]*g['d']+c[:,1:2]*UP])
    return aus
def kerben_zu(T,w):
    """Wand, die unten eine Kerbe hat, weil dort heute ein Anbau steht, den es im Spiel nicht gibt: Kerbe bis zum Fuß schließen"""
    r=w[0]; n=newell(r); lo=r[:,2].min()
    if len(w)>1 or len(r)<5 or abs(n[2])>.05 or lo>T['fuss']+1: return w
    d=np.cross(UP,n); d/=np.linalg.norm(d); u=(r-r[0])@d; o=np.r_[(r[0]+d*u.min())[:2],0.]; P=Polygon(np.c_[u-u.min(),r[:,2]]).buffer(0); b=np.ptp(u)
    x=np.unique(np.round(P.exterior.coords if P.geom_type=='Polygon' else [(0,0)],3)[:,0]); N=[]
    for x0,x1 in zip(x,x[1:]):   # unter der untersten Kante je Abschnitt
        if x1-x0<.05: continue
        q=[P.intersection(LineString([(v,-99),(v,99)])) for v in(x0+.01,x1-.01)]
        if any(e.is_empty for e in q): continue
        z0,z1=(e.bounds[1] for e in q)
        if max(z0,z1)>lo+.5: N.append(Polygon([(x0-.01,lo),(x1+.01,lo),(x1+.01,z1+.02),(x0-.01,z0+.02)]))
    if not N: return w
    N=unary_union(N).difference(verdeckt(T,o,d,n,b,0)); N=[q for q in teile(N.buffer(-.15).buffer(.151,join_style='mitre')) if q.area>.8]
    if not N: return w
    Q=unary_union([P,*N]).buffer(.01,join_style='mitre').buffer(-.01,join_style='mitre').intersection(box(0,lo,b,99))
    if Q.geom_type!='Polygon' or Q.interiors: return w
    stat['Kerbe geschlossen']+=1; c=np.array(shapely.geometry.polygon.orient(Q).exterior.coords)[:-1]; R=o+c[:,:1]*d+c[:,1:]*UP
    return [R if newell(R)@n>0 else R[::-1]]
def waende_von(T):
    """Alle Wände, zuerst die vom Boden aus, dann Giebel und andere Stücke, die erst weiter oben anfangen"""
    if not T['wall']: return []
    T['fuss']=fuss(T); W=T['wall'] if T['kirche'] or T['fn'].startswith('31001_3') and T['fp'].area>120 else [kerben_zu(T,w) for w in zusammen(T['wall'])]   # Fenster und Innenräume der großen Gebäude sind auf die Einzelwände abgestimmt
    T['alle']=sorted(W,key=lambda w:w[0][:,2].min()>T['fuss']+1)+fehlende(T); return T['alle']
def dreiecke(q):
    """Polygon in Dreiecke zerlegen, alle gegen den Uhrzeigersinn"""
    v,ix=ear(q); X=v[ix]; f=(X[:,1,0]-X[:,0,0])*(X[:,2,1]-X[:,0,1])-(X[:,1,1]-X[:,0,1])*(X[:,2,0]-X[:,0,0])<0; ix[f]=ix[f][:,::-1]; return v,ix.ravel()
def kollision(k,o,d,Q):
    if SPAET is not None: SPAET.append(('kollision',k,o,d,Q)); return
    x0,z0,x1,_=Q.bounds
    for q in teile(unary_union([Q,box(x0,z0-.3,x1,z0+.02)]) if z0<0 else Q): v,ix=dreiecke(q); KOL[k].append((o+v[:,:1]*d+v[:,1:2]*UP)[ix])
def luecken(T,ring,o,d,n,w,zb,Q):
    """Offene Flächen zwischen der Unterkante einer Wand, die erst weiter oben anfängt, und dem Nachbardach darunter, mit 30 cm
    Zugabe. Die Kante läuft oft schräg, oder das Dach liegt viel tiefer. Was schon eine andere eigene Wand schließt, fällt weg."""
    V=verdeckt(T,o,d,n,w,zb)
    if V.is_empty: return []
    c=np.array(shapely.geometry.polygon.orient(Q).exterior.coords)[:-1]; x=np.round(c[:,0],3); c=np.roll(c,-np.lexsort((c[:,1],x))[0],0); c=c[:np.lexsort((c[:,1],-np.round(c[:,0],3)))[0]+1]
    A=Polygon([*c,(c[-1][0],-40),(c[0][0],-40)]).buffer(0).intersection(unary_union([box(p.bounds[0],-40,p.bounds[2],90) for p in teile(V)])).difference(V)
    for r in T['alle']:
        r=r[0]
        if r is ring[0] or np.abs((r-o)@n).max()>.6 or np.ptp((r-o)@n)>.1: continue
        A=A.difference(Polygon(np.c_[(r-o)@d,r[:,2]-zb]).buffer(.02))
    return [q for q in teile(A.buffer(-.02).buffer(.021,join_style='mitre')) if q.area>.02]
def rest(k,o,d,n,teile_,mat,col):
    """Schlichte Wandstücke ohne Fenster dort, wo neben oder über dem Nachbarhaus sonst ein Loch bliebe"""
    for q in teile_:
        flaeche(k,o,d,n,q,mat,col); kollision(k,o,d,q)
UNTER=[]   # Abschnitte geteilter Fassaden, wie eigene Häuser für hausart.py
def abschnitte(T):
    """Heutige Blöcke sind oft 20 bis 50 m lang. 1926 standen dort schmale Häuser: lange Wände in Abschnitte mit eigenem Stil teilen.
    Gibt (Wand, Stil, Hausnummer) zurück. Bekannte, öffentliche und begehbare Häuser bleiben ganz."""
    st=T['st']; nr=HA_NR[T['id']]; aus=[]; T['teilung']=[]
    ganz=not T['innen'] or T['aussen'] or T['kirche'] or st['klein'] or st.get('plan') or st.get('soll') or T.get('fest') or T['nr'] in BEGEHBAR or T['fn'].startswith('31001_3') and T['fp'].area>120
    for w in waende_von(T):
        r=w[0]; n=newell(r); d=np.array([-n[1],n[0],0.]); L_=math.hypot(*d[:2]); lang=float(np.ptp((r@(d/L_)))) if L_>.5 else 0
        if ganz or lang<(20 if st.get('name') else 15.5) or r[:,2].min()>T['fuss']+1 or len(w)>1: aus.append((w,st,nr)); continue
        d/=L_; u=(r-r[0])@d; o=r[0]+d*u.min(); u=u-u.min(); m=o+d*lang/2; k=f"{T['id']}t{m[0]:.0f}{m[1]:.0f}"; q=rng(k); N=max(2,round(lang/9.2)); g=np.cumsum(q.uniform(.78,1.22,N)); g=np.r_[0,g/g[-1]*lang]
        Q=Polygon(np.c_[u,r[:,2]]).buffer(0); innen_=-1 if T['fp'].contains(Point((m+n*.3)[:2])) else 1; nv=n*innen_; nb=[st]
        for i in range(N):
            p=max(teile(Q.intersection(box(g[i],-99,g[i+1],999))),key=lambda x:x.area,default=None)
            if p is None: continue
            c=np.array(shapely.geometry.polygon.orient(p).exterior.coords)[:-1]; id_=f'{k}_{i}'; a_,b_=(o+d*g[i])[:2],(o+d*g[i+1])[:2]; h_=-nv[:2]*5; fp=Polygon([a_,b_,b_+h_,a_+h_])
            s_=stil(dict(id=id_,fp=box(0,0,10,T['fp'].area/N/10+8),kirche=False,fn='31001_1000',aussen=False,klein=False,innen=True),nb[-2:]); s_={**s_,'id':id_,'gv':float(q.choice([2.55,2.75,2.75,3.0,3.2]))}
            HA_NR[id_]=len(HA_NR)+1; UNTER.append(dict(id=id_,fp=fp,st=s_,kirche=False)); nb.append(s_); aus.append(([o+c[:,:1]*d+np.c_[np.zeros((len(c),2)),c[:,1]-o[2]]],s_,HA_NR[id_])); stat['Fassadenabschnitte']+=1
            T['teilung'].append(((o+d*g[i])[:2],(o+d*g[i+1])[:2],s_))
    return aus
def dachteile(T,r,h,v,x0,x1):
    """Grenzen und Stile der Dachabschnitte über geteilten Fassaden, in Metern längs der Traufe"""
    o,h,v=r[0,:2],h[:2],v[:2]/np.linalg.norm(v[:2]); tr=(r[:,:2]@v).min()+1.2   # nur Wände an der eigenen Traufe
    t=[(sorted(((a-o)@h,(b-o)@h)),c) for a,b,c in T.get('teilung',()) if abs((b-a)@h)>.97*np.linalg.norm(b-a) and (a+b)@v/2<tr]; t=[(g,c) for g,c in t if g[1]>x0+.3 and g[0]<x1-.3]
    if not t: return np.array([x0-1,x1+1]),[None]
    t.sort(key=lambda q:q[0][0]); g=[x0-1]; c=[]
    for (a,b),f in t:
        if c and a<g[-1]+.5: continue
        if c: g.append(a)
        c.append(f)
    return np.array(g+[x1+1]),c
def blick(p,n,L):
    """Schaut eine Wand frei auf die Straße L? An Plätzen und breiten Straßen liegt die Achse weiter weg als 11 m"""
    z=np.array(shapely.ops.nearest_points(Point(p),L)[1].coords[0]); s=LineString([p,z]); return (z-p)@n>.5*s.length and not any(shapely.intersects(FP[j],s) for j in TF.query(s))
def wand(T,ring,st):
    r=ring[0]; b=r[:,2].min(); lo=r[r[:,2]<b+.35][:,:2]
    n=newell(r)
    if abs(n[2])>.3 or np.hypot(n[0],n[1])<.5: return
    n=np.array([n[0],n[1],0]); n/=np.linalg.norm(n); d=np.cross(UP,n); o=r[0].copy(); u=(r-o)@d; i0=u.min(); o=o+d*i0; u=u-i0; w=u.max()
    if w<.01: return
    m=o[:2]+d[:2]*w/2; zb=float(hz([m[0]],[m[1]])[0]); o[2]=zb
    if T['fp'].contains(Point(m+n[:2]*.12)) and not T['fp'].contains(Point(m-n[:2]*.12)): n=-n; d=-d; o=o-d*w; u=w-u
    zz=r[:,2]-zb
    if b<=T['fuss']+1: p=o[:2]+d[:2]*np.linspace(0,w,max(2,int(w/2)+1))[:,None]; zz=np.where(r[:,2]<b+.05,min(-1.2,float(hz(p[:,0],p[:,1]).min())-zb-.4),zz)   # am Hang bis unter das Gelände
    Q=Polygon(np.c_[u,zz]).buffer(0); Q=max(teile(Q),key=lambda q:q.area,default=None); lose=[]
    if Q is None: return
    if w>.3 and b>T['fuss']+1:   # setzt erst über dem Nachbardach an: bis unter dieses Dach auffüllen. Nie die unteren Ecken ziehen, sonst passt der Giebel nicht mehr zum Dach
        g=teile(unary_union([Q,*luecken(T,ring,o,d,n,w,zb,Q)]).buffer(.001,join_style='mitre')); Q=max(g,key=lambda q:q.area); lose=[q for q in g if q is not Q]
    cov=1e9
    for q in(.12,.5,.88):
        pt=Point(o[:2]+d[:2]*w*q+n[:2]*.35); c=-9
        for j in TF.query(pt):
            if FP[j] is not T['fp'] and shapely.intersects(FP[j],pt): c=max(c,TEILE[j]['ztop']-zb)
        cov=min(cov,c)
    k=kach(*m); top=zz.max()
    mat=st['mat'] if st.get('mat') else 'bruchstein' if st['art']=='kirche' and not st.get('kputz') else 'backstein' if st['typ']=='backstein' and not st['klein'] else ('holz' if st['klein'] and st['brett'] else 'putz'); col=lin(st.get('kf',(1,.96,.9))) if mat=='bruchstein' else lin((.60,.49,.38)) if mat=='holz' else lin(np.clip(np.array(st.get('ziegelf',(1,.97,.94))),0,1)) if mat=='backstein' else lin((.80,.82,.92)) if mat=='klinker' and st['typ']=='backstein' else lin(st['inf'])
    sichtbar=lambda g:[q for q in teile(g) if not q.buffer(-.01).is_empty]
    if lose: stat['Lücke unter Wand geschlossen']+=len(lose); rest(k,o,d,n,lose,mat,col)
    if w<.12 or cov>1 or cov>=top-.4:
        R=Q.difference(verdeckt(T,o,d,n,w,zb)); Q=None if w<.12 or cov>=top-.4 else max(teile(Q.intersection(box(-1,cov-.3,w+1,99))),key=lambda q:q.area,default=None)
        R=sichtbar(R if Q is None else R.difference(Q))
        if Q is None and w>=.12: Q=max((q for q in R if q.area>6 and q.bounds[2]-q.bounds[0]>1.5),key=lambda q:q.area,default=None); R=[q for q in R if q is not Q]   # großes Stück: richtige Fassade
        rest(k,o,d,n,R,mat,col)
    if Q is None: return
    offen=w>1.2 and top>4.6 and not T.get('fest') and durchgang(o[:2]+d[:2]*.3,o[:2]+d[:2]*(w-.3),T['fp'])
    if offen: T['gang']=zb+3.4; Q=max(teile(Q.intersection(box(-1,3.4,w+1,99))),key=lambda q:q.area,default=None)
    if Q is None: return
    ms=Point(m+n[:2]*3.0); nah=TN.query_nearest(ms); dist=NAMSTR[nah[0]][1].distance(ms); sicht=LineString([m+n[:2]*.6,m+n[:2]*5.5]); frei=not any(shapely.intersects(FP[j],sicht) for j in TF.query(sicht) if FP[j] is not T['fp'])
    front=(dist<(24 if T.get('aussen') else 11) or dist<18 and frei and blick(m+n[:2]*.6,n[:2],NAMSTR[nah[0]][1])) and frei and cov<1 and Q.bounds[1]<2 and w>2.2 and not offen and T['innen'] and not st['klein'] and not st.get('hof'); sn=NAMSTR[nah[0]][0]; F=Fas(k,o,d,n); F.wand=Q.buffer(.3); shapely.prepare(F.wand); F.strd=NAMSTR[nah[0]][1].distance(Point(m)); F.sicht=frei and dist<22
    ob,he,ge,ng,hg,Z=geschosse(Q,st); H_=Q.bounds[3]; ends=(0,0); F.Z=list(Z)
    F.soll=soll_seite(st,F,w) if st.get('soll') and cov<1 and Q.bounds[1]<1 and he>7 else None
    if F.soll and st['art']=='fach' and H_-he<.8:
        v=st['soll']['vor']; F.st=[(Z[i-1],min(v.get(i,0),.42)) for i in(1,2) if v.get(i,0)>.02 and i<=ng]
        if F.st:
            s_=sum(a for _,a in F.st); e_=[not any(shapely.intersects(FP[j],p) for j in TF.query(p) if FP[j] is not T['fp']) for p in(Point(o[:2]-d[:2]*.5-n[:2]*.6),Point(o[:2]+d[:2]*(w+.5)-n[:2]*.6))]; zz_=F.st[-1][0]
            for e,b_ in zip(e_,((-s_,0),(w,w+s_))):
                if e: Q=unary_union([Q,box(b_[0],zz_,b_[1],he)]).buffer(0)
    elif front and st['vor']>.02 and st['art']!='kirche' and ng>=1 and H_-he<.7 and Q.bounds[1]<1:
        ecke=[not any(shapely.intersects(FP[j],p) for j in TF.query(p) if FP[j] is not T['fp']) for p in(Point(o[:2]-d[:2]*.4-n[:2]*.5),Point(o[:2]+d[:2]*(w+.4)-n[:2]*.5))]
        vv=min(st['vor'],.34/ng); vv=min(vv,.13/ng) if any(ecke) else vv; F.st=[(z,vv) for z in Z[:ng]]; ends=tuple(.10 if e else 0 for e in ecke)
    if F.st:
        zs=[-9]+[z for z,_ in F.st]+[99]
        for i,(a,e) in enumerate(zip(zs,zs[1:])):
            y=F.off(a+.01); q=Q.intersection(box(-1,a,w+1,e))
            if a<1.: flaeche(k,o,d,n,q.intersection(box(-1,-9,w+1,1.)),mat,col,y); q=q.intersection(box(-1,1.,w+1,99))
            if q.is_empty: continue
            flaeche(k,o,d,n,q,mat,col,y,min(e,he))
            if y>0:
                _,za,_,ze=q.bounds; p=lambda u_,z,y_:o+d*u_+UP*z+n*y_; x0,x1=q.bounds[0],q.bounds[2]; y0=F.off(a-.01)
                viereck(k,mat,[p(x0,za,0),p(x0,za,y),p(x0,ze,y),p(x0,ze,0)],np.array(st['inf'])*.9); viereck(k,mat,[p(x1,za,y),p(x1,za,0),p(x1,ze,0),p(x1,ze,y)],np.array(st['inf'])*.9); viereck(k,'holz',[p(x0,za,y0-.01),p(x1,za,y0-.01),p(x1,za,y),p(x0,za,y)],np.array(st['holz'])*.5)
    elif st.get('zonen'):
        for a,e,c_,m_ in st['zonen']: flaeche(k,o,d,n,Q.intersection(box(-1,a,w+1,e)),m_,lin(c_),0,he if e>50 else None)
    else:
        beh=st['behang'] and not front and H_>he+1.5 and st['art']!='kirche'
        for a,e in((-9,1.0),(1.0,he if beh else 99)): flaeche(k,o,d,n,Q.intersection(box(-1,a,w+1,e)),mat,col,0,he if e>2 and H_-he<.7 else None)
        if beh: flaeche(k,o,d,n,Q.intersection(box(-1,he,w+1,99)),'schiefer',lin((.86,.62,.52) if st['dach'][0]>.9 else (.9,.95,1)))
    x0,z0,x1,z1=Q.bounds
    if z0<2 and T['innen'] and w>.6 and st_boden(T,o,d,n,x0,x1): pass
    kollision(k,o,d,Q)
    if w<1.1 or not T['innen'] and st['klein']: return
    rr=rng(T['id']+f'{m[0]:.1f}{m[1]:.1f}')
    if not T['innen']:
        he=Q.bounds[3]; ng=int(min(he,14)//3); nn=int(w//2.4); [F.modul('fenster',w*(i+.5)/nn,.9+3*g,1,1.5) for g in range(ng) for i in range(nn) if Q.buffer(-.1).contains(box(w*(i+.5)/nn-.5,.9+3*g,w*(i+.5)/nn+.5,2.4+3*g))]; return
    fassade(F,Q,st,front,sn in HAUPT,rr,sn)
    if front and st['art']!='kirche' and w>4 and rr.random()<.16: q=m+n[:2]*1.5; LAT.append((q[0],q[1]))
LAT=[]; FIRST=set()
