# Wer durch die Stadt läuft: jede Person ist eine Zeile in LEUTE. Bauen: python3 bauen.py
import numpy as np
from schneider import *
from koerper import KN,NR,GROSS,ausricht,weich
# Kopfmaße: Mitte y, Halbachsen, Höhe der Hutkrempe, Scheitel, Augen, Nase, Mund, Kinn
KOPF={'mann':dict(y=.012,rx=.142,ry=.155,kr=1.655,top=1.79,auge=(.052,1.595),nase=(-.17,1.53),mund=1.49,kinn=1.425,kb=.085),
 'alter':dict(y=.03,rx=.158,ry=.172,kr=1.60,top=1.70,auge=(.062,1.51),nase=(-.195,1.45),mund=1.395,kinn=1.30,kb=.115),
 'frau':dict(y=-.01,rx=.158,ry=.165,kr=1.575,top=1.67,auge=(.054,1.485),nase=(-.195,1.435),mund=1.39,kinn=1.325,kb=.09),
 'kind':dict(y=.005,rx=.158,ry=.166,kr=1.145,top=1.255,auge=(.057,1.06),nase=(-.165,1.025),mund=.98,kinn=.925,kb=.10)}
def kipphut(k,h): m=KOPF[k['name']]; return -.10 if h!='glocke' else -.16
def hut(k,B,art):
    m=KOPF[k['name']]; rx,ry=m['rx'],m['ry']; kp=kipphut(k,art); r=1.03; c=(0,m['y'],m['kr']); H=max(.085,m['top']-m['kr']-.005); T=[]
    if art in('fedora','melone','schlapp','stroh','kreissaege','zylinder'):
        kr={'fedora':.062,'melone':.045,'schlapp':.075,'stroh':.12,'kreissaege':.062,'zylinder':.045}[art]; st={'fedora':'filz','melone':'schwarz','schlapp':'filz','stroh':'stroh','kreissaege':'stroh','zylinder':'schwarz'}[art]; q=rx
        if art=='melone': P=[(q-.02,0),(q+kr,.002),(q+kr+.004,.010),(q+.012,.012),(q+.008,.03),(q+.002,H*.6),(q*.86,H*.98),(q*.55,H+.035),(1e-4,H+.045)]
        elif art=='kreissaege': P=[(q-.02,0),(q+kr,0),(q+kr,.010),(q+.010,.012),(q+.006,H*.95),(q-.01,H+.005),(1e-4,H+.008)]
        elif art=='stroh': P=[(q-.02,-.004),(q+kr,-.012),(q+kr,-.002),(q+.015,.012),(q+.006,.03),(q*.93,H*.8),(q*.7,H+.022),(q*.35,H+.036),(1e-4,H+.04)]
        elif art=='zylinder': P=[(q-.02,0),(q+kr,0),(q+kr,.009),(q+.010,.012),(q+.004,.03),(q+.008,.20),(q+.002,.206),(1e-4,.208)]
        else: P=[(q-.02,0),(q+kr,-.002),(q+kr,.008),(q+.012,.012),(q+.008,.03),(q*.96,H*.85),(q*.84,H+.032),(q*.5,H+.034),(1e-4,H+.026)]
        def form(X):
            X=X.copy(); rr=np.hypot(X[...,0],X[...,1]); au=np.clip((rr-q-.012)/kr,0,1)
            if art in('fedora','melone'): X[...,2]+=au*.028*np.abs(X[...,0]/np.maximum(rr,1e-6))**2-au*.010*(X[...,1]<0)
            if art in('stroh','schlapp'): X[...,2]+=au*.018*np.sin(3*np.arctan2(X[...,0],X[...,1])+.7)
            if art in('fedora','schlapp'): o=X[...,2]>H*.8; X[...,2]-=o*.032*np.exp(-(X[...,0]/.045)**2); X[...,0]*=1-o*.12*(X[...,1]<0)
            return X
        T.append(drehen(B,st,P,c,1.,ry/rx,28,kp,form)); bd={'fedora':'schwarz','melone':'schwarz','schlapp':'leder','stroh':'rot','kreissaege':'blau','zylinder':'schwarz'}[art]
        T.append(drehen(B,bd,[(q+.013,.012),(q+.0135,.040),(q+.006,.041)],c,1.,ry/rx,28,kp))
    elif art=='schieber':
        P=[(rx-.02,-.004),(rx+.010,-.004),(rx+.014,.018),(rx+.040,.040),(rx+.036,.060),(rx*.8,H+.012),(rx*.4,H+.022),(1e-4,H+.024)]
        def form(X): X=X.copy(); f=np.clip(X[...,2]/.05,0,1); X[...,1]-=f*.022; X[...,2]+=f*.010*np.where(X[...,1]>0,1,-1.2)*np.abs(X[...,1])/ry; X[...,2]+=f*.004*np.cos(8*np.arctan2(X[...,0],X[...,1])); return X
        T.append(drehen(B,'fisch',P,c,1.,ry/rx,32,kp,form)); T.append(schirm(B,'fisch',m,kp,.062))
    elif art in('couleur','baecker'):
        rx,ry=(rx+.012,ry+.014) if art=='baecker' else (rx,ry)
        P=[(rx-.02,-.004),(rx+.010,-.004),(rx+.012,.034),(rx+.030,.050),(rx+.030,.060),(rx*.6,.070),(1e-4,.074)]; hh=.018
        P=[(a,b+(hh if b>.045 else 0)) for a,b in P]; T.append(drehen(B,'blau' if art=='couleur' else 'leinen',P,c,1.,ry/rx,28,kp)); T.append(drehen(B,'gold' if art=='couleur' else 'leinen',[(rx+.013,.004),(rx+.014,.022),(rx+.010,.023)],c,1.,ry/rx,28,kp)); T+=[schirm(B,'schwarz',m,kp,.055)] if art=='couleur' else []
    elif art=='glocke':
        P=[(rx+.006,-.060),(rx+.052,-.078),(rx+.052,-.070),(rx+.018,-.040),(rx+.014,-.01),(rx+.013,.04),(rx*.98,H*.8),(rx*.80,H+.022),(rx*.48,H+.045),(1e-4,H+.052)]
        def form(X): X=X.copy(); a_=np.arctan2(X[...,0],-X[...,1]); r_=np.hypot(X[...,0],X[...,1]); X[...,2]-=np.clip((r_-rx-.016)/.03,0,1)*.016*np.abs(np.sin(a_)); return X
        T.append(drehen(B,'filz',P,c,1.,ry/rx,28,kp,form)); T.append(drehen(B,'schwarz',[(rx+.021,-.040),(rx+.018,-.004),(rx+.010,-.003)],c,1.,ry/rx,28,kp)); T+=[kugel(B,'rot',(rx+.018,m['y']-.03,m['kr']-.022),.024),kugel(B,'rot',(rx+.018,m['y']+.012,m['kr']-.016),.018)]
    t=zusammen([teil(V,F,u,an(V,'Head')) for V,F,u in T])
    ck,sk=np.cos(kp),np.sin(kp); lo={'glocke':-.035}.get(art,.004)
    def innen(V):
        y=V[:,1]-m['y']; z=V[:,2]-m['kr']; zl=-y*sk+z*ck; return lo+.004-zl
    return [t],(lambda V:innen(V)<0) if True else 0,innen
def schirm(B,stoff,m,kp,w):
    a=np.linspace(-1.05,1.05,13); X=[]
    for t,dz in((0,.006),(.5,.002),(1,-.012),(1,-.018),(0,-.002)):
        r=1+w*t*np.cos(a/1.05*np.pi/2)**.6/m['ry']; X.append(np.stack([(m['rx']+.008)*r*np.sin(a),-(m['ry']+.008)*r*np.cos(a),0*a+dz],-1))
    X=np.array(X); c,s=np.cos(kp),np.sin(kp); X=np.stack([X[...,0],X[...,1]*c-X[...,2]*s,X[...,1]*s+X[...,2]*c],-1)+np.array([0,m['y'],m['kr']]); U=uvp(B,stoff,np.linspace(0,1,13)[None].repeat(5,0),np.linspace(0,.6,5)[:,None].repeat(13,1)); V,F,u=gitter(X,U); return V,F[:,::-1],u[:,::-1]
def kopfhaube(k,B,stoff,kante,knoten=False,dick=.012,unten=None):
    """Kopftuch oder Bubikopf: Schale um den Hinterkopf, vorn offen. kante: (Höhe Stirn, Höhe unten, halber Öffnungswinkel)"""
    m=KOPF[k['name']]; P=k['V'][(k['W'][:,NR['Head']]>.5)]; zs,zu,wi=kante; mi=np.array([0,m['y']+.01]); Z,R=tafel(P,m['top']-.02,zu-.02,mi,.01,.02); R+=dick; n=30; a=np.linspace(-np.pi,np.pi,n+1)
    b=weich(wi*.8,wi*1.15,np.abs(a)); zb=zs*(1-b)+zu*b; t=np.linspace(0,1,11)[:,None]; zz=(m['top']-.018)*(1-t)+zb[None]*t; r=rad(Z,R,zz,a[None].repeat(11,0)); X=np.stack([r*np.sin(a),mi[1]-r*np.cos(a),zz],-1)
    sch=np.array([0,mi[1],m['top']+dick+.004]); ob=np.stack([sch+(X[0]-sch)*f+[0,0,.0] for f in(0,.5)]); ob[1,:,2]=m['top']+dick-.002; inn=X[-1]*1; inn[:,:2]=mi+(inn[:,:2]-mi)*.9; X=np.concatenate([ob,X,inn[None]]); v=np.linspace(0,1,len(X))[:,None].repeat(n+1,1); u=np.abs(np.linspace(-1,1,n+1))[None].repeat(len(X),0)
    T=[gitter(X,uvp(B,stoff,u,v),True)]
    if knoten: T+=[kugel(B,stoff,(0,-.10+m['y'],m['kinn']-.012),.020),rohr(B,stoff,[(0,-.10+m['y'],m['kinn']-.01),(.02,-.13+m['y'],m['kinn']-.05),(.03,-.135+m['y'],m['kinn']-.085)],[.010,.017,.004],6),rohr(B,stoff,[(0,-.10+m['y'],m['kinn']-.01),(-.02,-.13+m['y'],m['kinn']-.05),(-.028,-.135+m['y'],m['kinn']-.08)],[.010,.016,.004],6)]
    return [teil(V,F,u,an(V,'Head')) for V,F,u in T]
def gesicht_y(k,x,z,r=.016):
    V=k['V'][k['W'][:,NR['Head']]>.4]; d=np.hypot(V[:,0]-x,V[:,2]-z); q=V[(d<r)&(V[:,1]<.0)]; return q[:,1].min() if len(q) else np.interp(abs(x),[0,.1],[-.12,-.06])
def bart(k,B,art):
    m=KOPF[k['name']]; T=[]
    if art in('schnurr','voll'):
        zz=m['nase'][1]*.38+m['mund']*.62
        for vz in(-1,1):
            xs=np.array([0,.018,.036,.054,.066])*(1.15 if art=='schnurr' else 1); Q=[(vz*x,gesicht_y(k,vz*x,zz)-.006,zz-.2*x+(1.6*max(0,x-.036) if art=='schnurr' else -.2*x)) for x in xs]; T.append(rohr(B,'haar',Q,[.012,.013,.011,.007,.002],7))
    if art in('voll','spitz','back'):
        V,F=k['V'],k['F']; c=V[F].mean(1); kopf=k['W'][F][:,:,NR['Head']].min(1)>.3; unten=m['kinn']-.03; ob=m['mund']-.012 if art!='back' else m['mund']-.0
        seite=np.abs(c[:,0]); oben=ob+np.clip((seite-.05)/.07,0,1)*.10*GROSS[k['name']]/1.75; w=(c[:,2]>unten)&(c[:,2]<oben)&(c[:,1]<m['y']-.005)&kopf
        if art=='spitz': w&=seite<.052
        ii,um=np.unique(F[w],return_inverse=True); P=V[ii].copy(); f=um.reshape(-1,3); n=np.zeros_like(P); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
        for i in range(3): np.add.at(n,f[:,i],fn)
        n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; so=np.interp(np.abs(P[:,0]),[0,.05,.12],[ob,ob,ob+.10]); kante=weich(0,.03,so-P[:,2])*weich(m['y'],m['y']-.03,P[:,1]) if False else weich(0,.03,so-P[:,2])
        dk={'voll':.034,'spitz':.028,'back':.016}[art]; P+=n*(.004+dk*kante[:,None]); lang={'voll':.085,'spitz':.075,'back':.0}[art]*np.exp(-(P[:,0]/(.06 if art=='voll' else .022))**2)*weich(-(m['mund']-.03),-(m['kinn']-.01),-P[:,2])*weich(.02,.07,m['y']-P[:,1]); P[:,2]-=lang; P[:,1]-=lang*.25
        u=np.stack([(P[f][...,0]/.3+.5),(m['mund']+.1-P[f][...,2])/.35],-1); T.append((P,f,uvp(B,'haar',u[...,0],u[...,1])))
    return [teil(V,F,u,an(V,'Head')) for V,F,u in T]
def brille(k,B,stoff='eisen'):
    m=KOPF[k['name']]; ex,ez=m['auge']; y=min(gesicht_y(k,ex,ez),gesicht_y(k,ex-.015,ez))-.012; T=[]; a=np.linspace(0,2*np.pi,15); R=.030 if k['name']!='alter' else .032
    for vz in(-1,1):
        T.append(rohr(B,stoff,np.stack([vz*ex+R*np.cos(a),y+.25*np.abs(vz*ex+R*np.cos(a))**2*8*.3,ez+R*np.sin(a)],-1),.0032,5)); T.append(rohr(B,stoff,[(vz*(ex+R),y+.012,ez),(vz*(m['rx']-.012),y+.06,ez+.004),(vz*(m['rx']-.008),m['y']+.01,ez+.004)],.003,5))
    T.append(rohr(B,stoff,[(-(ex-R),y,ez+.004),(0,y-.006,ez+.012),(ex-R,y,ez+.004)],.0032,5)); return [teil(V,F,u,an(V,'Head')) for V,F,u in T]
def forme(k,**f):
    """Kopf und Körper abwandeln: nase, kinn, backen, ohren (Faktor), breit (Körper), schmal (Kopf)"""
    k=dict(k); V=k['V'].copy(); m=KOPF[k['name']]; w=weich(.3,.8,k['W'][:,NR['Head']])
    def zug(c,r,s):
        d=V-np.array(c); g=np.exp(-(d/np.array(r))**2@np.ones(3))*w; V[:]=V+d*(np.array(s)-1)*g[:,None]
    if 'nase' in f: zug((0,m['nase'][0]+.045,m['nase'][1]+.005),(.032,.05,.040),(1+(f['nase']-1)*.7,f['nase'],1+(f['nase']-1)*.5))
    if 'kinn' in f: zug((0,m['y']-.03,m['mund']+.01),(.10,.13,.07),(1,1+(f['kinn']-1)*.6,f['kinn']))
    if 'backen' in f: zug((0,m['y']-.03,m['mund']+.02),(.16,.13,.065),(f['backen'],1,1))
    if 'ohren' in f:
        for vz in(-1,1): zug((vz*(m['rx']-.03),m['y']+.03,m['auge'][1]-.02),(.045,.06,.06),(f['ohren'],f['ohren'],f['ohren']))
    if 'schmal' in f: V[:,0]*=1+(f['schmal']-1)*w
    if 'breit' in f:
        q=1+(f['breit']-1)*(1-w); a=k['W'][:,ARM].sum(1); tief=weich(k['J']['LeftLowerLeg'][2]*.6,k['J']['LeftUpperLeg'][2],V[:,2]); V[:,0]*=1+(q-1)*(1-.45*a)*np.maximum(tief,.25); V[:,1]=.03+(V[:,1]-.03)*(1+(q-1)*(1-a)*tief)
    if 'glatt' in f:   # Haare unter dem Hut anlegen
        pass
    k['V']=V; return k
# ---------- Gepäck: in der Haltung gebaut, in der es getragen wird ----------
def zurueck(V,D,b): M=np.linalg.inv(D[NR[b]]); return np.c_[V,np.ones(len(V))]@M[:3].T
def gepaeck(k,B,art,D):
    """D: Matrizen der Haltung im Stehen, passend zur Trageart"""
    J=k['J']; g=GROSS[k['name']]/1.75; T=[]; hand=(D[NR['RightHand']]@np.r_[(J['RightHand']*.4+J['Righthand']*.6),1])[:3]; ell=(D[NR['RightLowerArm']]@np.r_[J['RightLowerArm'],1])[:3]; wr=(D[NR['RightHand']]@np.r_[J['RightHand'],1])[:3]
    if art=='korb':
        c=ell*.35+wr*.65+np.array([0,0,-.235*g]); s=g
        T.append(drehen(B,'stroh',[(1e-4,0),(.10*s,0),(.135*s,.05*s),(.155*s,.13*s),(.165*s,.135*s),(.15*s,.14*s),(.13*s,.105*s),(1e-4,.10*s)],c,.8,1.15,18)); a=np.linspace(0,np.pi,11); T.append(rohr(B,'holz',np.stack([.0*a+c[0],c[1]+.17*s*np.cos(a),c[2]+.13*s+.125*s*np.sin(a)],-1),.010*s,6)); rs=np.random.RandomState(4)
        for i in range(8): T.append(kugel(B,['rot','gruen','rot','gold'][i%4],c+np.array([rs.uniform(-.07,.07)*s,rs.uniform(-.11,.11)*s,.135*s]),rs.uniform(.034,.044)*s,7))
        b='RightLowerArm'
    elif art=='buch':
        c=ell*.45+wr*.55+np.array([.035*g,0,.050*g]); T+=[kiste(B,'rot',c,(.15*g,.21*g,.035*g)),kiste(B,'leinen',c+[-.004,0,0],(.15*g,.20*g,.026*g)),kiste(B,'blau',c+[0,.01,.036*g],(.14*g,.19*g,.030*g)),kiste(B,'leder',c+[.005,-.01,.066*g],(.12*g,.17*g,.026*g))]; b='RightLowerArm'
    elif art=='tasche':
        c=hand+np.array([0,.01,-.185*g]); T+=[kiste(B,'leder',c,(.085*g,.36*g,.25*g)),kiste(B,'leder',c+[-.004*g,0,.055*g],(.095*g,.368*g,.13*g)),kiste(B,'gold',c+[-.05*g,.08*g,.0],(.012,.03,.035)),kiste(B,'gold',c+[-.05*g,-.08*g,.0],(.012,.03,.035))]; a=np.linspace(0,np.pi,7); T.append(rohr(B,'leder',np.stack([0*a+c[0],c[1]+.06*g*np.cos(a),c[2]+.12*g+.055*g*np.sin(a)],-1),.010*g,6)); b='RightHand'
    elif art=='stock':
        T.append(rohr(B,'holz',[(hand[0],hand[1]-.06,.012),(hand[0],hand[1]-.015,hand[2]*.6),(hand[0],hand[1],hand[2]+.02)],[.009,.011,.012],7)); a=np.linspace(0,np.pi,7); T.append(rohr(B,'holz',np.stack([0*a+hand[0],hand[1]+.03-.03*np.cos(a),hand[2]+.02+.03*np.sin(a)],-1),.012,7)); b='RightHand'
    elif art=='gabel':
        sch=(D[NR['Chest']]@np.r_[J['RightUpperArm']+np.array([.045,.02,.075])*g,1])[:3]; d=sch-hand; d/=np.linalg.norm(d); A=hand-d*.38*g; E=hand+d*1.12*g; T.append(rohr(B,'holz',[A,hand,sch,E],.014,7)); q=np.cross(d,[0,0,1.]); q/=np.linalg.norm(q); T.append(rohr(B,'eisen',[E-q*.085*g,E,E+q*.085*g],.010,6))
        for i in(-1,-.33,.33,1): p=E+q*.085*g*i; T.append(rohr(B,'eisen',[p,p+d*.13*g+np.array([0,0,.02]),p+d*.27*g+np.array([0,0,.055])],[.008,.007,.002],5))
        b='Chest'
    elif art=='pfeife':
        m=KOPF[k['name']]; y=gesicht_y(k,.03,m['mund']); T=[rohr(B,'schwarz',[(.028,y+.01,m['mund']),(.045,y-.05,m['mund']-.012),(.05,y-.075,m['mund']-.03)],[.004,.005,.009],6),drehen(B,'holz',[(.006,-.005),(.018,.0),(.020,.030),(.015,.034),(.013,.022),(1e-4,.02)],(.05,y-.085,m['mund']-.035),1,1,10)]; return [teil(V,F,u,an(V,'Head')) for V,F,u in T]
    elif art=='ranzen':
        y=k['V'][(np.abs(k['V'][:,2]-J['Chest'][2])<.05)&(np.abs(k['V'][:,0])<.08)][:,1].max(); c=np.array([0,y+.045,J['Chest'][2]+.02]); T=[kiste(B,'leder',c,(.23*g*1.2,.085,.24*g*1.2)),kiste(B,'fisch',c+[0,.006,.045],(.245*g*1.2,.095,.14*g*1.2)),kiste(B,'gold',c+[.05,.054,-.03],(.022,.01,.03)),kiste(B,'gold',c+[-.05,.054,-.03],(.022,.01,.03))]; return [teil(V,F,u,an(V,'Chest')) for V,F,u in T]
    return [teil(zurueck(V,D,b),F,u,an(V,b)) for V,F,u in T]
def zoepfe(k,B):
    m=KOPF[k['name']]; T=[]
    for vz in(-1,1):
        n=13; t=np.linspace(0,1,n); Q=np.stack([vz*(m['rx']-.005+.015*t),m['y']+.04-.045*t,m['auge'][1]-.02-.24*t],-1); T.append(rohr(B,'haar',Q,(.026-.010*t)*(1+.18*np.cos(np.arange(n)*np.pi)),8)); e=Q[-1]
        T+=[kugel(B,'rot',e+[0,0,.012],.017,6),rohr(B,'rot',[e+[-.035,-.006,.022],e+[0,-.01,.012],e+[.035,-.006,.022]],[.013,.005,.013],6),rohr(B,'haar',[e,e-[0,0,.022],e-[0,0,.045]],[.012,.017,.003],7)]
    return [teil(V,F,u,an(V,'Head')) for V,F,u in T]
def halstuch(k,B,stoff='rot',r=.018):
    J=k['J']; g=GROSS[k['name']]/1.75; P=k['V'][(np.abs(k['V'][:,2]-J['Neck'][2]-.02*g)<.03)&(k['W'][:,ARM].sum(1)<.2)]; m=np.array([0,np.median(P[:,1])]); h=huelle(P[:,:2]-m); a=PH[::3]; R=np.r_[h,h[0]][::3]*.92+.008; X=np.stack([R*np.sin(a),m[1]-R*np.cos(a),J['Neck'][2]+.012*g+.028*g*(-np.cos(a))],-1); V,F,u=rohr(B,stoff,X,r*g,7); return [teil(V,F,u,nahgewicht(k,V))]
# ---------- Die Leute ----------
# grund: Grundfigur, form: Gesicht und Figur, jacke: (Schnitt, Saumhöhe), rock, schuerze, hut, bart, brille, dabei: Gepäck, trage: '' | korb | schulter
LEUTE={
 'bauer':dict(grund='mann',form=dict(nase=1.35,kinn=1.10,backen=1.08,breit=1.10,ohren=1.1),jacke=('bauer',.80,.35),hut='stroh',bart='schnurr',dabei=['gabel'],trage='schulter'),
 'knecht':dict(grund='mann',form=dict(nase=.85,ohren=1.18,backen=1.05,breit=1.04),hut='schieber'),
 'student':dict(grund='mann',form=dict(nase=.9,schmal=.96),jacke=('student',.80,.25),hut='couleur',dabei=['buch'],trage='korb'),
 'student_brille':dict(grund='mann',form=dict(nase=1.12,kinn=.92,schmal=.93,breit=.95),jacke=('tweed',.80,.55),brille=1,dabei=['tasche']),
 'arbeiter':dict(grund='mann',form=dict(nase=1.2,kinn=1.15,breit=1.08),jacke=('arbeiter',.80,.3),hut='schieber',bart='back'),
 'herr':dict(grund='mann',form=dict(nase=1.05,kinn=1.06),jacke=('mantel',.52,.6),hut='fedora',bart='schnurr'),
 'baecker':dict(grund='mann',form=dict(nase=1.15,backen=1.16,breit=1.16),schuerze=.42,hut='baecker'),
 'professor':dict(grund='alter',form=dict(nase=.86,backen=.96,breit=.93),jacke=('gehrock',.44,0.),brille=1,bart='voll',dabei=['tasche']),
 'professor_hut':dict(grund='alter',form=dict(nase=.95,backen=.93,breit=.88,schmal=.95),jacke=('tweed',.62,.5),brille=1,bart='spitz',hut='melone',dabei=['buch'],trage='korb'),
 'altbauer':dict(grund='alter',form=dict(nase=1.12,ohren=1.15),hut='schlapp',bart='back',dabei=['pfeife','stock']),
 'buerger':dict(grund='alter',form=dict(nase=1.0),jacke=('mantel',.42,.65),hut='melone',bart='schnurr',dabei=['stock']),
 'wirt':dict(grund='alter',form=dict(nase=1.15,backen=1.06),schuerze=.36,bart='schnurr'),
 'baeuerin':dict(grund='frau',form=dict(nase=1.1,backen=1.05,breit=1.04),rock=('rock_rot',.27,0.),schuerze=.36,haube='tuch',dabei=['korb'],trage='korb'),
 'marktfrau':dict(grund='frau',form=dict(nase=1.25,kinn=1.08,backen=1.08,breit=1.08),jacke=('strick',.80,.6),haube='rot',schuerze=.38),
 'studentin':dict(grund='frau',form=dict(nase=.78,backen=.92,schmal=.94,breit=.84),rock=('rock_karo',.285,.35),jacke=('strick',.94,.8),bubi=1,hut='glocke',dabei=['buch'],trage='korb'),
 'dame':dict(grund='frau',form=dict(nase=.75,backen=.94,schmal=.95,breit=.86),jacke=('dame',.40,.55),pelz=1,hut='glocke'),
 'buergerin':dict(grund='frau',form=dict(nase=.85,breit=.90,schmal=.97),hut='kreissaege',dabei=['korb'],trage='korb'),
 'junge':dict(grund='kind',form=dict(),dabei=['ranzen']),
 'lausbub':dict(grund='kind',form=dict(nase=1.25,backen=1.06,ohren=1.12),hut='schieber'),
 'maedchen':dict(grund='kind',form=dict(nase=.85,ohren=.8,schmal=.98),jacke=('maedchen',.27,.5),bubi=1,zopf=1),
 'maedchen_rot':dict(grund='kind',form=dict(nase=1.0,backen=1.05,ohren=.8),rock=('rock_rot',.27,.0),haube='tuch',dabei=['korb'],trage='korb')}
def person(k0,B,name,haltung):
    p=LEUTE[name]; k=forme(k0,**p['form']); T=[]; rum=arm=None; g=GROSS[k['name']]/1.75; J=k['J']; hutweg=None; raus=[]
    if 'rock' in p:
        a,s,f=p['rock']; t,rk=rumpf(k,B,a,s,.016,0.10,f,oben=J['Spine'][2]+.005*g,groesse=(768,384)); T.append(t); zo=rk['z0']; ro=rad
        bein=k['W'][:,[NR[x+y] for x in('Left','Right') for y in('UpperLeg','LowerLeg','Foot')]].sum(1); sa=s
        if k['name']=='frau': raus.append(lambda V:(V[:,2]<zo-.02)&(V[:,2]>max(sa+.012,.284))&(k['W'][:,ARM].sum(1)<.5))
        else: raus.append(lambda V:(V[:,2]<zo-.02)&(V[:,2]>sa+.06)&(k['W'][:,ARM].sum(1)<.5))
    if 'jacke' in p:
        a,s,f=p['jacke']; lang=s<J['LeftUpperLeg'][2]-.2; dk=.018 if lang else .014; aermelbild(k,B,a,f); t,rum=rumpf(k,B,a,s,dk,.42 if a=='maedchen' else .24 if lang else .06,f,groesse=(640,640) if lang else (640,448),taille=.0 if a!='dame' else .012); T.append(t); T+=aermel(k,B,a,.985,.014 if lang else .012,f); arm=.985
    if 'schuerze' in p:
        k2=dict(k); 
        if T: V2=np.concatenate([k['V']]+[t['V'] for t in T[:2]]); W2=np.concatenate([k['W']]+[t['W'] for t in T[:2]]); k2.update(V=V2,W=W2)
        s=p['schuerze']; t,_=rumpf(k2,B,'schuerze',s,.020,.05,0.,oben=J['Neck'][2]-.14*g,vorn=.98); T.append(t)
        z=J['Spine'][2]+.02*g; P=rumpfpunkte(k2); P=P[np.abs(P[:,2]-z)<.07]; m=np.array([0,(P[:,1].min()+P[:,1].max())/2]); h=huelle(P[:,:2]-m)+.026; a=PH[::4]; X=np.stack([np.r_[h,h[0]][::4]*np.sin(a),m[1]-np.r_[h,h[0]][::4]*np.cos(a),0*a+z],-1); X=np.stack([X+[0,0,.018],X-[0,0,.018]]); V,F,u=gitter(X,uvp(B,'leinen',np.linspace(0,1,len(a))[None].repeat(2,0),np.array([[0.],[.2]]).repeat(len(a),1)),True); T.append(teil(V,F,u,nahgewicht(k,V)))
        for vz in(-1,1):
            q=[]; P=rumpfpunkte(k2)
            for zz in np.linspace(J['Neck'][2]-.15*g,J['Neck'][2]+.005*g,5):
                xx=vz*np.interp(zz,[J['Neck'][2]-.15*g,J['Neck'][2]+.005*g],[.085,.075])*g; pq=P[(np.abs(P[:,2]-zz)<.03)&(np.abs(P[:,0]-xx)<.03)]; q.append((xx,(pq[:,1].min() if len(pq) else -.1)-.010,zz+.005))
            V,F,u=rohr(B,'leinen',q,.009,6); T.append(teil(V,F,u,nahgewicht(k,V)))
    if p.get('pelz'): T+=halstuch(k,B,'pelz',.042)
    if 'haube' in p:
        m=KOPF[k['name']]; T+=kopfhaube(k,B,{'tuch':'tuch','rot':'blume'}[p['haube']],(m['kr']+.012,m['kinn']+.005,.95),True,.010)
    if p.get('bubi') : m=KOPF[k['name']]; T+=kopfhaube(k,B,'haar',(m['kr']+.01,m['mund']-.035,.86),False,.010)
    if 'haube' in p or p.get('bubi'):
        def verdeckt(V,m=KOPF[k['name']]): ph=np.abs(np.arctan2(V[:,0],-(V[:,1]-m['y']-.01))); return (k['W'][:,NR['Head']]>.5)&(((ph>1.25)&(V[:,2]>m['mund']))|(V[:,2]>m['top']-.05))
        raus.append(verdeckt)
    if p.get('zopf'): m=KOPF[k['name']]; T+=zoepfe(k,B)
    if 'hut' in p: t,hutweg,hutlinie=hut(k,B,p['hut']); T+=t
    if p.get('bubi') and hutweg:  # Haarschale unter dem Hut kappen
        for i,t in enumerate(T):
            if t['W'][:,NR['Head']].min()>.99 and t['V'][:,2].max()>KOPF[k['name']]['top']-.03 and t is not T[-1]:
                T[i]=kappen(t,-hutlinie(t['V'])-.012)
    if 'bart' in p: T+=bart(k,B,p['bart'])
    if p.get('brille'): T+=brille(k,B)
    for d in p.get('dabei',[]): T+=gepaeck(k,B,d,haltung[p.get('trage','')])
    rest=koerperrest(k,rum,arm,hutweg,None,(lambda V:np.any([f(V) for f in raus],0)) if raus else None)
    return zusammen([rest]+T)
