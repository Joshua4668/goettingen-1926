# ================= Verzug: alles leicht schief, bauchig, durchhängend =================
def _maske():
    g=[k for k in KIR]+[name[n] for n in('Universitätsaula','Auditorium','Deutsches Theater','Accouchierhaus') if n in name]+[rh]; m=ras(); [cv2.fillPoly(m,[px(q.exterior.coords)],255) for f in g for q in teile(f.buffer(3))]
    [cv2.fillPoly(m,[px(q.buffer(2).exterior.coords)],160) for q in(REIT,SYN)]; a=ras(); [cv2.fillPoly(a,[px(q.exterior.coords)],255) for q in teile(ALT.buffer(14))]; return (1-.88*cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),2.))*np.clip(cv2.GaussianBlur(a.astype(np.float32)/255,(0,0),4.)*2-1,0,1)
MSK=_maske()
def _sm(x,y):
    i=np.clip(x-org[0],0,MSK.shape[0]-1.01); j=np.clip(y-org[1],0,MSK.shape[1]-1.01); a=i.astype(int); b=j.astype(int); u=i-a; v=j-b
    return (MSK[a,b]*(1-u)+MSK[a+1,b]*u)*(1-v)+(MSK[a,b+1]*(1-u)+MSK[a+1,b+1]*u)*v
def feld(P):
    """Verschiebung in Metern an Punkten (n,3); am Boden null, nach oben wachsend"""
    P=np.asarray(P,float); out=np.zeros_like(P)
    for i in range(0,len(P),400000):
        p=P[i:i+400000]; x,y,z=p.T; h=np.clip(z-hz(x,y),0,40); a=np.minimum(h,14)*_sm(x,y); u=np.minimum(h/2.5,1)*_sm(x,y); s=np.sin
        out[i:i+400000,0]=a*(.0085*s(.47*x+.29*y+1.3)+.0070*s(-.33*x+.71*y+.42*h+.4)+.0045*s(1.13*x-.57*y+.65*h))
        out[i:i+400000,1]=a*(.0085*s(.31*x-.52*y+2.1)+.0070*s(.66*x+.38*y+.39*h+5.)+.0045*s(.62*x+1.07*y-.58*h))
        out[i:i+400000,2]=u*(.050*s(.83*x+.47*y+.2*h)+.045*s(-.61*x+.97*y+1.7)+.022*s(1.9*x+1.3*y+.5*h))
    return out
def teilen(P,N,U,C,L0):
    """Dreiecke halbieren, bis keine Kante länger als L ist"""
    P=P.reshape(-1,3,3);N=N.reshape(-1,3,3);U=U.reshape(-1,3,2);C=C.reshape(-1,3,3); F=[]; q=P.mean(1); w=_sm(q[:,0],q[:,1]); L=np.where(w>.45,L0,np.where(w>.05,7.,1e9))
    while len(P):
        e=np.linalg.norm(P-np.roll(P,-1,1),axis=2); m=e.max(1); k=m<=L; F.append((P[k],N[k],U[k],C[k])); k=~k; L=np.tile(L[k],2)
        if not k.any(): break
        j=e[k].argmax(1); r=np.arange(len(j)); T_=[]
        for A in(P[k],N[k],U[k],C[k]): a,b,c=A[r,j],A[r,(j+1)%3],A[r,(j+2)%3]; q=(a+b)/2; T_.append(np.concatenate([np.stack([a,q,c],1),np.stack([q,b,c],1)]))
        P,N,U,C=T_
    return [np.concatenate([f[i] for f in F]).reshape(-1,(3,3,2,3)[i]) for i in range(4)]
STAB=('balken','stein','schnitz','rinne')   # lange Teile, in Stücken verzogen, damit sie der gewellten Wand folgen
def ins_verziehen(typ,a):
    a=np.asarray(a,float); ex,ey,ez,o=a[:,0:3],a[:,3:6],a[:,6:9],a[:,9:12]
    if typ in STAB:
        L=np.linalg.norm(ex,axis=1); n=np.maximum(1,np.ceil(L/2.7)).astype(int); n=np.where(np.linalg.norm(ez,axis=1)>.75,1,n) if typ=='stein' else n; r=np.repeat(np.arange(len(a)),n); k=np.concatenate([np.arange(q) for q in n]) if len(n) else np.zeros(0); nn=n[r]; o=o[r]+ex[r]*((k+.5)/nn-.5)[:,None]; ex=ex[r]/nn[:,None]; ey=ey[r]; ez=ez[r]; c=a[r,12:15]
        q=np.abs(np.sin(o@np.array([12.99,78.23,37.72]))*437.58)%1; q2=np.abs(np.sin(o@np.array([39.35,11.14,83.16]))*243.1)%1
        if typ=='balken': ez=ez*(1.10+.22*q)[:,None]; ey=ey*(1.05+.35*q2)[:,None]; c=c*(.86+.26*q2)[:,None]
        if typ=='stein': c=c*(.92+.14*q2)[:,None]
        d1,d0=feld(o+ex/2),feld(o-ex/2); ex=ex+(d1-d0); mid=(d1+d0)/2; ez=ez+(feld(o+ez/2)-feld(o-ez/2)); return np.c_[ex,ey,ez,o+mid,c]
    if typ in('laterne','baum','denkmal','denkmal2','hirte') or a.shape[1]>15: return a
    d=feld(o); w=np.maximum(np.linalg.norm(ex,axis=1),1e-6)[:,None]; q=ex/w*np.maximum(w,.8); J=(feld(o+q/2)-feld(o-q/2))/np.maximum(w,.8); hh=np.maximum(np.linalg.norm(ez,axis=1),1e-6)[:,None]; g=ez/hh*np.maximum(hh,1.); Jz=(feld(o+g)-d)/np.maximum(hh,1.)
    return np.c_[ex+J*w,ey,ez+Jz*hh,o+d,a[:,12:15]]
def netz_verziehen(mat,P,N,U,C):
    if len(P)%3: return P,N,U,C
    P,N,U,C=teilen(P,N,U,C,3.0 if mat not in('ziegel','schiefer') else 7.0)
    return P+feld(P),N,U,C
