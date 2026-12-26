# ================= Deckung: Fässer, Kisten, Holzstapel, Tonnen, Kübel, Tische und Bänke sind fest (läuft in bauen.py nach walldeko.py) =================
# Dahinter kann man sich hinhocken, Farbkugeln bleiben darin stecken. Die Form ist ein geschlossener Kasten mit den Maßen des Bauteils.
# Nicht fest bleibt, was schon einen Kasten hat oder auf einem Wagen liegt, und was sonst eine enge Gasse verstopfen würde.
DECKUNG=dict(fass=.95,kisten=.95,kistenstapel=.97,holzstapel=1.,buecherkarren=.97,auslagetisch=1.,regentonne=.95,kuebel=(.62,.62,.55),bank=(1.7,.5,.8))   # Anteil der wahren Maße, oder Breite, Tiefe, Höhe
GASSE=1.2   # so breit muss der Durchgang davor bleiben
def _masse():
    d=open(os.environ.get('BAUTEILE','../gen/stadt_module.glb'),'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n]); aus={}
    for m in j['meshes']:
        t=m['name'].rsplit('_',1)[0]
        if t not in DECKUNG: continue
        for p in m['primitives']: a=j['accessors'][p['attributes']['POSITION']]; lo,hi=aus.get(t,(np.full(3,9.),np.full(3,-9.))); aus[t]=(np.minimum(lo,a['min']),np.maximum(hi,a['max']))
    return aus
DM=_masse(); DE=collections.Counter()
def zugebaut(p):
    """Kommt eine Person (Halbmesser 0,32 m, dazu der Sockel) von hier keine 2,8 m weit, steht der Gegenstand in einem Schlitz zwischen Häusern. Wer dort hineinfällt, sitzt fest"""
    q=Point(p[:2]); um=q.buffer(2.9); frei=um.difference(unary_union([FP[j] for j in TF.query(um)]).buffer(.42))
    return not any(t.distance(q)<.9 and t.distance(um.exterior)<.1 for t in teile(frei))
for k_ in sorted(INS):
    for typ in DECKUNG:
        if typ in INS[k_]: n_=len(INS[k_][typ]); INS[k_][typ]=[a for a in INS[k_][typ] if not zugebaut(np.asarray(a[9:12],float))]; DE['im Schlitz weg']+=n_-len(INS[k_][typ])
for k_ in sorted(INS):
    da=[(q.min(0),q.max(0)) for q in(np.asarray(a,float).reshape(-1,3) for a in KOL[k_])] if k_ in KOL else []; da=[(a,b) for a,b in da if (b-a)[:2].max()<4]
    A_=np.array([a for a,_ in da]).reshape(-1,3); B_=np.array([b for _,b in da]).reshape(-1,3)
    for typ in DECKUNG:
        for a in INS[k_].get(typ,()):
            X,Y,Z,o=(np.asarray(a[i:i+3],float) for i in(0,3,6,9)); g=DECKUNG[typ]; lo,hi=DM[typ]
            if isinstance(g,tuple): mx=mt=0.; b,t,h=g
            else: mx=(lo[0]+hi[0])/2; mt=-(lo[2]+hi[2])/2; b,t,h=(hi[0]-lo[0])*g,(hi[2]-lo[2])*g,hi[1]*.98   # im Bauteil zeigt -z nach hinten, in der Werkstatt +y
            p=o+X*mx+Y*mt; s=np.linalg.norm(X); d=X/s; n=np.array([-d[1],d[0],0.]); b,t,h=b*s,t*s,h*np.linalg.norm(Z)
            if len(A_) and ((A_[:,:2]<=p[:2]).all(1)&(B_[:,:2]>=p[:2]).all(1)&(B_[:,2]>o[2]+.1)&(A_[:,2]<o[2]+.5)).any(): DE['schon fest']+=1; continue
            if o[2]-boden_(p)>.3: DE['liegt auf']+=1; continue
            R_=Polygon([p[:2]+d[:2]*x*b/2+n[:2]*y*t/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]); eng=False
            for r_ in(d,-d,n,-n):   # Steht auf der einen Seite ein Haus, muss auf der anderen Platz bleiben
                v=r_[:2]; w_=(b if abs(r_@d)>.5 else t)/2; frei_v=freiraum(p,r_,4.,w_)-w_; frei_h=freiraum(p,-r_,4.,w_)-w_
                if frei_h<GASSE and frei_v<GASSE: eng=True
            if eng: DE['zu eng']+=1; continue
            if weg_ab(p)<max(b,t)/2+.55: DE['im Gehweg']+=1; continue
            z=float(o[2]); e=[np.array([*q,0.]) for q in list(R_.exterior.coords)[:4]]
            KOL[k_].append(np.concatenate([[a_+UP*(z-.2),b_+UP*(z-.2),b_+UP*(z+h),a_+UP*(z-.2),b_+UP*(z+h),a_+UP*(z+h)] for a_,b_ in zip(e,e[1:]+e[:1])]+[[e[i]+UP*(z+h) for i in(0,1,2,0,2,3)]])); DE[typ]+=1
print('Deckung',dict(DE))
