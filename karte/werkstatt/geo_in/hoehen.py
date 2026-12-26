# Traufhöhen: Das heutige Stadtmodell kennt ganze Zeilen mit fünf gleich hohen Geschossen. 1926 standen in den Nebenstraßen meist zwei bis drei Obergeschosse,
# und kaum zwei Nachbarn waren gleich hoch. Läuft in bauen.py, sobald alle bekannten Häuser feststehen, und vor den Anbaudächern.
_BEG={b.rsplit('_',1)[0] for b in json.load(open('begehbar.json'))}; _HS=unary_union([l for n,l in NAMSTR if n in('Markt','Weender Straße','Kornmarkt','Groner Straße','Theaterstraße')]).buffer(20); _ID=collections.defaultdict(list)
assert len(SK)==len(TEILE)
for T,sk in zip(TEILE,SK): _ID[sk].append(T)   # Teile langer Wohnzeilen sind eigene Häuser, siehe stilschluessel()
for id_,l_ in _ID.items():
    st=l_[0]['st']; c=unary_union([T['fp'] for T in l_]).centroid
    if l_[0]['id'] in _BEG or not l_[0]['innen'] or any(T['kirche'] or T.get('fest') or T['fn'].startswith('31001_3') or any(T['st'].get(k) for k in('plan','soll','name','w')) for T in l_): continue   # begehbare, bekannte und öffentliche Häuser behalten ihre Höhe
    if any('ort' in g and np.hypot(g['ort'][0]-c.x,g['ort'][1]-c.y)<45 for g in GROSSE): continue
    r=rng('traufe'+id_); lim=float(r.choice([10.6,11.6,12.4]) if _HS.contains(c) else r.choice([8.2,9.0,10.0,11.0],p=[.25,.30,.30,.15]))+r.uniform(-.3,.3)
    for T in l_:
        zb=T['zb']; zmin=min(q[0][:,2].min() for q in T['roof']) if T['roof'] else zb; he=zmin-zb
        if he<=lim+.4: continue
        h2=lim+(he-lim)*.12; tiefer=lambda w:[np.c_[q[:,:2],np.where(q[:,2]>=zmin,q[:,2]-he+h2,np.where(q[:,2]>zb,zb+(q[:,2]-zb)*h2/he,q[:,2]))] for q in w]
        T['wall'],T['roof']=[tiefer(w) for w in T['wall']],[tiefer(w) for w in T['roof']]; T['ztop']-=he-h2; stat['Traufe gesenkt']+=1
print('Traufe gesenkt',stat['Traufe gesenkt'])
