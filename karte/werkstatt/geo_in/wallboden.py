# ================= Boden am Wall und in der Vorstadt (läuft in bauen.py, nach den Straßenmasken) =================
# Krone: Kiesweg mit Grasrändern. Böschung: Gras. Draußen: Gehwege an den Straßen, Teiche.
_maske=lambda geo:(lambda m:([cv2.fillPoly(m,[px(q.exterior.coords)],255) for q in teile(geo)],m)[1])(ras())
_weich=lambda m,s=.7:cv2.GaussianBlur((m>0).astype(np.float32),(0,0),s)
WALLWEG=unary_union([s.linie for s in WALL]); BAND=unary_union([s.linie.buffer(15) for s in WALL])
_band=_weich(_maske(BAND)); _weg=ras(); [cv2.polylines(_weg,[px(s.linie.coords)],False,255,4) for s in WALL]; _weg=_weich(_weg,.6); _fahr=cv2.dilate(linien([(t,l) for t,l in STR if t['highway'] in ECHT],lambda t:BR[t['highway']]),np.ones((3,3),np.uint8))
_h1=hz(*np.meshgrid(org[0]+np.arange(_fahr.shape[0]),org[1]+np.arange(_fahr.shape[1]),indexing='ij')); _steil=cv2.GaussianBlur(np.hypot(*np.gradient(_h1)).astype(np.float32),(0,0),1.)>.30
_quer=(_fahr>0)&~_steil   # Straßen, die den Wall kreuzen, behalten ihr Pflaster, die Böschung daneben ist Gras
garten=np.where(_quer,garten,np.maximum(garten,_band*(hm==0))).astype(np.float32); garten=np.where(_quer,garten,garten*(1-_weg)).astype(np.float32); platten=np.where(_quer,platten,platten*(1-_band)).astype(np.float32)
m_ki=np.where(_quer,m_ki,np.maximum(m_ki*(1-_band),_weg)).astype(np.float32); m_as,m_bo,m_re=[np.where(_quer,m,m*(1-np.maximum(_band,_weg))).astype(np.float32) for m in(m_as,m_bo,m_re)]
_str=linien([(t,l) for t,l in STR if t['highway']=='aussen'],lambda t:BR['aussen']); _geh=((cv2.dilate(_str,np.ones((5,5),np.uint8))>0)&(_str==0)&(stm==0)&(hm==0)); platten=np.maximum(platten,_weich(_geh*255,.8)).astype(np.float32); garten=(garten*(1-_weich(_geh*255,.8))).astype(np.float32)
for t,g,i in W:
    if t.get('natural')=='water' and len(g)>3 and Polygon(g).is_valid and Polygon(g).area>150 and BODEN.intersects(Polygon(g)): wasser=np.maximum(wasser,_weich(_maske(Polygon(g).buffer(-.4)),.6)*(_fahr==0)).astype(np.float32)
# Wasser liegt nur unten, die Ufer sind Böschung
_ufer=_weich(((_h1-cv2.erode(_h1.astype(np.float32),np.ones((11,11),np.uint8)))>.75)*255,.6); garten=np.maximum(garten,np.minimum(wasser,_ufer)).astype(np.float32); wasser=(wasser*(1-_ufer)).astype(np.float32)
# Feines Bodenraster am Wall: Felder von 2 m werden dort in 1 m geteilt. Nahtlos, weil Zwischenpunkte an groben Nachbarn gemittelt werden.
FEIN=cv2.resize(_maske(unary_union([s.linie.buffer(27) for s in WALL])),(sh[1],sh[0]),interpolation=cv2.INTER_NEAREST)>0; FEIN=FEIN[:-1,:-1]
def bodenraster(i,j,kanal):
    """Bodennetz einer Kachel ab Rasterpunkt (i, j): Punkte, Normalen, UV, Farben, Dreiecke und die vier Randreihen"""
    m=K//2; f=np.zeros((m+2,m+2),bool); a0,b0=max(i-1,0),max(j-1,0); q=FEIN[a0:i+m+1,b0:j+m+1]; f[a0-i+1:a0-i+1+q.shape[0],b0-j+1:b0-j+1+q.shape[1]]=q
    x=X[i]+np.arange(-1,K+2.); y=Y[j]+np.arange(-1,K+2.); XX_,YY_=np.meshgrid(x,y,indexing='ij'); Z=hz(XX_,YY_); gx_,gy_=np.gradient(Z,1.); Z=Z[1:-1,1:-1].copy(); XX_,YY_,gx_,gy_=(q[1:-1,1:-1] for q in(XX_,YY_,gx_,gy_)); N_=np.stack([-gx_,-gy_,np.ones_like(gx_)],-1); N_/=np.linalg.norm(N_,axis=-1,keepdims=True)
    g=np.arange(m)*2+1; e=np.arange(m+1)*2
    A_=f[1:-1,:-1]&f[1:-1,1:]; Z[np.ix_(g,e)]=np.where(A_[:,:m+1],Z[np.ix_(g,e)],(Z[np.ix_(g-1,e)]+Z[np.ix_(g+1,e)])/2)
    B_=f[:-1,1:-1]&f[1:,1:-1]; Z[np.ix_(e,g)]=np.where(B_[:m+1],Z[np.ix_(e,g)],(Z[np.ix_(e,g-1)]+Z[np.ix_(e,g+1)])/2)
    n=K+1; id_=np.arange(n*n).reshape(n,n); I=[]; F_=f[1:-1,1:-1]
    a,b=np.where(~F_); a,b=a*2,b*2; I.append(np.stack([id_[a,b],id_[a+2,b],id_[a+2,b+2],id_[a,b],id_[a+2,b+2],id_[a,b+2]],-1).ravel())
    for u in(0,1):
        for v in(0,1): a,b=np.where(F_); a,b=a*2+u,b*2+v; I.append(np.stack([id_[a,b],id_[a+1,b],id_[a+1,b+1],id_[a,b],id_[a+1,b+1],id_[a,b+1]],-1).ravel())
    I=np.concatenate(I); R=np.zeros((n,n),bool); R.ravel()[I]=True; P=np.stack([XX_,YY_,Z],-1).reshape(-1,3); s_=lambda M:cv2.remap(M,((YY_-org[1])).astype(np.float32),((XX_-org[0])).astype(np.float32),cv2.INTER_LINEAR).ravel(); C_=np.stack([s_(q) for q in kanal[:3]],-1); U_=np.stack([s_(kanal[3]),s_(kanal[4])],-1)
    rand_=[q[R.ravel()[q]] for q in(id_[:,0],id_[-1,:],id_[::-1,-1],id_[0,::-1])]; neu=np.cumsum(R.ravel())-1; w=R.ravel()
    return P[w],N_.reshape(-1,3)[w],U_[w],C_[w],neu[I],[neu[q] for q in rand_]
