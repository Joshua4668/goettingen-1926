import numpy as np, bpy, math, os
D2=math.pi/180
TILE=dict(pflaster=2.2,bruchstein=2.6,sandstein=2.4,platten=2.6,putz=3.2,holz=1.6,ziegel=1.6,schiefer=1.3,neutral=1.5,glas=2,blatt=1,wasser=2,metall=1,bronze=1,schilder=1,stoff=1.5,licht=1,stein=2.0,stoffhell=1.5,backstein=1.5,schnitz=1.0,saum=1,schauglas=1,bleiglas=1,glasklar=1,laub=1,tuch=1,pholz=1.6,pmetall=1.5,rauch=1,dampf=1,wirbel=1,laternenglas=1,laternenscheibe=1)
def T(x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1):
    cx,sx,cy,sy,cz,sz=[f(a*D2) for a in(rx,ry,rz) for f in(math.cos,math.sin)]
    R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    M=np.eye(4); M[:3,:3]=R*s; M[:3,3]=(x,y,z); return M
# abgekantete Box als Schablone
def _tpl():
    ax=[(0,1,2),(1,2,0),(2,0,1)]; V=[];idx={}
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):
                for a in range(3): idx[(sx,sy,sz,a)]=len(V); V.append(((sx,sy,sz),a))
    Q=[];Tn=[]
    for a,b,c in ax:
        for s in(-1,1):
            q=[]
            for sb,sc in((-1,-1),(1,-1),(1,1),(-1,1)):
                k=[0,0,0];k[a]=s;k[b]=sb;k[c]=sc; q.append(idx[(*k,a)])
            Q.append(q)
        for sb in(-1,1):
            for sc in(-1,1):
                f=lambda sa,ax_:(lambda k:idx[(*k,ax_)])([ {a:sa,b:sb,c:sc}[t] for t in range(3)])
                Q.append([f(-1,b),f(1,b),f(1,c),f(-1,c)])
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1): Tn.append([idx[(sx,sy,sz,a)] for a in range(3)])
    S=np.array([v[0] for v in V],float); I=np.array([[1 if a!=v[1] else 0 for a in range(3)] for v in V],float)
    P=S*(1-.3*I)
    def fix(F):
        o=[]
        for f in F:
            n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); o.append(f if n@P[f].mean(0)>0 else f[::-1])
        return np.array(o)
    return S,I,fix(Q),fix(Tn)
_S,_I,_Q,_T=_tpl()
class Geo:
    def __init__(s): s.d={}; s.W=np.eye(4); s.L=[np.eye(4)]; s.warp=None; s.g='welt'; s.rng=np.random.default_rng(5); s.shade=None; s.feld=None
    def kram(s,feld,**k): return Kram(s,feld,**k)
    def push(s,M): s.L.append(s.L[-1]@M)
    def pop(s): s.L.pop()
    def scheibe(s):
        """Nummer der nächsten Fensterscheibe im Bauteil. Sie steckt als 2*Nummer in u, damit fenster.gdshader nicht jede gleich bemalt"""
        s.sch=getattr(s,'sch',{}); s.sch[s.g]=s.sch.get(s.g,-1)+1; return s.sch[s.g]
    def add(s,mat,P,uv=None,col=(1,1,1),along=None):
        P=np.asarray(P,float); m,k=P.shape[:2]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); 
        if k==4: n=n+np.cross(P[:,2]-P[:,0],P[:,3]-P[:,0])
        if uv is None and mat in('glas','schauglas','bleiglas','glasklar'):
            if k==4: uv=np.broadcast_to(np.array([(0,0),(1,0),(1,1),(0,1)],float),(m,4,2)); uv=uv+np.array([[[2.*s.scheibe(),0]] for _ in range(m)])
            else: uv=P[:,:,[0,2]]+np.array([.5,0])
        if uv is None:
            a=np.abs(n); uv=np.empty((m,k,2)); A=a.argmax(1); t=TILE[mat]
            for ax in range(3):
                q=A==ax
                if not q.any(): continue
                o=[i for i in range(3) if i!=ax]
                if along is not None and along in o: u,v=along,[i for i in o if i!=along][0]
                else: u,v=o
                uv[q]=P[q][:,:,[u,v]]/t
            if along is not None: uv=uv+s.rng.random(2)
        else: uv=np.asarray(uv,float)
        c=np.broadcast_to(np.asarray(col,float),(m,k,3)).copy()
        if mat in('stein','sandstein'): c=c*np.array(STEIN)
        X=P@s.L[-1][:3,:3].T+s.L[-1][:3,3]
        if s.shade is not None: c*=s.shade(X)[...,None]
        if s.warp is not None: X=s.warp(X)
        X=X@s.W[:3,:3].T+s.W[:3,3]
        s.d.setdefault((s.g,mat),{3:[],4:[]})[k].append((X,uv,c))
    def box(s,mat,c,sz,bev=.02,col=(1,1,1),R=None,along=None):
        if mat=='sandstein': mat='stein'
        h=np.asarray(sz,float)/2; b=min(bev,h.min()*.6); V=_S*(h-_I*b)
        if mat=='holz' and along is None: along=int(np.argmax(sz))
        if R is not None: s.push(np.vstack([np.hstack([R,np.asarray(c,float)[:,None]]),[0,0,0,1]]))
        else: V=V+np.asarray(c,float)
        if s.feld is not None:
            V0=_S*(h-_I*b)
            for F in(_Q,_T): uv,c_=s.feld.kasten(V0,F,h); s.add('kram',V[F],uv,c_)
            if along is not None: s.rng.random(2); s.rng.random(2)   # Zufallsfolge der übrigen Teile bleibt gleich
            if R is not None: s.pop()
            return
        s.add(mat,V[_Q],None,col,along); s.add(mat,V[_T],None,col,along)
        if R is not None: s.pop()
    def beam(s,a,b,w,d,mat='holz',col=(1,1,1),bev=.025,up=(0,-1,0)):
        a,b=np.asarray(a,float),np.asarray(b,float); x=b-a; L=np.linalg.norm(x); x/=L; y=np.asarray(up,float); y=y-x*(x@y); y/=np.linalg.norm(y); z=np.cross(x,y)
        s.box(mat,(a+b)/2,(L,d,w),bev,col,np.stack([x,y,z],1),0)
    def quad(s,mat,p,uv=None,col=(1,1,1)): s.add(mat,[p],None if uv is None else [uv],col)
    def lathe(s,mat,prof,c=(0,0,0),n=16,col=(1,1,1),rot=0,sq=(1,1)):
        if mat=='sandstein': mat='stein'
        pr=np.array(prof,float); a=(np.arange(n+1)/n)*2*np.pi+rot*D2; C=np.stack([np.cos(a)*sq[0],np.sin(a)*sq[1]],1)
        V=np.concatenate([pr[:,None,:1]*C[None],np.repeat(pr[:,None,1:],n+1,1)],2)+np.asarray(c,float)
        ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; R=max(pr[:,0].max(),.05); t=TILE[mat]
        U=np.stack(np.broadcast_arrays((np.arange(n+1)/n*max(1,round(2*np.pi*R/t)))[None],(ln/t)[:,None]),2)
        f=lambda A:np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1]],2).reshape(-1,4,A.shape[2])
        P,Q=f(V),f(U); area=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)>1e-7
        if s.feld is not None:
            i=np.tile(np.arange(n),len(pr)-1); j=np.repeat(np.arange(len(pr)-1),n); r,_,k,z0,dz,_=s.feld.rund(P,n); R0=pr[:,0].max(); c0=np.asarray(c,float); A=np.empty((len(P),4,2)); kugel=getattr(s,'_kugel',False)
            for q in range(len(P)):
                a,b=j[q],i[q]%k; flach=not kugel and abs(pr[a+1,1]-pr[a,1])<abs(pr[a+1,0]-pr[a,0])
                if flach: A[q]=s.feld.uv(s.feld.deckel,.5+.48*(P[q,:,0]-c0[0])/R0,.5+.48*(P[q,:,1]-c0[1])/R0)
                else: A[q]=s.feld.uv(s.feld.feld,np.array([b,b+1,b+1,b])/k,(P[q,:,2]-z0)/dz if s.feld.feld!='eisen' else .4+.12*(P[q,:,2]-z0)/dz)
            c_=s.feld.farbe(r); oben=np.linalg.norm(P[:,2]-P[:,3],axis=1)<1e-3; unten=np.linalg.norm(P[:,0]-P[:,1],axis=1)<1e-3; voll=area&~oben&~unten   # an den Polen Dreiecke, Vierecke mit doppelter Ecke fallen sonst weg und die Kugel ist offen
            for w,e in((voll,[0,1,2,3]),(oben&~unten,[0,1,2]),(unten&~oben,[0,2,3])):
                if w.any(): s.add('kram',P[w][:,e],A[w][:,e],c_)
            return
        s.add(mat,P[area],Q[area],col)
    def tube(s,mat,pts,r,n=6,col=(1,1,1),cap=False):
        if mat=='sandstein': mat='stein'
        p=np.asarray(pts,float); r=np.broadcast_to(r,len(p)).astype(float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
        u=np.array([0,0,1.]) if abs(t[0,2])<.9 else np.array([1.,0,0]); V=[];ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        for i in range(len(p)):
            u=u-t[i]*(u@t[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(t[i],u); a=np.arange(n+1)/n*2*np.pi
            V.append(p[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
        V=np.array(V); U=np.stack(np.broadcast_arrays((ln/TILE[mat])[:,None],(np.arange(n+1)/n*.4)[None]),2)
        f=lambda A:np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1]],2).reshape(-1,4,A.shape[2])
        if s.feld is not None: g=f(U); g=g/np.maximum(g.reshape(-1,2).max(0),1e-6); s.add('kram',f(V),s.feld.uv(s.feld.feld,g[...,0],g[...,1]*.3+.35),s.feld.farbe(s.feld.zufall())); return
        s.add(mat,f(V),f(U),col)
    def ball(s,mat,c,r,n=10,col=(1,1,1),sq=(1,1,1)):
        a=np.linspace(-np.pi/2,np.pi/2,n//2+2); s.push(T(*c)@np.diag([*sq,1])); s._kugel=True; s.lathe(mat,np.stack([np.cos(a)*r+1e-5,np.sin(a)*r],1),n=n,col=col); s._kugel=False; s.pop()
    def leaves(s,c,r,n,size,cols,flat=.0,mat='blatt'):
        g=s.rng; u=g.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; r=np.broadcast_to(r,3)
        p=u*r*(g.uniform(.62,1.04,(n,1)))+c; nn=u+g.normal(0,.45,(n,3)); nn/=np.linalg.norm(nn,axis=1)[:,None]
        a=np.cross(nn,g.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(nn,a); z=size*g.uniform(.7,1.3,(n,1))
        P=np.stack([p-a*z,p-b*z*.55+nn*z*.12,p+a*z,p+b*z*.55+nn*z*.12],1); cs=np.array(cols)[g.integers(0,len(cols),n)]
        sh=(.55+.55*np.clip((u[:,2]*.7+.4),0,1))*g.uniform(.85,1.12,n); C=np.repeat((cs*sh[:,None])[:,None],4,1); s.add(mat,P,np.zeros((n,4,2)),C)
    # Wand in XZ-Ebene, Blick nach -Y, mit Öffnungen (x0,x1,z0,z1,bogen)
    def wall(s,mat,x0,x1,z0,z1,y=0,ops=(),dep=.28,col=(1,1,1),rmat=None,rcol=None,cell=1.6):
        X=sorted({x0,x1,*[o[0] for o in ops],*[o[1] for o in ops]}); Z=sorted({z0,z1,*[o[2] for o in ops],*[o[3] for o in ops]})
        sub=lambda A:np.concatenate([np.linspace(a,b,max(2,int(np.ceil((b-a)/cell))+1))[:-1] for a,b in zip(A,A[1:])]+[[A[-1]]])
        X,Z=sub(X),sub(Z); F=[]
        for a,b in zip(X,X[1:]):
            for c,d in zip(Z,Z[1:]):
                mx,mz=(a+b)/2,(c+d)/2
                if any(o[0]<mx<o[1] and o[2]<mz<o[3] for o in ops): continue
                F.append([(a,y,c),(b,y,c),(b,y,d),(a,y,d)])
        if F: s.add(mat,F,None,col)
        rm=rmat or mat; rc=rcol or col   # dep=0: nur die Wandfläche, ohne Laibungen
        for o in ops:
            a,b,c,d=o[:4]; k=o[4] if len(o)>4 else None; Y=y+dep
            if not k: pts=[(a,c),(a,d),(b,d),(b,c)]
            else:
                w=b-a; t=np.linspace(0,1,9)
                if k=='rund': arc=[(a+w/2-np.cos(np.pi*q)*w/2,d-w/2+np.sin(np.pi*q)*w/2) for q in t]
                elif k=='flach': arc=[(a+w*q,d-w*.22+np.sin(np.pi*q)*w*.22) for q in t]
                else:
                    h=.82*w; f=lambda q:np.sqrt(max(0,1-(1-q)**2)); arc=[(a+w*q,d-h+h*(f(2*q) if q<=.5 else f(2-2*q))) for q in t]
                pts=[(a,c),*arc,(b,c)]
                for (ax,az),(bx,bz) in zip(arc,arc[1:]): s.add(mat,[[(ax,y,az),(bx,y,bz),(bx,y,d),(ax,y,d)]],None,col)
            pts=pts+[pts[0]] if dep else []
            for (ax,az),(bx,bz) in zip(pts,pts[1:]):
                if abs(ax-bx)+abs(az-bz)<1e-6: continue
                s.add(rm,[[(ax,y,az),(ax,Y,az),(bx,Y,bz),(bx,y,bz)]],None,rc)
    def roof(s,A,B,C,D,mat='ziegel',sag=.12,col=(1,1,1),row=.33,rough=.02):
        A,B,C,D=[np.asarray(p,float) for p in(A,B,C,D)]; L=np.linalg.norm((C+D-A-B)/2); W=max(np.linalg.norm(B-A),np.linalg.norm(C-D)); n=max(2,int(round(L/row))); m=max(2,int(W/.8))
        N=np.cross(B-A,(D+C)/2-(A+B)/2); N/=np.linalg.norm(N); 
        if N[2]<0: N=-N
        g=s.rng; sg=np.linspace(0,1,m+1); wx=np.linalg.norm(B-A)
        def P(t,lift,j): 
            p=(A[None]*(1-sg)[:,None]+B[None]*sg[:,None])*(1-t)+(D[None]*(1-sg)[:,None]+C[None]*sg[:,None])*t
            q=p+N*lift; q[:,2]-=sag*4*sg*(1-sg)*np.sin(np.pi*min(1,t*.5+.25))+0; return q+N*j[:,None]
        J=g.normal(0,rough,(n+1,m+1)); u0=lambda t:np.linalg.norm(((A*(1-t)+D*t)[None]*(1-sg)[:,None]+(B*(1-t)+C*t)[None]*sg[:,None])-(A*(1-t)+D*t),axis=1)/TILE[mat]+ (np.linalg.norm(D-A)and t*0)
        e=(B-A)/wx; off=lambda t:((A*(1-t)+D*t)-A)@e/TILE[mat]
        for i in range(n):
            t0,t1=i/n,(i+1)/n; lo=P(t0,.075,J[i]); hi=P(t1,.012,J[i+1]); lw=P(t0,-.0,J[i]); v0=((-i-1)%4)/4; k=4 # v: 0 unten im Bild
            v0=(i%4)/4+.004; v1=(i%4+1)/4-.004; ua,ub=u0(t0)+off(t0),u0(t1)+off(t1)
            c=np.array(col)*g.uniform(.90,1.08,(m,1,1))*np.ones((m,4,3))
            s.add(mat,np.stack([lo[:-1],lo[1:],hi[1:],hi[:-1]],1) if np.cross(B-A,D+C-A-B)[2]>0 else np.stack([lo[:-1],hi[:-1],hi[1:],lo[1:]],1),
              np.stack([np.stack([ua[:-1],0*ua[1:]+v0],1),np.stack([ua[1:],0*ua[1:]+v0],1),np.stack([ub[1:],0*ua[1:]+v1],1),np.stack([ub[:-1],0*ua[1:]+v1],1)],1) if np.cross(B-A,D+C-A-B)[2]>0 else
              np.stack([np.stack([ua[:-1],0*ua[1:]+v0],1),np.stack([ub[:-1],0*ua[1:]+v1],1),np.stack([ub[1:],0*ua[1:]+v1],1),np.stack([ua[1:],0*ua[1:]+v0],1)],1),c)
            f=np.stack([lw[:-1],lw[1:],lo[1:],lo[:-1]],1); s.add(mat,f if np.cross(B-A,D+C-A-B)[2]>0 else f[:,::-1],np.full((m,4,2),.03),(.55,.45,.4))
        q=.06+sag*1.15; auf=np.cross(B-A,D+C-A-B)[2]>0; s.add('holz',[[A-N*q,D-N*q,C-N*q,B-N*q] if auf else [A-N*q,B-N*q,C-N*q,D-N*q]],None,(.25,.17,.12))
        lw=P(0,0,J[0]); lu=A+(B-A)*sg[:,None]-N*q   # Stirnbretter an Traufe und Seiten, sonst sieht man zwischen Ziegeln und Unterseite durch
        R=[*np.stack([lu[:-1],lu[1:],lw[1:],lw[:-1]],1),np.array([B-N*q,C-N*q,C,B]),np.array([D-N*q,A-N*q,A,D])]; s.add('holz',[r if auf else r[::-1] for r in R],None,(.25,.17,.12))
# ---------- Gemaltes Sammelblatt kram.webp: 4 x 4 Felder für Fässer, Kisten, Bänke und andere Deckung (gen/krambild.py)
# with G.kram('kiste'): legt alles darin auf dieses Feld. Bretterfelder haben 4 Bretter übereinander, Dauben laufen um das Fass.
KRAM=['dauben','deckel','kiste','kiste_alt','stirn','rinde','bank','eisen','tonne','apfel','kohl','pflaume','buch','papier','sandstein','wagen']
BUCH=[(.004,.160),(.172,.318),(.332,.460),(.474,.672),(.684,.822),(.834,.990)]   # linker und rechter Rand der sechs gemalten Buchrücken
BRETTER=('kiste','kiste_alt','bank','wagen')
class Kram:
    def __init__(s,G,feld,deckel=None,mal=1,ton=(1,1,1),teil=(0,1,0,1)): s.teil=teil; s.G=G; s.feld=feld; s.deckel=deckel or feld; s.mal=mal; s.ton=np.array(ton,float); s.nr=0
    def __enter__(s): s.alt=s.G.feld; s.G.feld=s; return s
    def __exit__(s,*a): s.G.feld=s.alt
    def uv(s,feld,u,v):
        i=KRAM.index(feld); r=.018; a,b,c,d=s.teil; u=a+(b-a)*np.clip(u,0,1); v=c+(d-c)*np.clip(v,0,1); return np.stack([(i%4+r+(1-2*r)*np.clip(u,0,1))/4,(3-i//4+r+(1-2*r)*np.clip(v,0,1))/4],-1)
    def zufall(s): s.nr+=1; return np.random.default_rng([s.nr,KRAM.index(s.feld),*map(ord,s.G.g)])   # eigene Folge, damit sich andere Bauteile nicht ändern
    def farbe(s,r): return s.ton*r.uniform(.88,1.)
    def kasten(s,V,F,h):
        """Flächen eines Kastens: Die lange Seite liegt längs im Feld, ein schmales Brett bekommt eines der vier gemalten"""
        r=s.zufall() if F is _Q else np.random.default_rng([s.nr,KRAM.index(s.feld),*map(ord,s.G.g)]); P=V[F]; n=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); c=s.farbe(r); reihe=int(r.integers(8)); L=int(np.argmax(h)); uv=np.empty((*P.shape[:2],2))
        for i,(p,a) in enumerate(zip(P,n.argmax(1))):
            q=(p+h)/(2*h)   # 0..1 je Achse
            if s.feld=='buch': x,z=[k for k in range(3) if k!=a] if a!=2 else (0,1); l_,r_=BUCH[reihe%6]; uv[i]=s.uv('buch',l_+(r_-l_)*(.05+.9*q[:,x]),.02+.88*q[:,2]) if a!=2 else s.uv('papier',q[:,1],.3+.1*q[:,0]); continue
            if a==L: b,d=[k for k in range(3) if k!=L]; u,v,breit=.12+q[:,b]*.1,q[:,d],0.
            else: b=3-L-a; u,v=q[:,L],q[:,b]; breit=h[b]/h[L]; v=.5+(v-.5)*min(1,h[b]/np.sort(h)[1]) if breit<.5 else v
            if s.feld in BRETTER and breit<.5: v=(reihe%4+.05+.90*v)/4; u=1-u if reihe>3 else u
            uv[i]=s.uv(s.feld,u,v)
        return uv,c
    def rund(s,P,n):
        """Gedrehte Teile: Wand rundum mal-fach wiederholt, waagerechte Flächen von oben auf das Deckelfeld"""
        r=s.zufall(); m=len(P)//n; k=n//s.mal; assert n%s.mal==0; Z=P[...,2]; z0,z1=Z.min(),Z.max(); R=np.abs(P[...,:2]).max(); return r,m,k,z0,max(z1-z0,1e-6),R
STEIN=[.88,.95,.82]
def obst_rund(me):
    """Obst bekommt weiche Kanten, sonst sehen die einfachen Kugeln wie Würfel aus"""
    n=len(me.loops); uv=np.empty(2*n,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); e=np.empty(n,np.int32); me.loops.foreach_get('edge_index',e); i=np.floor(uv.reshape(-1,2)*4); feld=(3-i[:,1])*4+i[:,0]
    if 'sharp_edge' not in me.attributes: return
    s=np.empty(len(me.edges),bool); me.attributes['sharp_edge'].data.foreach_get('value',s); s[e[np.isin(feld,[KRAM.index(q) for q in('apfel','kohl','pflaume')])]]=False; me.attributes['sharp_edge'].data.foreach_set('value',s)
MATS={}
def material(name):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    ro=dict(glas=.12,wasser=.05,metall=.45,bronze=.38,ziegel=.8,pflaster=.72,schilder=.5).get(name,.88); b.inputs['Roughness'].default_value=ro
    if name in('metall','bronze'): b.inputs['Metallic'].default_value=.75
    vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
    texn=dict(stoff='neutral',stoffhell='neutral',blatt=None,glas=None,wasser=None,metall='neutral',bronze='neutral',licht=None,**{k:None for k in('kram','saum','schauglas','bleiglas','glasklar','laub','tuch','pholz','pmetall','rauch','dampf','wirbel','vogel','laternenglas','laternenscheibe')}).get(name,name)
    if texn:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(f'tex/{texn}.png'),check_existing=True)
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        nt.links.new(t.outputs[0],mx.inputs[6]); nt.links.new(vc.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        if texn!='schilder':
            n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(os.path.abspath(f'tex/{texn}_n.png'),check_existing=True); n.image.colorspace_settings.name='Non-Color'
            nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.8; nt.links.new(n.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    else: nt.links.new(vc.outputs[0],b.inputs['Base Color'])
    if name=='licht': b.inputs['Emission Color'].default_value=(1,.55,.20,1); b.inputs['Emission Strength'].default_value=.9
    m.use_backface_culling=name not in('blatt','stoff','schilder'); MATS[name]=m; return m
def build(geo,only=None):
    objs=[]
    for (g,mat),v in geo.d.items():
        P=[];U=[];C=[];K=[]
        for k in(4,3):
            for X,uv,c in v[k]: P.append(X.reshape(-1,3));U.append(uv.reshape(-1,2));C.append(c.reshape(-1,3));K.append(np.full(len(X),k))
        P,U,C,K=map(np.concatenate,(P,U,C,K)); q=np.round(P,4); _,first,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
        me=bpy.data.meshes.new(f'{g}_{mat}'); V=P[first]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel())
        me.loops.add(len(inv)); me.loops.foreach_set('vertex_index',inv.astype(np.int32)); me.polygons.add(len(K)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(K)[:-1]].astype(np.int32))
        me.update(calc_edges=True); uvl=me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv',U.astype(np.float32).ravel())
        ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.c_[np.clip(C,0,1)**2.2,np.ones(len(C))].astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth',np.ones(len(K),bool)); me.set_sharp_from_angle(angle=38*D2); mat=='kram' and obst_rund(me); me.materials.append(material(mat))
        o=bpy.data.objects.new(f'{g}_{mat}',me); bpy.context.scene.collection.objects.link(o); objs.append(o)
    return objs
