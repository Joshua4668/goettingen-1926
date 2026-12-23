# ================= Vorstadt: was außerhalb des Walls anders ist als in der Altstadt (läuft in bauen.py, nach hz) =================
# Bis VORSTADT Meter vor dem Wall entstehen dieselben ausgearbeiteten Häuser wie innen, dahinter übernimmt umland.py.
AUSSCHNITT=[float(q) for q in os.environ['AUSSCHNITT'].split(',')] if os.environ.get('AUSSCHNITT') else None   # nur zum Testen: x0,y0,x1,y1
im_ausschnitt=lambda x,y,r=45:AUSSCHNITT is None or AUSSCHNITT[0]-r<=x<AUSSCHNITT[2]+r and AUSSCHNITT[1]-r<=y<AUSSCHNITT[3]+r   # r: Rand, damit Häuser über Kachelgrenzen ganz sind
for s in WALL: s.z=s.z-Z0
for m in MAUERN: m['oben']=m['oben']-Z0; m['unten']=m['unten']-Z0
for t in TREPPEN: t['z0']-=Z0; t['z1']-=Z0
def steg_z(x,y):
    """Höhe des Wallwegs, auch dort, wo er auf einer Brücke läuft"""
    p=np.array([x,y]); b=[(float(np.hypot(*(s.p[i]-p))),s.z[i]) for s in WALL for a,e in s.bruecken for i in range(max(a-3,0),min(e+4,len(s.p)))]; d,z=min(b,default=(99,0)); return round(float(z)+.04,2) if d<2 else None
AN_WALL=ALT.buffer(20); shapely.prepare(AN_WALL)
aussen_=lambda p:not AN_WALL.contains(p)
# Gebäude, die es 1926 nicht gab: Baujahr laut OSM oder bekannte Namen
NEU_NAMEN=('Stadthalle','Neues Rathaus','Iduna','Landgericht','Grotefendhaus','Arkaden am Gericht','SYCOR','Opel-Hochhaus','Sporthalle','Praktikumsgebäude','Freigeist','Colosseum','Fundbüro','IT-Medienhaus','Fitness','Verfügungsgebäude','Zentrales Hörsaal','Staats- und Universitätsbibliothek','Parkhaus')
def _neubauten():
    aus=[]
    for t,g,i in W:
        if 'building' not in t or len(g)<4: continue
        j=re.search(r'\d{4}',t.get('start_date','') or ''); spaet=j and int(j[0])>1927 and '<' not in t['start_date']
        if spaet or any(n in t.get('name','') for n in NEU_NAMEN): aus.append(Polygon(g).buffer(0))
    return aus
NEUBAU=_neubauten(); TNEU=STRtree(NEUBAU)
def neubau(fp): return any(NEUBAU[j].intersection(fp).area>.5*fp.area for j in TNEU.query(fp))
# LoD2-Häuser, an deren Stelle ein eigenes Bauteil steht: Bismarckhäuschen am Leinekanal
WEG={'DENILD5500003BBC','DENILD5500003Bdc'}   # Bismarckhäuschen (kommt als eigenes Modell), Betonzylinder in der Friedrichstraße
def vorsatz(q,ps):
    """Schmaler Streifen vor einem großen Haus, in den Daten ein eigener Teil, in Wirklichkeit dessen Fassade: kein Schuppen"""
    return q.area<.5*q.length and q.length>12 and any(o['fp'] is not q and o['fp'].area>50 and o['fp'].distance(q)<.4 for o in ps)
BISM_P=np.array([-181.6,-337.])
# Straßen draußen: schmaler als heute, ohne Parkplätze und Zufahrten
def strassen_1926(STR):
    aus=[]; vor=ALT.buffer(16)
    for t,l in STR:
        if vor.contains(l): aus.append((t,l)); continue
        innen=l.intersection(vor)
        if not innen.is_empty: aus+=[(t,q) for q in getattr(innen,'geoms',[innen]) if q.geom_type=='LineString' and q.length>.5]
        if t['highway'] in('service','footway') : continue
        q_=l.difference(vor); aus+=[({**t,'highway':'aussen'},q) for q in getattr(q_,'geoms',[q_]) if q.geom_type=='LineString' and q.length>.5]
    return aus
# Haustypen draußen: Gründerzeit, Backstein und Landhäuser statt Fachwerk
TYPEN_AUSSEN=dict(spaet=.005,renais=.005,kreuz=.02,raster=.05,verputzt=.13,klassik=.22,klein=.02,backstein=.20,stuck=.26,heimat=.09)
