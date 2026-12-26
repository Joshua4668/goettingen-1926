# Anbauten, Vorbauten und Treppenhäuser tragen in den Messdaten heutige Flachdächer. Hier bekommen sie Dächer, wie sie 1926 üblich waren (läuft in bauen.py, bevor die Stile verteilt werden).
def anbau_dach(T,H):
    """Zwerchgiebel, Schleppdach oder Pultdach an das Haupthaus H bauen, ohne H ein eigenes Satteldach. Gibt den Namen der Lösung zurück."""
    zb=T['zb']; unten=min(w[0][:,2].min() for w in T['wall']) if T['wall'] else zb-1.5; ze=min(r[0][:,2].min() for r in T['roof']); r=np.array(T['fp'].minimum_rotated_rectangle.exterior.coords)[:-1]; r=r if Polygon(r).exterior.is_ccw else r[::-1]
    if T['fp'].area<.8*Polygon(r).area: return 'zu verwinkelt'
    p=lambda q,z:np.array([*q,z])
    if H is not None:
        e=min(q[0][:,2].min() for q in H['roof']); f=max(q[0][:,2].max() for q in H['roof'])
        if ze-e>3.5: H=None   # ragt weit heraus
        elif f-e<1.2: return 'Haupthaus flach'
    if H is None:
        if T['fp'].area<12: return 'zu klein'
        T['wall'],T['roof']=satteldach(r,unten,ze,.9); T['ztop']=ze; return 'Satteldach'
    n_=H['fp'].buffer(.35); i=max(range(4),key=lambda i:LineString([r[i],r[(i+1)%4]]).intersection(n_).length); a,b,c,d=np.roll(r,-i,0); w=np.hypot(*(b-a)); t=np.hypot(*(c-b)); rein=(b-c)/t; e=max(e,zb+2.6)
    if ze<e-2.4:   # niedriger Anbau: Pultdach an die Hauswand
        zi,za,art=min(e-.2,ze+t*.55),ze,'Pultdach'
    elif w<=7.5 and t>=.9:   # Zwerchgiebel, der First läuft ins Hauptdach hinein
        ze=min(ze,e); steil=[math.tan(math.acos(min(1,abs(newell(q[0])[2])))) for q in H['roof']]; steil=np.clip(np.median([s for s in steil if .2<s<9] or [.8]),.4,2.); h=min(w/2*1.05,f-ze-.3)
        if h<.6: return 'kein Platz'
        q=(h/steil+.3)*rein; m1,m2=(c+d)/2,(a+b)/2+q
        T['wall']=[[np.array([p(b,unten),p(c,unten),p(c,ze),p(b,ze)])],[np.array([p(c,unten),p(d,unten),p(d,ze),p(m1,ze+h),p(c,ze)])],[np.array([p(d,unten),p(a,unten),p(a,ze),p(d,ze)])]]
        T['roof']=[[np.array([p(b+q,ze),p(m2,ze+h),p(m1,ze+h),p(c,ze)])],[np.array([p(d,ze),p(m1,ze+h),p(m2,ze+h),p(a+q,ze)])]]; T['roof']=[[o[0] if newell(o[0])[2]>0 else o[0][::-1]] for o in T['roof']]; T['ztop']=ze; return 'Zwerchgiebel'
    else: zi,za,art=e,max(e-t*.5,zb+2.4),'Schleppdach'
    if za>=zi-.05 or t>6: return 'kein Platz'
    T['wall']=[[np.array([p(b,unten),p(c,unten),p(c,za),p(b,zi)])],[np.array([p(c,unten),p(d,unten),p(d,za),p(c,za)])],[np.array([p(d,unten),p(a,unten),p(a,zi),p(d,za)])]]; T['roof']=[[np.array([p(a,zi),p(b,zi),p(c,za),p(d,za)])]]; T['ztop']=za; return art
_G=collections.defaultdict(list); _B={b.rsplit('_',1)[0] for b in json.load(open('begehbar.json'))}; ANB=collections.Counter()
for T in TEILE: _G[T['id']].append(T)
_BF=unary_union([T['fp'] for T in TEILE if T['id'] in _B])
for T in TEILE:
    if T['kirche'] or T['fn'].startswith('31001_3') or T.get('splitter') or T.get('fest') or T['id'] in _B or not T['roof'] or not 5<=T['fp'].area<=60: continue   # begehbare Häuser bleiben, ihre Räume sind auf die Wände abgestimmt
    if min(abs(newell(r[0])[2]) for r in T['roof'])<.985 or min(r[0][:,2].min() for r in T['roof'])-T['zb']<4.6: continue
    if T['fp'].minimum_rotated_rectangle.distance(_BF)<2.5: continue   # das neue Dach darf nicht in die Zimmer eines begehbaren Nachbarhauses ragen
    N=[o for o in _G[T['id']] if o is not T and o['fp'].area>T['fp'].area and o['roof'] and o['fp'].distance(T['fp'])<.3]
    ANB[anbau_dach(T,max(N,key=lambda o:o['fp'].boundary.intersection(T['fp'].buffer(.2)).length) if N else None)]+=1
print('Anbaudächer',dict(ANB))
