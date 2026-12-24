# ================= Große begehbare Gebäude: Türöffnungen in der Fassade und Lagedaten für karte/werkstatt/gross =================
# Wird von bauen.py nach verzug.py ausgeführt. gross.json: je Gebäude die Haupttür (ort, n = Richtung nach außen) und weitere Türen.
# Schneidet je Tür einen Kasten aus Wänden und Kollision. Die gemalte Tür davor bleibt stehen, das Spiel tauscht sie gegen die echte (skripte/grossbau.gd).
GROSS=json.load(open('gross.json',encoding='utf8')); GT=[]; GROSSORTE={}
TMOD=('tuer','bogentuer','portal','reittor','torblatt_rund','torblatt_spitz','torblatt_eckig')
def _z3(p): return [round(float(p[0]),3),round(float(p[2]),3),round(float(-p[1]),3)]
TBLATT=dict(tuer=(1.1,2.13),bogentuer=(1.6,3.22),reittor=(3,5.4),torblatt_spitz=(.8,.91),torblatt_rund=(.8,.91),torblatt_eckig=(.8,.91))   # Flügelmaße der Bauteile
def tuer_suchen(p,r=1.):
    """Nächstes gemaltes Türblatt am Punkt: Zeile aus INS mit Typ"""
    l=[(np.hypot(*(np.asarray(q[9:11])-p[:2])),t,np.asarray(q,float)) for k,v in INS.items() if abs((k[0]+.5)*K-p[0])<K and abs((k[1]+.5)*K-p[1])<K for t in TBLATT for q in v.get(t,())]
    l=min(l,key=lambda x:x[0],default=None)
    if l is None or l[0]>r: raise SystemExit(f'Große Gebäude: kein Türblatt bei {p}')
    return l[1],l[2]
def tuer_malen(m,e1,n,b,h,farbe=(.40,.28,.20),stein=(.50,.42,.36)):
    """Gemalte Spitzbogentür an einer Wand ohne Tür (Kirchen, deren Eingang im Modell fehlt)"""
    k=(int(m[0]//K),int(m[1]//K)); z=lambda q,y,c: np.array([*(e1*b/.8*q),*(-n),0,0,h/.91*q,*(m+n*y),*c],float)
    INS[k]['torblatt_spitz']=list(INS[k].get('torblatt_spitz',()))+[z(1,.02,farbe)]; INS[k]['torbogen_spitz']=list(INS[k].get('torbogen_spitz',()))+[z(q,y,stein) for q,y in((1.,.02),(1.1,.10))]
for n_,g_ in GROSS.items():
    p0=np.array(g_['ort'],float); fremd='fremd' in g_
    if not fremd and not g_.get('gemalt'): t0_,q0=tuer_suchen(p0); p0=q0[9:11]; n2=-q0[3:5]
    else: n2=np.array(g_['n'],float)
    n2=n2/np.hypot(*n2); e2=np.array([-n2[0],-n2[1],0]); e1=np.cross(e2,UP); o_=np.r_[p0,g_['fremd'] if fremd else float(hz_strasse(p0[0]+n2[0]*.6,p0[1]+n2[1]*.6))]
    tl=[]; tueren=[dict(a=0,b=0,**{k:g_[k] for k in('breite','hoehe','z','zabs','tief','vor') if k in g_})]+g_.get('weitere',[])
    for t_ in tueren:
        if g_.get('gemalt'): tuer_malen(o_+e1*t_['a']+e2*t_.get('b',0)+UP*t_['z'],e1,-e2,t_['breite']+.12,t_['hoehe']+.1)
        elif not fremd:
            typ,q=tuer_suchen((o_+e1*t_['a']+e2*t_.get('b',0))[:2]); d_=q[9:12]-o_; t_.update(a=float(d_@e1),b=float(d_@e2),z=float(d_[2]),breite=float(np.hypot(*q[:2]))*TBLATT[typ][0]-.06,hoehe=float(q[8])*TBLATT[typ][1]-.04)
        else: t_['z']=t_['zabs']-o_[2]
    if not fremd: ver=feld(np.r_[p0,o_[2]+2.][None])[0]; ver[2]=0; o_=o_+ver   # die Fassade ist leicht verzogen, das Innere rückt als Ganzes mit
    for t_ in tueren:
        r_=t_.get('dreh',0)*math.pi/180; a1=e1*math.cos(r_)+e2*math.sin(r_); a2=-e1*math.sin(r_)+e2*math.cos(r_); m_=o_+e1*t_['a']+e2*t_.get('b',0)+UP*t_['z']; mod=[]
        if not fremd:
            for k,v in INS.items():
                if abs((k[0]+.5)*K-m_[0])>K or abs((k[1]+.5)*K-m_[1])>K: continue
                for typ in TMOD:
                    for q in v.get(typ,()):
                        d_=np.asarray(q[9:12])-m_
                        if abs(d_@a1)<t_['breite']*.4 and abs(d_@a2)<1. and abs(d_[2])<1.: mod.append([f'k_{k[0]}_{k[1]}',typ,_z3(ins_verziehen(typ,np.array([q]))[0][9:12])])
            GT.append((m_,a1,a2,t_['breite']/2,t_['hoehe'],t_.get('vor',.9),t_.get('tief',.7)))
            if not mod: print('GROSS: keine gemalte Tür gefunden',n_,t_)
        tl.append({k:(round(v,3) if isinstance(v,float) else v) for k,v in dict(a=t_['a'],b=t_.get('b',0),z=t_['z'],breite=t_['breite'],hoehe=t_['hoehe'],module=mod,**({'dreh':t_['dreh']} if t_.get('dreh') else {})).items()})
    so=np.array([-.70,.36,-.72]); GROSSORTE[n_]=dict(name=g_['name'],o=_z3(o_),e1=[round(float(e1[0]),5),round(float(-e1[1]),5)],sonne=[round(float(so@e1),3),round(float(so@e2),3),-.72],tueren=tl)
def tueren_schneiden(P,*rest):
    """Dreiecke (3n,...) ohne die Teile, die in einem Türkasten liegen. rest: Werte je Ecke, werden mitgeteilt"""
    P=np.asarray(P,float).reshape(-1,3,3); R=[np.asarray(r,float).reshape(len(P),3,-1) for r in rest]
    for m_,a1,a2,hb,h_,vor,tief in GT:
        q=P-m_; x=np.stack([q@a1,q@a2,q[...,2]],-1); nah=(x[...,0].min(1)<hb)&(x[...,0].max(1)>-hb)&(x[...,1].min(1)<tief)&(x[...,1].max(1)>-vor)&(x[...,2].min(1)<h_)&(x[...,2].max(1)>.02)
        if not nah.any(): continue
        neu=[]; V=np.concatenate([P,*R],2)
        for t in V[nah]:
            rest_=[list(t)]
            for a_,g,s in((a1,hb,1),(a1,-hb,-1),(a2,tief,1),(a2,-vor,-1),(UP,h_,1),(UP,.02,-1)):   # draußen vor jeder Ebene behalten, innen weiter teilen
                innen=[]
                for e in rest_:
                    d=[s*((v[:3]-m_)@a_-g) for v in e]; au,in_=[],[]
                    for i in range(len(e)):
                        j=(i+1)%len(e)
                        (au if d[i]>=0 else in_).append(e[i])
                        if (d[i]>=0)!=(d[j]>=0): w=e[i]+(e[j]-e[i])*(d[i]/(d[i]-d[j])); au.append(w); in_.append(w)
                    if len(au)>2: neu+=[np.stack([au[0],au[i],au[i+1]]) for i in range(1,len(au)-1)]
                    if len(in_)>2: innen.append(in_)
                rest_=innen
        V=np.concatenate([V[~nah]]+([np.array(neu)] if neu else [])); fl=np.linalg.norm(np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]),axis=1)>1e-4; V=V[fl]; P=V[...,:3]; j=3; R2=[]
        for r in R: R2.append(V[...,j:j+r.shape[2]]); j+=r.shape[2]
        R=R2; stat['Großtür geschnitten']+=int(nah.sum())
    return [P.reshape(-1,3)]+[r.reshape(-1,r.shape[2]) for r in R]
def gross_schreiben(): os.makedirs(OUT+'/gross',exist_ok=True); json.dump(GROSSORTE,open(OUT+'/gross/orte.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print('gross',len(GROSSORTE))
