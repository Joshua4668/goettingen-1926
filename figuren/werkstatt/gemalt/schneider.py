# Kleidung, Hüte, Bärte und Gepäck passend um die Grundfiguren bauen. Bilder kommen aus kleider.jpg
import os,numpy as np
from PIL import Image
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from koerper import KN,NR,HIER,GROSS,weich,rockgewicht,vier,ARM
SEITE=2048; K=2.048   # Maße unten gelten für das Kleiderbild mit 2000 Punkten Breite
_bild=None
def bild():
    global _bild
    if _bild is None: _bild=np.asarray(Image.open(os.path.join(HIER,'kleider.jpg')).convert('RGB')).astype('f4')
    return _bild
def lies(x,y,q=None):
    q=bild() if q is None else q; return np.stack([ND.map_coordinates(q[...,c],[y,x],order=1,mode='nearest') for c in range(3)],-1)
# y0 Kragen, ys Schulter, y1 Saum, hw halbe Breite je Höhe, arm (Schulter, Bündchen, halbe Breite), fleck: Stoff für den Rücken, v: Ausschnitt (Tiefe, halber Winkel)
KLEID={
 'bauer':dict(c=250,y0=62,ys=108,y1=443,hw=[(55,42),(80,66),(108,112),(200,106),(330,108),(443,112)],arm=(138,128,92,404,27),fleck=(152,205,238,280),v=(92,.42)),
 'gehrock':dict(c=750,y0=44,ys=92,y1=430,hw=[(44,27),(70,40),(92,94),(200,92),(250,86),(300,92),(440,102)],arm=(641,112,622,346,24),fleck=(664,300,692,430)),
 'student':dict(c=1250,y0=56,ys=104,y1=440,hw=[(56,32),(80,56),(104,110),(200,106),(330,108),(440,108)],arm=(1126,128,1099,412,26),fleck=(1158,225,1184,312)),
 'tweed':dict(c=1750,y0=54,ys=104,y1=438,hw=[(54,31),(80,56),(104,110),(200,104),(330,107),(438,110)],arm=(1628,128,1597,416,26),fleck=(1662,215,1700,320)),
 'arbeiter':dict(c=250,y0=556,ys=608,y1=945,hw=[(550,40),(580,66),(608,108),(700,104),(830,107),(945,108)],arm=(140,632,93,918,26),fleck=(152,695,232,770)),
 'mantel':dict(c=750,y0=536,ys=590,y1=962,hw=[(530,38),(560,66),(590,97),(700,92),(800,99),(962,105)],arm=(650,612,610,838,28),fleck=(662,680,700,765),v=(96,.36)),
 'strick':dict(c=1250,y0=572,ys=605,y1=908,hw=[(566,46),(590,84),(605,102),(750,92),(850,104),(908,100)],arm=(1146,632,1100,930,24),fleck=(1155,650,1216,860),v=(112,.52)),
 'dame':dict(c=1750,y0=536,ys=588,y1=955,hw=[(530,42),(560,74),(590,90),(700,69),(760,72),(800,80),(955,102)],arm=(1666,612,1627,836,27),fleck=(1690,830,1738,945),v=(110,.34)),
 'schuerze':dict(c=250,y0=1104,ys=1150,y1=1456,hw=[(1104,54),(1150,62),(1195,80),(1235,84),(1350,97),(1456,106)]),
 'rock_rot':dict(c=750,y0=1050,ys=1070,y1=1436,hw=[(1050,72),(1070,75),(1150,100),(1300,132),(1436,150)]),
 'rock_karo':dict(c=1250,y0=1050,ys=1070,y1=1440,hw=[(1050,74),(1070,77),(1150,102),(1300,136),(1440,152)]),
 'maedchen':dict(c=1750,y0=1070,ys=1092,y1=1438,hw=[(1050,45),(1070,60),(1095,74),(1150,62),(1205,67),(1220,72),(1300,95),(1440,117)],arm=(1668,1100,1622,1284,24))}
def ohne_grund(b,rand=None):
    """Hintergrund des Kleiderbilds durch den nächsten Stoffpunkt ersetzen"""
    m=(np.abs(b-np.array([184,190,191.])).max(-1)<16)
    if rand is not None: m&=rand
    m=ND.binary_dilation(ND.binary_opening(m,iterations=1),iterations=5)
    if m.any() and not m.all(): i=ND.distance_transform_edt(m,return_distances=False,return_indices=True); b=b[tuple(i)]
    return b
_ruhig={}
def ruhig(f):
    """Stoffstück ohne große Flecken, damit es sich unauffällig wiederholt"""
    if f not in _ruhig:
        x0,y0,x1,y1=[int(v*K) for v in f]; q=bild()[y0:y1,x0:x1]; _ruhig[f]=q-ND.gaussian_filter(q,(18,18,0),mode='nearest')+q.mean((0,1))
    return _ruhig[f]
class Blatt:
    """Zweite Bildhälfte: hier landen Kleider und Stoffe, dazu die Maske (Rot färbbar, Grün Haar, Blau Helligkeit)"""
    def __init__(s): s.f=np.full((SEITE,SEITE,3),90,'f4'); s.m=np.zeros((SEITE,SEITE,3),'f4'); s.x=s.y=s.h=0; s.da={}
    def platz(s,w,h):
        if s.x+w>SEITE: s.x=0; s.y+=s.h; s.h=0
        assert s.y+h<=SEITE,'Blatt voll'
        r=(s.x,s.y,w,h); s.x+=w; s.h=max(s.h,h); return r
    def lege(s,name,b,faerb=0.,haar=0.):
        if name in s.da: return s.da[name]
        h,w=b.shape[:2]; r=s.platz(w,h); x,y=r[:2]; s.f[y:y+h,x:x+w]=b; l=(b@[.3,.59,.11]).mean()/255
        s.m[y:y+h,x:x+w]=[faerb if np.isscalar(faerb) else 0,haar,l]
        if not np.isscalar(faerb): s.m[y:y+h,x:x+w,0]=faerb
        s.da[name]=r; return r
    def uv(s,r,u,v,rand=3):
        x,y,w,h=r; return np.stack([(SEITE+x+rand+np.clip(u,0,1)*(w-2*rand))/(2*SEITE),1-(y+rand+np.clip(v,0,1)*(h-2*rand))/SEITE],-1)
def gitter(P,U,zu=False):
    """P (Zeilen, Spalten, 3) zu Dreiecken, Außenseite bei Zeilen nach unten und Spalten nach rechts"""
    n,m=P.shape[:2]; I=np.arange(n*m).reshape(n,m); a,b,c,d=I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]
    F=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); uv=U.reshape(-1,2)[F]; V=P.reshape(-1,3)
    if zu: J=I.copy(); J[:,-1]=I[:,0]; F=J.reshape(-1)[F]
    g=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); return V,F[g],uv[g]
def teil(V,F,uv,W): return dict(V=np.asarray(V,float),F=np.asarray(F),uv=np.asarray(uv,float),W=vier(W))
def an(V,b): W=np.zeros((len(V),len(KN))); W[:,NR[b]]=1; return W
def zusammen(T):
    n=0; o=dict(V=[],F=[],uv=[],W=[])
    for t in T: o['V'].append(t['V']); o['F'].append(t['F']+n); o['uv'].append(t['uv']); o['W'].append(t['W']); n+=len(t['V'])
    return {k:np.concatenate(v) for k,v in o.items()}
NF=72; PH=np.linspace(-np.pi,np.pi,NF+1)
def huelle(Q):
    """Radius der gespannten Hülle je Richtung"""
    R=np.stack([np.sin(PH[:-1]),-np.cos(PH[:-1])],-1); h=(Q@R.T).max(0); d=PH[:-1][:,None]-PH[None,:]; c=np.cos(d); r=np.where(c>.17,h[:,None]/np.maximum(c,.17),9).min(0); return r
def tafel(P,z0,z1,mitte,dz=.012,h=.028):
    Z=np.arange(z1-.03,z0+.05,dz); R=np.zeros((len(Z),NF+1)); ok=np.zeros(len(Z),bool)
    for i,z in enumerate(Z):
        q=P[np.abs(P[:,2]-z)<h][:,:2]-mitte
        if len(q)>5: R[i]=huelle(q); ok[i]=R[i].min()>.02 and R[i].max()<.6
    for j in range(NF+1): R[:,j]=np.interp(Z,Z[ok],R[ok,j])
    R[:,:-1]=ND.gaussian_filter(R[:,:-1],(1.2,1.5),mode=('nearest','wrap')); R[:,-1]=R[:,0]; return Z,R
def rad(Z,R,z,ph): return ND.map_coordinates(R,[(z-Z[0])/(Z[1]-Z[0]),(ph+np.pi)/(2*np.pi)*NF],order=1,mode='nearest')
def spiegel(x,n): x=np.mod(x,2*n); return np.where(x<n,x,2*n-x)
def rumpfpunkte(k): 
    a=k['W'][:,ARM].sum(1); return k['V'][(a<.45)&(k['W'][:,NR['Head']]<.4)]
def nahgewicht(k,P,ohne_arm=True):
    a=k['W'][:,ARM].sum(1); m=(k['W'][:,NR['Head']]<.4)&((a<.6) if ohne_arm else True); d,i=cKDTree(k['V'][m]).query(P,k=8); w=1/(d+.01)**2; return (k['W'][m][i]*w[...,None]).sum(1)/w.sum(1)[:,None]
def zachsel(k): return k['J']['LeftUpperArm'][2]-.15*GROSS[k['name']]/1.75
def kappen(t,wert):
    """Netz an der Linie wert=0 sauber abschneiden, wert<0 bleibt"""
    V,F,uv,W=t['V'],t['F'],t['uv'],t['W']; w=wert[F]; inn=w<0; n=inn.sum(1); aV=[V];aW=[W];aF=[F[n==3]];aU=[uv[n==3]]; z=len(V)
    for ein in(1,2):
        i=np.nonzero(n==ein)[0]
        if not len(i): continue
        a=np.argmax(inn[i]==(ein==1),1); o=[(a+q)%3 for q in range(3)]; f=[F[i,q] for q in o]; u=[uv[i,q] for q in o]; g=[w[i,q] for q in o]; m=len(i); P=[];U=[]
        for q in(1,2):
            t_=(g[0]/(g[0]-g[q]))[:,None]; aV.append(V[f[0]]*(1-t_)+V[f[q]]*t_); aW.append(W[f[0]]*(1-t_)+W[f[q]]*t_); U.append(u[0]*(1-t_)+u[q]*t_); P.append(np.arange(z,z+m)); z+=m
        if ein==1: aF.append(np.stack([f[0],P[0],P[1]],-1)); aU.append(np.stack([u[0],U[0],U[1]],1))
        else: aF+= [np.stack([P[0],f[1],f[2]],-1),np.stack([P[0],f[2],P[1]],-1)]; aU+=[np.stack([U[0],u[1],u[2]],1),np.stack([U[0],u[2],U[1]],1)]
    V=np.concatenate(aV);W=np.concatenate(aW);F=np.concatenate(aF);uv=np.concatenate(aU); ii,um=np.unique(F,return_inverse=True); return dict(V=V[ii],F=um.reshape(-1,3),uv=uv,W=W[ii])
def armweg(k,V):
    J=k['J']; S=np.where(V[:,0]>0,1,-1)[:,None]; A,E,H=[J['Left'+x] for x in('UpperArm','LowerArm','Hand')]; Q=V*np.array([1,1,1])*np.where(np.arange(3)==0,S,1); l1=np.linalg.norm(E-A); return ((Q-A)@(E-A))/l1,Q
def schulter(k,B,art,rr,m,z0,zs,ztop,saum,dicke,kipp,v):
    """Schulterpartie aus der Körperoberfläche selbst: geglättet, aufgedickt, mit demselben Bild"""
    g=GROSS[k['name']]/1.75; V,F,W=k['V'],k['F'],k['W']; a=W[:,ARM].sum(1); ok=(W[:,NR['Head']]<.5)&(V[:,2]>zachsel(k)-.16*g); t0,_=armweg(k,V); ok&=~((a>.5)&(t0>.26*g))
    f=F[ok[F].all(1)]; ii,um=np.unique(f,return_inverse=True); f=um.reshape(-1,3); P=V[ii].copy(); w=W[ii]; n=len(P); import scipy.sparse as sp
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); M=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); M.data[:]=1; gr=np.asarray(M.sum(1)).ravel(); D=sp.diags(1/np.maximum(gr,1)); L=D@M
    for i in range(12): P=.5*P+.5*(L@P); P=P+.33*(P-L@P) if i%2 else P
    N=np.zeros_like(P); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); [np.add.at(N,f[:,i],fn) for i in range(3)]
    for i in range(3): N=L@N
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; P=P+N*(dicke+.009*g); aw=w[:,ARM].sum(1); t,Q=armweg(k,P); ph=np.arctan2(P[:,0]-m[0],-(P[:,1]-m[1])); u=(ph/np.pi+1)/2; vv=(ztop-P[:,2])/(ztop-saum)
    J=k['J']; A,E,H=[J['Left'+x] for x in('UpperArm','LowerArm','Hand')]; l1=np.linalg.norm(E-A); l2=np.linalg.norm(H-E); Lg=l1+l2*.985; d=(E-A)/l1; e2=np.array([0,-1.,0]); e2=e2-d*(e2@d); e2/=np.linalg.norm(e2); e1=np.cross(e2,d); re=Q-A; ps=np.arctan2(re@e2,re@e1); ua=np.mod((np.pi-ps)/(2*np.pi),1)
    arm=np.zeros(len(f),bool); uf=u[f]; sp_=(uf.max(1)-uf.min(1))>.5; uf[sp_]=np.where(uf[sp_]<.5,uf[sp_]+1,uf[sp_]); uf=np.clip(uf,0,1); uv=B.uv(rr,uf,vv[f]); ra=B.da[k['name']+art+'arm']; ub=ua[f]; s2=(ub.max(1)-ub.min(1))>.5; ub[s2]=np.where(ub[s2]<.5,ub[s2]+1,ub[s2]); ub=np.clip(ub,0,1); uv[arm]=B.uv(ra,ub,np.clip(t/Lg,0,1)[f])[arm]
    tt=dict(V=P,F=f,uv=uv,W=w); oben=P[:,2]-(z0+kipp(P[:,2],ph))
    if v: oben=np.maximum(oben,P[:,2]-(z0-v[0]*np.maximum(0,1-np.abs(ph)/v[1])+kipp(P[:,2],ph)))
    unten=np.where(aw>.5,t-.20*g,zachsel(k)-.04*g-P[:,2]); unten=(1-weich(.3,.7,aw))*(zachsel(k)-.04*g-P[:,2])+weich(.3,.7,aw)*(t-.20*g)
    tt=dict(tt,oben=0); w1=oben; tt=kappen(tt,np.maximum(w1,unten)); tt['W']=vier(tt['W']); return tt
def rumpf(k,B,art,saum,dicke=.014,weit=0.,faerb=0.,umhaengen=1.,oben=None,vorn=None,groesse=(640,512),taille=None):
    """Jacke, Mantel, Rock oder Schürze. saum, oben: Höhe in m; weit: Zugabe je m unter der Hüfte; vorn: nur vorne, mit Umriss aus dem Bild"""
    s=KLEID[art]; J=k['J']; g=GROSS[k['name']]/1.75; hu=J['LeftUpperLeg'][2]; z0=oben if oben else J['Neck'][2]+.035*g; zs=J['LeftUpperArm'][2]+.035*g if not oben else z0-.03*g
    P=rumpfpunkte(k); m=np.array([0,(P[:,1].min()+P[:,1].max())/2*.4+J['Chest'][1]*.6]); Z,R=tafel(P,z0,saum,m); R=R+dicke
    if weit is not None:
        for i in range(len(Z)-2,-1,-1):
            if Z[i]<hu+.04*g: R[i]=np.maximum(R[i],R[i+1]+weit*(Z[1]-Z[0]))
    if taille: R-=taille*np.exp(-((Z-J['Spine'][2])/(.07*g))**2)[:,None]*np.maximum(np.abs(np.sin(PH)),.3)[None]
    kipp=lambda z,ph:0 if oben else .035*g*weich(zs-.02,z0,z)*(-np.cos(ph))
    # Bild rechnen
    w,h=groesse; pu,pv=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); ph=(pu*2-1)*np.pi; ztop=z0+.045*g; z=ztop+(saum-ztop)*pv
    y=np.interp(z,[saum,zs,z0],[s['y1'],s['ys'],s['y0']]); hw=np.interp(y,*zip(*s['hw'])); r=rad(Z,R,z,ph); xs=r*np.sin(ph); hb=np.abs(rad(Z,R,z,np.full_like(z,np.pi/2)))
    q=.55*np.clip(xs/hb,-1,1)+.45*np.clip(ph/(np.pi/2),-1,1)*np.sign(np.cos(ph)+1e-9)**0; vornbild=ohne_grund(lies((s['c']+q*hw*.93)*K,y*K),np.abs(q)>.7); ganz=vornbild
    if vorn is None:
        if 'fleck' in s:
            x0,y0,x1,y1=s['fleck']; pm=(s['y1']-s['ys'])/(zs-saum); hinten=lies(spiegel(np.abs(np.pi-np.abs(ph))*r*pm,x1-x0)*K,spiegel((zs-z)*pm,y1-y0)*K,ruhig(s['fleck']))*(.93+.10*np.cos(ph*6)*weich(.2,1,pv))[...,None]
            hinten*=(1-.18*np.exp(-((np.pi-np.abs(ph))/.03)**2))[...,None]
        else:
            q2=np.sin(ph); hinten=lies((s['c']+q2*hw*.93)*K,y*K)
        a=weich(np.pi/2-.02,np.pi/2+.16,np.abs(ph))[...,None]; ganz=vornbild*(1-a)+hinten*a
    ganz*=(.86+.14*weich(0,.06,1-pv))[...,None]
    fe=faerb
    if art=='student':   # Band in Blau, Weiß, Gold
        vo=np.abs(ph)<np.pi/2+.08; ro=(vornbild[...,0]>vornbild[...,1]*1.7)&(vornbild[...,0]>110)&vo; ganz[ro]=ganz[ro][:,[2,1,0]]*[1.,1.1,.95]+[0,22,25]
        band=ND.binary_dilation(ro|((vornbild.min(-1)>150)&vo),iterations=6)&vo; fe=faerb*(1-band)
    if art in('gehrock','tweed','arbeiter','student'): # Hemd und Schlips nicht färben
        kr=(np.abs(q)*hw<44)&(y<s['y0']+110)&((ganz.min(-1)>120)|(ganz[...,0]>ganz[...,2]*1.9)); fe=fe*(1-ND.binary_dilation(kr,iterations=5)*1.) if not np.isscalar(fe) or kr.any() else fe
    if art=='maedchen': fe=faerb*ND.binary_opening(ganz[...,2]>ganz[...,0]*1.15,iterations=2)
    rr=B.lege(k['name']+art,ganz,fe) if vorn is None else None
    # Netz
    ns=36 if vorn is None else 20; nz=17
    if vorn is None: a=np.linspace(-np.pi,np.pi,ns+1)[None].repeat(nz,0)
    v=s.get('v'); 
    if vorn is None:
        a0=a[0]; tief=(v[0]*(z0-saum)/(s['y1']-s['y0'])*np.maximum(0,1-np.abs(a0)/(v[1]*2.2)))if v else 0*a0
        if v: 
            t=np.linspace(-1,1,ns+1); a0=np.pi*(t*.72+.28*t**3); a=a0[None].repeat(nz,0); tief=v[0]*(z0-saum)/(s['y1']-s['y0'])*np.maximum(0,1-np.abs(a0)/(v[1]*2.2))
        t=np.linspace(0,1,nz)[:,None]; zo=np.minimum(z0-tief,zachsel(k)+.035*g) if not oben else z0-tief; zz=zo[None]*(1-t)+saum*t
    else:
        t=np.linspace(0,1,nz)[:,None]; zz=(z0*(1-t)+saum*t).repeat(ns+1,1); yy=np.interp(zz,[saum,zs,z0],[s['y1'],s['ys'],s['y0']]); br=np.interp(yy,*zip(*s['hw']))/106*vorn; a=np.linspace(-1,1,ns+1)[None]*br
    zz2=zz+kipp(zz,a); rn=rad(Z,R,zz2,a)
    if vorn is not None: rn=rn*1.0
    falten=.0
    if weit and vorn is None: falten=.010*g*weich(0,1,(hu-zz2)/max(hu-saum,.1))*np.cos(a*9)
    rn=rn+falten; X=np.stack([m[0]+rn*np.sin(a),m[1]-rn*np.cos(a),zz2],-1)
    u=(a/np.pi+1)/2 if vorn is None else (np.linspace(-1,1,ns+1)[None]*np.full_like(a,1)*.5+.5)
    if vorn is not None:   # eigenes, flaches Bild für die Schürze
        pu2,pv2=np.meshgrid(np.linspace(-1,1,256),np.linspace(0,1,512)); zq=z0*(1-pv2)+saum*pv2; yq=np.interp(zq,[saum,zs,z0],[s['y1'],s['ys'],s['y0']]); fl=lies((s['c']+pu2*np.interp(yq,*zip(*s['hw']))*.985)*K,yq*K); rr=B.lege(k['name']+art+'v',fl,faerb); U=B.uv(rr,u,(z0-zz)/(z0-saum))
    else: U=B.uv(rr,u,(ztop-zz2)/(ztop-saum))
    # umgeschlagene Kante unten und oben, damit der Stoff dick aussieht
    ein=lambda Q,d:np.stack([m[0]+(Q[...,0]-m[0])*d,m[1]+(Q[...,1]-m[1])*d,Q[...,2]],-1)
    X=np.concatenate([ein(X[:1],.93),X,ein(X[-1:],.93)]); U=np.concatenate([U[:1],U,U[-1:]])
    V,F,uv=gitter(X,U,vorn is None); 
    W=nahgewicht(k,V); un=weich(-(hu+.10*g),-(hu-.02*g),-V[:,2])[:,None]; W=W*(1-un)+rockgewicht(k['name'],V,J)*un
    erg=teil(V,F,uv,W)
    if vorn is None and not oben: erg=zusammen([erg,schulter(k,B,art,rr,m,z0,zs,ztop,saum,dicke,kipp,(v[0]*(z0-saum)/(s['y1']-s['y0']),v[1]*2.2) if v else None)])
    return erg,dict(Z=Z,R=R,m=m,z0=z0,saum=saum,v=(v[0]*(z0-saum)/(s['y1']-s['y0']),v[1]*2.2) if v else None)
def aermelbild(k,B,art,faerb):
    s=KLEID[art]; xs,ys,xe,ye,hw=s['arm']; w,h=160,256; pu,pv=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
    q=np.cos(pu*2*np.pi); b=lies((xs+(xe-xs)*pv+q*hw*.86)*K,(ys+(ye-ys)*pv)*K)
    if art=='student': ro=(b[...,0]>b[...,1]*1.6)&(b[...,0]>110); b[ro]=b[~ro].mean(0)
    if 'fleck' in s:   # Ärmel so hell wie der Rücken, sonst sieht man die Naht
        l=lambda x:np.median(x@np.array([.3,.59,.11])); x0,y0,x1,y1=s['fleck']; b=b*np.clip(l(bild()[int(y0*K):int(y1*K),int(x0*K):int(x1*K)])/l(b),.6,1.4)
    if art=='maedchen': faerb=0.
    return B.lege(k['name']+art+'arm',ohne_grund(b),faerb)
def aermel(k,B,art,bis=.97,dicke=.012,faerb=0.):
    J=k['J']; g=GROSS[k['name']]/1.75; rr=aermelbild(k,B,art,faerb); aus=[]
    for S,vz in(('Left',1),('Right',-1)):
        A,E,H=J[S+'UpperArm'],J[S+'LowerArm'],J[S+'Hand']; l1=np.linalg.norm(E-A); l2=np.linalg.norm(H-E); L=l1+l2*bis; T=np.linspace(.14*g,L,9); wa=k['W'][:,[NR[S+x] for x in('UpperArm','LowerArm','Hand')]].sum(1); P=k['V'][wa>.35]
        X=[]
        for i,t in enumerate(T):
            d1=(E-A)/l1; d2=(H-E)/l2; mi=weich(l1-.07*g,l1+.07*g,np.array(t)); c=A+d1*t if t<l1 else E+d2*(t-l1); d=d1*(1-mi)+d2*mi; d/=np.linalg.norm(d)
            e2=np.array([0,-1.,0]); e2-=d*(e2@d); e2/=np.linalg.norm(e2); e1=np.cross(e2,d); rel=P-c; na=np.abs(rel@d)<.03*g; pr=rel[na]; pr=pr[np.linalg.norm(pr-np.outer(pr@d,d),axis=1)<.16*g]
            Q=np.stack([pr@e1,pr@e2],-1); m0=np.median(Q,0) if len(Q) else np.zeros(2); m0=(Q.min(0)+Q.max(0))/2*.8 if len(Q) else m0
            ps=np.linspace(0,2*np.pi,13) if S=='Right' else np.pi-np.linspace(0,2*np.pi,13)
            if len(Q)>4:
                h_=((Q-m0)@np.stack([np.cos(ps[:-1]),np.sin(ps[:-1])],0)).max(0); r=np.r_[h_,h_[0]]*.98
            else: r=np.full(13,.05*g)
            r=.5*r+.5*r.mean()+dicke; r=np.maximum(r,np.interp(t,[0,l1,L],[.078,.062,.05])*g)
            X.append(c+m0[0]*e1+m0[1]*e2+r[:,None]*(np.cos(ps)[:,None]*e1+np.sin(ps)[:,None]*e2))
        X=np.array(X); X[1:-1]=.25*X[:-2]+.5*X[1:-1]+.25*X[2:]; cz=X[-1].mean(0); X=np.concatenate([X,(cz+(X[-1]-cz)*.8)[None]]); v=np.r_[np.clip(T/L,0,1),1.][:,None].repeat(13,1); u=np.linspace(0,1,13)[None].repeat(len(X),0)
        V,F,uv=gitter(X,B.uv(rr,u,v),True); 
        # Richtung prüfen
        n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); mi=V[F].mean(1); ach=A+np.clip(((mi-A)@(H-A))/((H-A)@(H-A)),0,1)[:,None]*(H-A)
        if ((mi-ach)*n).sum()<0: F=F[:,::-1]; uv=uv[:,::-1]
        t=((V-A)@(E-A))/l1; tl=np.minimum(t,l1)+np.maximum(0,(V-E)@(H-E)/l2); W=np.zeros((len(V),len(KN))); b_=weich(-.03*g,.09*g,tl); u_=weich(l1-.07*g,l1+.07*g,tl)
        W[:,NR['Chest']]=(1-b_)*.7; W[:,NR[S+'UpperArm']]=1-W[:,NR['Chest']]-u_*b_; W[:,NR[S+'LowerArm']]=u_*b_; aus.append(teil(V,F,uv,W))
    return aus
def koerperrest(k,rum=None,arm=None,hut=None,bis_bein=None,weg=None):
    """Alles vom Körper, was unter der Kleidung verschwindet, fällt weg"""
    V,F=k['V'],k['F']; g=GROSS[k['name']]/1.75; a=k['W'][:,ARM].sum(1); kopf=k['W'][:,NR['Head']]; fort=np.zeros(len(V),bool); J=k['J']
    if rum:
        ph=np.arctan2(V[:,0]-rum['m'][0],-(V[:,1]-rum['m'][1])); zo=rum['z0']-.035*g-.035*g*np.cos(ph)
        if rum['v']: zo=zo-rum['v'][0]*np.maximum(0,1-np.abs(ph)/rum['v'][1])*1.15-.02*(np.abs(ph)<rum['v'][1])
        rr=rad(rum['Z'],rum['R'],V[:,2],ph); inn=np.hypot(V[:,0]-rum['m'][0],V[:,1]-rum['m'][1])<rr-.003
        fort|=(a<.5)&(kopf<.3)&(V[:,2]<zo)&(V[:,2]>rum['saum']+(.012 if rum['saum']<k['J']['LeftUpperLeg'][2]-.2*g else .03)*g)&(inn|(V[:,2]>zachsel(k)-.10*g))
    if arm:
        for S in('Left','Right'):
            A,E,H=J[S+'UpperArm'],J[S+'LowerArm'],J[S+'Hand']; l=np.linalg.norm(H-E); t=(V-E)@(H-E)/l/l; wa=k['W'][:,[NR[S+x] for x in('UpperArm','LowerArm','Hand')]].sum(1); fort|=(wa>=.5)&(t<arm-.03)
    if hut is not None: fort|=(kopf>.4)&hut(V)
    if weg is not None: fort|=weg(V)
    n=~fort[F].all(1); F2=F[n]; uv=k['uv'][n]*[.5,1]; ii,um=np.unique(F2,return_inverse=True); return teil(V[ii],um.reshape(-1,3),uv,k['W'][ii])
# ---------- Stoffproben ----------
HAAR={'mann':(188,142,82),'alter':(172,170,166),'frau':(104,72,48),'kind':(172,88,42)}
def proben(B,grund=''):
    rs=np.random.RandomState(26); b=bild(); n=192
    def aus(x0,y0,x1,y1): return np.asarray(Image.fromarray(b[int(y0*K):int(y1*K),int(x0*K):int(x1*K)].astype('u1')).resize((n,n),3)).astype('f4')
    B.lege('fisch',aus(40,1540,250,1750),.75); B.lege('flick',aus(540,1540,960,1960),.5); B.lege('masche',aus(1040,1540,1240,1740),.8); B.lege('blume',aus(655,1170,845,1360),.0); B.lege('stroh',aus(1540,1540,1740,1740),.12)
    def glatt(c,st=7,streif=0,senk=0):
        z=ND.gaussian_filter(rs.randn(n,n),3,mode='wrap')*3+ND.gaussian_filter(rs.randn(n,n),14,mode='wrap')*14
        if streif: z+=ND.gaussian_filter(rs.randn(n,n),(26,1.6) if senk else (1.6,26),mode='wrap')*streif
        return np.clip(np.array(c,'f4')[None,None]*(1+z[...,None]*st/100),0,255)
    for nm,c,f,h,kw in(('filz',(96,88,82),1,0,{}),('schwarz',(44,42,46),0,0,{}),('leder',(112,68,40),0,0,{}),('holz',(136,96,60),0,0,dict(streif=10)),('eisen',(74,74,78),0,0,{}),('leinen',(226,216,196),0,0,dict(streif=4)),('rot',(142,48,42),0,0,{}),('gold',(196,152,72),0,0,{}),('haar',HAAR.get(grund,(150,120,92)),0,1,dict(streif=16,senk=1)),('pelz',(74,56,46),0,0,dict(streif=14,senk=1)),('gruen',(104,128,62),0,0,{}),('tuch',(190,170,140),1,0,dict(streif=3)),('blau',(56,78,116),0,0,{})): B.lege(nm,glatt(c,**kw),f,h)
def uvp(B,name,u,v): return B.uv(B.da[name],u,v,8)
# ---------- Grundformen ----------
def drehen(B,stoff,P,mitte,rx=1.,ry=1.,n=24,kipp=0.,form=None):
    """Drehkörper: P Liste (Radius, Höhe) von unten außen nach oben Mitte"""
    a=np.linspace(-np.pi,np.pi,n+1); P=np.array(P,float)[::-1]; r=P[:,0][:,None]; X=np.stack([r*np.sin(a)[None]*rx,-r*np.cos(a)[None]*ry,P[:,1][:,None]+0*a[None]],-1)
    if form is not None: X=form(X)
    c,s=np.cos(kipp),np.sin(kipp); X=np.stack([X[...,0],X[...,1]*c-X[...,2]*s,X[...,1]*s+X[...,2]*c],-1)+np.asarray(mitte); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; l/=max(l[-1],1e-6)
    U=uvp(B,stoff,np.abs(np.linspace(-1,1,n+1))[None].repeat(len(P),0),l[:,None].repeat(n+1,1)); return gitter(X,U,True)
def rohr(B,stoff,Q,r,n=8,um=1.):
    Q=np.array(Q,float); r=np.broadcast_to(np.array(r,float),(len(Q),)); d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; a=np.linspace(0,2*np.pi,n+1); X=[]
    ref=np.array([1.,0,0]) if abs(d[0]@[1,0,0])<.8 else np.array([0,1.,0])
    for q,t,ra in zip(Q,d,r):
        e1=ref-t*(ref@t); e1/=np.linalg.norm(e1); ref=e1; e2=np.cross(t,e1); X.append(q+ra*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2))
    X=np.array(X); X=np.concatenate([Q[:1,None].repeat(n+1,1),X,Q[-1:,None].repeat(n+1,1)]); U=uvp(B,stoff,np.linspace(0,1,n+1)[None].repeat(len(X),0),np.linspace(0,um,len(X))[:,None].repeat(n+1,1)); V,F,uv=gitter(X,U,True); return V,F[:,::-1],uv[:,::-1]
def kiste(B,stoff,c,s,R=np.eye(3)):
    s=np.array(s)/2; V=[];F=[];U=[]
    for ax in range(3):
        for vz in(-1,1):
            u,v=(ax+1)%3,(ax+2)%3; q=np.zeros((4,3)); q[:,ax]=vz*s[ax]; q[:,u]=np.array([-1,1,1,-1])*s[u]; q[:,v]=np.array([-1,-1,1,1])*s[v]; i=len(V)*4; V.append(q); f=[[0,1,2],[0,2,3]] if vz>0 else [[0,2,1],[0,3,2]]; e=np.array([[0,0],[1,0],[1,1],[0,1]],float)
            for t in f: F.append([i+j for j in t]); U.append(e[t])
    return np.concatenate(V)@np.array(R).T+np.array(c),np.array(F),(lambda U:uvp(B,stoff,U[...,0],U[...,1]))(np.array(U))
def kugel(B,stoff,c,r,n=8):
    t=np.linspace(-np.pi/2,np.pi/2,n//2+2); return drehen(B,stoff,[(np.cos(x)*r+1e-5,np.sin(x)*r) for x in t],c,n=n)
